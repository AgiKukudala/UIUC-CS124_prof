---
summary: Practice the loop patterns behind most array problems: counting, adding up, skipping with `continue`, testing divisibility, taking numbers apart, and combining them.
---

## A few shapes, many problems

Questions such as "how many students passed?", "what did we spend?" and "what is the average of the valid readings?" sound different. In code they have nearly the same shape: a variable set up before the loop, a loop that visits each value, and a step inside that updates the variable. You have already used that shape to find a largest value.

Such a reusable shape is often called a **pattern**. When you meet a new problem, ask three things. What do I need to remember? What should it hold before I have looked at anything? How does one value change it?

## Counting

To count the elements that pass a test, start a counter at 0 and add 1 for each one that passes.

```java
int[] scores = {72, 45, 90, 58, 66};
int passed = 0;
for (int i = 0; i < scores.length; i++) {
  if (scores[i] >= 60) {
    passed++;
  }
}
System.out.println(passed);
```

```output
3
```

The counter starts at 0 because before looking at anything you have found nothing. It is updated inside the `if`, so only matching elements change it. It is printed after the loop, when the count is complete.

A count is not the same as an index. Here `passed` ends at 3, meaning three elements qualified. It says nothing about where they are.

Loops can walk through other kinds of array in the same way. A `char[]` holds characters, which you compare with `==`:

```java
char[] votes = {'y', 'n', 'y', 'y'};
int yes = 0;
for (int i = 0; i < votes.length; i++) {
  if (votes[i] == 'y') {
    yes++;
  }
}
System.out.println(yes + " of " + votes.length);
```

```output
3 of 4
```

## Summing

To add values up, keep a running total. Start it at 0 and add each value with `+=`.

```java
int[] spent = {12, 7, 23};
int total = 0;
for (int i = 0; i < spent.length; i++) {
  total += spent[i];
}
System.out.println(total);
System.out.println(total / spent.length);
System.out.println((double) total / spent.length);
```

```output
42
14
14.0
```

Note what is added: `spent[i]`, the value. Writing `total += i` adds the positions 0, 1 and 2, which compiles and gives a plausible-looking wrong number.

An average is a sum divided by a count. Both `total` and `length` are `int`, so plain `/` drops any fraction. Writing `(double)` before `total` turns it into a `double` first, so the division keeps the fraction. Multiplying by `1.0`, as in `total * 1.0 / spent.length`, does the same job. Here the average happens to be a whole number, which is why `14` and `14.0` stand for the same amount.

A product works like a sum, with one change. It must start at 1, because anything multiplied by 0 stays 0.

!!! warning "Common mistake: resetting inside the loop"
    `int total = 0;` belongs **before** the loop. Inside the body it is created again on every run, so nothing accumulates, and it cannot be printed after the loop.

## Even, odd and multiples

The remainder operator `%` answers "does this divide evenly?". `n % d` is 0 exactly when `n` is a multiple of `d`. A number is **even** when `n % 2 == 0`.

```java
System.out.println(14 % 2);
System.out.println(15 % 2);
System.out.println(-15 % 2);
System.out.println(35 % 5 == 0);
```

```output
0
1
-1
true
```

The third line matters. In Java the remainder takes the sign of the number being divided, so a negative odd number gives -1. A test written as `n % 2 == 1` misses it. Test for odd with `n % 2 != 0`, which works for every `int`.

The remainder can be applied to a value or to an index, and they answer different questions. `a[i] % 2 == 0` asks whether the value is even. `i % 2 == 0` asks whether the position is even, which picks every other element:

```java
int[] a = {7, 10, 9, 4, 6};
for (int i = 0; i < a.length; i++) {
  if (i % 2 == 0) {
    System.out.print(a[i] + " ");
  }
}
System.out.println();
```

```output
7 9 6 
```

## Skipping with `continue`

Sometimes a value should be ignored altogether. The statement `continue;` abandons the rest of the current run of the body and moves on to the next one. In a `for` loop the update still happens, then the condition is checked as usual.

```java
int[] readings = {21, -999, 19, -999, 23};
int sum = 0;
int good = 0;
for (int i = 0; i < readings.length; i++) {
  if (readings[i] == -999) {
    continue;
  }
  sum += readings[i];
  good++;
}
System.out.println(sum + " from " + good + " readings");
```

```output
63 from 3 readings
```

