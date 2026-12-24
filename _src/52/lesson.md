---
summary: A recursive method solves a problem by calling itself on a smaller one; learn base cases, trace the calls, and know when a loop is the better choice.
---

## A method that calls itself

You have a method that needs to add up the digits of a number: for 4072 the answer is 4 + 0 + 7 + 2 = 13. A loop can do it. There is also a different way to think about it.

The digit sum of 4072 is the digit sum of 407, plus 2. The digit sum of 407 is the digit sum of 40, plus 7. Each question is the same question about a shorter number, until the number has one digit and the answer is obvious. Java lets you write exactly that, because a method may call itself:

```java
int digitSum(int n) {
  if (n < 10) {
    return n;
  }
  return digitSum(n / 10) + n % 10;
}

System.out.println(digitSum(4072));
System.out.println(digitSum(8));
```

```output
13
8
```

A method that calls itself is **recursive**, and solving a problem this way is **recursion**. Recall that `n / 10` drops the last digit and `n % 10` is that last digit. The method does one small piece of the work, the last digit, and hands the rest to another call.

## Base and recursive cases

Every working recursive method has two kinds of path through it.

- A **base case** is an input so simple that you return the answer without calling yourself. In `digitSum` it is `n < 10`.
- A **recursive case** calls the method again on a **smaller** problem and builds the answer from the result. Here it is `digitSum(n / 10) + n % 10`.

"Smaller" means closer to a base case. `n / 10` has one digit fewer than `n`, so after enough calls it must drop below 10.

When you write the recursive case, do not try to follow every call in your head. Assume that the method already works for the smaller input, and ask one thing: how do I get my answer from that one? Then check the base case, and check that every recursive call moves toward it.

A recursive method does not have to return anything. This one prints a countdown. When `seconds` reaches 0, there is nothing left to count:

```java
void countdown(int seconds) {
  if (seconds == 0) {
    System.out.println("liftoff");
    return;
  }
  System.out.println(seconds);
  countdown(seconds - 1);
}

countdown(3);
```

```output
3
2
1
liftoff
```

## Tracing the calls

How can one method be running several times at once? Each call gets its own parameters and local variables. When a method makes a call, it **pauses** in the middle of its line, keeps its variables, and waits. The paused calls are stacked up in memory in what is called the **call stack**. The newest call finishes first, and its caller then continues from where it stopped.

To trace a recursive method, write each call indented under the one that made it, then fill in the returns from the inside out.

```text
digitSum(4072)                  waits for digitSum(407), will add 2
  digitSum(407)                 waits for digitSum(40), will add 7
    digitSum(40)                waits for digitSum(4), will add 0
      digitSum(4)               base case
      returns 4
    returns 4 + 0 = 4
  returns 4 + 7 = 11
returns 11 + 2 = 13
```

Nothing is added on the way down. All the additions happen on the way back up.

Where you put a statement relative to the recursive call therefore matters. A statement **before** the call runs on the way down, and one **after** it runs on the way back.

```java
void dig(int depth) {
  if (depth > 3) {
    return;
  }
  System.out.println("down " + depth);
  dig(depth + 1);
  System.out.println("up " + depth);
}

dig(1);
```

```output
down 1
down 2
down 3
up 3
up 2
up 1
```

Here the recursion counts upward, and it still gets smaller in the sense that counts: the distance to the base case shrinks. The base case is an empty one. It just returns.

## Shrinking arrays and strings

An array cannot lose its first element, so you keep the same array and pass along the position where the remaining part begins. This method counts the negative values from index `from` to the end.

```java
int negatives(int[] values, int from) {
  if (from == values.length) {
    return 0;
  }
  int here = 0;
  if (values[from] < 0) {
    here = 1;
  }
  return here + negatives(values, from + 1);
}

System.out.println(negatives(new int[] {-4, 7, -1, 3}, 0));
System.out.println(negatives(new int[0], 0));
```

```output
2
0
```

The base case is the empty remainder, which holds no negative values. Stopping there, and not at the last element, means the empty array needs no special treatment. A linked list works the same way: handle one node, recurse on `node.next`, and stop at `null`.

A string can be shortened directly, since `substring(1)` gives everything after the first character:

```java
String spaced(String word) {
  if (word.length() <= 1) {
    return word;
  }
  return word.charAt(0) + " " + spaced(word.substring(1));
}

System.out.println(spaced("moon"));
```

```output
m o o n
```

## Combining smaller results

