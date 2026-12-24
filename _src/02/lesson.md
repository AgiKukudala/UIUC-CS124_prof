---
summary: A variable is a named place that holds a value of one type; learn to declare, initialize, assign and name variables using Java's primitive types.
---

## Remembering a value

So far your programs can only show text that you typed into them. Most useful programs need to remember things while they run: a score, a price, whether a door is locked. They also need those things to change.

A **variable** is a named place in the computer's memory that holds one value. You pick the name, you say what kind of value it may hold, and from then on you use the name to get the value back or to replace it.

```java
int score = 40;
System.out.println(score);
```

```output
40
```

The first line makes a variable called `score` and puts 40 in it. The second line prints what `score` holds. There are no quotes around `score`, and that matters. Without quotes, Java reads a word as a name and looks up its value. With quotes, it is only text:

```java
int score = 40;
System.out.println("score");
System.out.println(score);
```

```output
score
40
```

## Declaring and initializing

Creating a variable is called **declaring** it. A declaration has a **type**, which says what kind of value the variable holds, and then a name. Here the type is `int`, short for "integer", which means a whole number.

```java
int lives;
lives = 3;
System.out.println(lives);
```

```output
3
```

The first line declares `lives`. The second puts a value into it. The `=` symbol is the **assignment operator**. It does not state that two things are equal. It is an instruction: take the value on the right and store it in the variable on the left. Read `lives = 3` as "lives gets 3".

Giving a variable its first value is called **initializing** it. Usually you declare and initialize in one statement, as in `int lives = 3;`.

A variable that has been declared but never given a value cannot be read. Java does not quietly assume zero:

```java bad
int lives;
System.out.println(lives);   // error: might not have been initialized
```

The text after `//` is a note for the reader. Java ignores it.

## Assigning new values

A variable can be given a new value as often as you like. The new value replaces the old one, which is gone.

```java
int temperature = 15;
System.out.println(temperature);
temperature = 21;
System.out.println(temperature);
```

```output
15
21
```

Notice that the second assignment has no `int` in front. The type appears only once, when the variable is declared. Writing `int temperature = 21;` again would try to make a second variable with the same name, and the compiler refuses.

The right side of `=` can be another variable. Java reads its value and stores a **copy**:

```java
int first = 8;
int second = first;
first = 100;
System.out.println(first);
System.out.println(second);
```

```output
100
8
```

The line `int second = first;` happens once, at that moment. It copies the 8. It does not tie the two variables together, so changing `first` later leaves `second` alone.

Order matters here. To trace code with variables, keep a small table on paper and update it line by line:

```text
line                  first   second
int first = 8;          8
int second = first;     8       8
first = 100;           100      8
```

## The types you will use most

Four types cover most of what you will write at first.

| Type | Holds | Example values |
| --- | --- | --- |
| `int` | a whole number | `7`, `0`, `-250` |
| `double` | a number with a decimal point | `3.5`, `-0.25`, `2.0` |
| `boolean` | a truth value | `true`, `false` |
| `char` | a single character | `'A'`, `'7'`, `'?'` |

A value written directly in code, such as `7` or `'A'`, is called a **literal**. The way you write it tells Java its type.

```java
int pages = 320;
double rating = 4.5;
boolean available = true;
char shelf = 'C';
System.out.println(pages);
System.out.println(rating);
System.out.println(available);
System.out.println(shelf);
```

```output
320
4.5
true
C
```

A `char` literal uses **single** quotes and holds exactly one character. Double quotes make a string, which is a different thing: `'C'` is a `char`, and `"C"` is a string that happens to have one character in it. A `boolean` literal is `true` or `false` with no quotes and no capitals.

A `double` can hold a whole value too, and it still prints with a decimal point:

```java
double distance = 5;
System.out.println(distance);
```

```output
5.0
```

Java turns the whole number 5 into 5.0 for you, because nothing is lost. The other direction is not allowed, because the part after the point would have to be thrown away:

```java bad
int count = 2.5;   // error: possible lossy conversion from double to int
```

## The eight primitive types

The four types above belong to a group of eight built into the language, called the **primitive types**. Each holds one simple value.

| Type | Kind | Size in memory | Notes |
| --- | --- | --- | --- |
| `byte` | whole number | 8 bits | from -128 to 127 |
| `short` | whole number | 16 bits | from -32,768 to 32,767 |
| `int` | whole number | 32 bits | about plus or minus 2.1 billion |
| `long` | whole number | 64 bits | far larger numbers |
| `float` | decimal | 32 bits | less precise |
| `double` | decimal | 64 bits | the usual choice |
| `boolean` | truth value | not fixed | `true` or `false` |
| `char` | character | 16 bits | one character |

A **bit** is the smallest piece of memory, holding a 0 or a 1. More bits allow a wider range of values, or more digits. The two decimal types differ in range as well as precision: a `float` reaches about 3.4 followed by 38 places, while a `double` reaches about 1.8 followed by 308.

A `char` is stored as a number too. Every character has its own code, and `'A'` is 65 while `'a'` is 97. When you print a `char`, Java shows the character that the number stands for, not the number.

Two literals need a letter on the end. A whole number literal is an `int` unless it ends in `L`, and a decimal literal is a `double` unless it ends in `f`:

```java
long stars = 9000000000L;
float weight = 2.5f;
System.out.println(stars);
System.out.println(weight);
```

```output
9000000000
2.5
```

Without the `L`, `9000000000` is rejected because it does not fit in an `int`. Without the `f`, `float weight = 2.5;` is rejected because a `double` may not fit in a `float`. In everyday code, use `int` for whole numbers and `double` for decimals, and reach for the others only when you have a reason.

## Why types matter

In Java every variable has one type for its whole life. The compiler checks every assignment against it before the program runs. This is called **static typing**.

```java bad
boolean finished = false;
finished = 1;   // error: int cannot be converted to boolean
```

This can feel strict. The payoff is that a whole family of mistakes, such as storing a name where a number belongs, is caught before anyone runs the program. The type also tells a reader what a variable is for.

!!! warning "Common mistake: quotes around values"
    `int age = "19";` and `boolean open = "true";` do not compile. Anything in double quotes is a string, even when it looks like a number or a truth value.

## Names and style

A name may contain letters, digits, `_` and `$`, but it cannot start with a digit and cannot contain spaces. Words that Java already uses, such as `int`, `true` or `boolean`, cannot be names. Capitals count, so `total` and `Total` are two different names.

Those are the rules. Style is what makes code pleasant to read:

- Start variable names with a small letter and capitalize each following word: `highScore`, `seatsLeft`. This is called **camel case**.
- Say what the value means. `price` is better than `p`, and `isOpen` is better than `flag`.
- Put a space on each side of `=`.

None of these changes what the program does, but you will read your own code many times while fixing it, and clear names make that much faster.

## Recap

- A variable has a type, a name and a value. Declare it once: `int age = 19;`.
- `=` stores the value on the right into the variable on the left.
- A new assignment replaces the old value. Assigning one variable to another copies the value.
- A variable cannot be read before it has been given a value.
- The eight primitive types are `byte`, `short`, `int`, `long`, `float`, `double`, `boolean` and `char`.
- `char` uses single quotes, strings use double quotes, and `true` and `false` use none.
- Java is statically typed: the compiler checks that each value fits its variable's type.
- Write names in camel case and make them say what they hold.
