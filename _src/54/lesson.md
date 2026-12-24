---
summary: Use recursion to count the nodes that meet a condition on their children and to search a tree in no particular order, and work out what each costs.
---

## Questions about shape

Adding up a tree and counting its nodes treat every node the same way. Many questions do not. A company chart is a tree: how many people manage nobody? A tournament bracket is a tree: which matches have only one entry? A tree of folders: is there a file with a certain number anywhere inside?

The first two ask you to **count the nodes that satisfy a condition** about their children. The third asks you to **search**. Both use the recursion you already know: handle the empty tree, call the method on both children, combine the answers.

The examples use this tree and the usual node class.

```text
        12
      /    \
     7      15
    / \       \
   3   9       20
```

## Counting leaves

A leaf is a node with no children. To count them, ask what each kind of tree should answer:

- An empty tree has no leaves: 0.
- A tree that is a single leaf has one: 1.
- Any other node is not a leaf, so its tree has exactly the leaves of its two subtrees.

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

int countLeaves(Node node) {
  if (node == null) {
    return 0;
  }
  if (node.left == null && node.right == null) {
    return 1;
  }
  return countLeaves(node.left) + countLeaves(node.right);
}

Node root = new Node(12,
    new Node(7, new Node(3), new Node(9)),
    new Node(15, null, new Node(20)));
System.out.println(countLeaves(root));
```

```output
3
```

There are two base cases here, and they do different jobs. The **`null` case** is about safety and the empty tree. The **leaf case** is the thing being counted. You need both, in this order.

Without the `null` test, the leaf test reads `node.left` on a missing child. The node holding 15 has no left child, so `countLeaves` would be handed `null` and stop with a `NullPointerException`. Without the leaf test, nothing ever returns anything but 0, and the method counts no leaves at all.

Follow the calls on the right side of the drawing. The node 15 is not a leaf, so it asks both children. Its left is `null` and answers 0. Its right is the leaf 20 and answers 1. So 15 reports 0 + 1 to the root, and the root adds that to the 2 leaves reported from the left.

The last line has no `1 +`. The node at this point is not a leaf, so it adds nothing for itself.

## Conditions on children

Other conditions look at the children in other ways. A node has **exactly one child** when one reference is `null` and the other is not. Comparing the two tests with `!=` says that directly:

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

int countOnlyChild(Node node) {
  if (node == null) {
    return 0;
  }
  int mine = 0;
  if ((node.left == null) != (node.right == null)) {
    mine = 1;
  }
  return mine + countOnlyChild(node.left) + countOnlyChild(node.right);
}

Node root = new Node(12,
    new Node(7, new Node(3), new Node(9)),
    new Node(15, null, new Node(20)));
System.out.println(countOnlyChild(root));
```

```output
1
```

Only the node holding 15 has one child. The nodes 12 and 7 have two, and the leaves have none.

When the condition reads a child's **value**, check that the child exists first. The `&&` operator evaluates its right side only when the left side is `true`, so the order of the two tests protects you:

```java part
if (node.left != null && node.left.value > node.value) {
  mine = 1;
}
```

A node without a left child makes the first test `false`, and `mine` stays as it was. Missing children are simply skipped, which is usually what "has a child that..." means.

Written the other way around, `node.left.value` is read before anyone has asked whether there is a left child, and the method fails at the first node that has none.

!!! warning "Common mistake: assuming a node that is not a leaf has two children"
    `node.left.value + node.right.value` is safe only after **both** references have been checked. Ruling out leaves still leaves nodes with a single child.

## Each node counts itself

`countOnlyChild` uses a pattern worth naming. Each call works out `mine`, what this one node contributes, which is 0 or 1. Then it adds what the two subtrees report. The condition decides `mine` and nothing else: **both recursive calls happen whether the node matches or not**.

The tempting mistake is to return as soon as the node matches:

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

int countBig(Node node) {
  if (node == null) {
    return 0;
  }
  if (node.value > 10) {
    return 1;  // wrong: skips everything below this node
  }
  return countBig(node.left) + countBig(node.right);
}

Node root = new Node(12,
    new Node(7, new Node(3), new Node(9)),
    new Node(15, null, new Node(20)));
