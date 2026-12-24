---
summary: A function is a named piece of code that takes inputs and can hand back a result; learn to write one, call it, and tell returning from printing.
---

## Code worth naming

Imagine a program that converts three temperatures from Fahrenheit to Celsius:

```java
double morning = (50 - 32) * 5 / 9.0;
double noon = (68 - 32) * 5 / 9.0;
double night = (41 - 32) * 5 / 9.0;
System.out.println(morning);
System.out.println(noon);
System.out.println(night);
```

```output
10.0
20.0
5.0
```

The same formula appears three times. If it has a mistake, you must find and fix every copy. A reader also has to work out what `- 32) * 5 / 9.0` is for.

A **function** is a piece of code with a name, which you write once and run whenever you need it. In Java, functions are usually called **methods**. You may also meet the older word **subroutine**. All three mean nearly the same thing here.

```java
double toCelsius(int fahrenheit) {
  return (fahrenheit - 32) * 5 / 9.0;
}
System.out.println(toCelsius(50));
System.out.println(toCelsius(68));
System.out.println(toCelsius(41));
```

```output
10.0
20.0
5.0
```

The formula now lives in one place, and its name says what it does. Functions let you fix things once, and let you think about one small job at a time.

Turning repeated code into a method follows the same steps each time. Find the lines that are alike. Notice what differs between the copies, which here is only the Fahrenheit number: that becomes an input. Notice what each copy produces: that becomes the result. Then give the whole thing a name that describes the job, so that a reader never needs to open it to guess what it does.

## Declaring and calling

Writing a function down is **declaring** it. Running it is **calling** it.

```java
void cheer() {
  System.out.println("Go!");
  System.out.println("Go!");
}
System.out.println("ready");
cheer();
cheer();
```

```output
ready
Go!
Go!
Go!
Go!
```

The declaration has these parts:

| Part | Here | Meaning |
| --- | --- | --- |
| Return type | `void` | What the function hands back. `void` means nothing |
| Name | `cheer` | What you write to call it, in `camelCase` |
| Parentheses | `()` | The inputs it needs. Empty means none |
| Body | `{ ... }` | The statements that run on each call |

Declaring a function runs nothing. In the output, `ready` comes first even though the body of `cheer` is written above that line. The body runs only when the function is called, by writing its name followed by parentheses. When the body finishes, execution comes back to the point just after the call.

## Parameters and arguments

A function that always does exactly the same thing is limited. **Parameters** are variables listed in the parentheses of the declaration. The values you put in the parentheses of a call are **arguments**. Each call copies its arguments into the parameters, then runs the body.

```java
void printLine(char symbol, int width) {
  for (int i = 0; i < width; i++) {
    System.out.print(symbol);
  }
  System.out.println();
}
printLine('=', 8);
int size = 3;
printLine('*', size + 1);
```

```output
========
****
```

In the first call, `symbol` is `'='` and `width` is 8. In the second, the argument `size + 1` is worked out first, and `width` receives 4.

Arguments are matched to parameters by **position**, not by name. The first argument goes to the first parameter. The number of arguments must be right and each type must fit, or the code does not compile:

```java bad
void printLine(char symbol, int width) {
  System.out.println(width);
}
printLine(8, '=');   // error: wrong order
```

Each parameter needs its own type: `(int width, int height)`, never `(int width, height)`. Parameters and variables declared in the body are **local**: they exist only while that call is running and cannot be used outside the function.

Locals also start fresh. Each call gets its own new parameters and variables, and nothing is left over from the call before. Two functions can each have a variable called `total`, and the two have nothing to do with each other. This is what lets you read one function at a time without wondering what the rest of the program calls things.

## Returning a value

Most functions compute something and hand it back. The statement `return` followed by an expression does that, and the **return type** in front of the name says what kind of value it is.

```java
int area(int width, int height) {
  return width * height;
}
int room = area(4, 5);
System.out.println(room);
System.out.println(area(2, 3) + 10);
```

```output
20
16
```

The word `int` before `area` is a promise: every call produces an `int`. You can think of the call `area(4, 5)` as being replaced by the value 20. So a call can be stored in a variable, used in arithmetic, placed in a condition or printed.

