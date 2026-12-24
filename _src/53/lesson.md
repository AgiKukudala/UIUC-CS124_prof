---
summary: A tree stores values in nodes that branch; learn the vocabulary, build a binary tree from a node class, and use recursion to add up and count it.
---

## When data branches

An array and a linked list have one thing in common: the values sit in a line. Each value has one neighbor before it and one after it. A lot of information is not shaped like that.

Think about the folders on a computer. A folder holds other folders, and each of those holds more. A family line branches the same way, and so does the knockout bracket of a sports tournament. So does a class hierarchy, where one superclass has several subclasses. Data arranged in levels like this is called **hierarchical**. One thing leads to several, each of which leads to several more.

A **tree** is a data structure for this shape. It is made of **nodes**, each holding a value, connected so that every node can lead to nodes below it. You already know the main ingredient from linked lists: a node is an object, and it connects to another node by holding a reference to it. The difference is that a list node holds one `next` reference, while a tree node can hold more than one.

In a **binary tree**, each node has at most two nodes below it, called its **left child** and its **right child**. Binary trees are the kind you will work with here.

## Words for trees

Here is a binary tree of six numbers. Trees are drawn upside down, with the start at the top.

```text
        8
      /   \
     3     10
    / \      \
   1   6      14
```

The words for its parts come from both family trees and real ones.

| Word | Meaning | In the drawing |
| --- | --- | --- |
| **root** | the one node at the top, where the tree starts | 8 |
| **child** | a node directly below another | 3 and 10 are children of 8 |
| **parent** | the node directly above | 10 is the parent of 14 |
| **leaf** | a node with no children | 1, 6 and 14 |
| **subtree** | a node together with everything below it | 3, 1 and 6 |
| **depth** | the number of steps from the root to a node | 8 has depth 0, 6 has depth 2 |
| **height** | the depth of the deepest node | this tree has height 2 |

Two rules make something a tree. Every node except the root has **exactly one** parent. And following children downwards never brings you back to a node you have visited. So there is exactly one path from the root to each node.

Left and right are part of the information. In the drawing, 14 is the **right** child of 10, and 10 has no left child. A tree in which 14 is the left child is a different tree.

## A node class

A node needs a value and two references, one for each child:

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

Node only = new Node(5);
System.out.println(only.value);
System.out.println(only.left);
```

```output
5
null
```

The first constructor builds a leaf. Its `left` and `right` are never assigned, so they hold the default for a reference, which is `null`. In a tree, `null` means "there is no child here".

The second constructor takes the two children as well, so you can build a tree from the bottom up, or in one nested expression. The fields are `public` to keep tree code short. This class is a plain container for the tree's parts.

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

Node three = new Node(3, new Node(1), new Node(6));
Node ten = new Node(10, null, new Node(14));
Node root = new Node(8, three, ten);

System.out.println(root.value);
System.out.println(root.left.value);
System.out.println(root.right.right.value);
```

```output
8
3
14
```

This is the tree in the drawing. Each dot follows one reference: `root.right` is the node holding 10, and `root.right.right` is the node holding 14.

!!! warning "Common mistake: following a missing child"
    `root.right.left` is `null`, so `root.right.left.value` compiles and then stops the program with a `NullPointerException`. Before you read a field through a child, you need to know the child is there.

A whole tree is handled through one reference, the one to its root. An **empty tree** has no nodes at all, and its root is simply `null`.

## Every subtree is a tree

Cover the top of the drawing and look only at what hangs from the 3:

```text
     3
    / \
   1   6
```

That is a complete binary tree of its own, with its own root. The same is true under the 10, and under every leaf. This gives a definition that describes a tree in terms of smaller trees. A binary tree is either:

- empty (`null`), or
- a node with a value, a left binary tree and a right binary tree.

A definition with a simple case and a case that refers to itself is exactly the shape of a recursive method. The simple case of the data, the empty tree, becomes the **base case**. The two smaller trees are where the **recursive calls** go.

A loop is awkward here. A loop follows one path, and at every node with two children you would have to remember the other side for later. Recursion does that remembering for you: each call waits on the call stack while the calls below it run, and then continues where it stopped.