Here -999 means "the sensor failed". For those elements, neither `sum` nor `good` changes. You could write the same loop by putting both updates inside `if (readings[i] != -999)`. Any `continue` can be rewritten as an `if` around the rest of the body in this way. `continue` is useful when that rest is long, because it deals with the unwanted case first and keeps the code from being nested.

Compare the two jump statements:

| Statement | Effect |
| --- | --- |
| `break;` | Leaves the loop. No more runs. |
| `continue;` | Ends this run only. The loop goes on. |

Neither one undoes anything. Statements that come before the `break` or `continue` have already run in that pass, and their effect stays:

```java
int[] a = {5, 8, 0, 4};
int seen = 0;
for (int i = 0; i < a.length; i++) {
  seen++;
  if (a[i] == 0) {
    break;
  }
}
System.out.println(seen);
```

```output
3
```

The 0 is counted, because `seen++` ran before the loop was left.

!!! warning "Common mistake: continue in a while loop"
    A `while` loop has no separate update. If `continue` skips over the statement that changes the counter, the same element is examined forever. Change the counter before `continue`, or use a `for` loop.

## Taking a number apart

Some problems are about the digits of a number. Two operations are enough:

- `n % 10` is the last digit of `n`. For 4072 it is 2.
- `n / 10` is `n` without its last digit. For 4072 it is 407, because integer division drops the remainder.

Repeat until nothing is left:

```java
int n = 4072;
while (n > 0) {
  System.out.println(n % 10);
  n = n / 10;
}
```

```output
2
7
0
4
```

The digits arrive from **right to left**. The 0 in the middle is not special: the loop stops when `n` becomes 0, which happens only after every digit has been removed.

One case needs thought. If `n` is 0 to begin with, the body never runs, although 0 has one digit. A program that counts digits must handle it separately. Also notice that the loop destroys `n`. If you need the original afterwards, work on a copy such as `int rest = n;`.

## Combining patterns

Most real tasks need several patterns at once. You can usually run them in one loop, each with its own variable. This loop counts the even values and finds the largest of them:

```java
int[] a = {3, 8, 5, 12, 7};
int evens = 0;
int bestEven = -1;
for (int i = 0; i < a.length; i++) {
  if (a[i] % 2 != 0) {
    continue;
  }
  evens++;
  if (bestEven == -1 || a[i] > a[bestEven]) {
    bestEven = i;
  }
}
System.out.println(evens + " even, largest " + a[bestEven]);
```

```output
2 even, largest 12
```

The first element cannot be the starting "best" here, since it might not be even. So `bestEven` starts as -1, meaning none yet, and the first even value takes the place. If an array had no even values, `a[bestEven]` would crash, so a complete program checks for -1 first.

Another combination remembers the **previous** step. To find the longest run of the same value, keep the length of the current run and the best length seen:

```java
int[] a = {4, 4, 9, 9, 9, 4};
int current = 1;
int longest = 1;
for (int i = 1; i < a.length; i++) {
  if (a[i] == a[i - 1]) {
    current++;
  } else {
    current = 1;
  }
  if (current > longest) {
    longest = current;
  }
}
System.out.println(longest);
```

```output
3
```

The loop starts at 1 so that `a[i - 1]` always exists. This version assumes the array has at least one element.

Trace it once to see why two variables are needed. After each pass, the run in progress and the best run are:

```text
index        1    2    3    4    5
value        4    9    9    9    4
current      2    1    2    3    1
longest      2    2    2    3    3
```

`current` answers "how long is the run ending here?", so it falls back to 1 whenever the value changes. `longest` answers "what is the best so far?", so it never goes down. If you printed `current` at the end, you would be reporting only the final run.

When a combined loop gives a wrong answer, check the patterns one at a time. Give each variable its own column in a trace, and test an input where the answer is at the very end, one where nothing qualifies, and one where everything does.

## Recap

- Decide what to remember, what it starts as, and how one value changes it.
- A counter starts at 0 and goes up for each match. A sum starts at 0, a product at 1.
- Add the value `a[i]`, not the index `i`.
- Use `(double)` before dividing when an average should keep its fraction.
- `n % 2 == 0` means even. Test odd with `!= 0`, since negative odd numbers leave -1.
- `continue` skips to the next run. `break` leaves the loop. Neither undoes what already ran.
- `n % 10` is the last digit and `n / 10` removes it. Handle 0 separately if digits are counted.
- Patterns combine in one loop, each with its own variable.
