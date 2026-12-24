---
summary: Write complete array methods of your own, using the enhanced for loop where it fits, an index where it does not, and early return to finish as soon as you can.
---

## From a sentence to a method

So far you have mostly met finished methods, or filled in parts of them. Now the job is the whole thing: someone describes what they need in a sentence or two, and you produce a method that does it for every input, including the awkward ones. That takes a few tools used with judgement, and a habit of thinking about the awkward inputs before they surprise you.

A method is complete when it meets its description for all the arguments a caller is allowed to pass, not only for the one you happened to try. A description that says "an array of scores" allows an empty array, an array with a single score, and one where every score is the same, unless it says otherwise. It helps to picture someone else calling your method who has not read its body and only knows what it promises.

## The enhanced for loop

Many loops over an array use the index for one purpose only: to fetch the next element. Java has a shorter loop for that case, the **enhanced `for` loop**:

```java
int[] minutes = {12, 45, 30};
int total = 0;
for (int m : minutes) {
  total = total + m;
}
System.out.println(total);
```

```output
87
```

Read `for (int m : minutes)` as "for each `int` `m` in `minutes`". On the first pass `m` is 12, then 45, then 30. There is no counter, no condition and no `i++`, so there is nothing to get off by one.

The type in front must suit the elements: an array of `double` needs `for (double d : prices)`. The variable exists only inside the loop body.

`break` and `continue` work here as in other loops, and so does `return`:

```java
boolean contains(int[] values, int target) {
  for (int v : values) {
    if (v == target) {
      return true;
    }
  }
  return false;
}

int[] lockers = {14, 3, 22};
System.out.println(contains(lockers, 3));
System.out.println(contains(lockers, 9));
```

```output
true
false
```

`contains` returns `true` from inside the loop as soon as it meets a match, so later elements are never looked at. It returns `false` only after the loop, when every element has been seen and none matched. No index appears anywhere, because the question is only whether the value occurs.

The enhanced loop says what you mean more directly than a counting loop does. A reader who sees `for (int v : values)` knows at once that every element is visited, in order, and that nothing in the loop depends on position. With the counting form they would have to read the header to be sure it does not start late, stop early or skip.

## When it does not fit

The loop variable is a **copy** of the element. Assigning to it changes nothing in the array:

```java
int[] stock = {5, 8};
for (int item : stock) {
  item = item + 10;
}
System.out.println(stock[0] + " " + stock[1]);
```

```output
5 8
```

To change elements, you need `stock[i] = ...` and therefore an index. That is one of several jobs the enhanced loop cannot do:

| You need to | Why an index is required |
| --- | --- |
| Change the array | You must write to `a[i]` |
| Report where something is | The loop variable holds the value, not the position |
| Look at neighbors | You need `a[i - 1]` or `a[i + 1]` |
| Walk two arrays together | One index reaches into both |
| Go backwards or skip elements | The enhanced loop always visits all, front to back |

None of this makes the enhanced loop second best. It is the right choice for totals, counts, largest and smallest values, and yes-or-no questions about single elements. If you find yourself adding a counter variable beside it just to know where you are, switch to the counting loop, which already has that counter built in.

Neighbors deserve care, because the loop bounds change with them. To compare each element with the one before it, start at 1, since index 0 has nothing before it:

```java
int countDrops(int[] prices) {
  int drops = 0;
  for (int i = 1; i < prices.length; i++) {
    if (prices[i] < prices[i - 1]) {
      drops++;
    }
  }
  return drops;
}

int[] week = {9, 7, 8, 4};
System.out.println(countDrops(week));
```

```output
2
```

!!! tip "Choosing a loop"
    Ask whether the body mentions the position in any way. If it only needs the values, use the enhanced loop. Otherwise use the counting loop.

## Comparing mirror positions

A related pattern pairs each element with its **mirror position**: the first with the last, the second with the second to last, and so on. In an array `a`, the mirror of index `i` is `a.length - 1 - i`.

```text
index      0    1    2    3    4
value    [ 6 |  2 |  9 |  2 |  6 ]
           |    |         |    |
           |    +---------+    |
           +-------------------+
pairs: (0, 4)  (1, 3)  and index 2 is its own mirror
```

To check whether an array reads the same in both directions, compare the pairs. Only the first half of the indices is needed, because each comparison covers two elements:

```java
boolean isSymmetric(int[] a) {
  for (int i = 0; i < a.length / 2; i++) {
    if (a[i] != a[a.length - 1 - i]) {
      return false;
    }
  }
  return true;
}

int[] even = {4, 1, 1, 4};
int[] odd = {6, 2, 9, 2, 5};
System.out.println(isSymmetric(even));
System.out.println(isSymmetric(odd));
```

```output
true
false
```

With five elements, `a.length / 2` is 2, so the loop checks indices 0 and 1. The middle element has no partner and needs no check.

It is worth tracing the bound for an even and an odd length. Four elements give `4 / 2`, which is 2: indices 0 and 1 are paired with 3 and 2, and everything is covered. Five elements also give 2, because integer division drops the half. An empty array and an array of one element give 0, so the loop never runs and the method returns `true`. That is sensible: there is no pair that differs.

The same pairing is used to reverse an array in place, by swapping each pair instead of comparing it. The half-way bound matters even more there.

## Writing a complete method

When a task arrives as words, settle these things before writing the loop:

1. **The signature.** What goes in, what comes out, and what is the method called? "Which day was warmest" returns a position (`int`), "how warm was it" returns a value.
2. **The special inputs.** What should happen for an empty array, for one element, for ties?
3. **An example worked by hand**, with the expected result written down.

Then write the code. Suppose the task is: "return the largest gap between one reading and the next, or 0 if there are fewer than two readings."

Reading that carefully settles the signature, `int biggestJump(int[] readings)`, and the special inputs. A "gap" has no direction, so a fall of 9 counts the same as a rise of 9. For the worked example, take 60, 64, 55, 57: the gaps are 4, 9 and 2, so the answer is 9.

```java
int biggestJump(int[] readings) {
  int biggest = 0;
  for (int i = 1; i < readings.length; i++) {
    int jump = readings[i] - readings[i - 1];
    if (jump < 0) {
      jump = -jump;
    }
    if (jump > biggest) {
      biggest = jump;
    }
  }
  return biggest;
}

int[] temps = {60, 64, 55, 57};
int[] single = {70};
System.out.println(biggestJump(temps));
System.out.println(biggestJump(single));
```

```output
9
0
```

The short array needs no `if` of its own: the loop starts at 1, so it never runs, and the starting value 0 is returned. It is worth checking whether your ordinary code already handles a special case before adding a branch for it.

Starting a "best so far" at 0 is safe here only because a gap cannot be negative. For the largest **element**, start with the first element instead, and decide separately what an empty array means.

## Returning early

`return` ends the method immediately. Use that in two ways.

First, get special cases out of the way at the top. These opening checks are often called **guard clauses**, and after them the rest of the method can assume an ordinary input:

```java
double middleValue(int[] sorted) {
  if (sorted.length == 0) {
    return 0.0;
  }
  int half = sorted.length / 2;
  if (sorted.length % 2 == 1) {
    return sorted[half];
  }
  return (sorted[half - 1] + sorted[half]) / 2.0;
}

int[] five = {1, 3, 4, 8, 9};
int[] four = {1, 3, 4, 8};
System.out.println(middleValue(five));
System.out.println(middleValue(four));
```

```output
4.0
3.5
```

No `else` is needed after a branch that returns: execution only reaches the next line when the condition was false.

Second, stop a loop the moment the answer is settled. Here the question is at which visit a punch card becomes full:

```java
int fullAt(int[] stamps, int needed) {
  int total = 0;
  for (int i = 0; i < stamps.length; i++) {
    total = total + stamps[i];
    if (total >= needed) {
      return i;
    }
  }
  return -1;
}

int[] visits = {3, 4, 2, 5};
System.out.println(fullAt(visits, 7));
System.out.println(fullAt(visits, 20));
```

```output
1
-1
```

The first call returns in the second pass and never looks at the rest. The second call runs out of visits, so control reaches the line after the loop.

!!! warning "Common mistake: deciding too soon"
    An `else { return false; }` inside a search loop ends the method after the first element. A "not found" answer belongs after the loop.

## Recap

- `for (int v : values)` visits every element in order and gives you each value.
- Assigning to that variable does not change the array.
- Use an index to write elements, report positions, look at neighbors, walk two arrays or go backwards.
- The mirror of index `i` is `a.length - 1 - i`; comparing mirror pairs needs only `a.length / 2` turns.
- Decide the signature, the special inputs and one worked example before coding.
- Guard clauses handle special cases first. Return from a loop as soon as the answer is certain, and give the "never happened" answer after it.
