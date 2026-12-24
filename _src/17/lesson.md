---
summary: null means a variable refers to no object at all; learn where it comes from, why it causes crashes, and how to check for it in the right order.
---

## A variable with nothing to refer to

Think of a sign-up form with a box for a middle name. Some people type one. Some leave the box blank because they have none. And sometimes the program never asked. These are different situations, and a program needs a way to say the last one: there is no string here at all.

Java's word for that is **`null`**. A `String` variable or an array variable holds a reference to an object, and `null` is the special reference that points to no object.

```java
String middle = null;
System.out.println(middle);
System.out.println(middle == null);
```

```output
null
true
```

Printing a `null` reference shows the four letters `null`, but the variable does not contain that word. It contains no string at all. Writing `null` needs no quotes. `"null"` with quotes is an ordinary string of length 4.

```text
  String a = "hi";       a ----->  "hi"
  String b = "";         b ----->  ""     (a string with no characters)
  String c = null;       c ----->  nothing
```

## What can be null

Any variable of a **reference type** can be `null`. So far those are strings and arrays. The **primitive types**, such as `int`, `double`, `boolean` and `char`, cannot. They hold their value directly, so there is always a value there.

```java bad
int count = null;   // error: an int cannot be null
```

You also meet `null` without writing it. A new array of numbers is filled with zeros and a new array of `boolean` with `false`. A new array of strings is filled with `null`:

```java
String[] seats = new String[3];
seats[1] = "Mina";
System.out.println(seats[0]);
System.out.println(seats[1]);
System.out.println(seats.length);
```

```output
null
Mina
3
```

The array exists and has three places. Two of them refer to nothing yet. The same is true of an array of any reference type: `new` makes the slots, not what goes in them.

`null` is also not the same as never assigning a variable. If you declare `String s;` and read it before giving it a value, the code does not compile. `String s = null;` is an assignment, so it compiles.

## The NullPointerException

A `null` reference has no characters, no length and no methods. If you use the dot on it, or index into it as an array, the program stops with a **`NullPointerException`**:

```java throws
String name = null;
System.out.println("start");
System.out.println(name.length());
System.out.println("end");
```

```output
start
```

The message names what could not be done, along these lines:

```text
java.lang.NullPointerException: Cannot invoke "String.length()"
because "name" is null
```

The code compiles, because the compiler only knows that `name` is a `String`. It does not track whether there is an object behind it at this moment. Each of these fails the same way when the variable is `null`:

- `name.equals("Ada")`, or any other method call
- `values.length` and `values[0]` on an array
- `for (int v : values)`, since the loop has to ask the array for its elements

Some things are fine. You may assign `null`, pass it to a function, return it, compare it with `==`, and join it with `+`, which produces the text `null`.

## Checking before you use it

The cure is to ask first. `==` and `!=` are exactly right here, because the question is about the reference and not about any characters:

```java
int letters(String word) {
  if (word == null) {
    return 0;
  }
  return word.length();
}

System.out.println(letters("plum"));
System.out.println(letters(null));
```

```output
4
0
```

Handling the unusual case at the top and returning early keeps the rest of the function simple: after the `if`, you know `word` refers to a string. What the function should do with `null` depends on its job. It might return 0, return `null`, skip the item, or use `assert word != null;` if receiving `null` can only mean that the caller has a bug.

!!! warning "Common mistake: testing with equals"
    `word.equals(null)` cannot detect a `null`. If `word` is `null`, the call itself crashes. If it is not, the answer is always `false`. Write `word == null`.

## The order of checks

A guard and a use often share one condition. It works because `&&` **short-circuits**: if the left side is `false`, the right side is never evaluated.

```java
String code = null;
if (code != null && code.length() > 3) {
  System.out.println("long");
} else {
  System.out.println("missing or short");
}
```

```output
missing or short
```

Reverse the two sides and the program crashes, because Java evaluates left to right and reaches `code.length()` before the test:

```java throws
String code = null;
if (code.length() > 3 && code != null) {
  System.out.println("long");
}
```

With `||` the pattern turns around. The right side runs only when the left is `false`, so you test for `== null`:

```java
String code = null;
boolean unusable = code == null || code.length() == 0;
System.out.println(unusable);
```

```output
true
```

