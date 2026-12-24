---
summary: Turn a problem statement into an algorithm and then into a method, through worked examples that search, compare arrays, build new ones and handle special values.
---

## Before you type

The hardest part of writing a method is often not Java. It is working out what the computer should do, step by step. If you start typing at once, you end up designing and coding at the same time, and patching each other's mistakes. It goes better to design first, even if the design is four lines on paper.

An **algorithm** is a precise series of steps that solves a problem. A method is one way of writing an algorithm down.

The problem statement describes a result, such as "the closest size" or "the songs in common". It seldom says how to get there, and it often leaves out what happens in unusual cases. Filling in both is your job, and the examples in this lesson each show one part of it.

## From words to a method

Use the same route for every problem:

1. **Restate it.** What exactly goes in, and what comes out?
2. **Solve small cases by hand**, and notice what you actually did.
3. **List the awkward cases**: empty, one element, ties, no answer.
4. **Write the steps** in plain words.
5. **Translate** each step into Java, and test with your hand-solved cases.

Step 2 is the one people skip. You can probably find the answer to a small case by looking at it, but the computer cannot "look". It sees one element at a time. So ask yourself: if the values were covered and uncovered one by one, what would I need to remember? The answer to that question becomes your variables.

For the largest value, the memory is one number. For an average, it is two: a total and a count. For "where is the smallest?", it is a position. If you find that you would have to remember every value seen so far, you either need a new array or a second loop that goes back over the earlier elements.

## Searching with a twist

Problem: "A shop has shoes in certain sizes. Given a customer's size, return the size in stock that is closest to it."

By hand, with stock `{36, 44, 39, 42}` and a customer of size 41: the differences are 5, 3, 2 and 1, so 42 wins. Uncovering values one at a time, you only need to remember the **best size so far**. Awkward cases: an empty stock has no answer, so require at least one size; with a tie, say that the one listed first wins.

The steps: take the first size as the best; for every other size, if it is strictly closer than the best, it becomes the best; return the best.

```java
int gap(int a, int b) {
  if (a > b) {
    return a - b;
  }
  return b - a;
}

int closest(int[] sizes, int wanted) {
  assert sizes.length > 0 : "nothing in stock";
  int best = sizes[0];
  for (int size : sizes) {
    if (gap(size, wanted) < gap(best, wanted)) {
      best = size;
    }
  }
  return best;
}

int[] stock = {36, 44, 39, 42};
System.out.println(closest(stock, 41));
System.out.println(closest(stock, 30));
```

```output
42
36
```

In the first call the best size changes from 36 to 44, then to 39 and finally to 42, each time because the new value is strictly closer. In the second call nothing beats 36, the first element, so it is returned unchanged. Both paths are worth testing: one where the answer is the starting value and one where it is found later.

Notice the helper `gap`. "How far apart are two numbers" is a small question of its own, and giving it a name keeps the main loop readable. Whenever a step in your plan is more than a line or two, consider making it a method.

## When every element must pass

Questions such as "are all the scores passing?" or "is every seat empty?" ask whether **all** elements satisfy a condition. One failure settles the answer as no. A yes can only be given after checking everything.

```java
boolean allAtLeast(int[] scores, int bar) {
  for (int s : scores) {
    if (s < bar) {
      return false;
    }
  }
  return true;
}

int[] exams = {71, 88, 64};
System.out.println(allAtLeast(exams, 60));
System.out.println(allAtLeast(exams, 70));
System.out.println(allAtLeast(new int[0], 70));
```

```output
true
false
true
```

The third line often surprises people. "Every score in an empty list is at least 70" counts as true, because nobody can point to a score that is not. If your task needs an empty array to give `false`, add a guard at the top and say so in the description of the method.

Look for a **counterexample**, an element that breaks the rule, and return `false` the moment you find one. For an empty array there is no counterexample, so the answer is `true`. This is the mirror image of asking whether **any** element passes, where you return `true` on the first success and `false` at the end.

## Comparing two arrays

Problem: "Two students each have a playlist of song numbers. How many songs do they have in common at the start, before the lists first differ?"

The lists may have **different lengths**, which changes the design. By hand, `{5, 9, 2, 7}` and `{5, 9, 4}` agree on 5 and 9, then differ: the answer is 2. If one list is a complete beginning of the other, the answer is the shorter length. So the loop must stop at whichever array ends first:

```java
int sharedStart(int[] a, int[] b) {
  int count = 0;
  while (count < a.length && count < b.length && a[count] == b[count]) {
    count++;
  }
  return count;
}

int[] mine = {5, 9, 2, 7};
int[] yours = {5, 9, 4};
int[] short1 = {5};
System.out.println(sharedStart(mine, yours));
System.out.println(sharedStart(mine, short1));
```

```output
2
1
```

The order of the three conditions matters. `&&` stops at the first false condition, so `a[count]` is only read after both length checks have passed.