The interesting decision in a recursive method is how to **combine** what comes back. Counting adds 1 or 0. A yes-or-no question uses `&&` or `||`. A maximum compares:

```java
boolean isRising(int[] values, int from) {
  if (from >= values.length - 1) {
    return true;
  }
  return values[from] < values[from + 1] && isRising(values, from + 1);
}

System.out.println(isRising(new int[] {2, 5, 9}, 0));
System.out.println(isRising(new int[] {2, 5, 4}, 0));
```

```output
true
false
```

The base case answer has to be right for the way you combine. Fewer than two values cannot be out of order, so it is `true`. A sum starts from 0 for the same reason.

!!! warning "Common mistake: dropping the result"
    Writing `negatives(values, from + 1);` on its own line calls the method and throws the answer away. The caller has to use what comes back, usually in its `return`.

## When it never stops

Leave out the base case, or fail to move toward it, and each call makes another. Every paused call takes space on the call stack, and the stack has a limit. When it is full, Java stops the program with a `StackOverflowError`.

```java throws
int total(int n) {
  return n + total(n - 1);
}

System.out.println("start");
System.out.println(total(5));
```

```output
start
```

The calls go on past 0 into negative numbers. The error message is a very long stack trace with the same line over and over, which is how you recognize it.

A base case that exists but can be jumped over fails the same way. If the test is `n == 0` and the method calls itself with `n - 2`, then an odd `n` skips from 1 to -1 and never matches. Writing `n <= 0` closes the gap.

## Recursion or a loop

Anything you can do with recursion can be done with a loop, and the other way around. Writing a loop is called the **iterative** version. Compare the digit sum:

```java
int digitSumLoop(int n) {
  int sum = 0;
  while (n > 0) {
    sum += n % 10;
    n = n / 10;
  }
  return sum;
}

System.out.println(digitSumLoop(4072));
```

```output
13
```

Both make one step per digit, so both do work proportional to the number of digits. The loop uses a fixed amount of memory. The recursion holds one paused call per step, so its memory grows with the depth, and a depth in the tens of thousands can be enough to overflow even when the logic is correct.

Use a loop for a plain walk along a line of values. Recursion earns its place when a problem branches into smaller copies of itself, as the trees in the next lesson do. Good code is correct, readable and also reasonably efficient, so choose the version that gives you all three.

## Repeating the same work

A staircase has `n` steps and you climb 1 or 2 at a time. How many different ways are there to reach the top? Your last move was either 1 step, from step `n - 1`, or 2 steps, from step `n - 2`. So the ways to reach `n` are the ways to reach those two, added together.

```java
int ways(int n) {
  if (n <= 1) {
    return 1;
  }
  return ways(n - 1) + ways(n - 2);
}

int callsFor(int n) {
  if (n <= 1) {
    return 1;
  }
  return 1 + callsFor(n - 1) + callsFor(n - 2);
}

System.out.println(ways(20));
System.out.println(callsFor(20));
```

```output
10946
21891
```

The second method counts how many calls `ways` makes: itself, plus the calls under each branch. `ways` is correct and very wasteful: twenty-one thousand calls for twenty steps. Look at what gets computed twice.

```text
ways(4)
  ways(3)
    ways(2)
      ways(1)
      ways(0)
    ways(1)
  ways(2)          the same work as above, again
    ways(1)
    ways(0)
```

Each extra step multiplies the number of calls by about 1.6, so the time grows exponentially. The cure is to remember answers in an array and compute each one only once. This is called **memoization**.

```java
long ways(int n, long[] memo) {
  if (n <= 1) {
    return 1;
  }
  if (memo[n] == 0) {
    memo[n] = ways(n - 1, memo) + ways(n - 2, memo);
  }
  return memo[n];
}

System.out.println(ways(50, new long[51]));
```

```output
20365011074
```

A 0 in `memo` means "not computed yet", which is safe because every real answer is at least 1. Now the number of calls grows in step with `n`, so the method is `O(n)`.

## Recap

- A recursive method needs a base case and a recursive case that moves toward it.
- Trust the call on the smaller input, then decide how to build your answer from its result.
- Each call has its own variables and waits on the call stack. Code after the recursive call runs on the way back.
- For arrays, pass the index where the remaining part starts.
- Missing or skipped base cases end in `StackOverflowError`.
- A loop uses less memory for simple repetition. Recursion suits problems that branch.
- Solving the same subproblem repeatedly can be exponential; memoization fixes it.
