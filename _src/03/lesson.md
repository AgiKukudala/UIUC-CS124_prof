---
summary: Calculate with variables: comments, assignment, arithmetic, integer division and remainders, mixing int and double, precedence, shortcuts, and printing labeled results.
---

## Making values do something

Storing numbers is only useful if the program can work with them: add up a bill, find how many minutes are left over, decide how much each person owes. Java does this with **operators**, symbols that compute a new value from one or two others. In `3 + 4`, the `+` is the operator and 3 and 4 are its **operands**.

A piece of code that produces a value, such as `3 + 4` or `price * 2`, is called an **expression**.

Operators work on variables as well as on numbers you type. Where a variable appears in an expression, Java looks up its current value and uses that. The expression `price * 2` reads `price` but does not change it. A variable changes only when an assignment stores something in it.

## Comments

Before the arithmetic, one tool for explaining it. A **comment** is text in your code that Java ignores. It is for people.

```java
// The rest of this line is a comment.
int width = 6; // a comment can follow a statement
/* This form can
   run over several lines. */
System.out.println(width);
```

```output
6
```

Use comments to say **why** something is done, or to note a unit such as minutes or cents. A comment that only repeats the code, such as `// set width to 6`, adds nothing. Comments are also handy for switching a line off for a moment while you test.

## Assignment runs right to left

In `total = price + tip;`, Java first works out the whole right side, then stores the result in the variable on the left. That order makes this legal, even though it looks odd as mathematics:

```java
int count = 5;
count = count + 1;
System.out.println(count);
```

```output
6
```

Read it as "count gets the old count plus one". Java reads `count`, finds 5, adds 1 to get 6, and only then stores 6 back into `count`.

The result is computed once, at that moment. It does not stay connected to the variables that went into it:

```java
int apples = 3;
int fruit = apples + 2;
apples = 10;
System.out.println(fruit);
```

```output
5
```

To trace code like this, write down each variable's value and cross it out when a new one is stored. Do the right side using the values at that moment, then update the left side. Most mistakes in tracing come from using a new value too early or an old one too late.

## Arithmetic operators

The four familiar operations are `+`, `-`, `*` for multiplication and `/` for division.

```java
int a = 20;
int b = 6;
System.out.println(a + b);
System.out.println(a - b);
System.out.println(a * b);
System.out.println(a / b);
```

```output
26
14
120
3
```

The last line is not a misprint.

### Integer division

When both operands are `int`, the result of `/` is also an `int`. Anything after the decimal point is **thrown away**, not rounded. 20 divided by 6 is 3.33, so you get 3. `29 / 10` is 2, not 3, and `1 / 2` is 0. For negative results the fraction is dropped the same way, so `-7 / 2` is -3.

This is useful when you want to know how many whole groups fit: 200 minutes hold `200 / 60`, or 3, whole hours.

Integer division is not a flaw to work around. It answers a different question from ordinary division: not "how much does each get, fractions included?" but "how many whole ones?". Decide which question you are asking, then choose the types to match.

### The remainder operator

The `%` symbol is the **remainder** operator, often read "mod". It has nothing to do with percentages. `a % b` is what is left over after taking out as many whole copies of `b` as fit.

```java
int minutes = 200;
System.out.println(minutes / 60);
System.out.println(minutes % 60);
System.out.println(4 % 9);
```

```output
3
20
4
```

200 minutes are 3 hours and 20 minutes. The last line shows that when the right number does not fit even once, the whole left number is left over.

Two uses come up constantly. `n % 2` is 0 exactly when `n` is even, and `n % 10` gives the last digit of a positive whole number, while `n / 10` removes it. With a negative left operand the remainder is negative or zero: `-7 % 2` is -1.

!!! danger "Dividing by zero"
    With `int` values, `x / 0` and `x % 0` compile, but the program stops when that line runs, with an error named `ArithmeticException`.

## Mixing `int` and `double`

If either operand is a `double`, the other one is converted to `double`, and the result is a `double` with its fraction kept.

```java
System.out.println(7 / 2);
System.out.println(7 / 2.0);
System.out.println(7.0 / 2);
System.out.println(3 + 0.5);
```

```output
3
3.5
3.5
3.5
```

The type of each operation depends on **its own** operands, not on where the result is going. This catches many people:

```java
int total = 9;
int people = 2;
double share = total / people;
System.out.println(share);
```

```output
4.0
```

