---
summary: Loops run the same statements again and again; learn `while` and `for`, how to trace them by hand, and how to avoid running one time too many.
---

## Saying it once

Suppose you want to print the numbers from 1 to 5. With what you know so far, you write five statements:

```java
System.out.println(1);
System.out.println(2);
System.out.println(3);
System.out.println(4);
System.out.println(5);
```

```output
1
2
3
4
5
```

For five numbers that is bearable. For five thousand it is not. It gets worse when the count is only known while the program runs: if a variable says how many lines to print, no fixed list of statements can be right for every value.

A **loop** is a statement that runs a block of code repeatedly. You write the step once and describe when to keep going. Computers are very good at doing one small thing millions of times, and loops are how you ask for that.

## The `while` loop

A `while` loop has a condition in parentheses and a **body** in braces. Java checks the condition. If it is `true`, the body runs, and then Java goes back and checks the condition again. When the condition is `false`, Java skips past the closing brace and carries on.

```java
int number = 1;
while (number <= 3) {
  System.out.println(number);
  number++;
}
System.out.println("done");
```

```output
1
2
3
done
```

It looks much like an `if` statement. The difference is what happens after the body: an `if` moves on, while a `while` asks the question again.

Three things make this loop work, and nearly every loop needs all three:

- **A starting point.** `number` is 1 before the loop begins.
- **A condition.** `number <= 3` says when to keep going.
- **A change.** `number++` adds 1, so the condition eventually becomes `false`.

The condition is checked **before** each run of the body, including the first. If it is `false` at the start, the body runs zero times:

```java
int battery = 0;
while (battery > 0) {
  System.out.println("still running");
  battery--;
}
System.out.println("off");
```

```output
off
```

The condition is also not watched continuously. If it becomes `false` halfway through the body, the rest of the body still runs. Java only looks again when it reaches the end.

## Tracing a loop

To **trace** code is to run it by hand, writing down the value of each variable as it changes. It is the most useful skill in this lesson, because a loop is short on the page and long when it runs.

```java
int total = 0;
int step = 1;
while (step < 8) {
  total += step;
  step = step * 2;
}
System.out.println(total + " " + step);
```

```output
7 8
```

Make one row for each time the condition is checked:

```text
check   step   step < 8?   total after body   step after body
  1       1      true             1                  2
  2       2      true             3                  4
  3       4      true             7                  8
  4       8      false       (body does not run)
```

The body ran three times, but the condition was checked four times. The last check is the one that fails. Notice also that `step` ends at 8, the first value that does **not** pass the test. A loop variable almost never ends on the last value the body used.

!!! tip "Trace, do not guess"
    When a loop surprises you, make the table. Guessing what a loop "should" do is how a wrong loop keeps looking right.

## The `for` loop

The starting point, the condition and the change appear so often that Java has a loop that puts all three on one line:

```java
for (int i = 0; i < 4; i++) {
  System.out.println("lap " + i);
}
```

```output
lap 0
lap 1
lap 2
lap 3
```

The parentheses hold three parts, separated by semicolons:

| Part | Example | When it runs |
| --- | --- | --- |
| Initialization | `int i = 0` | Once, before anything else |
| Condition | `i < 4` | Before every run of the body |
| Update | `i++` | After every run of the body |

So the order is: initialize, check, body, update, check, body, update, and so on until a check fails. The update happens after the body even though it is written above it.

The variable `i` is a traditional name for a counter. The loop above runs four times, with `i` taking the values 0, 1, 2 and 3. Starting at 0 and using `<` is the usual pattern in Java: `for (int i = 0; i < n; i++)` runs exactly `n` times.

The three parts are flexible. A loop can count down, or move in larger steps:

```java
for (int i = 10; i > 0; i -= 3) {
  System.out.print(i + " ");
}
System.out.println();
```

```output
10 7 4 1 
```

`System.out.print` stays on the same line, and the empty `println` ends it.

Any of the three parts may also be left out, as long as both semicolons stay. This header has no initialization, because the variable already has its value, and no update, because the body makes the change itself:

```java
int left = 3;
for (; left > 0;) {
  System.out.print(left + " ");
  left--;
}
System.out.println();
```

```output
3 2 1 
```

A loop like this reads better as a `while`. A missing condition counts as `true`, so `for (;;)` never stops on its own.

## Variables and scope

A variable declared inside braces exists only inside them. That rule applies to loops too. A variable declared in a loop body is created fresh on every run, and a variable declared in a `for` loop's parentheses disappears when the loop ends.

