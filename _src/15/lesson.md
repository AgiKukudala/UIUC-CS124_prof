---
summary: A String holds text of any length; learn to join, measure, slice, search, split and compare strings, and to turn text into numbers.
---

## Text in your programs

A `char` holds exactly one character. Names, messages, addresses and lines typed by a user are many characters long, and you do not know in advance how many. Java's type for text is `String`.

You have been printing strings since your first program. A **string literal** is text written between double quotes, and you can store it in a variable:

```java
String city = "Urbana";
String empty = "";
String one = "x";
System.out.println(city);
```

```output
Urbana
```

The quotes are not part of the text. `""` is the **empty string**, a perfectly good string with no characters in it. `"x"` is a `String` that happens to be one character long, which is a different thing from the `char` written `'x'` with single quotes.

The `+` operator joins strings end to end, which is called **concatenation**. If one side of `+` is a string, the other side is turned into text first:

```java
String first = "Ada";
int age = 19;
String line = first + " is " + age;
System.out.println(line);
System.out.println(1 + 2 + "a");
System.out.println("a" + 1 + 2);
```

```output
Ada is 19
3a
a12
```

`+` works from left to right. In the second print, `1 + 2` is ordinary addition because neither side is text yet. In the third, `"a" + 1` produces `"a1"`, and joining 2 onto that gives `"a12"`. Java never adds spaces for you, so put them inside the quotes.

A few characters need a backslash inside a literal: `\"` is a double quote, `\\` is one backslash, and `\n` starts a new line.

## Methods and dot notation

A `String` is not one of the primitive types. It is an **object**: a value that carries data together with operations on that data. You ask a string to do something by writing the string, a dot, and the name of a **method**, followed by parentheses. It is a function call, except that the value before the dot is what the method works on.

The method `length` tells you how many characters a string has. The method `charAt` gives you the character at one index:

```java
String word = "planet";
System.out.println(word.length());
System.out.println(word.charAt(0));
System.out.println(word.charAt(word.length() - 1));
```

```output
6
p
t
```

Indices work as they do for arrays. They start at 0, so the last one is `length() - 1`, and an index outside that range stops the program:

```text
  "planet", length() is 6

  index    0    1    2    3    4    5
         +----+----+----+----+----+----+
         | p  | l  | a  | n  | e  | t  |
         +----+----+----+----+----+----+
```

Spaces, digits and punctuation are characters too, so `"a b!".length()` is 4.

!!! warning "Common mistake: two kinds of length"
    An array's size is `values.length`, with no parentheses. A string's size is `word.length()`, with them. Writing either one the other way does not compile. Also, `word[0]` does not work on a string. Use `word.charAt(0)`.

## Cutting out pieces

The method `substring` copies a stretch of a string into a new string. With two arguments, `substring(begin, end)` starts at index `begin` and stops **just before** index `end`. With one argument, it runs from there to the end.

```java
String word = "planet";
System.out.println(word.substring(0, 4));
System.out.println(word.substring(2, 5));
System.out.println(word.substring(4));
```

```output
plan
ane
et
```

The character at `end` is left out. This looks odd at first, but it has two useful results. The length of the piece is always `end - begin`, and `substring(0, k)` together with `substring(k)` splits a string into two parts with nothing lost or repeated.

It also means that `end` may equal the length of the string: `word.substring(2, 6)` is allowed and gives `"anet"`. If `begin` equals `end`, you get the empty string. Anything further out, or an `end` smaller than `begin`, stops the program with an exception.

Notice that `charAt(2)` gives a `char`, while `substring(2, 3)` gives a `String` of length one.

## Searching inside a string

Often you do not know where the piece you want begins. `indexOf` looks for some text and returns the index where its **first** occurrence starts. If the text is not there at all, it returns **-1**. When you only need a yes or no, `contains` returns a `boolean`.

```java
String address = "sam@example.org";
System.out.println(address.indexOf("@"));
System.out.println(address.indexOf("example"));
System.out.println(address.indexOf("e"));
System.out.println(address.indexOf("z"));
System.out.println(address.contains(".org"));
```

```output
3
4
4
-1
true
```

The letter `e` appears more than once, and only the first position is reported. Searching is case sensitive: `address.indexOf("Sam")` is -1.

`indexOf` and `substring` are usually used together. Find the separator, then cut on either side of it:

```java
String address = "sam@example.org";
int at = address.indexOf("@");
System.out.println(address.substring(0, at));
System.out.println(address.substring(at + 1));
```

```output
sam
example.org
```

The first piece ends just before the `@`, and the second starts one past it. If there were no `@`, `at` would be -1 and the first `substring` would fail, so check for -1 when the separator might be missing. You can also give `indexOf` a second argument, the index to start searching from: `address.indexOf("e", at + 3)` skips earlier matches.

## Changed copies of a string

Several methods give back an altered version of a string:

| Method | Result |
| --- | --- |
| `toUpperCase()` | letters changed to capitals |
| `toLowerCase()` | letters changed to small letters |
| `trim()` | spaces, tabs and line breaks removed from both **ends** |
| `replace(old, with)` | **every** occurrence of `old` swapped for `with` |

