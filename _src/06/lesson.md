---
summary: An array keeps many values of one type in order under a single name; learn to create one, read and change its elements by index, and avoid stepping outside it.
---

## One name for many values

Suppose a program has to remember the high temperature for each day of a week. With what you know so far, that takes seven variables:

```java
int monday = 61;
int tuesday = 58;
int wednesday = 64;
// ...and four more
```

This gets painful quickly. A month needs thirty variables, and a year needs 365. Worse, the program has no idea that these variables belong together or that Tuesday comes after Monday. That order is information too, and it is lost.

An **array** solves both problems. It stores any number of values of the same type, in order, under one name. It is your first **data structure**: a way of organizing data so that the arrangement itself means something. In an array, what the arrangement tells you is each value's position.

## Creating an array

An array variable is declared by putting square brackets after the type of the values it will hold. `int[]` is read "int array", and `double[]` is "double array".

```java
int[] temperatures = new int[7];
double[] prices = new double[3];
boolean[] lightsOn = new boolean[4];
```

Look at the first line in two halves:

- On the left, `int[] temperatures` declares a variable that can refer to an array of `int` values.
- On the right, `new int[7]` creates the array itself, with room for seven values. The number in the brackets is the array's **size**.

Each value stored in an array is called an **element**. All the elements have the same type: an `int[]` holds only `int` values, and trying to put a `boolean` in one is a compile error.

The size is fixed at the moment the array is created. You can choose it with a variable, as in `new int[days]`, but once the array exists it can never grow or shrink. If you need eight elements instead of seven, you have to create a new array.

## Using an index

To work with one element, write the array's name followed by a position in square brackets. The position is called an **index**. An element used this way behaves just like an ordinary variable: you can read it, assign to it, or use it in a calculation.

```java
int[] temperatures = new int[3];
temperatures[0] = 61;
temperatures[1] = 58;
temperatures[2] = 64;

System.out.println(temperatures[1]);
temperatures[1] = temperatures[1] + 5;
System.out.println(temperatures[1]);
System.out.println(temperatures[0] + temperatures[2]);
```

```output
58
63
125
```

The first index is **0**, not 1. That surprises nearly everyone at first. It helps to read an index as "how many elements to skip": skip none and you are at the first element, skip one and you are at the second.

```text
int[] temperatures, size 3

  index       0      1      2
           +------+------+------+
  value    |  61  |  63  |  64  |
           +------+------+------+
           first  second  third (and last)
```

This has a consequence worth memorizing. In an array of size 3, the valid indices are 0, 1 and 2. The last index is always **the size minus one**.

The index does not have to be a literal. Any `int` expression works, and this is where arrays become powerful, because the program can work out which element it wants:

```java
int[] temperatures = {61, 58, 64};
int today = 1;
System.out.println(temperatures[today]);
System.out.println(temperatures[today + 1]);
```

```output
58
64
```

Keep the index and the value apart in your mind. `today` is 1, which is a position. `temperatures[today]` is 58, which is what is stored there.

## Array literals

The last example created its array in a shorter way. When you already know the values, list them in braces:

```java
int[] scores = {90, 72, 85, 100};
char[] grades = {'A', 'C', 'B', 'A'};
System.out.println(scores[3]);
System.out.println(grades[1]);
```

```output
100
C
```

This is an **array literal**. There is no `new` and no size, because Java counts the values for you. The array `scores` has size 4 because four values are listed.

The braces alone work only in the statement that declares the variable. To give an existing variable a new array later, you have to name the type as well:

```java
int[] scores = {90, 72};
scores = new int[] {90, 72, 85};
System.out.println(scores[2]);
```

```output
85
```

Notice what the second line does. It does not add an element to the old array. It creates a second, bigger array and makes `scores` refer to that one instead.

## What a new array contains

After `new int[7]`, before you have stored anything, the elements already have values. Java fills every new array with a **default value** that depends on the type:

| Type of element | Default value |
| --- | --- |
| `int`, `long`, `short`, `byte` | `0` |
| `double`, `float` | `0.0` |
| `boolean` | `false` |
| `char` | the character with code 0, which is invisible when printed |

```java
int[] counts = new int[2];
double[] totals = new double[2];
boolean[] finished = new boolean[2];
System.out.println(counts[0]);
System.out.println(totals[1]);
System.out.println(finished[1]);
```

```output
0
0.0
false
```

This is different from an ordinary variable. If you write `int count;` and then try to print `count` before assigning it, your code does not compile. An array's elements never have that problem, which is handy when zero is the starting value you wanted. It can also hide a mistake: if you forget to store a score, the array will not complain. It will quietly report a score of 0.

## Stepping outside the array

What happens if you use an index that does not exist? The code compiles, because in general the compiler cannot know what an index will be. The problem appears when the line runs:

```java throws
int[] scores = {90, 72, 85, 100};
System.out.println(scores[0]);
System.out.println(scores[4]);
System.out.println("finished");
```

```output
90
```

Java checks every index before it uses it. Index 4 is outside 0 to 3, so the program stops with an error message like this one:

```text
Exception in thread "main" java.lang.ArrayIndexOutOfBoundsException:
Index 4 out of bounds for length 4
```

The program ends right there. The first line was printed, and `finished` never was. Get used to reading this message closely, since it tells you both the index you used and the size of the array (its "length"). When the two numbers are equal, as they are here, you have almost certainly forgotten that the last index is the size minus one.

!!! warning "Common mistake: counting from one"
    To get the last element of a four-element array, it is tempting to write `scores[4]`, because it is the fourth element. The fourth element is at index 3. Negative indices do not work either: `scores[-1]` stops the program in the same way.

## Two things that surprise people

**Printing the array itself.** `System.out.println(scores)` does not print the values. It prints something like `[I@1b6d3586`, which is Java's way of saying "an int array", followed by a number that identifies this particular one. To see what is inside, print the elements one at a time:

```java
int[] scores = {90, 72, 85};
System.out.print(scores[0]);
System.out.print(" ");
System.out.print(scores[1]);
System.out.print(" ");
System.out.println(scores[2]);
```

```output
90 72 85
```

Writing a line for every element is tedious, and it only works if you know the size in advance. The next lesson fixes that with loops.

**Confusing the two uses of brackets.** Square brackets do two different jobs. In `new int[4]`, the 4 is a size: how many elements to make. In `scores[4]`, the 4 is an index: which element to use. The same number means "four elements" in the first case and "the fifth element" in the second.

```java bad
int[] scores = new int[4];
scores = 95;   // error: which element?
```

Forgetting the brackets altogether is an error the compiler does catch. The variable `scores` refers to a whole array, so it cannot be given a single `int`. You have to say which element you mean: `scores[0] = 95;`.

## Where ordered data comes from

Arrays are worth the effort because so much of the world can be written as a list of numbers. Turning something into numbers so that a computer can work with it is called **digitization**, and the result is very often an array:

- **Sound** is a long series of measurements of air pressure. Music is usually stored with 44,100 of them for every second.
- **A grayscale image** is a series of brightness values, one for each dot, read left to right and top to bottom.
- **Text** is a series of characters.
- **A heart monitor** produces one voltage after another.

In every case the order matters as much as the values. Play the same sound measurements in a different order and you get noise. That is exactly the kind of information an array keeps and separate variables lose.

## Recap

- An array holds a fixed number of values of one type, in order. `int[] a = new int[5];` makes one with five elements.
- An array literal lists the values: `int[] a = {4, 8, 15};`. Java works out the size.
- `a[i]` is the element at index `i`. You can read it and assign to it like any variable.
- Indices start at 0, so the last one is the size minus one.
- The elements of a new array start at `0`, `0.0` or `false`.
- An index outside the array compiles but stops the program with an `ArrayIndexOutOfBoundsException`.
- The size never changes. Printing the array variable itself does not show its elements.
