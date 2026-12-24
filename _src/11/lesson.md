---
summary: Learn to tell compiler errors, runtime errors and wrong answers apart, read what Java tells you, and track down a bug calmly and methodically.
---

## Three ways to be wrong

Every programmer writes code that does not work, many times a day. What separates someone who gets stuck for an hour from someone who is moving again in five minutes is rarely talent. It is knowing what kind of problem they are looking at and what to do about it.

A **bug** is any difference between what your program does and what it should do. **Debugging** is finding the cause of a bug and fixing it. Bugs show up in three ways:

| Kind | When you find out | What you see |
| --- | --- | --- |
| **Compiler error** | Before anything runs | A message naming a line |
| **Runtime error** | While the program runs | A crash, with a message and a stack trace |
| **Wrong answer** | Only if you check | Output that is not what you expected |

They get harder as you go down the table. The compiler points at the problem for you. A crash at least tells you where it happened. A wrong answer says nothing at all, and you have to notice it yourself.

## Reading compiler errors

Java checks your whole program before running any of it. If something breaks the rules of the language, you get a **compiler error** and nothing runs, not even the lines above the mistake.

```java bad
int apples = 6;
int pears = 4
System.out.println(apples + pears);
```

The message looks like this:

```text
your code:2:14: error: ';' expected
int pears = 4
             ^
```

Read it in three parts. `2:14` is the line number and the position along that line. `';' expected` says what the compiler wanted. The `^` points at the spot where it noticed the problem.

"Noticed" matters. The compiler points where the code stopped making sense, which is sometimes a little after the real mistake. A missing brace may only be noticed at the very end of the file. If the marked line looks fine, look at the lines just above it.

When there are several errors, **fix the first one and run again**. One missing symbol can confuse the compiler into reporting problems that are not really there.

### Messages you will meet often

| Message | What it usually means |
| --- | --- |
| `';' expected` | A statement was not ended |
| `cannot find symbol` | A name is misspelled, has the wrong capitals, or was never declared here |
| `incompatible types` | A value of one type is used where another is required |
| `variable x might not have been initialized` | Some path reads `x` before anything is assigned to it |
| `missing return statement` | Some path reaches the end of a method without returning |

The last one is worth a closer look, because the code often seems complete:

```java bad
int firstEven(int[] values) {
  for (int i = 0; i < values.length; i++) {
    if (values[i] % 2 == 0) {
      return values[i];
    }
  }
}
```

The rule is that every way through a method that returns a value must end in a `return`. If no element is even, the loop finishes and the method falls off the end. Adding `return -1;` after the loop fixes it.

`incompatible types` often appears when a `double` meets an `int`. `int half = 7 / 2.0;` is rejected with `possible lossy conversion from double to int`, because storing 3.5 in an `int` would lose the fraction.

### Style errors

Some tools, including the ones used in programming courses, also check **style**: indentation, spacing, names and braces. Writing `if(x>0){` in place of `if (x > 0) {` does not change what the program does, and the compiler accepts it. A style checker reports it as a **style error**, naming a line and a rule. Fix these too, since evenly formatted code makes real bugs easier to see.

## Runtime errors and stack traces

A program can follow every rule of the language and still ask for something impossible while it runs. Java then stops with a **runtime error**. The official name for what it raises is an **exception**. You will learn much more about exceptions later; for now, read them as detailed crash reports.

```java throws
int share(int total, int people) {
  return total / people;
}

System.out.println(share(20, 4));
System.out.println(share(20, 0));
```

```output
5
```

The first call works. The second divides an `int` by zero, which has no answer:

```text
Exception in thread "main" java.lang.ArithmeticException: / by zero
	at share (your code:2)
	at (your code:6)
```

The first line gives the **name** of the exception and a short explanation. The lines below it are the **stack trace**: the chain of calls that were in progress when the crash happened. The top line is where it failed, inside `share` on line 2. The line under it says who made that call: line 6.

So line 2 is where the program broke, but the bad value came from line 6. Read a trace from the top down until you find the place where something wrong was handed over. When you run a file in VS Code, each line of the trace also names the file and class, but you read it the same way.

These are the exceptions you are most likely to see now:

| Exception | Typical cause |
| --- | --- |
| `ArrayIndexOutOfBoundsException` | An index below 0, or equal to the length or above |
| `ArithmeticException` | An `int` divided by zero, or `%` by zero |
| `NegativeArraySizeException` | `new int[n]` with a negative `n` |
| `AssertionError` | An `assert` found its condition false |

Dividing a `double` by zero does not crash. It produces `Infinity` or `NaN` ("not a number"), and the program carries on with a useless value.

## When the answer is just wrong

The hardest bugs produce no message. The program compiles, runs, finishes, and prints the wrong thing. These are often called **logic errors**.