```java
String raw = "  Red Fox  ";
System.out.println("[" + raw.trim() + "]");
System.out.println("[" + raw.toUpperCase() + "]");
System.out.println("banana".replace("an", "AN"));
System.out.println("[" + raw + "]");
```

```output
[Red Fox]
[  RED FOX  ]
bANANa
[  Red Fox  ]
```

`trim` leaves the space between the two words alone. The last line is the important one: `raw` has not changed. None of these methods edits the string it is called on. Each one returns a new string, and if you want to keep it you have to store it, as in `raw = raw.trim();`.

Because each call returns a string, you can chain calls. `raw.trim().toLowerCase()` trims first, then lowercases the trimmed result.

## Splitting into words

`split` cuts a string apart wherever a separator appears and returns the pieces as a `String[]`. The separators themselves are thrown away. Since the result is an ordinary array, you already know how to work with it:

```java
String line = "milk,eggs,bread";
String[] items = line.split(",");
System.out.println(items.length);
for (String item : items) {
  System.out.println(item);
}
```

```output
3
milk
eggs
bread
```

Two details matter. First, two separators in a row have an empty string between them, so `"a  b".split(" ")` with two spaces has **three** pieces, the middle one `""`. Empty pieces at the very end are dropped, but ones at the start or in the middle are kept.

Second, the argument is treated as a pattern. Spaces, commas, colons, semicolons and dashes mean themselves. Characters such as `.`, `|`, `+` and `*` have special meanings, so avoid them as separators for now.

## Comparing strings

To ask whether two strings contain the same characters, use `equals`:

```java
String saved = "open";
String typed = "OPEN".toLowerCase();
System.out.println(typed);
System.out.println(typed.equals(saved));
System.out.println(typed == saved);
```

```output
open
true
false
```

Both variables spell `open`, yet `==` says `false`. A `String` variable does not hold the characters themselves. It holds a **reference** to a string object, as an array variable refers to an array. `==` asks whether both sides refer to the **same object**. `equals` asks whether the two objects have the same text. Here `toLowerCase` built a second object.

You can create a separate object on purpose with `new`:

```java
String a = "tea";
String b = "tea";
String c = new String("tea");
System.out.println(a == b);
System.out.println(a == c);
System.out.println(a.equals(c));
```

```output
true
false
true
```

The first line is the trap. Identical literals in a program share one object, so `==` can appear to work while you test with literals, and then fail when the text comes from input, from `substring` or from `+` while the program runs. Do not rely on it. Compare text with `equals`, always. Use `equalsIgnoreCase` when capitals should not matter. You rarely need `new String` in real code; it is useful here to show the difference.

## Numbers from text

The string `"42"` is two characters, not the number forty-two. Joining and adding behave very differently on the two. To turn text into a number, use `Integer.parseInt` or `Double.parseDouble`:

```java
String apples = "12";
String price = "0.5";
System.out.println(apples + 3);
System.out.println(Integer.parseInt(apples) + 3);
System.out.println(Integer.parseInt(apples) * Double.parseDouble(price));
```

```output
123
15
6.0
```

The text has to look like the number you ask for. `Integer.parseInt` accepts digits with an optional sign. Given `"3.5"`, `"ten"`, `""` or `" 7"` with a space, it stops the program with a `NumberFormatException`. Text from a user often has stray spaces, so `trim` it before parsing.

```java throws
String entry = " 7";
System.out.println(Integer.parseInt(entry.trim()));
System.out.println(Integer.parseInt(entry));
```

```output
7
```

Going the other way needs no method: `"" + 42` is the string `"42"`.

### Formatting text

Joining with `+` gives you no say in how a number looks. `String.format` does. You give it a **pattern** containing placeholders, followed by the values that fill them in order. `%s` takes a string, `%d` a whole number, and `%.2f` a decimal shown with two digits after the point:

```java
String item = "tea";
String line = String.format("%d x %s = $%.2f", 3, item, 7.5);
System.out.println(line);
```

```output
3 x tea = $7.50
```

Plain text in the pattern is copied as it is. The result is an ordinary `String`, rounded for display only. A placeholder that does not match its value, such as `%d` for a `double`, stops the program.

## Recap

- A `String` is an object holding any number of characters. `+` joins, working left to right.
- `s.length()` counts characters and `s.charAt(i)` reads one, with indices from 0.
- `s.substring(begin, end)` includes `begin` and excludes `end`.
- `indexOf` returns the first position, or -1. `contains` returns a `boolean`.
- `toUpperCase`, `toLowerCase`, `trim` and `replace` return new strings and leave the original alone.
- `split` returns a `String[]`, which may contain empty strings.
- Compare text with `equals`. `==` only asks whether both sides are the same object.
- `Integer.parseInt` and `Double.parseDouble` turn text into numbers.
- `String.format` builds text from a pattern with placeholders such as `%s`, `%d` and `%.2f`.
