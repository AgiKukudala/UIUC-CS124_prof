---
summary: An algorithm is a precise plan for solving a problem; learn to design one first, then search an array and find its largest or smallest value.
---

## A plan before code

You have a stack of exam papers and you want to know whether yours is in it. You would not need a computer to know what to do: pick up the first paper, read the name, and if it is not yours, move to the next. Stop when you find your name or run out of papers.

That description is an **algorithm**: a finite list of clear steps that solves a problem. It says nothing about Java. You could follow it with your hands, or explain it to a friend who has never programmed.

An **implementation** is one way of writing an algorithm down so that a computer can carry it out. One algorithm has many implementations. You could write the paper search with a `for` loop or a `while` loop, with different variable names, in Java or in another language. The idea stays the same.

The difference matters when something goes wrong. A program can fail because the plan is wrong, such as a search that gives up after the first paper. It can also fail because the plan is fine and the code does not say what the plan says, such as a `<=` where `<` was meant. You fix the first by thinking and the second by reading your code.

An algorithm also has to be exact. "Find the big one" is not a step a computer can follow. "Compare this value with the biggest seen so far, and keep the larger" is.

## Design before you code

When a problem is new, typing Java immediately means solving two problems at once: what to do, and how to say it. Separate them.

1. **State the problem.** What are you given, and what should come out?
2. **Solve a small case by hand.** Notice what you look at and what you remember.
3. **Write the steps in plain language.** These are your plan.
4. **Test the plan on awkward cases.** What if there is nothing to look at, or only one thing, or the answer is at the very end?
5. **Translate each step into Java.**

Here is step 3 for finding the longest of several song lengths:

```text
remember the first length as the longest so far
for each of the other lengths:
    if it is longer than the longest so far:
        remember it instead
report the longest so far
```

Now step 4. With one song, the middle lines never run, and that song is correctly reported. With no songs, the first line has nothing to remember, so the plan needs a decision about that case before any code is written. If the longest song is the last one, the plan still reaches it, because it looks at every length.

Writing like this is often called **pseudocode**. It has no rules of grammar. Its job is to let you check the logic before braces and semicolons get in the way.

## Asking an array its length

Algorithms on arrays need to know where the array ends. Every array can tell you: write the array's name, a dot, and `length`.

```java
int[] laps = {62, 59, 61, 58};
System.out.println(laps.length);
System.out.println(laps[laps.length - 1]);
```

```output
4
58
```

`length` is the number of elements, so the last index is `length - 1`. There are no parentheses after it: it is `laps.length`, not `laps.length()`. You can read it but not assign to it, because an array's size is fixed.

It gives you a loop header that is correct for an array of any size:

```java
int[] laps = {62, 59, 61, 58};
for (int i = 0; i < laps.length; i++) {
  System.out.print(laps[i] + " ");
}
System.out.println();
```

```output
62 59 61 58 
```

Add a fifth value to the braces and the loop needs no change. An array can even have length 0, as in `new int[0]`. The loop above then runs zero times.

## Linear search

**Linear search** checks the elements one at a time, from one end, looking for a value. It is the exam paper algorithm.

```java
int[] bibs = {41, 7, 93, 18};
int wanted = 93;
boolean found = false;
for (int i = 0; i < bibs.length; i++) {
  if (bibs[i] == wanted) {
    found = true;
  }
}
System.out.println(found);
```

```output
true
```

The variable `found` starts as `false`, meaning "not seen yet". A match changes it to `true`, and nothing changes it back.

!!! warning "Common mistake: deciding too soon"
    Adding `else { found = false; }` inside the loop breaks the search. Every later element that does not match would erase the earlier success, so `found` would only describe the **last** element. One mismatch tells you nothing about the rest of the array. You know a value is absent only after you have looked everywhere.

Often you want to know **where** the value is. Store the index instead of a `boolean`, and start with a number that cannot be an index:

