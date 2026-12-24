---
summary: Combine conditions with and, or and not, build chains of else if in the right order, nest decisions, and understand where a variable exists.
---

## Questions with more than one part

Real rules rarely depend on a single comparison. A ticket is cheaper if you are under 12 **or** over 65. A door opens if the card is valid **and** the building is open. You could write these with `if` statements inside one another, but Java has operators that join conditions directly, and a tidy form for choosing among many cases.

## And, or and not

Three **logical operators** work on `boolean` values.

| Operator | Read it as | The result is `true` when |
| --- | --- | --- |
| `a && b` | and | both are `true` |
| `a || b` | or | at least one is `true` |
| `!a` | not | `a` is `false` |

The `|` character is the vertical bar, usually above the Enter key. All the possible cases fit in a small **truth table**:

| `a` | `b` | `a && b` | `a || b` |
| --- | --- | --- | --- |
| `true` | `true` | `true` | `true` |
| `true` | `false` | `false` | `true` |
| `false` | `true` | `false` | `true` |
| `false` | `false` | `false` | `false` |

Note that `||` is not the either-but-not-both "or" of everyday speech. When both sides are true, it is true.

```java
int age = 70;
boolean member = false;
System.out.println(age >= 65 && member);
System.out.println(age >= 65 || member);
System.out.println(!member);
```

```output
false
true
true
```

A logical operator gives back a `boolean`, so its result can be stored or combined again. A line such as `boolean canEnter = age >= 18 && hasPass;` gives the whole rule a name, and the `if` that follows can simply say `if (canEnter)`. Splitting a long condition into named pieces like this is often the easiest way to make it correct.

Evaluate a condition the way you evaluate arithmetic. Replace each comparison by `true` or `false` first, then apply the operators one at a time until a single value remains.

### Writing ranges

Each side of `&&` or `||` has to be a complete condition. In mathematics you write `0 < x < 10`, but Java rejects that. `0 < x` produces a `boolean`, and a `boolean` cannot be compared with 10.

```java bad
int x = 5;
System.out.println(0 < x < 10);   // error
```

Write both comparisons: `x > 0 && x < 10`. In the same way, "x is 1 or 2" is `x == 1 || x == 2`. The shorter `x == 1 || 2` does not compile.

## Parentheses and precedence

`!` is applied first, then `&&`, then `||`. Comparisons such as `<` happen before `&&` and `||`, so `x > 0 && x < 10` needs no extra parentheses. Operators of the same kind are evaluated from left to right.

Mixing `&&` and `||` is where parentheses matter:

```java
boolean weekend = true;
boolean holiday = false;
boolean raining = true;
System.out.println(weekend || holiday && !raining);
System.out.println((weekend || holiday) && !raining);
```

```output
true
false
```

The first line groups as `weekend || (holiday && !raining)`. The second asks for a day off **and** dry weather. Add parentheses whenever both operators appear, even where Java would already do what you mean.

To negate a whole condition, put it in parentheses: `!(x > 5)`. The opposite of `>` is `<=`, not `<`. The opposite of an "and" is an "or" of the opposites: `!(a && b)` means the same as `!a || !b`.

When you are unsure whether a negated condition is right, try it on numbers. Pick a value inside the range, one outside it and one on each boundary. The original and its negation must always disagree. If they ever give the same answer, one of them is wrong.

## Short-circuit evaluation

Java evaluates the left side of `&&` or `||` first, and skips the right side when the answer is already settled. If the left side of `&&` is `false`, the whole thing is `false`. If the left side of `||` is `true`, the whole thing is `true`. This is called **short-circuit evaluation**.

It saves a little work, but its real value is safety. It lets the left side protect the right side:

```java
int people = 0;
int slices = 8;
if (people != 0 && slices / people >= 2) {
  System.out.println("Enough pizza");
} else {
  System.out.println("Cannot share");
}
```

```output
Cannot share
```

Dividing by zero would stop the program, but the division never happens, because `people != 0` is already `false`. Written the other way round, `slices / people >= 2 && people != 0` would crash. The order of the two sides matters.

