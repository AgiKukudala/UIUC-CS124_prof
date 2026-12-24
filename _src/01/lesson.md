---
summary: A program is a list of instructions that run in order; write your first ones with System.out.println and print, and fix your first compile errors.
---

## What a program is

A computer is very fast and completely literal. It does exactly what it is told, in exactly the order it is told, and it never guesses what you meant. A **program** is a list of instructions written so that a computer can follow them.

You write those instructions in a **programming language**, a language with strict rules about what each word and symbol means. The language in this course is **Java**. The text you type is called **source code**, or just **code**.

Here is a complete piece of Java that you can run:

```java
System.out.println("Hello, world!");
```

```output
Hello, world!
```

It has one instruction, and that instruction makes the computer display a line of text. The text a program displays is called its **output**. In this site, the box under a piece of code labeled output shows exactly what appears when it runs. Press Run to see for yourself, then change the words between the quotes and run it again. You cannot break anything by experimenting.

## Statements run in order

One complete instruction in Java is called a **statement**. A program usually has many, and the computer carries them out one at a time, from the top to the bottom. It finishes one before it starts the next.

```java
System.out.println("Wake up");
System.out.println("Make toast");
System.out.println("Catch the bus");
```

```output
Wake up
Make toast
Catch the bus
```

The order of the lines in the code is the order of the lines in the output. If you swap the first two statements, the program makes toast before waking up. The computer has no idea that this is strange. It only follows the list.

A statement ends with a **semicolon**, the `;` symbol. It plays the part that a period plays in an English sentence: it says "this instruction is finished". Java does not use the end of a line for that. You could put all three statements on one line and the program would behave the same, but nobody would enjoy reading it, so write one statement per line.

This idea, that statements happen one after another, is worth taking seriously. When you want to know what a program does, put your finger on the first line and move down, writing the output as you go. This is called **tracing**, and you will use it in every lesson.

## Printing a line

Showing text on the screen is called **printing**, even though no paper is involved. The statement that does it looks busy the first time, so here it is piece by piece:

```text
System.out.println("See you soon");
```

| Piece | What it is |
| --- | --- |
| `System` | a part of Java that deals with the computer running your program |
| `.` | a dot, which means "look inside": go from the thing on the left to something it has |
| `out` | the output, where printed text goes |
| `println` | the instruction to print a line, short for "print line" and said "print-lin" |
| `( )` | parentheses, which hold what you are handing to `println` |
| `" "` | double quotes, which mark where your text starts and stops |
| `;` | the end of the statement |

You do not need to understand all the machinery behind `System.out` yet. Treat `System.out.println(...)` as the way to say "show this".

### Text in quotes

A piece of text between double quotes is called a **string**, because it is a string of characters. Java does not read what is inside the quotes as code. It copies it to the output, character for character, including spaces, capital letters, digits and punctuation. The quotes themselves are not printed.

```java
System.out.println("  Room 12:   2 + 2  ");
System.out.println("System.out.println");
```

```output
  Room 12:   2 + 2  
System.out.println
```

The first line keeps its extra spaces, and it shows `2 + 2` rather than 4, because inside quotes those are only characters. The second line prints the words `System.out.println`, because inside quotes they are not an instruction.

If the parentheses are empty, `println` prints an empty line. That is useful for leaving a gap:

```java
System.out.println("Chapter 1");
System.out.println();
System.out.println("It was raining.");
```

```output
Chapter 1

It was raining.
```

## `print` and `println`

Java has a second printing statement, `System.out.print`, without the `ln`. The difference is what happens **after** the text:

- `println` prints the text and then moves to the start of the next line.
- `print` prints the text and stays where it is.

So the next thing printed after a `print` appears on the same line, directly after it.

```java
System.out.print("Sun");
System.out.print("flower");
System.out.println("!");
System.out.println("The end");
```

```output
Sunflower!
The end
```

The first three statements build one line between them. Nothing is inserted between the pieces, not even a space. If you want a space, it has to be inside one of the strings:

```java
System.out.print("good ");
System.out.println("morning");
```

```output
good morning
```

A helpful way to trace this is to imagine a cursor, like the blinking bar in a text editor. Each statement types its text at the cursor, and `println` then presses Enter. It does not matter what printed the text that is already on the line. So a `println` that follows a `print` adds to the unfinished line first, and only then moves down.

!!! warning "Common mistake: thinking println starts a new line first"
    `println` moves to a new line **after** its text, not before. In the pair `print("A")` then `println("B")`, the output is `AB` on one line.

## Compile errors

Before your program runs, a tool called the **compiler** reads all of your code and translates it into a form the computer can run. This step is called **compiling**. If any part of the code breaks the rules of Java, the compiler stops and reports a **compile error**. Then nothing runs at all, not even the lines above the mistake.

Compile errors are normal. People who have programmed for years see them every day. The message usually gives a line number and a short description, and learning to read it saves a lot of time.

### Missing semicolon

```java bad
System.out.println("First");
System.out.println("Second")
```

The compiler says `';' expected`. The second statement never ends. Notice that `First` is not printed either, even though that line is fine.

### Missing quote

```java bad
System.out.println("Where is the end?);
```

The message is `unclosed string literal`. A **string literal** is a string written directly in the code, and this one was opened but never closed. Java does not allow a string to continue onto the next line. A missing parenthesis is caught in the same way, with a message such as `')' expected`.

### Wrong capitals

Java is **case-sensitive**: a capital letter and a small letter are different characters. `System` has a capital S, and `out` and `println` are all small letters.

```java bad
system.out.println("Hi");
```

```java bad
System.out.Println("Hi");
```

The first fails with `package system does not exist` and the second with `cannot find symbol`. A **symbol** here means a name, and "cannot find symbol" means "I know of nothing by that name". When you see it, check spelling and capitals first.

Capitals inside quotes are a different matter. `"HI"` and `"hi"` both compile, and each prints exactly what it says.

!!! tip "Fix the first error first"
    One mistake can confuse the compiler about everything after it, so it may report several errors. Fix the first one, run again, and see what is left.

One more thing you will see in code: a line that starts with `//` is a note for people. The computer ignores it. Exercises often use such a note to show where your code goes.

```java
// this line is a note, and it prints nothing
System.out.println("This one prints");
```

```output
This one prints
```

## Recap

- A program is a list of instructions. One instruction is a statement.
- Statements run one at a time, from top to bottom.
- A statement ends with a semicolon.
- `System.out.println("text");` prints the text and then moves to the next line. `System.out.println();` prints an empty line.
- `System.out.print("text");` prints the text and stays on the same line.
- Text in double quotes is a string. It is printed exactly, without the quotes.
- Java is case-sensitive: `System` and `system` are not the same.
- If the code has a compile error, none of it runs.
