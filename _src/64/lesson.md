---
summary: Build your own map from an array of linked lists, and see how buckets let put and get find a key without searching everything.
---

## The cost of looking things up

You have used a `HashMap` many times: give it a key, and it hands back the value stored with that key. Now you will build one yourself, because the way it works is one of the most useful ideas in programming.

The obvious approach uses something you already know. Keep the pairs in a list, and to look up a key, walk down the list comparing keys until you find it. That works, but the walk is linear. With ten pairs nobody cares. With a million pairs, one lookup may compare a million keys, and a program that does a million lookups may make around half a trillion comparisons.

An array is different. Getting `a[5000]` takes the same time as getting `a[0]`, because the computer can go straight there. The difficulty is that an array wants an `int` index, and your keys are names, words or other objects. So the plan has two parts:

1. Turn the key into an `int`.
2. Use that `int` to pick one position in an array, and search only there.

## An array of linked lists

Several keys may end up at the same position, so each position has to hold more than one pair. The structure that does this is an array of linked lists. It is called a **hash table**, and each position in the array, together with its list, is called a **bucket**.

```text
buckets (length 4)

  index 0    [ ] -> (8, "kiwi") -> (4, "fig") -> null
  index 1    [ ] -> null
  index 2    [ ] -> (6, "plum") -> null
  index 3    [ ] -> (3, "date") -> null
```

Here the keys are numbers, and the values are fruit names. Bucket 0 holds two pairs, bucket 1 is empty, and the other two buckets hold one pair each. To find the key 6, you go straight to bucket 2 and look at the short list there. The other pairs are never examined.

Each node in a list holds a key, a value and a reference to the next node. The map should work with any kind of object, so the key and the value are both declared as `Object`, the class that every other class extends.

```java
class Node {
  Object key;
  Object value;
  Node next;

  Node(Object setKey, Object setValue, Node setNext) {
    key = setKey;
    value = setValue;
    next = setNext;
  }
}

Node[] buckets = new Node[4];
buckets[0] = new Node(4, "fig", null);
buckets[0] = new Node(8, "kiwi", buckets[0]);
System.out.println(buckets[0].key + " " + buckets[0].next.key);
System.out.println(buckets[1]);
```

```output
8 4
null
```

A new array of nodes holds `null` everywhere, which is exactly what an empty bucket should be. The third argument of the constructor is the node that comes after the new one. Passing the current first node, `buckets[0]`, puts the new pair at the front of the list without walking it. When you write `4` where an `Object` is expected, Java boxes it into an `Integer`.

## From key to bucket

Every object has a method called `hashCode` that returns an `int`. It is inherited from `Object`, and classes such as `String` and `Integer` override it. For now, treat it as ready made. You need to know three things about it: objects that are equal according to `equals` return the same number, two different objects are allowed to return the same number, and the number can be negative. The next lesson explains how such numbers are produced and how to write the method yourself.

```java
Integer number = 42;
String letter = "a";
System.out.println(number.hashCode());
System.out.println(letter.hashCode());
System.out.println("cat".hashCode());
```

```output
42
97
98262
```

A hash code can be far bigger than your array. The remainder operator brings it into range: with 4 buckets, you want a number from 0 to 3. But `%` alone has a trap. In Java, the remainder of a negative number is negative or zero:

```java
System.out.println(-7 % 4);
System.out.println(Math.floorMod(-7, 4));
System.out.println(Math.floorMod(7, 4));
```

```output
-3
1
3
```

`-3` is not a valid index. The method `Math.floorMod(a, n)` returns a result from 0 to `n - 1` whenever `n` is positive, even if `a` is negative. For an `a` that is zero or positive, it gives the same answer as `%`.

You might think of `Math.abs(hash) % n` instead. It fails for one value. An `int` reaches from -2147483648 to 2147483647, so there is no positive `int` to match the smallest one, and `Math.abs` hands it back still negative:

```java
System.out.println(Math.abs(Integer.MIN_VALUE));
System.out.println(Math.abs(Integer.MIN_VALUE) % 6);
System.out.println(Math.floorMod(Integer.MIN_VALUE, 6));
```

```output
-2147483648
-2
4
```

A real string can have that hash code, so this is not only a theoretical case. Use `floorMod`.

## Putting a pair in

The method `put` stores a value under a key. A map holds each key **at most once**, so there are two cases. If the key is already there, replace its value. If it is not, add a node. You can only tell which case you have after looking through the whole bucket.

```java
public class SimpleMap {
  private class Node {
    private Object key;
    private Object value;
    private Node next;

    Node(Object setKey, Object setValue, Node setNext) {
      key = setKey;
      value = setValue;
      next = setNext;
    }
  }

  private Node[] buckets = new Node[8];
  private int size = 0;

  private int indexFor(Object key) {
    return Math.floorMod(key.hashCode(), buckets.length);
  }

  public void put(Object key, Object value) {
    int index = indexFor(key);
    for (Node node = buckets[index]; node != null; node = node.next) {
      if (node.key.equals(key)) {
        node.value = value;
        return;
      }
    }
    buckets[index] = new Node(key, value, buckets[index]);
    size++;
  }

  public int size() {
    return size;
  }
}

SimpleMap ages = new SimpleMap();
ages.put("Ana", 19);
ages.put("Ben", 22);
ages.put("Ana", 20);
System.out.println(ages.size());
```