`total / people` divides two `int` values and gives 4. Only afterwards is that 4 converted to 4.0 for `share`. To keep the fraction, make one operand a `double` before dividing, for instance `total * 1.0 / people`.

A `double` result cannot be stored in an `int` variable at all. `int x = 7 / 2.0;` does not compile. Also, `double` values are stored approximately, so `0.1 + 0.2` prints `0.30000000000000004`.

A good habit when a result looks wrong is to check the types of the two values on each side of every `/`. A variable's name tells you nothing about that, only its declaration does.

## Precedence

When an expression has several operators, **precedence** decides which go first. `*`, `/` and `%` happen before `+` and `-`. Operators of the same level are applied from left to right. Parentheses come first of all.

```java
System.out.println(2 + 3 * 4);
System.out.println((2 + 3) * 4);
System.out.println(20 / 2 * 5);
System.out.println(10 - 4 - 3);
```

```output
14
20
50
3
```

`20 / 2 * 5` is `10 * 5`, because the two operators share a level and go left to right. When you are unsure, add parentheses. They cost nothing and tell the reader what you meant.

## Shortcuts and the `!` operator

Changing a variable based on its own value is so common that Java has short forms.

| Short form | Same effect as |
| --- | --- |
| `x += 5;` | `x = x + 5;` |
| `x -= 5;` | `x = x - 5;` |
| `x *= 5;` | `x = x * 5;` |
| `x /= 5;` | `x = x / 5;` |
| `x %= 5;` | `x = x % 5;` |
| `x++;` | `x = x + 1;` |
| `x--;` | `x = x - 1;` |

```java
int points = 10;
points += 5;
points *= 2;
points--;
System.out.println(points);
```

```output
29
```

Write `x++;` as a statement on its own line. Using it inside a larger expression is legal but confusing.

For `boolean` values there is the `!` operator, read "not". It gives the opposite value: `!true` is `false` and `!false` is `true`.

```java
boolean lit = false;
lit = !lit;
System.out.println(lit);
```

```output
true
```

## Printing labeled results

A bare number in the output does not say what it is. You can join a string and a value with `+`:

```java
int hours = 3;
System.out.println("Hours: " + hours);
```

```output
Hours: 3
```

When one side of `+` is a string, `+` joins instead of adding. Java works from left to right, so the position of the string matters:

```java
System.out.println(1 + 2 + " cats");
System.out.println("cats: " + 1 + 2);
System.out.println("cats: " + (1 + 2));
```

```output
3 cats
cats: 12
cats: 3
```

In the second line, `"cats: " + 1` makes the string `cats: 1`, and adding 2 to a string tacks on the character 2. Use parentheses when you mean arithmetic. For now, use string `+` only for printing labels.

## Working through a calculation

Longer calculations are easier to write and to check as a series of small steps, each stored under a clear name. Suppose 17 books are packed into boxes that hold 5, and each full box weighs 3.5 kilograms.

```java
int books = 17;
int perBox = 5;
double boxWeight = 3.5;

int fullBoxes = books / perBox;
int loose = books % perBox;
double shipped = fullBoxes * boxWeight;

System.out.println("Full boxes: " + fullBoxes);
System.out.println("Loose books: " + loose);
System.out.println("Weight: " + shipped);
```

```output
Full boxes: 3
Loose books: 2
Weight: 10.5
```

Follow it line by line. `17 / 5` is 3, because both are `int` and the fraction is dropped. `17 % 5` is 2, the books that did not fit. Then `3 * 3.5` mixes an `int` with a `double`, so the answer is the `double` 10.5.

Notice that the three results agree with each other: 3 boxes of 5 plus 2 loose books is 17. Checks like this are worth doing whenever you use `/` and `%` together, since `(a / b) * b + a % b` always equals `a`.

The names do some of the explaining. If you had written the whole thing as one long expression inside `println`, a mistake would be much harder to find. With separate variables you can print any step on its own and see where the numbers stop making sense.

## Recap

- `//` and `/* */` mark comments, which Java ignores.
- The right side of `=` is computed first, then stored.
- `int / int` drops the fraction. `%` gives the remainder.
- If one operand is a `double`, the result is a `double`.
- `*`, `/`, `%` go before `+`, `-`; equal levels go left to right.
- `+=`, `-=`, `*=`, `/=`, `%=`, `++` and `--` update a variable. `!` flips a `boolean`.
- With a string on one side, `+` joins text.