```java
double average(int[] values) {
  int sum = 0;
  for (int i = 0; i < values.length; i++) {
    sum = sum + values[i];
  }
  return sum / values.length;
}

int[] marks = {3, 4};
System.out.println(average(marks));
```

```output
3.0
```

The average of 3 and 4 is 3.5. Java did exactly what was written: `sum / values.length` divides two `int` values, so the fraction is thrown away before the result is turned into a `double`. Either divide `(double) sum` by the length, or declare `sum` as a `double`.

You only catch this if you **know the right answer in advance**. Before you run a method, work out by hand what it should return for a few inputs. Pick them to be revealing:

- an ordinary case,
- the smallest case, such as an array with one element or none,
- a case on a boundary, such as a value exactly equal to a limit,
- a case where the answer sits at the very first or very last position.

A **test** is one of these cases written as code: it calls your method and compares the result with the expected one. When a test fails, read its report before touching anything. It usually gives you three things: the input or call, the expected value and the actual value.

```text
largest({-8, -3, -12})
  expected: -3
  actual:   0
```

Compare the last two. Here the answer is 0, which is not even in the array, so look for a 0 that the method made up. A difference of exactly one element, or a missing fraction, is a clue of the same kind.

A method that works for `{4, 4, 4}` may still be badly wrong, because identical values hide many mistakes.

## Print debugging

When the answer is wrong, you need to see what the program is actually doing. The simplest tool is to print values at points along the way. This is **print debugging**.

This method is supposed to find the largest value:

```java
int largest(int[] values) {
  int best = 0;
  for (int i = 0; i < values.length; i++) {
    System.out.println("i=" + i + " value=" + values[i] + " best=" + best);
    if (values[i] > best) {
      best = values[i];
    }
  }
  return best;
}

int[] lows = {-8, -3, -12};
System.out.println(largest(lows));
```

```output
i=0 value=-8 best=0
i=1 value=-3 best=0
i=2 value=-12 best=0
0
```

The trace shows the problem at a glance. `best` is already 0 before the first element, and nothing negative can beat it. Starting with `int best = values[0];` fixes it.

Good debugging prints are labeled, so that you know which number is which, and placed where they test an idea. "Is `best` what I think it is when the loop starts?" is a question a print can answer.

!!! warning "Common mistake: leaving the prints in"
    A method that returns the right value but still prints debugging lines is not finished. Those lines end up mixed into the output of whoever calls it. Delete them once the bug is found.

## Checking requirements with `assert`

Some methods only make sense for certain arguments. A method that finds the largest value needs at least one value. Such a requirement is called a **precondition**, and an `assert` statement lets you write it down where Java can check it:

```java throws
int largest(int[] values) {
  assert values.length > 0 : "need at least one value";
  int best = values[0];
  for (int i = 1; i < values.length; i++) {
    if (values[i] > best) {
      best = values[i];
    }
  }
  return best;
}

int[] some = {2, 9, 4};
int[] none = new int[0];
System.out.println(largest(some));
System.out.println(largest(none));
```

```output
9
```

`assert condition : "message";` does nothing when the condition is true. When it is false, the program stops with an `AssertionError` that carries your message. The `: "message"` part is optional.

Read an assert as a statement of what the method **requires**: "do not call me without at least one value". If it fails, the mistake is usually in the caller. Without the assert, the same call would crash on `values[0]` with a message about indices, which says much less about what went wrong.

Two cautions. An `assert` checks for programming mistakes, not for situations your method is supposed to handle. If the description says "return -1 for an empty array", write an `if`. And Java leaves assertions **off by default**: they are checked only when switched on with the `-ea` option. Course tools and this site switch them on, but elsewhere an `assert` may do nothing at all.

## A method for finding bugs

Changing things at random until the output looks right takes a long time and tends to leave new bugs behind. Do this instead.

1. **Read the message**, all of it, including line numbers.
2. **Reproduce** the problem with the smallest input that still shows it.
3. **State what you expected** and what happened, as specific values.
4. **Narrow it down.** Print or trace by hand to find the first point where a value differs from what you expected. The bug is at or before that point.
5. **Form one explanation** and make one change that tests it.
6. **Run your earlier cases again**, to see that the fix did not break them.

Tracing by hand means writing each variable in a column and updating it as you go through the lines, doing what the code says and not what you meant. It is slow for big inputs and very fast for small ones, which is why step 2 comes early.

## Recap

- A compiler error stops the program before it starts. Fix the first message first.
- A runtime error stops it partway. The exception name says what went wrong, and the top of the stack trace says where.
- A wrong answer produces no message. Know the expected result before you run.
- Print labeled values to find where the program first differs from your expectation, then remove the prints.
- `assert condition : "message";` states what a method requires and stops the program if a caller breaks it.
- Shrink the input, change one thing at a time, and retest.
