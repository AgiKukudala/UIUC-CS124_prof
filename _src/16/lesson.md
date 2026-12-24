---
summary: Treat characters as numbers, convert between types with casts, and write loops that examine a string one character at a time and build new strings.
---

## Characters are numbers

Many text problems go deeper than the ready-made `String` methods. Is this password made only of letters? What does a word look like spelled backwards? To answer, you have to work with the characters one at a time, and it helps to know what a character really is.

Inside the computer, every `char` is stored as a number. Each character has its own code, fixed by a standard called **Unicode**. A few are worth recognizing:

| Characters | Codes |
| --- | --- |
| `'0'` to `'9'` | 48 to 57 |
| `'A'` to `'Z'` | 65 to 90 |
| `'a'` to `'z'` | 97 to 122 |
| space | 32 |

You never have to memorize these. What matters is the pattern: the digits are in order, the capitals are in order, and the small letters are in order, each in one unbroken run.

## Casting between types

To convert a value to another primitive type, write the type in parentheses in front of it. This is called a **cast**.

```java
char letter = 'A';
int code = (int) letter;
System.out.println(code);
System.out.println((char) (code + 2));
System.out.println((int) 7.9);
System.out.println((int) -7.9);
System.out.println((double) 7 / 2);
```

```output
65
C
7
-7
3.5
```

Casting a `double` to an `int` drops everything after the decimal point. It does not round. In the last line the cast applies to 7 alone, before the division, so this is `7.0 / 2`. Writing `(double) (7 / 2)` would divide the integers first and give `3.0`.

Java converts for you when nothing can be lost on the way, as when an `int` is stored in a `double` or a `char` in an `int`. When something could be lost, it insists on a cast, so that you say you mean it:

```java bad
double average = 8.6;
int whole = average;   // error: possible lossy conversion from double to int
```

A cast does not check whether the value fits. A number too large for the new type comes out as something quite different, so cast only when you know the value is in range.

## Arithmetic with characters

When you do arithmetic with a `char`, Java turns it into an `int` first. The result of `'a' + 1` is the number 98, not the letter `b`. To get a character back, cast the result:

```java
char c = 'a';
System.out.println(c + 1);
System.out.println((char) (c + 1));
System.out.println('e' - 'a');
System.out.println('7' - '0');
```

```output
98
b
4
7
```

The last two lines are the useful ones. `c - 'a'` gives a small letter's position in the alphabet, counting from 0, and `c - '0'` gives the number that a digit character stands for. Both work because those characters sit in unbroken runs, and neither requires you to know any codes.

Since characters are numbers, you can compare them too. This tests for a small letter:

```java
char c = 'q';
boolean small = c >= 'a' && c <= 'z';
System.out.println(small);
```

```output
true
```

Java also has ready-made tests: `Character.isDigit(c)`, `Character.isLetter(c)`, and conversions such as `Character.toUpperCase(c)`, which returns a `char`.

!!! warning "Common mistake: adding characters to text"
    `"" + 'a' + 1` is the string `"a1"`, but `'a' + 1 + ""` is `"98"`. Until a `String` is involved, `+` on characters is addition. Also, `c = c + 1` does not compile for a `char`, because the right side is an `int`. Write `c = (char) (c + 1)`, or `c++`.

### Moving through the alphabet

Put the two ideas together and you can step a letter forward by some number of places. There is one catch: past `z` the codes do not return to `a`. The next code after `'z'` belongs to a punctuation mark. To wrap around, turn the letter into its position from 0 to 25, add the step, take the remainder after dividing by 26, and turn the position back into a letter:

```java
char c = 'y';
int position = c - 'a';
int moved = (position + 3) % 26;
System.out.println((char) ('a' + moved));
```

```output
b
```

Here `y` is at position 24. Adding 3 gives 27, and `27 % 26` is 1, which is `b`. The same three moves work for capitals if you use `'A'` as the starting point.

## Strings never change

Strings are **immutable**: once a string object exists, its characters can never be altered. There is no method that edits one, and this does not compile:

```java bad
String word = "cat";
word.charAt(0) = 'b';   // error: not something you can assign to
```

What you can do is build a new string and make your variable refer to it:

```java
String word = "cat";
String other = word;
word = "b" + word.substring(1);
System.out.println(word);
System.out.println(other);
```

```output
bat
cat
```

The variable `word` changed. The string `"cat"` did not, and `other` still refers to it. This is why sharing a string is safe: nobody who holds the same object can change it under you. It is also why `word.toUpperCase();` on a line by itself does nothing useful.

## Looping over characters

To visit every character, count an index from 0 up to `length() - 1`:

```java
String code = "a1b22";
int digits = 0;
for (int i = 0; i < code.length(); i++) {
  if (Character.isDigit(code.charAt(i))) {
    digits++;
  }
}
System.out.println(digits);
```

```output
3
```

A string does not work directly in an enhanced `for` loop. Its method `toCharArray` gives you a `char[]` holding the same characters, which does:

```java
String word = "hum";
for (char c : word.toCharArray()) {
  System.out.print((int) c + " ");
}
System.out.println();
```

```output
104 117 109 
```

The array is a **copy**. Changing one of its elements is allowed, but the string stays as it was. To turn a `char[]` back into a string, write `new String(letters)`.

## Building a result string

Many tasks produce a new string from an old one. The pattern resembles computing a sum: start with the empty string, then add one piece per turn.

```java
String word = "a-b-c";
String result = "";
for (int i = 0; i < word.length(); i++) {
  char c = word.charAt(i);
  if (c != '-') {
    result = result + Character.toUpperCase(c);
  }
}
System.out.println(result);
```

```output
ABC
```

Each turn creates a new string and lets `result` refer to it. Where you put the new piece decides the order. `result = result + c` keeps the original order, while `result = c + result` puts each new character in front and so reverses the text:

```java
String word = "stop";
String backward = "";
for (int i = 0; i < word.length(); i++) {
  backward = word.charAt(i) + backward;
}
System.out.println(backward);
```

```output
pots
```

Start from `""`, not from a variable with no value, and declare it **before** the loop. Declared inside, it would be emptied on every turn.

Filtering and changing are the two things this pattern does. An `if` decides which characters make it into the result, and the expression you add decides what each one looks like on the way in. You can use either or both in one loop. If you need to know how many characters were kept, ask the finished string for its `length()` instead of keeping a second counter.

Watch the type of what you add. `result + c` attaches a character because `result` is a string. `result + (c + 1)` attaches a number, since the parentheses add the two first. Cast inside them when you mean a letter: `result + (char) (c + 1)`.

## Comparing from both ends

A **palindrome** reads the same in both directions, like `level` or `noon`. One way to test for it is to reverse the string and compare with `equals`. Another is to compare the characters in pairs, moving inward from both ends:

```java
boolean isPalindrome(String s) {
  for (int i = 0; i < s.length() / 2; i++) {
    if (s.charAt(i) != s.charAt(s.length() - 1 - i)) {
      return false;
    }
  }
  return true;
}

System.out.println(isPalindrome("level"));
System.out.println(isPalindrome("lever"));
```

```output
true
false
```

The partner of index `i` is `length() - 1 - i`. The loop only needs to reach the middle, since after that the same pairs would be checked again. In a string of odd length the middle character has no partner and needs no check. An empty string and a one-character string pass without the loop running at all. One mismatch is enough to answer `false`, but `true` has to wait until every pair has been seen, so `return true` goes after the loop.

This works only on exact characters: `"Level"` fails because `'L'` and `'l'` have different codes. If capitals or spaces should not count, clean the string first, with `toLowerCase` or by building a copy that keeps only letters, and then test the cleaned copy.

## Recap

- A `char` is stored as a number. Digits, capitals and small letters each form an unbroken run.
- A cast such as `(int) x` converts a value. From `double` to `int` it drops the fraction.
- Arithmetic on a `char` gives an `int`. Cast back with `(char)`.
- `c - 'a'` is a letter's position and `c - '0'` is a digit's value.
- Strings are immutable. Methods and `+` make new strings.
- Loop with `charAt`, or over the copy from `toCharArray`.
- Build results by starting at `""` and adding pieces; adding in front reverses.
- The partner of index `i` from the other end is `length() - 1 - i`.
