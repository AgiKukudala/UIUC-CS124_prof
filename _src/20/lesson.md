---
summary: Java ships with thousands of ready-made classes; learn to import them, read their documentation, and use Random, Arrays, Math, LocalDate and a first collection.
---

## Code you did not write

In earlier lessons you wrote your own loops to print an array, to copy it and to find its largest value. Those are good exercises, but programmers do not rewrite them in every program. Someone has already written them, tested them, and shipped them with Java.

A **library** is a collection of code that is written once so that many programs can use it. The library that comes with Java is called the **standard library**. You have been using it from your first day: `String` and all of its methods, such as `substring` and `split`, are part of it, and so is `System.out.println`.

Using a library well is a skill of its own. You need to find the class that does your job, work out what to give it and what it gives back, and tell your program where the class lives. That saves you work, and it also saves you bugs, because library code has been used by millions of programs.

```java
import java.util.Arrays;

int[] laps = {74, 69, 71};
Arrays.sort(laps);
System.out.println(Arrays.toString(laps));
```

```output
[69, 71, 74]
```

Three lines do what would take two loops and some care by hand. The rest of this lesson explains each part of them, starting with the first line.

## Packages and imports

The standard library holds thousands of classes. To keep them organised, Java groups related classes into **packages**, which work much like folders. A package name is a chain of words joined by dots, such as `java.util` (general tools, including arrays and collections) or `java.time` (dates and times).

The **fully qualified name** of a class is its package name followed by its own name, such as `java.util.Random`. You can always write that whole name, but it gets long. An **import** statement lets you write the short name instead. It goes at the top of the file, before the code that uses it.

```java
import java.util.Random;

Random first = new Random(7);
java.util.Random second = new java.util.Random(7);
System.out.println(first.nextInt(100) == second.nextInt(100));
```

```output
true
```

Both variables have the same class. The first line of code used the short name, thanks to the import. The second spelled out the full name and would have worked without one.

An import does not add code to your program or make it run slower. It only tells the compiler what a short name stands for. Forget it, and the compiler does not know what you mean:

```java bad
Random dice = new Random(7);   // error: cannot find symbol
```

Two things need no import at all. Classes in the package `java.lang` are imported for you in every file, which is why `String`, `Math`, `Integer` and `System` just work. And primitive types such as `int` are part of the language itself.

You can also write `import java.util.*;`, where the `*` means "any class of this package that I mention". It does **not** reach into packages with longer names: `import java.*;` will not find `java.util.Random`. Naming each class is usually clearer, because a reader can see where every name comes from.

!!! note "Snippets and imports"
    In a full Java file the imports come before the class. In the snippets on this site, write them at the very top, as in the examples.

## Reading the documentation

Nobody memorises the standard library. Programmers look things up in the **documentation**, which has one page for each class. The page starts with what the class is for, and then lists its methods.

Each method is listed with its **signature** and a description. Here is what two entries of the `Math` page tell you:

```text
static int    max(int a, int b)     Returns the greater of two int values.
static double sqrt(double a)        Returns the square root of a double value.
```

Read a signature from left to right:

- `static` means that you call the method on the class itself, as in `Math.max(3, 8)`. You do not create an object first. A method without `static`, such as `length` on a `String`, is called on an object you already have.
- The next word is the **return type**: what you get back. `void` means nothing.
- Then come the method's name and, in parentheses, the types of its parameters.

The return type answers a question that trips up many people: does this method change what I gave it, or hand me something new? `Arrays.sort` returns `void`, so it must change the array you pass in. `toUpperCase` on a string returns a `String`, so you have to store what it returns.

```java bad
import java.util.Arrays;

int[] laps = {74, 69, 71};
int[] ordered = Arrays.sort(laps);   // error: sort returns nothing
```

Read the description too. It states the edge cases: what happens with an empty array, a negative number, or an index that is too large.

## The Math class

`Math` is in `java.lang`, so it needs no import. All of its methods are static.

| Call | Result | Type returned for these arguments |
| --- | --- | --- |
| `Math.abs(-4)` | `4`, the distance from zero | `int` |
| `Math.max(3, 8)` | `8` | `int` |
| `Math.min(3, 8)` | `3` | `int` |
| `Math.pow(2, 5)` | `32.0`, 2 to the 5th power | `double` |
| `Math.sqrt(49)` | `7.0` | `double` |
| `Math.floor(6.8)` | `6.0`, rounded down | `double` |
| `Math.ceil(6.2)` | `7.0`, rounded up | `double` |
| `Math.round(6.5)` | `7`, the nearest whole number | `long` |

The return types matter. `Math.pow` gives a `double` even when both inputs are whole numbers, so storing its result in an `int` needs a cast. `Math.round` of a `double` gives a `long`.

```java
double distance = Math.abs(3.5 - 9.0);
int squared = (int) Math.pow(12, 2);
int boxes = (int) Math.ceil(17 / 5.0);
System.out.println(distance);
System.out.println(squared);
System.out.println(boxes);
```

```output
5.5
144
4
```

The last calculation is a common one: 17 items in boxes of 5 need 4 boxes. Notice the `5.0`. With `17 / 5`, integer division would produce 3 before `ceil` ever saw the number, and rounding 3 up gives 3.

## Random numbers

The class `java.util.Random` produces numbers that look random. You create an object and then ask it for values. `nextInt(bound)` returns an `int` from 0 up to, but **not including**, the bound. So `nextInt(6)` can give 0, 1, 2, 3, 4 or 5, and a die roll is `nextInt(6) + 1`.