A `while` loop suits this job because the number of passes is not known in advance: it ends either at the first difference or at the end of the shorter array, and `count` holds the answer in both cases.

A different question, "does every song of `a` appear somewhere in `b`?", ignores positions. That is an "all" pattern on `a` with an "any" search of `b` inside it. Writing the search as its own method leaves two simple loops:

```java
boolean has(int[] values, int target) {
  for (int v : values) {
    if (v == target) {
      return true;
    }
  }
  return false;
}

boolean coveredBy(int[] a, int[] b) {
  for (int v : a) {
    if (!has(b, v)) {
      return false;
    }
  }
  return true;
}

int[] small = {2, 4};
int[] big = {4, 8, 2};
System.out.println(coveredBy(small, big));
System.out.println(coveredBy(big, small));
```

```output
true
false
```

## Building a new array

A method can create an array and return it. The return type is `int[]`. The first question is always **how long** it must be, because an array cannot grow.

The caller receives the new array as the value of the call and can store it, loop over it or pass it on. An array of length 0 is a perfectly good result when there is nothing to report, and it lets the caller loop over the answer without a special check.

If there is one result for each input element, the length is the same, and matching indices connect them:

```java
int[] doubledCopy(int[] a) {
  int[] result = new int[a.length];
  for (int i = 0; i < a.length; i++) {
    result[i] = a[i] * 2;
  }
  return result;
}

int[] base = {3, 4};
int[] twice = doubledCopy(base);
System.out.println(base[0] + " " + twice[0] + " " + twice[1]);
```

```output
3 6 8
```

If only **some** elements are kept, you do not know the length in advance. Work in two passes: count the keepers, then create the array and fill it. The position you write to is separate from the position you read from.

```java
int[] longerThan(int[] songs, int limit) {
  int count = 0;
  for (int s : songs) {
    if (s > limit) {
      count++;
    }
  }
  int[] result = new int[count];
  int next = 0;
  for (int s : songs) {
    if (s > limit) {
      result[next] = s;
      next++;
    }
  }
  return result;
}

int[] seconds = {200, 340, 150, 410};
int[] long1 = longerThan(seconds, 180);
System.out.println(long1.length);
System.out.println(long1[0] + " " + long1[1] + " " + long1[2]);
```

```output
3
200 340 410
```

The two loops must use exactly the same condition. If the first counted with `>` and the second filled with `>=`, the second could write past the end of `result`. When the condition is longer than one comparison, move it into a method and call that method from both loops.

## Changing an array in place

Sometimes the task is to modify the caller's array rather than return a new one. Read the problem for which is wanted: "return a copy with" means leave the original alone, "update" or "replace in" means change it.

Changing in place needs care when elements depend on each other. To shift every element one step to the left and move the first to the end, save the first before it is overwritten:

```java
void rotateLeft(int[] a) {
  if (a.length == 0) {
    return;
  }
  int first = a[0];
  for (int i = 0; i < a.length - 1; i++) {
    a[i] = a[i + 1];
  }
  a[a.length - 1] = first;
}

int[] turns = {1, 2, 3};
rotateLeft(turns);
System.out.println(turns[0] + " " + turns[1] + " " + turns[2]);
```

```output
2 3 1
```

Compare the loop bound with the body: it stops at `a.length - 2`, because the body reads `a[i + 1]`. The last element is filled in after the loop from the saved value. When you are unsure whether an in-place change is safe, trace three elements by hand and write the whole array after every pass.

## Handling special values

Real data has gaps. A common choice is a **sentinel value**, a number that cannot be real data and stands for "nothing here", such as -1 for a missing step count. The algorithm has to skip it everywhere, both in the sum and in the count:

```java
int averageSteps(int[] days) {
  int total = 0;
  int known = 0;
  for (int d : days) {
    if (d != -1) {
      total = total + d;
      known++;
    }
  }
  if (known == 0) {
    return -1;
  }
  return total / known;
}

int[] week = {4000, -1, 6000};
int[] lost = {-1, -1};
System.out.println(averageSteps(week));
System.out.println(averageSteps(lost));
```

```output
5000
-1
```

Dividing by `days.length` would count the missing day as a day with no steps. And when nothing is known, there is no average: the method says so with the same sentinel, instead of dividing by zero.

!!! warning "Common mistake: a sentinel that can be real"
    -1 works for step counts, which are never negative. It would be a poor choice for temperatures, where -1 is an ordinary value.

## Recap

- Design before coding: restate the task, solve small cases by hand, list awkward cases, write steps, translate.
- What you must remember while seeing one element at a time becomes your variables.
- "All" returns `false` at the first failure and `true` after the loop.
- With two arrays of different lengths, check both bounds before reading either element.
- A result array needs its length first. For filtering, count and then fill, with a separate write position.
- Decide whether to change the given array or return a new one.
- Skip sentinel values, and decide what to return when there is no answer.
