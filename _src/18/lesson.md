---
summary: Build a secret-message encoder and decoder in stages, using small helper functions, wrap-around with the remainder operator, and tests that check the round trip.
---

## The message and the rules

A problem that sounds simple can still be too big to write in one go. This lesson takes one such problem and builds it a piece at a time, with each piece small enough to check before the next one rests on it.

You and a friend want to pass notes that others cannot read at a glance. You agree on a **staircase cipher**, a made-up scheme with these rules:

- You agree on a secret starting number, the **shift**.
- The first letter of the message moves that many places forward in the alphabet.
- Each later letter moves one place further than the letter before it.
- Capitals stay capitals. Spaces, digits and punctuation stay as they are and do not count as letters.

With a starting shift of 3, the word `code` is turned into `fsik`:

```text
  letter   c    o    d    e
  shift    3    4    5    6
  result   f    s    i    k
```

Work a small case like this by hand before writing anything. It settles what the rules mean and gives you an answer to test against.

The rules also raise questions you should answer now, because code cannot leave them open. What happens to an empty message? The result is empty too. What is the largest shift allowed? Any number that is 0 or more, so wrapping must cope with big values. Do accented letters count? Keep it to the 26 plain letters and copy everything else. Writing these down takes a minute and saves you from discovering them one failure at a time.

## Planning the pieces

The work splits into jobs you can name. For each, say what goes in and what comes out before you think about how:

| Piece | Takes | Gives back |
| --- | --- | --- |
| Move one small letter | a letter, an amount | the moved letter |
| Handle any character | a character, an amount | the moved letter, or the character unchanged |
| Encode a message | the message, the shift | the secret text |
| Decode | the secret text, the shift | the original message |

The order of the table is the order to build in. Each piece uses only the ones above it, so whenever something goes wrong, the fault is most likely in the newest part. That is a much smaller place to search than the whole program.

A first version can also be narrower than the final one. Handling only small letters, with a fixed amount, gets a working loop quickly. Capitals and the growing shift can then be added one at a time, running the code after each change.

## Shifting one letter

Start with the smallest job: move one small letter forward by some amount. Adding to the character code works until you run past `z`, so work with the letter's **position** from 0 to 25 and wrap it with `%`:

```java
char shiftSmall(char c, int amount) {
  int position = c - 'a';
  int moved = (position + amount) % 26;
  return (char) ('a' + moved);
}

System.out.println(shiftSmall('c', 3));
System.out.println(shiftSmall('y', 3));
System.out.println(shiftSmall('a', 53));
```

```output
f
b
b
```

The remainder after dividing by 26 is always between 0 and 25 when the number divided is not negative. So `y`, at position 24, moves to 27, which wraps to 1. A large amount is no problem: 53 is two full trips around the alphabet and one step more.

Testing the edges now is cheap. Try the first letter, the last letter, and an amount bigger than 26. If any were wrong, you would be looking at four lines, not at a whole program.

## Capitals and everything else

The next job is to accept **any** character. There are three kinds: small letters, capitals, and others. The only difference between the first two is where the run of codes begins, so give one function that starting point as a parameter instead of writing the arithmetic twice:

```java
char shiftFrom(char c, char first, int amount) {
  int moved = (c - first + amount) % 26;
  return (char) (first + moved);
}

char shiftChar(char c, int amount) {
  if (c >= 'a' && c <= 'z') {
    return shiftFrom(c, 'a', amount);
  }
  if (c >= 'A' && c <= 'Z') {
    return shiftFrom(c, 'A', amount);
  }
  return c;
}

System.out.println(shiftChar('h', 2));
System.out.println(shiftChar('Z', 2));
System.out.println(shiftChar('?', 2));
```

```output
j
B
?
```

`shiftFrom` does the arithmetic. `shiftChar` only decides which case applies. Each `return` leaves at once, so the last line is reached only by a character that is not a letter.

A function that does one thing is called a **helper** when it exists to make a bigger one simple. The loop you write next will not have to think about codes or wrapping at all.

## Walking through the message

Now assemble the result: start with an empty string, visit every character, and add its shifted form. The new part is the growing shift. It goes up after a **letter**, not after every character, so it cannot be worked out from the loop index alone. It needs its own variable:

```java
char shiftFrom(char c, char first, int amount) {
  return (char) (first + (c - first + amount) % 26);
}

String encode(String message, int shift) {
  String result = "";
  int amount = shift;
  for (char c : message.toCharArray()) {
    if (c >= 'a' && c <= 'z') {
      result += shiftFrom(c, 'a', amount);
      amount++;
    } else if (c >= 'A' && c <= 'Z') {
      result += shiftFrom(c, 'A', amount);
      amount++;
    } else {
      result += c;
    }
  }
  return result;
}

System.out.println(encode("code", 3));
System.out.println(encode("Go, me!", 1));
```

```output
fsik
Hq, pi!
```

Follow the second call. `G` moves 1 to `H`, and `o` moves 2 to `q`. The comma and the space are copied and leave the shift at 3, so `m` moves 3 to `p`, and `e` moves 4 to `i`.

!!! warning "Common mistake: using the index as the shift"
    Writing `shift + i` looks neat, but `i` also counts spaces and punctuation. The output would be right for single words and wrong for sentences, so a test with one word would not catch it.

## Going backwards

Decoding subtracts where encoding added. There is a trap here: in Java, the remainder of a negative number is negative or zero.

```java
System.out.println((1 - 3) % 26);
System.out.println(((1 - 3) % 26 + 26) % 26);
```

```output
-2
24
```

A position of -2 would give a character before `a`, which is not a letter. Adding 26 and taking the remainder again always lands in 0 to 25. The first `%` brings the number to between -25 and 25, adding 26 makes it positive, and the second `%` removes the extra trip if there was one.

```java
char unshiftFrom(char c, char first, int amount) {
  int moved = ((c - first - amount) % 26 + 26) % 26;
  return (char) (first + moved);
}

System.out.println(unshiftFrom('b', 'a', 3));
System.out.println(unshiftFrom('F', 'A', 3));
System.out.println(unshiftFrom('a', 'a', 27));
```

```output
y
C
z
```

The rest of the decoder has the same shape as `encode`: the same loop and the same counter, with subtraction in place of addition. The shift still **increases**, because you have to undo the first letter with the first amount and the second with the second.

```java
String decode(String secret, int shift) {
  String result = "";
  int amount = shift;
  for (char c : secret.toCharArray()) {
    if (Character.isLetter(c)) {
      char first = 'a';
      if (Character.isUpperCase(c)) {
        first = 'A';
      }
      int moved = ((c - first - amount) % 26 + 26) % 26;
      result += (char) (first + moved);
      amount++;
    } else {
      result += c;
    }
  }
  return result;
}

System.out.println(decode("fsik", 3));
System.out.println(decode("Hq, pi!", 1));
```

```output
code
Go, me!
```

This version chooses the start of the run first, then does the arithmetic once. `Character.isUpperCase` tells the two cases apart. It assumes the message uses only the 26 plain letters, since `isLetter` also accepts letters such as `é`.

## Testing the pair

An encoder and a decoder give you a strong test: encoding and then decoding must give back the original. This is called a **round trip**.

```java
String turn(String text, int shift, int direction) {
  String result = "";
  int amount = shift;
  for (char c : text.toCharArray()) {
    if (c >= 'a' && c <= 'z') {
      int moved = ((c - 'a' + direction * amount) % 26 + 26) % 26;
      result += (char) ('a' + moved);
      amount++;
    } else {
      result += c;
    }
  }
  return result;
}

String secret = turn("meet at noon", 20, 1);
System.out.println(secret);
assert turn(secret, 20, -1).equals("meet at noon");
System.out.println("round trip ok");
```

```output
gzaq ys npqq
round trip ok
```

This shorter version handles only small letters, but shows one more idea: the two directions differ by a sign, so a single function with `direction` set to 1 or -1 can do both.

When a round trip fails, do not stare at both functions at once. Print the encoded text and compare it with your hand-worked table. If it is wrong, the encoder has the bug. If it is right, look at the decoder. Then shrink the input to the shortest message that still fails, often one or two characters.

Also try the inputs at the edges: an empty message, a message of only punctuation, a shift of 0 and a shift above 26. Each takes one line to test.

A round trip alone is not enough. A function that returned its input unchanged would pass it. So also compare at least one encoded result with an answer you worked out by hand, as you did for `code`.

## Recap

- Work a small example by hand before you write code.
- Split a large task into helpers and test each one before building on it.
- `(position + amount) % 26` wraps forward around the alphabet.
- For subtraction, use `((x % 26) + 26) % 26`, since `%` can give a negative result.
- Keep a separate counter when something advances only for some characters.
- Build the result from `""`, adding one character per turn.
- Test a round trip, and also at least one exact expected result.
