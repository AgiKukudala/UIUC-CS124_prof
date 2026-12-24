---
summary: An exception interrupts a program when something goes wrong; use try and catch to recover from the failures you can handle, without hiding the rest.
---

## When a statement cannot finish

A program adds up prices that people typed into a form. Most entries are fine, and then somebody types `ten`:

```java throws
String[] typed = {"4", "ten", "6"};
int total = 0;
for (String text : typed) {
  total = total + Integer.parseInt(text);
  System.out.println("total is now " + total);
}
System.out.println("done");
```

```output
total is now 4
```

`Integer.parseInt` has to return an `int`, and there is no `int` it could honestly return for `ten`. So it does not return at all. Instead it **throws an exception**: it creates an object that describes the problem and abandons what it was doing.

An **exception** is that object, and also the event of normal execution being interrupted. You have already seen several of them end a program with a stack trace:

| Exception | A typical cause |
| --- | --- |
| `ArrayIndexOutOfBoundsException` | An index outside the array |
| `NullPointerException` | Calling a method through `null` |
| `NumberFormatException` | Parsing text that is not a number |
| `ArithmeticException` | Dividing an `int` by zero |
| `ClassCastException` | A cast that does not fit the object |

The message printed when the program stops is a **stack trace**, and it begins roughly like this:

```text
java.lang.NumberFormatException: For input string: "ten"
    at java.base/java.lang.NumberFormatException.forInputString(...)
    at java.base/java.lang.Integer.parseInt(...)
```

The first line gives the type of the exception and its message. The lines below list the methods that were running, innermost first. Further down is the line of your own code that made the call, which is usually where to look.

If nothing deals with an exception, the program stops. That is why the 6 was never added and `done` was never printed. This lesson is about dealing with it.

## `try` and `catch`

You put the code that might fail in a `try` block, and follow it with a `catch` block that says what to do if it does:

```java
String text = "ten";
try {
  int price = Integer.parseInt(text);
  System.out.println("price " + price);
} catch (NumberFormatException e) {
  System.out.println("not a number: " + text);
}
System.out.println("done");
```

```output
not a number: ten
done
```

The part in parentheses, `NumberFormatException e`, says which kind of exception this block handles and gives the exception object a name, much like a method parameter. When the `catch` block finishes, the program carries on after the whole `try`-`catch`. The exception has been **caught**, and it is over.

A variable declared inside the `try` block, such as `price`, exists only there. If you need the value afterwards, declare the variable before the `try`. You also have to give it a value on every path, because the compiler knows the assignment inside `try` may never happen:

```java bad
int price;
try {
  price = Integer.parseInt("ten");
} catch (NumberFormatException e) {
  System.out.println("not a number");
}
System.out.println(price);   // error: might not have been initialized
```

Starting with `int price = 0;` fixes it, and so does assigning a fallback value inside the `catch`. Choose the fallback with care: it should be a value that the rest of the program can treat correctly.

## Where control goes

The moment an exception is thrown, the rest of the `try` block is skipped. Java does not go back to finish it.

```java
int[] stock = {5, 0};
System.out.println("A");
try {
  System.out.println("B");
  int share = 100 / stock[1];
  System.out.println("C " + share);
} catch (ArithmeticException e) {
  System.out.println("D");
}
System.out.println("E");
```

```output
A
B
D
E
```

`C` is missing because the division failed on the line before it. If `stock[1]` were 4, the output would be `A`, `B`, `C 25`, `E`: with no exception, the `catch` block is skipped entirely. Every trace of a `try`-`catch` comes down to these two paths.

The exception does not have to start in the `try` block itself. If a method called from there throws one and does not catch it, the method ends immediately and the exception travels to the caller:

```java
int perPerson(int cost, int people) {
  System.out.println("dividing");
  int result = cost / people;
  System.out.println("divided");
  return result;
}

try {
  int each = perPerson(60, 0);
  System.out.println(each);
} catch (ArithmeticException e) {
  System.out.println("nobody to share with");
}
```

```output
dividing
nobody to share with
```

`divided` never prints, `perPerson` never returns a value, and `each` is never assigned. The exception keeps travelling outward through the callers until a matching `catch` is found. If none is, the program stops.

Changes made before the failure stay made. A `try` block does not undo anything. If a loop inside `try` fails on its third element, whatever the first two iterations added to a total or stored in an array is still there when the `catch` runs:

```java
int[] parts = new int[3];
try {
  parts[0] = 1;
  parts[1] = Integer.parseInt("two");
  parts[2] = 3;
} catch (NumberFormatException e) {
  System.out.println(parts[0] + " " + parts[1] + " " + parts[2]);
}
```

```output
1 0 0
```

The first assignment happened. The second never completed, so its element keeps the default, and the third was never reached.

