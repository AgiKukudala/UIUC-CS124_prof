---
summary: A linked list stores each value in its own node with a reference to the next one; learn to build a chain, walk it, and reach values by position.
---

## A list without shifting

An array-backed list keeps its values side by side, which is why `get(i)` is instant. The same rule causes its trouble: to insert at the front, every value has to move over, and when the array is full everything has to be copied.

A **linked list** drops the side-by-side rule. Each value lives in its own small object, wherever Java happens to put it, and each object holds a reference to the object that comes after it. The order of the list is recorded in those references, not in positions in memory.

Think of a scavenger hunt. You are handed only the first clue. Each clue tells you something and says where the next one is hidden. You can reach all of them, but only by following them in order.

## Nodes and links

One of those small objects is called a **node**. It has a field for a value and a field, usually named `next`, that refers to another node. The type of `next` is the class itself:

```java
class Node {
  int value;
  Node next;

  Node(int setValue, Node setNext) {
    value = setValue;
    next = setNext;
  }
}

Node third = new Node(30, null);
Node second = new Node(20, third);
Node head = new Node(10, second);
System.out.println(head.value);
System.out.println(head.next.value);
System.out.println(head.next.next.value);
```

```output
10
20
30
```

A class that has a field of its own type is not a problem. The field does not contain another node. It holds a **reference** to one, or `null`. The last node's `next` is `null`, which marks the end of the chain.

```text
head
 |
 v
+----+------+      +----+------+      +----+------+
| 10 | next-|----->| 20 | next-|----->| 30 | null |
+----+------+      +----+------+      +----+------+
                    second             third
```

The variable `head` refers to the first node. It is the only thing you need to keep in order to reach the whole list, because each node leads to the next. An empty list is simply a `head` that is `null`.

Read `head.next.next.value` one dot at a time: start at the first node, move to the next, move once more, and take that node's value.

The nodes were created from the last to the first, because the constructor needs the following node to exist already. That order also gives a short way to build a chain from an array: go backwards, and put each new node in front of the chain so far.

```java part
Node head = null;
for (int i = values.length - 1; i >= 0; i--) {
  head = new Node(values[i], head);
}
```

On the right side, `head` is still the old front, so the new node links to it. Then the assignment makes the new node the front.

## Walking the chain

To visit every node, use a second variable as a finger that moves along the chain. It starts at the head and repeatedly jumps to `next` until it falls off the end.

```java
class Node {
  int value;
  Node next;

  Node(int setValue, Node setNext) {
    value = setValue;
    next = setNext;
  }
}

Node head = new Node(5, new Node(8, new Node(2, null)));
Node current = head;
int total = 0;
while (current != null) {
  System.out.println("at " + current.value);
  total += current.value;
  current = current.next;
}
System.out.println("total " + total);
```

```output
at 5
at 8
at 2
total 15
```

`current = current.next;` changes which node `current` refers to. It does not change any node, and it does not move `head`. After the loop, `current` is `null` and the list is exactly as it was.

The condition matters. `while (current != null)` runs the body once for every node, and not at all for an empty list. `while (current.next != null)` stops **on** the last node without processing it, and throws a `NullPointerException` if the list is empty.

!!! warning "Common mistake: walking with head"
    `head = head.next;` also moves along, but it throws away your only reference to the front of the list. The nodes you pass can no longer be reached. Copy `head` into another variable first.

## Searching a chain

A search is a walk that can stop early. This method reports the position of the first node holding `target`, or -1 if no node does. Since nodes do not know their own positions, the method counts while it moves.

```java
class Node {
  int value;
  Node next;

  Node(int setValue, Node setNext) {
    value = setValue;
    next = setNext;
  }
}

int indexOf(Node head, int target) {
  int index = 0;
  Node current = head;
  while (current != null) {
    if (current.value == target) {
      return index;
    }
    current = current.next;
    index++;
  }
  return -1;
}

Node head = new Node(6, new Node(3, new Node(6, null)));
System.out.println(indexOf(head, 3));
System.out.println(indexOf(head, 6));
System.out.println(indexOf(head, 9));
System.out.println(indexOf(null, 6));
```

```output
1
0
-1
-1
```

Returning inside the loop ends the walk at the first match, so the second 6 is never reached. The last call passes an empty list. The loop condition is false at once, and no special case is needed.

In the worst case, a missing target, the search visits all `n` nodes, so it is `O(n)`. Searching an unsorted array is `O(n)` too. Linking makes a search no faster and no slower in Big-O terms.

Watch the order of the two statements at the bottom of the loop when you write one of these. `current` moves and `index` counts, once each per node. If `current = current.next` ends up inside the `if`, a first node that does not match is examined forever.

A condition that looks at the value also needs care. In `while (current != null && current.value != target)`, the `null` test has to come first. Java evaluates `&&` from the left and stops when the left side is false, so `current.value` is only read when there is a node to read.

## A list class with an inner class

Code that uses a list should not have to handle nodes. So you put the chain inside a class that keeps `head` private. The node class is only meaningful to the list, so you can declare it inside the list class. A class declared inside another class is called an **inner class**.

```java
class LinkedIntList {
  private class Node {
    private int value;
    private Node next;

    private Node(int setValue, Node setNext) {
      value = setValue;
      next = setNext;
    }
  }

  private Node head;

  LinkedIntList(int[] values) {
    for (int i = values.length - 1; i >= 0; i--) {
      head = new Node(values[i], head);
    }
  }

  String show() {
    String result = "";
    for (Node current = head; current != null; current = current.next) {
      result += "[" + current.value + "]";
    }
    return result;
  }
}

LinkedIntList list = new LinkedIntList(new int[] {4, 9, 1});
System.out.println(list.show());
```