Short-circuiting also means that the right side may never run at all. That is fine for a comparison, which only looks at values. Be careful if the right side changes something, such as `count++ > 0`, because the change happens only sometimes. Keep conditions free of changes and this cannot surprise you.

## `else if` chains

To choose among several cases, add more conditions with **`else if`**:

```java
int score = 84;
if (score >= 90) {
  System.out.println("A");
} else if (score >= 80) {
  System.out.println("B");
} else if (score >= 70) {
  System.out.println("C");
} else {
  System.out.println("Not yet");
}
```

```output
B
```

Java checks the conditions from the top down. At the **first** one that is `true`, it runs that block and skips everything else in the chain. The final `else` catches whatever is left, and it is optional. Only one block can ever run.

A chain reads like a series of questions: is it this? If not, is it that? If not, what about the next one? Each `else if` is asked only when every earlier answer was no.

Because of this, each condition may assume that all the ones above it were false. In the second branch, you already know the score is below 90, so `score >= 80 && score < 90` is not needed.

### Order matters

Put the narrowest test first. Here the conditions are in the wrong order:

```java
int score = 95;
if (score >= 70) {
  System.out.println("C");
} else if (score >= 90) {
  System.out.println("A");
}
```

```output
C
```

A score of 95 passes the first test, so the second is never reached. In fact no score can ever reach it. The code compiles and runs, and is still wrong.

!!! warning "Common mistake: separate ifs"
    If you write several `if` statements without `else`, every true condition runs its block. Use a chain when exactly one case should apply.

Before writing a chain, list the cases and their limits, then check that every possible value lands in exactly one of them. Try a value from the middle of each case and each value where one case turns into the next. Without a final `else`, a value that matches no test simply runs nothing, so include one when "none of the above" should still produce a result.

## Nesting

A block can contain another `if`. This is called **nesting**, and it suits a second question that only makes sense after the first:

```java
boolean loggedIn = true;
int balance = 3;
if (loggedIn) {
  if (balance > 10) {
    System.out.println("Order placed");
  } else {
    System.out.println("Add money");
  }
} else {
  System.out.println("Please log in");
}
```

```output
Add money
```

Each `else` belongs to the `if` whose braces it follows, and indentation shows the levels. Two or three levels are readable. When nesting gets deeper, `&&` or a chain is often clearer.

Nesting and `&&` can often express the same rule. `if (a) { if (b) { ... } }`, with no `else` on either level, does the same as `if (a && b) { ... }`. Once the two levels need different messages, as above, nesting is the natural choice, because each level can have its own `else`.

## Where a variable exists

A variable declared inside a block exists only from its declaration to the closing brace of that block. That region is its **scope**.

```java bad
int hour = 9;
if (hour < 12) {
  int bonus = 2;
}
System.out.println(bonus);   // error: cannot find symbol
```

To use a value after the block, declare the variable before it and assign inside:

```java
int hour = 9;
int rate = 0;
if (hour < 12) {
  rate = 5;
} else {
  rate = 8;
}
System.out.println(rate);
```

```output
5
```

Inner blocks can see the variables of the blocks around them, but not the other way round. Two separate blocks may each declare their own variable with the same name. Inside an inner block you cannot redeclare a name that is still in scope outside it.

This also explains what happens with a chain. A variable declared in one branch does not exist in the other branches or after the chain. And if you declare the variable before the chain without a starting value, Java accepts a later use only when **every** path assigns it. An `if` with no `else` leaves one path where nothing is assigned, so the compiler refuses.

## Recap

- `&&` needs both sides true, `||` needs at least one, `!` flips.
- Each side must be a full condition: `x > 0 && x < 10`.
- `!` binds first, then `&&`, then `||`. Use parentheses when mixing.
- The right side is skipped when the left side settles the answer.
- In an `else if` chain only the first true branch runs, so order the tests carefully.
- A variable declared in a block is gone after its closing brace.
