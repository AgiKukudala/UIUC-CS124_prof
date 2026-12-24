---
summary: Add and remove values in a linked list by changing references, keep first and last positions fast, and compare its costs with an array-backed list.
---

## Relinking instead of shifting

A linked list records its order in references. Each node holds a value and a `next` reference, `head` refers to the first node, and the last node's `next` is `null`. Adding a value at the front is `head = new Node(value, head);`, and reaching position `i` takes `i` steps from the head.

That design changes what insertion means. In an array, making room in the middle means moving every later value. In a chain, no value moves at all. You change one or two references so that the walk goes through a new node, or goes around an old one.

The work is small, but it is easy to get wrong. A node that nothing refers to any more cannot be reached again, so one assignment in the wrong order can lose most of your list. Draw the boxes before you write the code.

## Inserting in the middle

To put 25 between 20 and 30, you need a reference to the node **before** the gap. Call it `before`.

```text
                  before
                    |
                    v
head -> [10] -----> [20] -----> [30] -> null
```

Two references have to change, and the order matters. First point the new node at the node that will follow it. Then point `before` at the new node.

```text
Step 1: added.next = before.next;

head -> [10] -----> [20] -----> [30] -> null
                                 ^
                    [25] --------+

Step 2: before.next = added;

head -> [10] -----> [20]        [30] -> null
                      |          ^
                      +--> [25] -+
```

After step 1 nothing in the list has changed, since no existing node refers to the new one. Step 2 makes it part of the chain.

Now try the other order. If `before.next = added;` runs first, the only reference to the node holding 30 is overwritten. Then `added.next = before.next;` reads `added` itself, so the new node links to itself. The rest of the list is gone, and a walk would circle forever.

With a constructor that takes the next node, both steps fit on one line, in the safe order:

```java part
before.next = new Node(value, before.next);
```

The right side is finished first, using the old `before.next`, and only then assigned.

To insert at position `index`, the node before the gap is at `index - 1`. Position 0 has no node before it, so it is handled separately: there the reference to change is `head`.

## Removing a node

To remove a node, make its predecessor skip over it. Here `before` holds 10, and the node to remove holds 20.

```text
before.next = before.next.next;

head -> [10] ----------------+
                             v
                    [20] -> [30] -> null
```

The node holding 20 still exists for a moment and still refers to 30. But nothing in the list refers to it, so a walk never visits it. Java reclaims unreachable objects on its own; there is no delete statement.

The first node again needs its own case, because no node comes before it: `head = head.next;`. Removing the last node needs no special case. There `before.next.next` is `null`, which is exactly what the new last node should hold. Removing from an empty list is an error, and checking the index first catches it.

Save the value before you unlink, so that you can return it. Here is a complete list that implements the `IntList` interface:

```java
interface IntList {
  int size();
  int get(int index);
  void set(int index, int value);
  void add(int index, int value);
  int remove(int index);
}

class LinkedIntList implements IntList {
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

  private void check(int index, int limit) {
    if (index < 0 || index >= limit) {
      throw new IllegalArgumentException("bad index " + index);
    }
  }

  private Node nodeAt(int index) {
    Node current = head;
    for (int i = 0; i < index; i++) {
      current = current.next;
    }
    return current;
  }

  public int size() {
    return size;
  }

  public int get(int index) {
    check(index, size);
    return nodeAt(index).value;
  }

  public void set(int index, int value) {
    check(index, size);
    nodeAt(index).value = value;
  }

  public void add(int index, int value) {
    check(index, size + 1);
    if (index == 0) {
      head = new Node(value, head);
    } else {
      Node before = nodeAt(index - 1);
      before.next = new Node(value, before.next);
    }
    size++;
  }

  public int remove(int index) {
    check(index, size);
    int removed;
    if (index == 0) {
      removed = head.value;
      head = head.next;
    } else {
      Node before = nodeAt(index - 1);
      removed = before.next.value;
      before.next = before.next.next;
    }
    size--;
    return removed;
  }
}

IntList list = new LinkedIntList();
list.add(0, 10);
list.add(1, 30);
list.add(1, 20);
System.out.println(list.get(0) + " " + list.get(1) + " " + list.get(2));
System.out.println(list.remove(2));
System.out.println(list.remove(0));
System.out.println(list.get(0) + " " + list.size());
```

```output
10 20 30
30
10
20 1
```

The code after the class only uses `IntList` methods. An array-backed list written for the same interface would print the same four lines. What differs is how long each call takes.

## Keeping a tail reference

Adding at the end of this list means walking all of it to find the last node, which is `O(n)`. A second field, `tail`, that always refers to the last node removes the walk.