```output
2
```

There were three calls to `put` and there are two pairs, because the third call found `"Ana"` and changed the value in place. The loop uses a node variable instead of a counter: it starts at the first node of the bucket and follows `next` until it runs off the end. For an empty bucket the body never runs.

The comparison is `node.key.equals(key)`, not `==`. Two separate `String` objects can spell the same word, and a map should treat them as one key.

!!! warning "Common mistake: adding inside the loop"
    Do not add the new node in an `else` inside the loop. That adds a node as soon as **one** key differs, even if the matching key is further down the list. Add only after the loop has finished without finding the key.

This map does not accept `null` as a key: `null.hashCode()` would throw a `NullPointerException`. Java's `HashMap` does allow one `null` key, by treating it specially.

## Getting a value back

`get` follows the same path. It computes the bucket, walks that one list, and returns the value of the node whose key matches. If no node matches, it returns `null`.

```java
public class SimpleMap {
  private class Node {
    private Object key;
    private Object value;
    private Node next;

    Node(Object setKey, Object setValue, Node setNext) {
      key = setKey;
      value = setValue;
      next = setNext;
    }
  }

  private Node[] buckets = new Node[8];

  private int indexFor(Object key) {
    return Math.floorMod(key.hashCode(), buckets.length);
  }

  public void put(Object key, Object value) {
    Node node = find(key);
    if (node != null) {
      node.value = value;
    } else {
      int index = indexFor(key);
      buckets[index] = new Node(key, value, buckets[index]);
    }
  }

  private Node find(Object key) {
    for (Node node = buckets[indexFor(key)]; node != null; node = node.next) {
      if (node.key.equals(key)) {
        return node;
      }
    }
    return null;
  }

  public Object get(Object key) {
    Node node = find(key);
    if (node == null) {
      return null;
    }
    return node.value;
  }

  public boolean containsKey(Object key) {
    return find(key) != null;
  }
}

SimpleMap capitals = new SimpleMap();
capitals.put("Peru", "Lima");
capitals.put("Kenya", "Nairobi");
String city = (String) capitals.get("Peru");
System.out.println(city);
System.out.println(capitals.get("Chad"));
System.out.println(capitals.containsKey("Kenya"));
```

```output
Lima
null
true
```

The search now lives in one private helper, `find`, and three public methods share it.

Because `get` returns an `Object`, the caller has to cast the result before using it as a `String`. If someone had stored a number under `"Peru"`, that cast would compile and then throw a `ClassCastException`. A later lesson on generics removes this weakness.

`get` returning `null` can mean two things: the key is missing, or the key is there and its value is `null`. When the difference matters, ask `containsKey`.

## Load and performance

How fast is `get`? It does a fixed amount of work to find the bucket, and then it walks one list. All the cost is in the length of that list.

The average length is the number of pairs divided by the number of buckets. That ratio is called the **load factor**. With 6 pairs in 8 buckets it is 0.75. With 8000 pairs in 8 buckets it is 1000, and each lookup walks a long list: the array is barely helping.

The average only helps if the pairs are spread out. Suppose every key had the same hash code. All pairs would land in one bucket, and the map would be a single linked list with a lot of empty slots beside it.

| Situation | Time for `get` or `put` with `n` pairs |
| --- | --- |
| Keys spread out, load factor kept small | Constant on average, `O(1)` |
| All keys in one bucket | Linear, `O(n)` |

A `put` of a new key is not faster than a `get`, even though adding at the front of a list is instant. It first has to search the list to be sure the key is not already there.

## Growing the table

To keep the lists short as pairs arrive, the map needs more buckets. An array cannot grow, so you make a bigger one and move every node into it. This is called **resizing**, or rehashing.

You cannot copy bucket 3 to bucket 3. The index depends on the length of the array, so each key's index has to be computed again. With 4 buckets, the key 6 goes to index 2. With 8 buckets, it goes to index 6.

```java part
private void grow() {
  Node[] old = buckets;
  buckets = new Node[old.length * 2];
  for (Node head : old) {
    for (Node node = head; node != null; node = node.next) {
      int index = indexFor(node.key);
      buckets[index] = new Node(node.key, node.value, buckets[index]);
    }
  }
}
```

Assigning the new array to `buckets` first matters, because `indexFor` uses `buckets.length`. The method builds fresh nodes, so it never changes a `next` reference in the list it is still walking.

A resize takes linear time, since it touches every pair. It happens rarely, though: doubling means the next one is twice as far away, so the cost spread over all the calls to `put` stays constant on average. Java's `HashMap` resizes when the load factor passes 0.75 by default.

Nothing here keeps the keys in order. Which bucket a key lands in depends on its hash code, not on when you added it or where it falls in the alphabet. That is why you should never rely on the order in which a hash map lists its keys.

## Recap

- A hash table is an array of linked lists. Each list is a bucket.
- The bucket for a key is `Math.floorMod(key.hashCode(), buckets.length)`. Plain `%` can give a negative index, and so can `Math.abs` for one value.
- `put` searches the bucket with `equals`, replaces the value if the key is found, and adds a node only if it is not.
- `get` searches one bucket and returns `null` if the key is absent.
- The load factor is pairs divided by buckets. Keeping it small makes `get` and `put` constant time on average. The worst case is linear.
- Resizing needs a new index for every key.
