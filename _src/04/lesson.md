---
summary: Compare values to get true or false, then use if and else so that your program does different things in different situations, and avoid confusing = with ==.
---

## Programs that choose

Every program so far has done the same statements in the same order every time. Real programs have to react. A thermostat turns on the heat only when the room is cold. A shop gives a discount only on large orders. To do that, a program needs to ask a yes-or-no question and then act on the answer.

The question is a **boolean expression**: an expression whose value is `true` or `false`. The acting is done by a **conditional statement**, which runs some code only when the answer calls for it.

## Comparison operators

**Comparison operators** take two values and produce a `boolean`.

| Operator | Meaning |
| --- | --- |
| `==` | is equal to |
| `!=` | is not equal to |
| `<` | is less than |
| `>` | is greater than |
| `<=` | is less than or equal to |
| `>=` | is greater than or equal to |

```java
int age = 17;
System.out.println(age < 18);
System.out.println(age == 18);
System.out.println(age != 18);
System.out.println(age >= 17);
```

```output
true
false
true
true
```

The two-character operators are written in that order: `<=` and `>=`, never `=<`. The boundary deserves attention. `age > 17` and `age >= 17` differ only when `age` is exactly 17, and that is where mistakes hide. "At least 17" means `>=`. "More than 17" means `>`.

Arithmetic happens before comparison, so `total + 5 > 20` adds first and then compares.

Comparisons work on numbers of different types: an `int` can be compared with a `double`, and `3 == 3.0` is `true`. Characters can be compared too, using their number codes, so `letter == 'y'` asks whether a `char` variable holds a small `y`. Be careful with calculated `double` values. Because they are stored approximately, `0.1 + 0.2 == 0.3` is `false`. To compare measurements, ask whether they are close enough, using `<` and `>`.

## Storing a comparison

The result of a comparison is an ordinary value, and you can keep it in a `boolean` variable:

```java
int battery = 12;
boolean low = battery < 20;
System.out.println(low);
battery = 90;
System.out.println(low);
```

```output
true
true
```

`low` was computed once, from the value `battery` had at that moment. Changing `battery` later does not change it, in the same way that a stored sum is not recalculated.

Storing a comparison is useful when a good name makes the code explain itself. A line such as `boolean isAdult = age >= 18;` says what the number 18 is for. Names for `boolean` variables often read like a claim that is either true or false: `isOpen`, `hasKey`, `tooHot`.

## `=` is not `==`

These two look alike and do completely different jobs.

- `=` **assigns**. `x = 5` stores 5 in `x`.
- `==` **compares**. `x == 5` asks whether `x` holds 5, and changes nothing.

```java
int x = 3;
System.out.println(x == 5);
System.out.println(x);
System.out.println(x = 5);
System.out.println(x);
```

```output
false
3
5
5
```

The third statement is legal but surprising: an assignment also has a value, namely what was stored. In a condition that expects a `boolean`, Java catches the slip for numbers, because an `int` is not a `boolean`:

```java bad
int x = 3;
if (x = 5) {   // error: int cannot be converted to boolean
  System.out.println("five");
}
```

With a `boolean` variable, though, `if (done = true)` compiles. It stores `true` and then runs the body every time.

!!! warning "Common mistake: assigning inside a condition"
    Never put `=` inside a condition. To compare, write `==`. To test a `boolean`, write its name alone: `if (done)`.

## The `if` statement

An **`if` statement** runs a group of statements only when its condition is `true`.

```java
int temperature = 35;
if (temperature > 30) {
  System.out.println("Stay in the shade.");
}
System.out.println("Have a good day.");
```

```output
Stay in the shade.
Have a good day.
```

The parts are: the word `if`, a boolean **condition** in parentheses, and then statements between braces `{` and `}`. If the condition is `true`, the statements between the braces run. If it is `false`, they are skipped. Either way the program continues after the closing brace. With `temperature` at 20, only `Have a good day.` would appear.

There is no semicolon after the condition. Writing `if (x > 0);` creates an `if` that does nothing, and the braces after it then run every time.