```java
class Line {
  private class Node {
    private int ticket;
    private Node next;

    private Node(int setTicket) {
      ticket = setTicket;
    }
  }

  private Node head;
  private Node tail;

  void addLast(int ticket) {
    Node added = new Node(ticket);
    if (head == null) {
      head = added;
    } else {
      tail.next = added;
    }
    tail = added;
  }

  int removeFirst() {
    int ticket = head.ticket;
    head = head.next;
    if (head == null) {
      tail = null;
    }
    return ticket;
  }
}

Line line = new Line();
line.addLast(7);
line.addLast(8);
System.out.println(line.removeFirst());
System.out.println(line.removeFirst());
line.addLast(9);
System.out.println(line.removeFirst());
```

```output
7
8
9
```

The empty list is the case to watch. There is no old last node to link from, so `head` itself must be set. In the other direction, removing the only node has to clear `tail` as well as `head`. Otherwise `tail` keeps referring to a node that has left the list.

Every method that can change which node is last must now keep `tail` right, just as every change must keep `size` right.

## Links in both directions

A tail reference does **not** make removing the last value fast. To remove it, you need the node before it, so that its `next` can become `null`. Nodes only point forward, so the only way to find that node is to walk from the head.

A **doubly linked list** gives each node a second reference, `prev`, to the node before it.

```text
       +------+      +------+      +------+
null <-| prev |<-----| prev |<-----| prev |
       |  10  |      |  20  |      |  30  |
       | next |----->| next |----->| next |-> null
       +------+      +------+      +------+
          ^                           ^
         head                        tail
```

Now `tail.prev` is the new last node, found in one step:

```java part
tail = tail.prev;
tail.next = null;
```

(A list with only one node needs the empty case, as before.) Removing at the end becomes `O(1)`. The price is an extra reference in every node and more assignments to get right on every change. Java's own `java.util.LinkedList` is doubly linked.

Count what "both directions" costs when you write one. Inserting in the middle of a doubly linked list changes four references: the new node's `prev` and `next`, the `next` of the node before it, and the `prev` of the node after it. Missing one leaves a list that looks right when walked forward and wrong when walked backward.

When a program only touches the two ends, linked lists shine. A line of waiting customers adds at the back and serves from the front, and both take constant time however long the line grows.

## Array list or linked list

Here `n` is the size of the list. The linked column assumes a `tail` reference.

| Operation | Array-backed | Singly linked | Doubly linked |
| --- | --- | --- | --- |
| `get` or `set` in the middle | `O(1)` | `O(n)` | `O(n)` |
| add at the front | `O(n)` | `O(1)` | `O(1)` |
| add at the end | `O(1)` amortized | `O(1)` | `O(1)` |
| remove at the front | `O(n)` | `O(1)` | `O(1)` |
| remove at the end | `O(1)` | `O(n)` | `O(1)` |
| add or remove in the middle | `O(n)` | `O(n)` | `O(n)` |

The last row surprises people. A linked list does not shift values, but it has to **walk** to the middle before it can relink. The relinking is `O(1)` and the walk is `O(n)`. An array finds the middle at once and then spends `O(n)` shifting.

To review the Big-O behind the table: `O(1)` means the work does not depend on the size of the list, and `O(n)` means that doubling the list can double the work. These are worst cases. `get(0)` on a linked list is quick, but `get` as a whole is `O(n)` because the position asked for might be the last.

So choose by what your program does most. Reading by position favors the array. Heavy traffic at the front favors linking. When neither matters much, the array-backed `ArrayList` is the usual choice: it uses less memory, and values that sit side by side are quicker for a computer to read.

The same method can be fast on one kind of list and slow on the other. `list.add(0, x)` repeated `n` times is `O(n^2)` in total for an array-backed list and `O(n)` for a linked one. A loop of `get(i)` calls is `O(n)` for the array and `O(n^2)` for the chain.

!!! warning "Common mistake: assuming linked means fast at inserting"
    If your code finds the insertion point by position or by searching, the finding already costs `O(n)`. Linking only saves time when you are at the right node already, or at an end.

## Recap

- To insert after `before`: link the new node forward first, then link `before` to it.
- To remove after `before`: `before.next = before.next.next;`.
- The first position has no predecessor, so `head` is what changes.
- Check the empty list, the only node, the first position and the last position.
- A `tail` reference makes adding at the end `O(1)`. It must be updated whenever the last node changes.
- A singly linked list still needs `O(n)` to remove the last node. A doubly linked list does it in `O(1)`.
- Arrays win at access by position. Linked lists win when the work is at the ends.