The return type can be any type: `double`, `boolean`, `char`, `String` (the type of text in double quotes), an array such as `int[]`, and so on. A `boolean` function makes a condition read well:

```java
boolean isLeapYear(int year) {
  return (year % 4 == 0 && year % 100 != 0) || year % 400 == 0;
}
if (isLeapYear(2028)) {
  System.out.println("29 days in February");
}
```

```output
29 days in February
```

If you call a function and do nothing with the result, the value is thrown away. A line reading `area(4, 5);` compiles and has no visible effect.

## Every path must return

`return` does two things: it supplies the value and it **ends the function** right away. Nothing after it in that call runs, even from inside a loop.

```java
int firstMultiple(int[] values, int k) {
  for (int i = 0; i < values.length; i++) {
    if (values[i] % k == 0) {
      return values[i];
    }
  }
  return -1;
}
System.out.println(firstMultiple(new int[] {7, 10, 15}, 5));
System.out.println(firstMultiple(new int[] {7, 9}, 5));
```

```output
10
-1
```

As soon as 10 is found, the loop and the function are over. The last line is reached only when the loop finishes without finding anything.

A function with a return type must return a value along **every path** through it. The compiler checks this and refuses code that could reach the closing brace:

```java bad
String sign(int n) {
  if (n > 0) {
    return "positive";
  } else if (n < 0) {
    return "negative";
  }
}   // error: what about 0?
```

Adding `return "zero";` after the chain fixes it. The compiler does not reason about values, so even conditions that cover every number, such as `n > 0` and `else if (n <= 0)`, are rejected. End with a plain `else`, or with a `return` after the `if`.

## Returning against printing

This is the most important difference in the lesson. **Printing** shows text to a person. **Returning** gives a value to the code that made the call. They are not interchangeable.

```java
int doubleIt(int n) {
  return n * 2;
}
void showDouble(int n) {
  System.out.println(n * 2);
}
int result = doubleIt(5);
showDouble(5);
System.out.println(result + 1);
```

```output
10
11
```

The call to `doubleIt` prints nothing. The 10 on the first line of output comes from `showDouble`. But only `doubleIt` produced a value the program could go on using, to print 11.

A `void` function has no value, so asking for one is a compile error:

```java bad
void showDouble(int n) {
  System.out.println(n * 2);
}
int result = showDouble(5);   // error: nothing to store
```

!!! warning "Common mistake: printing where you should return"
    If a task says a function **returns** something, printing the answer does not do it. The caller receives nothing from `println`. Return the value, and let the caller decide whether to print it.

A good habit is to have a function compute and return, and to do the printing outside. The same function then works whether the result is shown, added up or compared.

When you are not sure which one a task wants, look at its verb. "Return the total" means a non-`void` return type and a `return` statement. "Print the total" means a `println`, and usually a `void` method. To test a method that returns something, print the call yourself, as in `System.out.println(area(2, 3));`, and keep that line outside the method.

## Removing debug output

While a function is misbehaving, it helps to print what it is doing. A print added only to investigate is called **debug output**. It is a quick way to watch values change, as in a trace that the computer writes for you.

```java
int sumTo(int n) {
  int sum = 0;
  for (int i = 1; i <= n; i++) {
    sum += i;
    System.out.println("i=" + i + " sum=" + sum);
  }
  return sum;
}
System.out.println(sumTo(3));
```

```output
i=1 sum=1
i=2 sum=3
i=3 sum=6
6
```

The return value is correct, but every call now prints extra lines. Anyone who uses `sumTo` gets that noise mixed into their output, and a check that compares output exactly will see it as wrong. Once the problem is found, delete the debug lines. The function should do its stated job and nothing else.

Debug output does not change what is returned, which is why it is easy to overlook: the answer looks right. Before you call a function finished, run it once and read everything that appears. Any line you cannot explain from the task should go.

## Recap

- A function, or method, is named code that you write once and call many times. It replaces repeated code.
- Declaring does not run it. Calling it, with `name(...)`, does.
- Parameters are the variables in the declaration. Arguments are the values in the call, matched by position.
- The return type says what comes back. `void` means nothing.
- `return` ends the function at once, and every path of a non-`void` function must return a value.
- Returning hands a value to the caller. Printing only shows text.
- Remove debug printing when you are done.
