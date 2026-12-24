---
summary: Pass depth and other information down a tree, hide it behind a helper method, and collect results from a recursive walk into a list or a map.
---

## Answers that depend on position

A sum or a count can be built from whatever the children report. Other questions depend on **where** a node is. How far down is each person in a company chart? Which values sit two steps below the top? What route leads from the root to each leaf?

A node cannot answer these by itself: it holds references to its children and nothing about what is above it. The information has to be handed to it on the way down.

The **depth** of a node is the number of steps from the root to it. This site counts **edges**, the links between nodes, so the root has depth 0. The **height** of a tree is the depth of its deepest node, so a single node has height 0. Some books count nodes instead and get numbers one larger, so always check which is meant.

```text
        10                 depth 0
      /    \
     6      14             depth 1
    / \       \
   2   8       20          depth 2
              /
             17            depth 3
```

This tree has height 3.

## Height, from the bottom up

Height does not need anything from above. A node is one step above the taller of its two subtrees:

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

int height(Node node) {
  if (node == null) {
    return -1;
  }
  return 1 + Math.max(height(node.left), height(node.right));
}

Node root = new Node(10,
    new Node(6, new Node(2), new Node(8)),
    new Node(14, null, new Node(20, new Node(17), null)));
System.out.println(height(root));
System.out.println(height(new Node(5)));
```

```output
3
0
```

The `-1` for an empty tree looks odd, but it makes a leaf come out right: `1 + Math.max(-1, -1)` is 0. `Math.max` matters too. Adding the two heights would mix two separate branches, when height follows only one path, the longest.

Work up the drawing from the bottom. The leaves 2, 8 and 17 have height 0. The node 6 sits above two leaves, so it has height 1. The node 20 also has height 1, and 14, above it, has height 2. The root takes the larger of 1 and 2 and adds one, which gives 3.

Notice that height and depth are measured from opposite ends. The node 14 has depth 1, because it is one step below the root, and height 2, because the longest way down from it takes two steps.

Here the answer travels **up**, as a return value. Depth travels the other way.

## Passing depth down

To tell each call how deep it is, add a parameter. The root is called with 0, and every recursive call passes `depth + 1`:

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

void show(Node node, int depth) {
  if (node == null) {
    return;
  }
  System.out.println(node.value + " at depth " + depth);
  show(node.left, depth + 1);
  show(node.right, depth + 1);
}

Node root = new Node(10,
    new Node(6, new Node(2), null),
    new Node(14));
show(root, 0);
```

```output
10 at depth 0
6 at depth 1
2 at depth 2
14 at depth 1
```

The node 14 is printed after 2 but still gets depth 1. Every call has its **own** `depth` variable, a copy of what its caller passed. Nothing done further down the left side can change the number that the right side receives.

A return value can use the parameter. This method adds up every value multiplied by its depth:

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

int weighted(Node node, int depth) {
  if (node == null) {
    return 0;
  }
  return node.value * depth
      + weighted(node.left, depth + 1)
      + weighted(node.right, depth + 1);
}

System.out.println(weighted(new Node(10, new Node(6), new Node(14)), 0));
```

```output
20
```

The root contributes `10 * 0`, and the children contribute 6 and 14.

!!! warning "Common mistake: changing the parameter instead of passing a new value"
    `show(node.left, depth++)` passes the **old** value and only then adds 1, so the child gets the same depth as its parent. It also changes `depth` for the call on the right. Write `depth + 1`, which computes a new number and leaves `depth` alone.

## Hiding the extra parameter

A caller who wants the weighted sum should not have to know that it starts at 0, and could pass the wrong number. Write one method with the parameters the question needs, and let it call a **helper method** that carries the extras:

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

public int weighted(Node root) {
  return weighted(root, 0);
}

private int weighted(Node node, int depth) {
  if (node == null) {
    return 0;
  }
  return node.value * depth
      + weighted(node.left, depth + 1)
      + weighted(node.right, depth + 1);
}

System.out.println(weighted(new Node(1, new Node(2), new Node(3))));
```

```output
5
```

The two methods can share a name because their parameter lists differ, which is overloading. The public one only starts the recursion. The private one does the work and calls **itself**, with two arguments.

## Collecting into a list

Suppose you want all the values above a limit, not only how many there are. Make one list, hand it down to every call, and let each node add to it:

```java
import java.util.ArrayList;
import java.util.List;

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

List<Integer> above(Node root, int limit) {
  List<Integer> found = new ArrayList<>();
  collect(root, limit, found);
  return found;
}

void collect(Node node, int limit, List<Integer> found) {
  if (node == null) {
    return;
  }
  if (node.value > limit) {
    found.add(node.value);
  }
  collect(node.left, limit, found);
  collect(node.right, limit, found);
}

Node root = new Node(10,
    new Node(6, new Node(2), new Node(8)),
    new Node(14));
System.out.println(above(root, 7));
```

```output
[10, 8, 14]
```

The parameter `found` holds a copy of a **reference**, so every call adds to the same `ArrayList`. That is why `collect` returns nothing.

The order of the statements sets the order of the list. Adding **before** the two calls lists a node ahead of everything below it. Adding **between** them lists the whole left side, then the node, then the right side. Adding **after** them lists a node once both subtrees are done.

## Collecting into a map

A map works the same way when results need to be grouped. Here the key is a depth and the value is the list of numbers found at that depth:

```java
import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import java.util.TreeMap;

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

void group(Node node, int depth, Map<Integer, List<Integer>> levels) {
  if (node == null) {
    return;
  }
  if (!levels.containsKey(depth)) {
    levels.put(depth, new ArrayList<>());
  }
  levels.get(depth).add(node.value);
  group(node.left, depth + 1, levels);
  group(node.right, depth + 1, levels);
}

Map<Integer, List<Integer>> levels = new TreeMap<>();
group(new Node(10, new Node(6, new Node(2), null), new Node(14)), 0, levels);
System.out.println(levels);
```

```output
{0=[10], 1=[6, 14], 2=[2]}
```

Recall that a `TreeMap` keeps its keys in sorted order, so the depths print from 0 upwards. The `if` creates a list the first time a depth appears. Without it, `levels.get(depth)` returns `null` and the call to `add` fails.

The key can be anything you want to group by. To count the nodes by number of children, use the keys 0, 1 and 2, and add 1 to `counts.getOrDefault(children, 0)` at each node.

## Choosing a direction

Before writing a tree method, decide where each piece of information comes from.

| The answer depends on | How it travels | Examples |
| --- | --- | --- |
| What is below a node | returned by the recursive calls | size, sum, height |
| What is above a node | passed in as a parameter | depth, the route from the root |
| Results from all over the tree | added to one list or map that every call shares | values above a limit, nodes grouped by depth |

Some methods need two of these at once. To find the depth of the **deepest negative value**, each call needs its own depth, which comes from above, and the best result from each side, which comes from below. Call it with `deepest(root, 0)`; an answer of `-1` means there is no negative value:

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

int deepest(Node node, int depth) {
  if (node == null) {
    return -1;
  }
  int below = Math.max(deepest(node.left, depth + 1), deepest(node.right, depth + 1));
  if (node.value < 0 && depth > below) {
    return depth;
  }
  return below;
}

System.out.println(deepest(new Node(-1, new Node(4, new Node(-7), null), new Node(-2)), 0));
```

```output
2
```

The root is negative at depth 0, the node -2 at depth 1 and the node -7 at depth 2. Each call compares its own depth with the deepest result from below and returns the larger one that qualifies.

When a method gives wrong answers, check these two directions separately. Is each call being handed the right value? Is each returned result being used?

## What it costs

Each method here visits every node once, so with constant work per node it takes `O(n)` time. Two habits break that.

The first is building a new list in every call and copying the children's lists into it with `addAll`. A value is then copied once at every level it climbs. In a bushy tree that is about `O(n log n)`, and in a chain it is `O(n^2)`. Passing one list down avoids all of the copying.

The second is calling another recursive method, such as `height`, from **inside** each call of a walk. Each `height` call walks a whole subtree, so the same nodes are walked again and again. In a chain of `n` nodes the walks have lengths `n`, `n - 1` and so on down to 1, which adds up to `O(n^2)`. Pass the information down, or return it up, so each node is handled once.

## Recap

- Depth is counted in edges from the root, which has depth 0. A single node has height 0, and an empty tree has height -1.
- Information from below comes back as a return value. Information from above goes down as a parameter.
- Pass `depth + 1`, never `depth++`.
- A helper method carries the extra parameters so callers do not have to.
- To collect results, make one list or map and pass it to every call.
- Copying lists at every node, or walking subtrees again at every node, can turn linear time into quadratic.