System.out.println(countBig(root));
```

```output
1
```

The tree has three values above 10: 12, 15 and 20. The method sees 12, returns 1 and never looks below. In `countLeaves`, returning early was right, because nothing lies below a leaf. For any other condition, a matching node can have more matches underneath.

## Searching an unordered tree

Does the tree contain the value 9? Nothing says where a value may be, so any node could hold it. The value is in a tree if it is at the root, **or** in the left subtree, **or** in the right subtree. The empty tree contains nothing.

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
  if (node.value == target) {
    return true;
  }
  return contains(node.left, target) || contains(node.right, target);
}

Node root = new Node(12,
    new Node(7, new Node(3), new Node(9)),
    new Node(15, null, new Node(20)));
System.out.println(contains(root, 9));
System.out.println(contains(root, 8));
```

```output
true
false
```

The `||` operator combines the two sides, and it also stops early. If the left call returns `true`, the right call is never made. A search for 9 visits 12, 7, 3 and 9, then every waiting call returns `true` and the right half of the tree is never touched.

Two mistakes are common here. Calling `contains(node.left, target);` on its own line throws the answer away. Writing `return contains(node.left, target);` before looking at the right side makes the method give up after one half.

## Asking about every node

A search asks whether **some** node matches. The mirror question asks whether **all** of them do: is every value in the tree positive? Now one bad node settles the answer, wherever it is.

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

boolean allPositive(Node node) {
  if (node == null) {
    return true;
  }
  return node.value > 0 && allPositive(node.left) && allPositive(node.right);
}

Node root = new Node(12,
    new Node(7, new Node(3), new Node(-9)),
    new Node(15, null, new Node(20)));
System.out.println(allPositive(root));
System.out.println(allPositive(root.right));
```

```output
false
true
```

Compare this with `contains`. The operator is `&&` instead of `||`, and the empty tree answers `true` instead of `false`. An empty tree holds no value that breaks the rule. If `allPositive(null)` returned `false`, every tree would fail, because every path in a tree ends at `null`.

The `&&` also stops early: at the first `false`, the remaining calls are skipped.

| Question | `null` answers | Combine with |
| --- | --- | --- |
| Does some node match? | `false` | `||` |
| Do all nodes match? | `true` | `&&` |
| How many nodes match? | `0` | `+` |

## Finding the node itself

Sometimes `true` is not enough and you want the node, perhaps to change it. The method then returns a `Node`, and `null` means "not found". You cannot combine two nodes with `||`, so keep the left answer in a variable and look at it:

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

Node find(Node node, int target) {
  if (node == null) {
    return null;
  }
  if (node.value == target) {
    return node;
  }
  Node found = find(node.left, target);
  if (found != null) {
    return found;
  }
  return find(node.right, target);
}

Node root = new Node(12,
    new Node(7, new Node(3), new Node(9)),
    new Node(15, null, new Node(20)));
System.out.println(find(root, 15).right.value);
System.out.println(find(root, 4));
```

```output
20
null
```

A `return` inside a recursive call sends a value back only to the call that made it. It does not end the whole search. Each level has to pass the found node up, which is what `return found;` does.

## What it costs

A counting method visits every node, whatever the tree holds. Each node gets a fixed amount of work: a few comparisons and an addition. That is `O(n)` time for `n` nodes, in the best case and in the worst.

Searching depends on luck:

| Case for `contains` | Nodes examined | Time |
| --- | --- | --- |
| The target is at the root | 1 | `O(1)` |
| The target is the last node visited | all `n` | `O(n)` |
| The target is not in the tree | all `n` | `O(n)` |

The worst case is what matters when you promise how fast something is, so searching an unordered tree is `O(n)`. The shape of the tree does not help. A short bushy tree still has to be searched node by node, because a value in the left half tells you nothing about the right half. It is no faster than searching an array from one end to the other.

A tree in which every node has only one child is, in effect, a linked list: one reference to follow at each step, and a height of `n - 1`. Recursion on it goes as deep as the list is long.

The shape does affect memory. The calls waiting on the stack follow one path down from the root, so the stack grows with the height of the tree.

## Recap

- Handle `null` first. A leaf test or a child's value can only be read from a node that exists.
- A leaf has `left == null && right == null`. Exactly one child means the two `== null` tests differ.
- To count matching nodes, add this node's 0 or 1 to the counts of both subtrees, and do not stop at a match unless nothing can lie below it.
- To search an unordered tree, check this node, then the left side, then the right. Use the value each call returns.
- Counting is always `O(n)`. Searching is `O(1)` at best and `O(n)` at worst.