## Catching the right type

A `catch` block runs only if the exception fits its type. An exception of another type passes straight by, as if there were no `try` at all:

```java throws
int[] counts = new int[2];
try {
  counts[2] = 1;
} catch (NumberFormatException e) {
  System.out.println("bad number");
}
System.out.println("after");
```

Exception types are classes, arranged by inheritance like any others. This is the part of the family you need now:

```text
Exception
  RuntimeException
    ArithmeticException
    ClassCastException
    NullPointerException
    IllegalArgumentException
      NumberFormatException
    IndexOutOfBoundsException
      ArrayIndexOutOfBoundsException
      StringIndexOutOfBoundsException
```

Because an exception is an object, a `catch` for a superclass also catches its subclasses. `catch (IndexOutOfBoundsException e)` handles a bad array index and a bad string position alike.

The object carries information. `e.getMessage()` returns the description, and printing `e` shows the type as well:

```java
try {
  int n = Integer.parseInt("4x");
  System.out.println(n);
} catch (NumberFormatException e) {
  System.out.println(e.getMessage());
  System.out.println(e);
}
```

```output
For input string: "4x"
java.lang.NumberFormatException: For input string: "4x"
```

## Several `catch` blocks

One `try` may have several `catch` blocks. Java checks them from top to bottom and runs the **first** one that fits. At most one of them runs.

```java
String look(String[] codes, int i) {
  try {
    int value = Integer.parseInt(codes[i]);
    return "value " + value;
  } catch (NumberFormatException e) {
    return "not a number";
  } catch (ArrayIndexOutOfBoundsException e) {
    return "no such entry";
  }
}

String[] codes = {"12", "B7"};
System.out.println(look(codes, 0));
System.out.println(look(codes, 1));
System.out.println(look(codes, 5));
```

```output
value 12
not a number
no such entry
```

Since the first fit wins, a more specific type must come before a more general one. The other order would leave a block that can never run, and the compiler rejects it:

```java bad
try {
  int n = Integer.parseInt("7");
} catch (IllegalArgumentException e) {
  System.out.println("bad argument");
} catch (NumberFormatException e) {   // error: already caught
  System.out.println("bad number");
}
```

Notice that each `catch` here has something different to say. The reader of `look` learns which failures are expected and what the method does about each, without having to search the body for every operation that might go wrong. A failure that is not listed, such as a `null` array, still travels to the caller.

When two unrelated types deserve the same response, one block can name both, separated by `|`, as in `catch (NumberFormatException | ArithmeticException e)`.

## Trying again

Sometimes the right response to a failure is another attempt: ask the user again, or use the next source. Put the `try` **inside** the loop, so that a failure ends one attempt and not the loop.

```java
String[] answers = {"many", "", "3", "8"};
int copies = 0;
int i = 0;
boolean done = false;
while (!done && i < answers.length) {
  try {
    copies = Integer.parseInt(answers[i]);
    done = true;
  } catch (NumberFormatException e) {
    System.out.println("try again");
  }
  i++;
}
System.out.println(copies);
```

```output
try again
try again
3
```

The line `done = true` is reached only when parsing succeeded. Note also that the loop has two ways to end: success, or running out of answers. A retry loop with no limit can spin forever if the failure never goes away.

With the `try` **outside** the loop, the first bad value would jump to the `catch` and the loop would be over.

## Do not swallow errors

An empty `catch` block is legal, and it is one of the most damaging things you can write:

```java part
try {
  total = total + Integer.parseInt(text);
} catch (NumberFormatException e) {
}
```

The bad value vanishes without a trace. The program finishes, reports a total that is too small, and gives nobody a reason to doubt it. This is called **swallowing** an exception. Catch an exception only when you can do something sensible about it: use a stated fallback, count and report the failure, or try again.

Catching too much is the same mistake in another form. `catch (Exception e)` also catches the `NullPointerException` and the bad index caused by your own bugs, and treats them as if they were bad input. Name the specific type you expect.

!!! warning "Common mistake: using catch in place of a check"
    If you can test for a problem cheaply before it happens, do that. `if (i < names.length)` and `if (name != null)` say what you mean. An exception from a bad index or a `null` usually points to a bug that should be fixed, not caught.

## Recap

- An exception is an object describing a failure. Throwing it interrupts normal execution.
- When one is thrown inside `try`, the rest of the block is skipped and the first matching `catch` runs.
- After a `catch` finishes, execution continues after the whole statement. With no exception, every `catch` is skipped.
- An uncaught exception leaves methods one by one until something catches it or the program stops.
- A `catch` also matches subclasses, so list specific types before general ones.
- For retries, put the `try` inside the loop and make sure the loop can end.
- Never leave a `catch` empty, and do not catch more than you can handle.
