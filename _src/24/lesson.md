---
summary: Write tests with assert that catch broken code, understand compile time, run time and the JVM, and let Java infer local variable types with var.
---

## Does it actually work?

You write a function, call it once, see a sensible answer and move on. A week later it turns out to be wrong for an empty array, or for a negative number, or on the boundary of a range. One call showed that the code works for one input, and nothing more.

A **test** is code that calls your code with a chosen input and checks the answer against what you know is right. You write the check once, and the computer repeats it every time you change something. If a change breaks an earlier case, you find out at once.

```java
int lowest(int[] values) {
  int best = values[0];
  for (int value : values) {
    if (value < best) {
      best = value;
    }
  }
  return best;
}

assert lowest(new int[] {5, 2, 9}) == 2;
System.out.println("passed");
```

```output
passed
```

An `assert` states something that must be true. If it is, nothing happens. If it is not, the program stops with an `AssertionError`.

## Writing a test with assert

It helps to gather the checks into a method of their own, one method per function being tested. The expected value is one you worked out by hand, not one copied from what your code printed. If you copy the output of a buggy function into the test, the test will defend the bug.

```java throws
int twice(int n) {
  return n + n + 1;
}

void testTwice() {
  assert twice(0) == 0;
  assert twice(4) == 8;
}

System.out.println("start");
testTwice();
System.out.println("done");
```

```output
start
```

The first assert fails, so `done` is never printed. The error message names the line, which points at the input that went wrong.

Compare values the right way. For strings and lists use `equals`, and for arrays use `Arrays.equals`, since `==` asks whether they are the same object. For `double` results, rounding can leave tiny differences, so check that the answer is close enough:

```java
double third = 0.1 + 0.2;
assert third != 0.3;
assert Math.abs(third - 0.3) < 0.000001;
System.out.println(third);
```

```output
0.30000000000000004
```

!!! warning "Assertions can be off"
    Java ignores `assert` unless it is started with the `-ea` option. The course's tools turn it on. Programs running for real users, which programmers call **production**, as opposed to **development** where you build and test, usually leave it off. So use `assert` to check your own work, not to handle bad input.

A test method returns nothing. Its job is to finish quietly when all is well, so silence is good news. Calling it at the end of your program, or whenever you change the function, takes a moment and checks every case again. That is the real value: you can rework a function freely, because the tests will tell you if you broke a case that used to work.

Keep each assert simple, with one call and one expected value. When one fails, you can see at once which input caused it. A single long condition joined by `&&` would only tell you that something, somewhere, was wrong. Tests should also be independent of each other, so build a fresh input for each case when the function might change what it is given.

## Choosing test cases

You cannot try every input, so choose ones that are likely to expose mistakes. For each function, look for:

| Kind of case | Examples |
| --- | --- |
| a typical input | a few ordinary values |
| the smallest inputs | an empty array, a single element, `0` |
| boundaries | the first and last value that is allowed, and just outside them |
| special values | negative numbers, repeated values, all equal |
| position | the answer at the start, in the middle, at the end |

Think about the promise the function makes and test every part of it. If the description says the result is a new list and the original is untouched, then check the original too. If it says that ties go to the earlier value, include a tie. A behaviour that no test mentions can break without anyone noticing.

Boundaries matter most. If a rule says "65 or older", test 64, 65 and 66. Writing `>` for `>=` gives a wrong answer only for 65.

```java
String ticket(int age) {
  if (age >= 65) {
    return "senior";
  }
  return "standard";
}

assert ticket(64).equals("standard");
assert ticket(65).equals("senior");
assert ticket(66).equals("senior");
System.out.println("boundary checked");
```

```output
boundary checked
```

## Catching broken versions

A good test is one that fails when the code is wrong and passes when it is right. To judge a test, imagine likely mistakes and ask whether it would notice each.

Here is a broken `lowest` that always starts from 0:

```java
int lowest(int[] values) {
  int best = 0;
  for (int value : values) {
    if (value < best) {
      best = value;
    }
  }
  return best;
}

assert lowest(new int[] {-3, -8}) == -8;
System.out.println("this input does not expose the bug");
```

```output
this input does not expose the bug
```

All the values are negative, so starting at 0 happens not to matter. An array of positive numbers, such as `{5, 2, 9}`, would return 0 and fail. You need both kinds of input, because each exposes a different mistake.

A test can also be wrong in the other direction. If it demands something the description never promised, it fails a correct function. When the order of a result is not specified, do not insist on one.

To check a test, you can break your own code on purpose. Change a `<` to `<=`, or remove a special case, and run the tests. If they still pass, they are missing an input, and you have just learned which kind. Then undo the change.

## Compile time and run time

Your program goes through two stages. At **compile time** the compiler, `javac`, reads the source and checks it. At **run time** the program executes.

The compiler catches mistakes it can see by reading: a missing semicolon, a misspelled name, a `String` stored in an `int`, a variable read before it is assigned. If there is one, nothing runs at all.

```java bad
int count = "five";   // error: incompatible types
```

Other problems depend on values that exist only while running: an index past the end, a `null` where an object is needed, division of an integer by zero, a failed `assert`. This code compiles and then fails:

```java throws
int[] data = {1, 2};
System.out.println("running");
System.out.println(data[2]);
```

```output
running
```

A third kind is the **logic error**: the program compiles, runs, and gives the wrong answer. Neither the compiler nor Java can spot it, and this is the kind that tests are for.

## Bytecode and the JVM

`javac` does not produce instructions for your particular processor. It translates a `.java` file into **bytecode**, stored in a `.class` file. A program called the **Java Virtual Machine**, or **JVM**, reads the bytecode and carries it out.

```text
Hello.java  --javac-->  Hello.class  --JVM-->  the program runs
 (source)    compile      (bytecode)    run
```

You usually do not run these steps by hand, because your editor or the course's tools do it when you press run. It is still useful to know which step failed. A message from the compiler means no bytecode was produced, so no line of your program has run. An exception or a failed assert means the program compiled and was running when something went wrong.

Because the bytecode is the same everywhere, one `.class` file runs on Windows, macOS or Linux, provided each has a JVM. The JVM also watches which parts of your program run often and turns those into fast machine code while it runs.

## Type inference with var

For a local variable with a value, you may write `var` instead of the type. The compiler **infers** the type from the value on the right. This is still static typing: the type is fixed at compile time.

```java
import java.util.ArrayList;

var count = 3;                      // int
var ratio = 3 / 2.0;                // double
var name = "Ada";                   // String
var items = new ArrayList<String>(); // ArrayList<String>
items.add(name);
System.out.println(count + " " + ratio + " " + items);
```

```output
3 1.5 [Ada]
```

`var` works only where the compiler has something to look at. These are all rejected: `var x;` (no initializer), `var y = null;` (no type to infer), `var z = {1, 2};` (an array literal needs a type), and `var` as a field, a method parameter or a return type.

```java bad
var total = 10;
total = "ten";   // error: total is an int
```

Watch the diamond. In `var list = new ArrayList<>();` neither side states the element type, so you get an `ArrayList<Object>`. Write the type on the right instead. Use `var` when the type is obvious from the line, and spell it out when a reader would have to guess, as with `var result = compute();`.

## Recap

- A test calls your code with chosen inputs and asserts the expected answers, worked out by hand.
- Compare strings and lists with `equals`, arrays with `Arrays.equals`, and doubles with a tolerance.
- Cover typical, empty, smallest, boundary and negative cases.
- A good test catches broken versions and accepts correct ones.
- `assert` runs only when enabled, and is usually off in production.
- The compiler finds mistakes before the program runs; others appear at run time; logic errors need tests.
- `javac` makes bytecode; the JVM runs it.
- `var` infers a local variable's type from its initializer, which it must have.