## Blocks and braces

A group of statements between braces is called a **block**. Indent the statements inside a block by two spaces so that the structure is visible.

Java allows you to leave the braces off, and then only the **single next statement** belongs to the `if`. Indentation has no effect on this:

```java
int coins = 0;
if (coins > 0)
  System.out.println("You can buy a snack.");
  System.out.println("Enjoy it.");
```

```output
Enjoy it.
```

The second message looks as if it belongs to the `if`, but it does not. Always write the braces, even for one statement. It costs two characters and prevents this bug.

A few other habits make conditions easy to read: put a space after `if` and around each operator, put the opening brace on the same line as the condition, and give the closing brace its own line.

## `if` and `else`

Often you want one thing when the condition holds and another when it does not. Add **`else`** followed by a second block:

```java
int score = 48;
if (score >= 60) {
  System.out.println("You passed.");
} else {
  System.out.println("Try again.");
}
```

```output
Try again.
```

Exactly one of the two blocks runs, never both and never neither. `else` has no condition of its own: it means "in every other case".

Compare that with two separate `if` statements. Each one is checked on its own, and the first block can change what the second one sees:

```java
int level = 4;
if (level < 5) {
  level = level + 10;
}
if (level >= 5) {
  level = level - 1;
}
System.out.println(level);
```

```output
13
```

Both blocks ran. The first raised `level` from 4 to 14. The second condition was then checked against 14, not 4, so it was true as well and took one away. With `else` in place of the second `if`, only the first block would have run, leaving 14.

Choose between the two forms by asking whether the cases exclude each other. "Pass or fail" is one decision with two outcomes, so use `if` and `else`. "Add a gift if the order is large" and "add a card if it is a birthday" are two separate decisions, so use two `if` statements.

To trace a conditional, work out the condition to `true` or `false` first, write that down, and only then decide which lines to follow. Do not read a block's contents as if they had happened until you know the block runs.

## Changing a variable inside a block

A block may assign to a variable that was declared before it, and the new value remains afterwards. This is how a condition can adjust a result:

```java
int total = 80;
int shipping = 6;
if (total >= 50) {
  shipping = 0;
}
System.out.println(total + shipping);
```

```output
80
```

Notice where `shipping` is declared: before the `if`, so that it still exists when the last line needs it. The block only assigns to it. Writing `int shipping = 0;` inside the braces would be a mistake, because `shipping` already exists.

Start with the ordinary case, then let an `if` handle the exception. It often reads better than an `if` with an `else`.

## Testing the boundaries

A condition that is wrong by one usually works for most values, so trying a few convenient numbers will not reveal it. Test the values where the answer is supposed to change.

Suppose a parcel travels free when it weighs at most 5 kilograms and costs 4 otherwise. The boundary is 5, so try 4, 5 and 6:

```java
int weight = 5;
if (weight <= 5) {
  System.out.println("free");
} else {
  System.out.println("costs 4");
}
```

```output
free
```

Run it again with `weight` set to 4 and to 6. If you had written `<` by mistake, only the value 5 would give the mistake away.

It also helps to say each condition aloud with the words of the problem. "At most 5" is `<= 5`. "Fewer than 5" is `< 5`. "No less than 5" is `>= 5`. When a sentence could mean either one, such as "up to 5", find out which is meant before you write the code.

Then check that both paths do something sensible. For each block, name one value that reaches it. If you cannot find such a value, the condition is wrong. In a program with `if (age < 0)` after ages have already been checked, that block would never run, and code that never runs is a sign of confused thinking.

## Recap

- A comparison such as `a < b` has the value `true` or `false`.
- `==` compares, `=` assigns. Never assign inside a condition.
- `if (condition) { ... }` runs the block only when the condition is `true`.
- `else { ... }` runs when it is `false`. Exactly one of the two blocks runs.
- Without braces, an `if` controls only the next statement. Always use braces.
- No semicolon goes after the condition.
- Two separate `if` statements are checked independently.