Read the first as "there is a string **and** it is long", and the second as "there is no string **or** it is empty". In both, the `null` test comes first.

## Null, empty and blank

Three values that look like "nothing" behave quite differently:

| Value | `length` | Methods |
| --- | --- | --- |
| `null` | none | any call crashes |
| `""` | 0 | all work |
| `"   "` | 3 | all work |

The method `isEmpty()` is `true` when the length is 0. A string of spaces is not empty, so to treat it as blank, trim it first: `s.trim().isEmpty()`.

Arrays have the same split. `new int[0]` is an **empty array**: a real array with length 0. A loop over it runs zero times with no trouble. A loop over a `null` array crashes. So the full check for "is there anything here?" has two parts:

```java
boolean hasData(int[] values) {
  return values != null && values.length > 0;
}

System.out.println(hasData(new int[0]));
System.out.println(hasData(null));
System.out.println(hasData(new int[] {5}));
```

```output
false
false
true
```

## Arrays with gaps

An array of strings can exist while some of its elements are `null`. Then there are two levels to check: the array itself, and each element before you use it.

```java
int totalLetters(String[] words) {
  if (words == null) {
    return 0;
  }
  int total = 0;
  for (String word : words) {
    if (word != null) {
      total += word.length();
    }
  }
  return total;
}

String[] list = {"fig", null, "kiwi"};
System.out.println(totalLetters(list));
```

```output
7
```

Checking `words != null` says nothing about `words[1]`. Each reference is separate. An enhanced `for` loop visits `null` elements like any others, so the test goes inside the body. If you also need to fill a gap or report where it is, use an index loop, because assigning to the loop variable would not change the array.

## Comparing two strings by letters

Suppose you want to count the positions at which two strings have the same character. Before the loop, settle every case in which an index could fail: either string may be `null`, and the two may have different lengths.

```java
int matches(String a, String b) {
  if (a == null || b == null || a.length() != b.length()) {
    return -1;
  }
  int count = 0;
  for (int i = 0; i < a.length(); i++) {
    if (a.charAt(i) == b.charAt(i)) {
      count++;
    }
  }
  return count;
}

System.out.println(matches("cart", "card"));
System.out.println(matches("cart", "car"));
```

```output
3
-1
```

The order of the three tests matters. The lengths are only asked for once both strings are known to exist. After the guard, one index is safe for both strings, because they are the same length. Looping over one length without that check would step past the end of a shorter partner.

## Returning null

A function that looks for something needs a way to say that there was nothing to find. When it returns a reference type, `null` is a natural answer:

```java
String firstLong(String[] words, int size) {
  for (String word : words) {
    if (word.length() >= size) {
      return word;
    }
  }
  return null;
}

String[] fruit = {"fig", "banana", "date"};
System.out.println(firstLong(fruit, 4));
System.out.println(firstLong(fruit, 9));
```

```output
banana
null
```

This is better than returning `""`, which a caller could mistake for a real result that happens to be empty. The price is that every caller has to remember the possibility. `firstLong(fruit, 9).length()` compiles and then crashes. Store the result in a variable and test it first:

```java
String found = null;
if (found == null) {
  System.out.println("nothing found");
} else {
  System.out.println(found.toUpperCase());
}
```

```output
nothing found
```

The same choice exists for arrays, but there an empty array is often the kinder answer. If a function collects matches and finds none, returning `new String[0]` lets the caller loop over the result with no special case. Keep `null` for a situation that really differs from "none", such as "there was no input at all", and say in a comment which one your function returns.

Functions that receive `null` also need a decision. Guard against it when `null` is an expected input, for instance an optional field. When `null` can only mean that some other code is broken, letting the program stop early is often better than returning a made-up answer that hides the bug.

## Recap

- `null` is a reference to no object. It is not `""`, not `"null"` and not 0.
- Reference types can be `null`. Primitives cannot.
- A new `String[]` is filled with `null`.
- Calling a method, reading `.length`, indexing or looping over `null` throws a `NullPointerException`.
- Test with `== null` or `!= null`.
- In `x != null && ...` and `x == null || ...`, the `null` test must come first.
- Empty strings and empty arrays are real objects with length 0.
- Check an array and each of its elements separately, and compare lengths before walking two strings together.