```java bad
for (int i = 0; i < 3; i++) {
  System.out.println(i);
}
System.out.println(i);   // error: i no longer exists
```

So anything you want to use **after** a loop has to be declared **before** it. This matters most for a running total:

```java
int sum = 0;
for (int i = 1; i <= 4; i++) {
  sum += i;
}
System.out.println(sum);
```

```output
10
```

If `int sum = 0;` were moved inside the body, every run would start again from 0, and the line after the loop would not compile.

If you do need the counter afterwards, declare it before the loop and leave the type out of the parentheses:

```java
int i;
for (i = 0; i < 3; i++) {
  System.out.println("tick");
}
System.out.println(i);
```

```output
tick
tick
tick
3
```

The loop ended because `i` reached 3, and 3 is what it still holds.

## Off by one

An **off-by-one error** is a loop that runs one time too many or one time too few. It is probably the most common loop bug, and it usually comes from the start value or from the choice between `<` and `<=`.

| Loop header | Values of `i` | Runs |
| --- | --- | --- |
| `for (int i = 0; i < 5; i++)` | 0 1 2 3 4 | 5 |
| `for (int i = 0; i <= 5; i++)` | 0 1 2 3 4 5 | 6 |
| `for (int i = 1; i < 5; i++)` | 1 2 3 4 | 4 |
| `for (int i = 1; i <= 5; i++)` | 1 2 3 4 5 | 5 |

The quickest check is to ask two questions: what is the **first** value the body sees, and what is the **last**? Then try a tiny case. If the loop is meant to run `n` times, what does it do when `n` is 1? When `n` is 0?

Arrays make this mistake visible. An array of size 3 has indices 0, 1 and 2, so the condition must use `<`:

```java
int[] pages = {12, 30, 8};
int count = 3;
for (int i = 0; i < count; i++) {
  System.out.println("day " + (i + 1) + ": " + pages[i]);
}
```

```output
day 1: 12
day 2: 30
day 3: 8
```

The counter `i` is used as the index, so one statement handles every element. With `i <= count`, the loop would print all three lines and then stop with an `ArrayIndexOutOfBoundsException` at `pages[3]`. Here the size is kept in its own variable, `count`. The next lesson shows how to ask an array for its size.

## Loops that never end

If a condition never becomes `false`, the loop never ends. This is an **infinite loop**. The code compiles, and there may be no error message at all. The program just stays busy, or prints forever, until something stops it.

The usual cause is a missing change:

```text
int count = 1;
while (count <= 5) {
  System.out.println(count);   // prints 1 again and again
}
```

Nothing in the body changes `count`, so `count <= 5` stays `true`. Other causes are a change in the wrong direction (`count--` here) and a condition that steps over its target. In the loop below, `n` takes the values 1, 3, 5, 7, 9, 11 and so on, and is never exactly 10:

```text
for (int n = 1; n != 10; n += 2) { ... }
```

Writing `n < 10` fixes it, because a "less than" test still fails after a jump past the limit.

!!! warning "Common mistake: a stray semicolon"
    In `while (count <= 5); { count++; }` the semicolon right after the condition is an empty body. The loop repeats nothing forever, and the braces that follow are never reached.

## Choosing a loop

Both loops can do the same jobs. Pick the one that says what you mean.

| Use | When | Example |
| --- | --- | --- |
| `for` | You know how many times, or you are walking through positions | every index of an array |
| `while` | You repeat until something happens, and cannot say in advance how many times | keep saving until you can afford it |

Here is a job that suits `while`. How many times can 100 be halved, using integer division, before it reaches 0?

```java
int value = 100;
int halvings = 0;
while (value > 0) {
  value = value / 2;
  halvings++;
}
System.out.println(halvings);
```

```output
7
```

The values are 50, 25, 12, 6, 3, 1 and 0. You did not need to know the answer to write the loop. That is the point of `while`.

## Recap

- A loop repeats its body while a condition is `true`. The condition is checked before every run, so the body can run zero times.
- A loop usually needs a starting value, a condition, and a change that moves toward making the condition `false`.
- `for (initialization; condition; update)` runs the initialization once, then repeats check, body, update.
- `for (int i = 0; i < n; i++)` runs `n` times. `i` goes from 0 to `n - 1`.
- A variable declared in a loop's parentheses or body is gone after the loop. Declare totals before it.
- Off-by-one errors come from the start value and from `<` against `<=`. Check the first and last values.
- A condition that never becomes `false` gives an infinite loop.
- Use `for` to count and `while` to repeat until something happens.
