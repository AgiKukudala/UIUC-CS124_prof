---
summary: A binary search tree keeps smaller values to the left and larger to the right, so searching and inserting follow one path, fast only when balanced.
---

## Searching without a clue

To find a value in an ordinary binary tree, you may have to look at every node. When the node at the root is not the one you want, nothing tells you whether to go left or right, so you must try both. With a million values, that is up to a million comparisons.

Think of a dictionary. You do not read it from the first page. You open it, see whether your word comes earlier or later, and ignore everything on the wrong side. A tree can allow the same thing if its values are arranged by a rule.

## The ordering rule

A **binary search tree** (BST) is a binary tree in which, at **every** node:

- all values in the left subtree are **smaller** than the node's value, and
- all values in the right subtree are **larger**.

Here the trees hold no duplicate values.

```text
          50
        /    \
      30      70
     /  \    /  \
   20    40 60   80
```

Check the root: 30, 20 and 40 are all below 50, and 70, 60 and 80 are all above it. Then check 30 and 70 in the same way.

The rule is about whole **subtrees**, not only children. Look at this tree:

```text
          50
        /    \
      30      70
     /  \
   20    60
```

Every child is on the correct side of its own parent: 60 is larger than 30, so it sits to the right of 30. It is still **not** a search tree. The node 60 is in the left subtree of 50, and 60 is not smaller than 50. A search for 60 would start at 50, go right, and never find it.

A useful way to think about it is that each position in the tree has a **range** of values allowed there. The root may hold anything. Its left subtree is limited to values below 50, and its right subtree to values above 50. Every further step narrows the range again. The empty place to the right of 30 allows only values between 30 and 50, which is why 60 cannot be there.

!!! warning "Common mistake: checking only parent and child"
    A tree can pass a test that compares each node with its two children and still break the rule. Each value has to fit every ancestor above it, not only the nearest one.

The rule is a promise that code relies on. The class of the nodes is the same as for any binary tree, and nothing in it enforces the order.

## Following one path

To search for a target, compare it with the value at the current node. If they are equal, you are done. If the target is smaller, it can only be in the left subtree. Otherwise it can only be in the right subtree. Running out of nodes means it is not there.

```java
public class Node {
  public int value;
  public Node left;
  public Node right;

  public Node(int setValue) {
    value = setValue;
  }

  public Node(int setValue, Node setLeft, Node setRight) {
    value = setValue;
    left = setLeft;
    right = setRight;
  }
}

boolean contains(Node node, int target) {
  if (node == null) {
    return false;
  }
  if (target == node.value) {
    return true;
  }
  if (target < node.value) {
    return contains(node.left, target);
  }
  return contains(node.right, target);
}

Node root = new Node(50,
    new Node(30, new Node(20), new Node(40)),
    new Node(70, new Node(60), new Node(80)));
System.out.println(contains(root, 60));
System.out.println(contains(root, 35));
```

```output
true
false
```

Searching for 60 compares it with 50 (go right), then 70 (go left), then finds 60. Searching for 35 goes 50, 30, 40 and then to the missing left child of 40.

It helps to say what you know at each step. After going right from 50, the target can only be above 50. After then going left from 70, it can only be between 50 and 70. The method does not store these limits; the path it takes enforces them.

Compare this with searching an unordered tree, which calls itself on **both** sides. Here each call makes **at most one** recursive call. The subtree you skip is ruled out completely.

Since you never come back to a node, a loop works as well as recursion. This version replaces the current node with one of its children:

```java
public class Node {
  public int value;
  public Node left;
  public Node right;

  public Node(int setValue) {
    value = setValue;
  }

  public Node(int setValue, Node setLeft, Node setRight) {
    value = setValue;
    left = setLeft;
    right = setRight;
  }
}

boolean containsLoop(Node root, int target) {
  Node current = root;
  while (current != null) {
    if (target == current.value) {
      return true;
    }
    if (target < current.value) {
      current = current.left;
    } else {
      current = current.right;
    }
  }
  return false;
}

System.out.println(containsLoop(new Node(8, new Node(3), new Node(10)), 10));
```

```output
true
```

## Inserting a value

A new value has to go where a search for it would look. So follow the search path until you fall off the tree, and put a new leaf in that empty place.

The neat way to write this is a method that **returns the root of the subtree** after inserting. For an empty subtree, the answer is a new node. Otherwise the method inserts into one side, stores the result back into that side, and returns the node it was given:

```java
public class Node {
  public int value;
  public Node left;
  public Node right;

  public Node(int setValue) {
    value = setValue;
  }

  public Node(int setValue, Node setLeft, Node setRight) {
    value = setValue;
    left = setLeft;
    right = setRight;
  }
}

Node insert(Node node, int value) {
  if (node == null) {
    return new Node(value);
  }
  if (value < node.value) {
    node.left = insert(node.left, value);
  } else if (value > node.value) {
    node.right = insert(node.right, value);
  }
  return node;
}

Node root = null;
root = insert(root, 50);
root = insert(root, 70);
root = insert(root, 30);
root = insert(root, 60);
System.out.println(root.value);
System.out.println(root.left.value);
System.out.println(root.right.left.value);
```

```output
50
30
60
```

Inserting 60 goes right from 50 and left from 70, finds `null`, and returns a new node, which the call for 70 stores in its `left`. The other assignments on the way back store what was already there. A value equal to the node's matches neither branch, so inserting a duplicate changes nothing.

!!! warning "Common mistake: ignoring the returned node"
    `insert(node.left, value);` on its own creates the new node and loses it. So does `insert(root, 50);` when `root` is `null`: assigning to the parameter inside the method cannot change the caller's variable. Always write `root = insert(root, value);`.

Here is the tree growing, one insert at a time:

```text
 after 50     after 70     after 30       after 60

    50           50            50             50
                   \          /  \          /    \
                    70       30    70      30      70
                                                  /
                                                60
```

Existing nodes never move. Each new value becomes a leaf, so the first value inserted stays at the root for good, and the early values decide the shape of everything that follows.

## Smallest, largest and order

The smallest value is found by going left until there is no left child. That node may still have a right child. The largest is found the same way on the right. Neither needs a single comparison of values.

The rule also gives you sorted order for free. Visit the whole left subtree, then the node, then the whole right subtree. This is called an **in-order traversal**:

```java
public class Node {
  public int value;
  public Node left;
  public Node right;

  public Node(int setValue) {
    value = setValue;
  }

  public Node(int setValue, Node setLeft, Node setRight) {
    value = setValue;
    left = setLeft;
    right = setRight;
  }
}

void printInOrder(Node node) {
  if (node != null) {
    printInOrder(node.left);
    System.out.println(node.value);
    printInOrder(node.right);
  }
}

printInOrder(new Node(50, new Node(30, null, new Node(40)), new Node(70)));
```

```output
30
40
50
70
```

This visits every node, so it takes `O(n)` time.

## Balanced against lopsided

A search or an insert looks at one node per level, so its cost depends on the **height** of the tree. The same values can make trees of very different heights, depending on the order in which they arrive.

Insert 40, 20, 60, 10, 30, 50, 70 and you get a **balanced** tree, one whose two sides are about equally deep at every node:

```text
          40
        /    \
      20      60
     /  \    /  \
   10    30 50   70
```

Insert the same values as 10, 20, 30, 40, 50, 60, 70. Each is larger than everything before it, so each goes to the right:

```text
10
  \
   20
     \
      30
        \
         40
           \
            50
              \
               60
                 \
                  70
```

This **lopsided** tree is a linked list in disguise. Looking for 70 takes seven comparisons instead of three.

In a balanced tree, each step down discards about half of what is left. You can only halve `n` about `log n` times, so the height is `O(log n)`.

| Operation | Balanced tree | Lopsided tree (a chain) |
| --- | --- | --- |
| Search | `O(log n)` | `O(n)` |
| Insert | `O(log n)` | `O(n)` |
| Visit all in order | `O(n)` | `O(n)` |

With a million values, a balanced tree needs about 20 comparisons and a chain may need a million. Sorted input, which is common, is exactly what produces the chain. The `insert` above does nothing to prevent it. There are search trees that rearrange themselves to stay balanced, but the ordering rule alone does not.

## Recap

- In a binary search tree, everything in a node's left subtree is smaller and everything in its right subtree is larger.
- Search compares and goes one way, never both.
- Insert adds a new leaf where the search ends. Keep what it returns: `root = insert(root, value);`.
- The smallest value is at the far left, the largest at the far right.
- An in-order traversal gives the values in increasing order.
- Search and insert cost one step per level: `O(log n)` when balanced, `O(n)` when lopsided.