The numbers are calculated from a starting value called the **seed**. Two `Random` objects created with the same seed produce the same sequence:

```java
import java.util.Random;

Random a = new Random(2024);
Random b = new Random(2024);
for (int i = 0; i < 3; i++) {
  int roll = a.nextInt(6) + 1;
  int again = b.nextInt(6) + 1;
  System.out.println(roll == again);
}
```

```output
true
true
true
```

This is useful when you need to test a program or reproduce a bug: with a fixed seed, every run makes the same "random" choices. With `new Random()`, with no seed, you get different numbers from one run to the next, which is what a game wants.

!!! warning "Common mistake: a new generator for every number"
    Create one `Random` object and call it many times. If you create `new Random(5)` inside a loop, each pass starts the same sequence again and you get the same first number over and over.

`Random` also has `nextBoolean()` for a coin flip and `nextDouble()` for a value from 0.0 up to, but not including, 1.0.

## The Arrays class

`java.util.Arrays` is a set of static methods that work on arrays. Do not confuse it with the arrays themselves: the class name starts with a capital `A` and needs an import.

| Call | What it does |
| --- | --- |
| `Arrays.toString(a)` | returns text such as `[4, 8, 15]` |
| `Arrays.sort(a)` | puts the elements of `a` in increasing order, changing `a` |
| `Arrays.copyOf(a, n)` | returns a new array of size `n` with the start of `a` |
| `Arrays.equals(a, b)` | is `true` if both hold the same elements in the same order |
| `Arrays.fill(a, v)` | stores `v` in every element of `a` |

Because `sort` changes the array, make a copy first when the original order still matters:

```java
import java.util.Arrays;

int[] arrivals = {42, 17, 30};
int[] sorted = Arrays.copyOf(arrivals, arrivals.length);
Arrays.sort(sorted);
System.out.println(Arrays.toString(arrivals));
System.out.println(Arrays.toString(sorted));
```

```output
[42, 17, 30]
[17, 30, 42]
```

Writing `int[] sorted = arrivals;` would not make a copy. It gives the same array a second name, and sorting through either name changes the one array.

`copyOf` can also change the size. A shorter size cuts the end off, and a longer one pads with the default value of the type:

```java
import java.util.Arrays;

int[] base = {5, 6, 7};
System.out.println(Arrays.toString(Arrays.copyOf(base, 2)));
System.out.println(Arrays.toString(Arrays.copyOf(base, 5)));

int[] same = {5, 6, 7};
System.out.println(base == same);
System.out.println(Arrays.equals(base, same));

Arrays.fill(same, -1);
System.out.println(Arrays.toString(same));
```

```output
[5, 6]
[5, 6, 7, 0, 0]
false
true
[-1, -1, -1]
```

As with strings, `==` asks whether two variables refer to the very same object. `Arrays.equals` compares the contents.

## Dates with LocalDate

Calendar arithmetic is easy to get wrong: months have different lengths, and some years have an extra day. The class `java.time.LocalDate` represents one date, without a time of day, and knows all of those rules.

You do not use `new`. A static method called `of` builds the date from a year, a month (1 to 12) and a day:

```java
import java.time.LocalDate;

LocalDate start = LocalDate.of(2028, 2, 27);
LocalDate later = start.plusDays(3);
System.out.println(start);
System.out.println(later);
System.out.println(later.getMonthValue());
System.out.println(start.isBefore(later));
System.out.println(start.getDayOfWeek());
```

```output
2028-02-27
2028-03-01
3
true
SUNDAY
```

Three days after 27 February 2028 is 1 March, because 2028 is a leap year with a 29th of February. You did not have to know that.

Like a `String`, a `LocalDate` is **immutable**: it never changes. `plusDays` returns a new date and leaves `start` alone, so a call whose result you ignore does nothing useful. To read the parts of a date, use `getYear`, `getMonthValue` and `getDayOfMonth`. `getDayOfWeek().getValue()` gives the day as a number, from 1 for Monday to 7 for Sunday.

Asking for a date that does not exist, such as `LocalDate.of(2027, 2, 29)`, stops the program with a `DateTimeException`.

## A first look at collections

An array has a fixed size. The package `java.util` also has **collections**: objects that hold many values and can grow. The one you will use most is a list:

```java
import java.util.ArrayList;
import java.util.List;

List<String> songs = new ArrayList<>();
songs.add("Tide");
songs.add("Lantern");
System.out.println(songs.size());
System.out.println(songs);
```

```output
2
[Tide, Lantern]
```

You never said how many songs there would be. Unlike an array, the list also prints its contents on its own. The `<String>` says what kind of value it holds. The next two lessons cover lists, maps and sets properly.

## Recap

- The standard library is code that ships with Java. Related classes are grouped into packages.
- `import java.util.Random;` lets you write `Random`. Classes in `java.lang`, such as `String` and `Math`, need no import.
- A method's signature tells you what it takes and returns. A `void` method such as `Arrays.sort` changes what you give it.
- `Math.pow`, `Math.sqrt`, `Math.floor` and `Math.ceil` return `double`.
- `nextInt(n)` returns 0 to `n - 1`. The same seed gives the same sequence.
- `Arrays.toString`, `sort`, `copyOf`, `equals` and `fill` save you loops. `==` does not compare contents.
- A `LocalDate` never changes; `plusDays` returns a new one.
- A list is a collection that grows as you add to it.