```java
int[] bibs = {41, 7, 93, 18};
int wanted = 55;
int position = -1;
for (int i = 0; i < bibs.length; i++) {
  if (bibs[i] == wanted) {
    position = i;
  }
}
System.out.println(position);
```

```output
-1
```

No index is negative, so `-1` is a safe way to say "not found". Starting at 0 would not work, because 0 would also mean "found at the front".

## Stopping early with `break`

Once you find your paper, you stop looking. The statement `break;` does that: it leaves the loop immediately and carries on with the code after it.

```java
int[] rolls = {3, 6, 2, 6, 1};
int position = -1;
for (int i = 0; i < rolls.length; i++) {
  if (rolls[i] == 6) {
    position = i;
    break;
  }
}
System.out.println("first six at " + position);
```

```output
first six at 1
```

There are two sixes. With `break`, the loop stops at the first one and `position` is 1. Without it, the loop would carry on, find the second six, and leave `position` at 3. So `break` can change the answer, not only the time taken.

Notice where `break` sits: **inside** the `if`. Placed after the `if`'s closing brace, it would end the loop during the first run whether or not anything matched.

`break` leaves the loop, not just the `if`. Any statements left in the body are skipped, and so is the `for` loop's update. In a loop inside another loop, it leaves only the inner one.

## Keeping the best so far

To find the largest value in an array, you cannot stop early: the largest might be last. Walk through every element, and keep one variable holding the **best so far**.

```java
int[] depths = {14, 31, 9, 27};
int deepest = depths[0];
for (int i = 1; i < depths.length; i++) {
  if (depths[i] > deepest) {
    deepest = depths[i];
  }
}
System.out.println(deepest);
```

```output
31
```

Before each run, `deepest` is the largest of the elements looked at so far. After the last run you have looked at all of them, so it is the largest of all.

```text
looked at     14   31    9   27
deepest       14   31   31   31
```

The starting value is where this usually goes wrong. Starting at 0 looks natural, but try it on values that are all negative:

```java
int[] temps = {-8, -3, -11};
int warmest = 0;
for (int i = 0; i < temps.length; i++) {
  if (temps[i] > warmest) {
    warmest = temps[i];
  }
}
System.out.println(warmest);
```

```output
0
```

No element beats 0, so the program reports a temperature that is not in the array. Start with the first element, `temps[0]`, and the answer is -3. For the **smallest** value, start the same way and use `<`. Both need at least one element, since an empty array has no `temps[0]` and no largest value.

## Remembering where it was

Sometimes the question is which element wins: the day with the most rain, not only the amount. Keep the index of the best element. The value is then always available from the array.

```java
int[] rain = {4, 12, 0, 12, 7};
int wettest = 0;
for (int i = 1; i < rain.length; i++) {
  if (rain[i] > rain[wettest]) {
    wettest = i;
  }
}
System.out.println("day " + wettest + " had " + rain[wettest]);
```

```output
day 1 had 12
```

Two days had 12. Because the test uses `>`, a tie does not replace the holder, so the **first** of them wins. With `>=`, each tie would take over, and the answer would be day 3. Neither is wrong in itself. Decide which the problem asks for.

Do not mix up the two kinds of variable. `wettest` is a position, so it is compared through the array: `rain[i] > rain[wettest]`. Writing `rain[i] > wettest` compares millimeters with a day number, and it compiles without complaint.

## Recap

- An algorithm is the step-by-step plan. An implementation is that plan written in code.
- Design first: state the problem, try a small case, write the steps, check awkward cases, then translate.
- `a.length` is the number of elements, with no parentheses. Loop with `i < a.length`.
- Linear search checks elements one at a time. Conclude "not there" only after the loop.
- `-1` is the usual way to say that no index was found.
- `break` leaves the loop at once. Put it inside the `if` that found what you wanted.
- For a largest or smallest value, start with the first element, not 0.
- Keep an index when you need to know where. `>` keeps the first of equal values and `>=` keeps the last.