```output
[4][9][1]
```

Marking `Node` as `private` means no code outside `LinkedIntList` can name it, so nobody else can rewire your chain. The list's own methods can still use the node's private fields, because everything is inside the same outer class.

`show` walks with a `for` loop. It is the same walk as before: start, condition and step are written on one line.

## Getting and setting by position

The `IntList` operations `get` and `set` work with positions, but a chain has no index to jump to. To reach position 2 you start at the head and follow `next` twice. A private helper does the walking so that both methods can share it.

```java
class LinkedIntList {
  private class Node {
    private int value;
    private Node next;

    private Node(int setValue, Node setNext) {
      value = setValue;
      next = setNext;
    }
  }

  private Node head;
  private int size;

  LinkedIntList(int[] values) {
    for (int i = values.length - 1; i >= 0; i--) {
      head = new Node(values[i], head);
      size++;
    }
  }

  private Node nodeAt(int index) {
    if (index < 0 || index >= size) {
      throw new IllegalArgumentException("bad index " + index);
    }
    Node current = head;
    for (int i = 0; i < index; i++) {
      current = current.next;
    }
    return current;
  }

  int size() {
    return size;
  }

  int get(int index) {
    return nodeAt(index).value;
  }

  void set(int index, int value) {
    nodeAt(index).value = value;
  }
}

LinkedIntList list = new LinkedIntList(new int[] {4, 9, 1});
list.set(1, 7);
System.out.println(list.get(1));
System.out.println(list.get(2));
System.out.println(list.size());
```

```output
7
1
3
```

The loop in `nodeAt` runs exactly `index` times: zero times for the head, once for the second node. Checking the index first means you get a clear message instead of walking off the end into a `NullPointerException`.

`nodeAt` returns a reference to the node itself, not a copy. That is why `set` can assign to `value` and change what is stored in the list.

## Keeping track of size

A chain does not know how long it is, unlike an array with its `length`. You could count the nodes every time somebody asks:

```java part
int size() {
  int count = 0;
  for (Node current = head; current != null; current = current.next) {
    count++;
  }
  return count;
}
```

This is correct, but it walks the whole list, so it is `O(n)`. The class above keeps a `size` field instead and changes it whenever the number of nodes changes. Then `size()` is `O(1)`.

The price is a promise you must keep: every method that adds or removes a node also has to update `size`. If one forgets, the list will report the wrong length even though the chain is fine.

## Adding at the front

A new value can go in front of the chain without disturbing any node that is already there. It takes the same move you used to build a list from an array: create a node that links to the old front, and make `head` refer to it.

```java
class LinkedIntList {
  private class Node {
    private int value;
    private Node next;

    private Node(int setValue, Node setNext) {
      value = setValue;
      next = setNext;
    }
  }

  private Node head;
  private int size;

  void addFirst(int value) {
    head = new Node(value, head);
    size++;
  }

  String show() {
    String result = "";
    for (Node current = head; current != null; current = current.next) {
      result += "[" + current.value + "]";
    }
    return result;
  }
}

LinkedIntList list = new LinkedIntList();
list.addFirst(1);
list.addFirst(2);
list.addFirst(3);
System.out.println(list.show());
```

```output
[3][2][1]
```

Read the line in `addFirst` from the right. `new Node(value, head)` uses the **old** head as the new node's `next`. Only after the node exists is it assigned to `head`. An empty list needs no special case: the old head is `null`, so the new node is both the first and the last.

Because each value goes in front, they come out in the reverse of the order you added them. That is why building from an array runs from the back to the front. And `size++` sits right next to the line that creates the node, so the two cannot drift apart.

This takes the same few steps whether the list holds three values or three million, so it is `O(1)`. An array-backed list has to shift everything, which is `O(n)`.

## What it costs

Let `n` be the number of values in the list.

| Operation | Linked list | Array-backed list |
| --- | --- | --- |
| `get(i)`, `set(i, v)` | `O(n)` | `O(1)` |
| `get(0)`, the first value | `O(1)` | `O(1)` |
| `size()` with a field | `O(1)` | `O(1)` |
| add at the front | `O(1)` | `O(n)` |

Reaching position `i` takes `i` steps, so the worst case is `O(n)`. The classic trap is a loop like this:

```java part
for (int i = 0; i < list.size(); i++) {
  total += list.get(i);
}
```

It looks like one pass, but every `get` starts again from the head. It takes 0 steps, then 1, then 2, up to `n - 1`, which adds to about half of `n * n`. The loop is `O(n^2)`. Walking with `current = current.next` visits each node once and is `O(n)`.

Adding at the front is where linking pays off. Inserting at other positions and removing values come in the next lesson.

## Recap

- A node holds a value and a `next` reference. The last node's `next` is `null`.
- `head` refers to the first node. An empty list has `head == null`.
- Walk with a separate variable: `for (Node c = head; c != null; c = c.next)`.
- An inner class such as `private class Node` keeps the nodes hidden inside the list.
- `get(i)` and `set(i, v)` follow `i` links, so they are `O(n)`.
- Searching stops at the first match and is `O(n)` in the worst case.
- `head = new Node(v, head);` adds at the front in `O(1)`, and works on an empty list.
- A stored `size` is `O(1)`, but every change to the chain must keep it right.
- Calling `get(i)` inside a loop over a linked list makes the loop `O(n^2)`.