## Adding up a tree

To add every value in a tree, answer one question: **if someone handed you the sum of the left subtree and the sum of the right subtree, what would you do?** You would add them, plus this node's own value.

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

int sum(Node node) {
  if (node == null) {
    return 0;
  }
  return node.value + sum(node.left) + sum(node.right);
}

Node root = new Node(8,
    new Node(3, new Node(1), new Node(6)),
    new Node(10, null, new Node(14)));
System.out.println(sum(root));
System.out.println(sum(null));
```

```output
42
0
```

The base case is the empty tree, whose sum is 0. Because a leaf's two children are `null`, and `sum(null)` is safe, the method needs no special case for leaves and no checks before the recursive calls.

The hard part is believing the recursive calls. Do not try to follow all of them in your head while writing the method. Assume `sum(node.left)` gives the right total for the smaller tree, and check only that this node combines the answers correctly. That trust is justified: each call works on a smaller tree, so the calls must reach `null`, and `null` is answered correctly.

To convince yourself once, trace a small tree:

```text
     3
    / \
   1   6
```

```text
sum(3)
  = 3 + sum(1) + sum(6)
  sum(1) = 1 + sum(null) + sum(null) = 1 + 0 + 0 = 1
  sum(6) = 6 + sum(null) + sum(null) = 6 + 0 + 0 = 6
  = 3 + 1 + 6 = 10
```

The call for 3 does not finish until both calls below it have returned.

!!! warning "Common mistake: forgetting one side"
    `return node.value + sum(node.left);` compiles and runs without complaint. It quietly skips every right subtree. When a recursive tree method gives a number that is too small, check that both children are used.

A second mistake is calling a method without using what it returns. Writing `sum(node.left);` on a line of its own computes a total and throws it away.

## Counting the nodes

The **size** of a tree is its number of nodes. The method has the same shape as `sum`, with one change: each node contributes 1, whatever value it holds.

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

int size(Node node) {
  if (node == null) {
    return 0;
  }
  return 1 + size(node.left) + size(node.right);
}

Node root = new Node(50, new Node(20, new Node(90), null), new Node(70));
System.out.println(size(root));
```

```output
4
```

```text
       50
      /  \
    20    70
   /
 90
```

The call for 50 gets 2 from the left (the nodes 20 and 90) and 1 from the right (the node 70), then adds 1 for itself.

Most tree methods follow this pattern:

1. Handle the empty tree.
2. Get an answer from the left subtree and from the right subtree.
3. Combine the two answers with something about this node.

Only the base value and the combining step change from problem to problem.

!!! tip "Choose what null returns"
    Ask what the right answer is for a tree with no nodes. A sum or a count of nothing is 0. Other questions have other answers, and some, such as "what is the largest value?", have no sensible answer for an empty tree at all. Then the base case has to be chosen with care.

## How long it takes

`sum` is called once for every node, plus once for every `null` child. A tree with `n` nodes has `n + 1` of those empty places, so there are `2n + 1` calls, and each does a fixed amount of work: a comparison and two additions. The running time is therefore `O(n)`, linear in the number of nodes. A tree with twice as many nodes takes about twice as long.

You cannot do better for a sum. A value that is never looked at cannot be added.

Note that there are two recursive calls in each call, yet the time is not exponential. The two calls work on **different** nodes, so no node is ever handled twice. This is unlike a recursive method that solves the same smaller problem over and over.

Memory is a separate question. Calls that are still waiting stay on the call stack, and at any moment they lie on one path from the root downwards. So the stack is at most about as deep as the tree's height. A bushy tree of a million nodes can be only about twenty levels deep. A tree that is one long chain is as deep as it has nodes, and a very long chain can cause a `StackOverflowError`.

## Recap

- A tree is made of nodes. In a binary tree each node has at most a left child and a right child.
- The root has no parent; every other node has exactly one. A leaf has no children.
- A node with all that lies below it is a subtree, which is itself a tree.
- A missing child is `null`, and so is an empty tree.
- A recursive tree method handles `null`, asks both subtrees, and combines their answers with its own node.
- `sum` and `size` visit every node once, so they take `O(n)` time. The call stack grows with the height of the tree.
