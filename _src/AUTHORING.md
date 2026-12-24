# Authoring guide for the CS 124 study site

You are writing lessons for a study site. The reader is a student taking CS 124 (Introduction to
Computer Science I at Illinois, taught in Java) who may never have programmed before. They learn
best by reading a clear explanation and then immediately solving problems on it. They will read
these pages for long stretches while studying, so every lesson has to teach the material properly
on its own, and every stated output has to be true.

Each lesson is five Markdown files in `_src/<NN>/`, where `NN` is the two-digit lesson number:

    _src/NN/lesson.md         the tutorial
    _src/NN/p1.md ... p4.md   four practice problems, easy to hard

and one file of questions, `_quiz/NN.toml`, described in `_quiz/AUTHORING.md`.

A build script turns these into styled HTML, and a verifier compiles and runs all the code. Two
lessons are the standard to match in depth, tone, and format. Read all five files of both:

- `_src/06/` (Arrays): an early lesson, before functions exist
- `_src/28/` (Encapsulation): a lesson about writing classes

## Original work only

The site follows the course's topics and order, which are public, and nothing else. Do not copy or
paraphrase course text, examples, or problems, and do not look them up: no course website, no course
tools, no published solutions. Everything here is written from scratch.

- Write **original** practice problems with your own scenarios and names. The course's own problem
  names are listed on its public topic page; do not reuse any of their tasks. For example, the course
  has problems about counting odd array values, summing even values, reversed arrays, Rot-13, tic-tac-toe,
  "last four values", score trackers, restaurant and course getters, magic squares, and Hawaiian words.
  Pick something else that practises the same skill.
- Never name a person who works on the course, and never mention due dates, grading, points, or the
  autograder.

**Top-level variables.** In a snippet, statements at the top level run inside a method of the generated program, so a method in the same snippet cannot see a variable declared there. Pass it as a parameter instead.

## The course, lesson by lesson

Use only Java that the student has already met by the time of your lesson, plus what your lesson
introduces. This is strict: a problem in lesson 5 must not need a loop, and nothing before lesson 10 may
define a method. Cover everything in your lesson's scope line, in your own words and order.

Week 1
- 01 Welcome to CS 124: what a program is, statements run in order, `System.out.println` and `print`, text in quotes, a first look at compile errors (missing semicolon or quote, wrong capitals). No variables.
- 02 Variables and Types: declaring, initializing, assigning; the eight primitive types with emphasis on `int`, `double`, `boolean`, `char`; literals; why a typed language; naming and code style.
- 03 Operations on Variables: comments; assignment runs right to left; arithmetic, integer division, `%`, mixing `int` and `double`; precedence; `+=`, `++`; `!` on a boolean. String `+` only for printing labels.
- 04 Conditional Expressions and Statements: comparison operators, boolean expressions, `=` against `==`, `if`, `if`-`else`, blocks.
- 05 Compound Conditionals: `&&`, `||`, `!`, short-circuiting, `else if` chains and their order, nesting, scope of a variable declared in a block.

Week 2
- 06 Arrays (finished): creating, zero-based indexing, literals, defaults, out of bounds.
- 07 Loops: `while`, `for`, tracing, loop variable scope, off-by-one, infinite loops, choosing a kind of loop.
- 08 Algorithms: algorithm against implementation, designing before coding, linear search, array `.length`, `break`, tracking a best-so-far value.
- 09 Practice with Loops and Algorithms: `continue`, counting and summing over arrays, even and odd with `%`, digits of a number, combining patterns.
- 10 Functions: why, parameters and arguments, calling, `return` and return types, returning against printing, removing debug output. Methods are written without `static` or a class.

Week 3
- 11 Errors and Debugging: compiler errors, runtime errors, wrong answers; reading messages and stack traces; print debugging; `assert` for preconditions; a calm method for finding bugs.
- 12 More About Functions: tracing calls, parameters are copies, array patterns as functions (search, count, sum, compare position by position), overloading, `void`.
- 13 Practice with Functions: the enhanced `for` loop and when it does not fit, writing complete functions on arrays, early return.
- 14 Functions and Algorithms: from a problem statement to an algorithm to a function: worked examples with search, comparing two arrays, building a result array, handling special values.

Week 4
- 15 Strings: literals, `+`, methods and dot notation (`length`, `charAt`, `substring`, `indexOf`, `toUpperCase`, `trim`, `split`, `contains`, `replace`), `equals` against `==`, `new`, parsing numbers from text.
- 16 Algorithms and Strings: casting between primitive types, `char` arithmetic, immutability, loops over characters, building a result string, `toCharArray`, palindromes and similar.
- 17 null: what `null` is, `NullPointerException`, checking before use, order of checks with `&&`, null and empty arrays and strings, more string practice.
- 18 Practice with Strings: one longer problem solved in stages (use a substitution or shift cipher of your own design, not Rot-13), wrap-around with `%`, helper functions, assembling the result.
- 19 Multidimensional Arrays: arrays of arrays, rows and columns, literals, nested loops, non-rectangular arrays, row and column sums, 3D briefly.

Week 5
- 20 Imports and Libraries: packages, `import`, reading documentation, `Random`, `Arrays` (`toString`, `sort`, `copyOf`, `equals`, `fill`), `Math`, a date class, a first look at collections.
- 21 Lists and Type Parameters: `List` and `ArrayList`, `add`, `get`, `set`, `remove`, `size`, boxing and wrapper classes, `==` on boxed values, `List<String>`, declaring with `List`, removing while looping.
- 22 Maps and Sets: `Map` and `HashMap` (`put`, `get`, `containsKey`, `getOrDefault`, `keySet`, `entrySet`), counting with a map, `Set` and `HashSet`, choosing a collection.
- 23 Practice with Collections: collections inside collections, grouping, parsing text into a map of lists or sets, plan before coding.
- 24 Testing and Compilation: writing tests that catch broken versions, choosing cases, `assert` in tests; compile time against run time, bytecode and the JVM; local type inference with `var`.

Week 6
- 25 Introduction to Objects: classes as templates, instances, fields, `new`, dot notation, objects as parameters, default field values, dead code. No methods, constructors or modifiers of your own yet.
- 26 Objects, Continued: instance methods, how a method reads and changes the fields of its own instance, two instances with separate state.
- 27 Constructors: running code at creation, constructor parameters, overloaded constructors, the default constructor and when it disappears. Use names like `setAge` for parameters.
- 28 Encapsulation (finished): `private` and `public`, getters, setters, validation.
- 29 Static: `this` (for fields and for passing the object itself), `static` methods, `static` fields, constants with `static final`, why static code cannot use instance fields.

Week 7
- 30 Data Modeling 1: choosing a class name, state and methods for a small real system (your own game or system, not tic-tac-toe); records.
- 31 Inheritance: `extends`, `super(...)` and `super.method()`, what a subclass can use, `protected`, `Object`, overriding `toString`, `@Override`.
- 32 Polymorphism: a superclass variable holding a subclass instance, which override runs, upcasting, downcasting, `instanceof` with a pattern variable, `ClassCastException`.
- 33 Equality and Object Copying: `equals` against `==`, writing `equals(Object)` properly, copy constructors, shallow against deep copies, what records give you. `hashCode` is lesson 65: mention only that it exists.
- 34 Data Modeling 2: a larger model with several classes that work together (your own system, not office hours), responsibilities, has-a against is-a, arrays or lists of objects.

Week 8
- 35 References: variables hold references, what assignment and parameter passing copy, aliasing, reference equality against `equals`, simplifying needlessly complex code.
- 36 References and Polymorphism: type of the variable against type of the object, what a method receives, arrays of references, shallow copies, generality against capability.
- 37 Catching Exceptions: what an exception is, `try`-`catch`, control flow when one is thrown, catching specific types, several `catch` blocks, retry loops, not swallowing errors.
- 38 Throwing Exceptions: `throw`, when to throw, `IllegalArgumentException` and `IllegalStateException`, checked, unchecked and errors, `throws`, custom exception classes.
- 39 Working with Exceptions: rethrowing, wrapping with a cause, `finally`, patterns (validate input, validate state, collect failures), designing exception types.

Week 9
- 40 Using Interfaces: `abstract` classes, interfaces as what an object can do, an interface as a type, `Comparable` and the meaning of `compareTo`'s result. Raw `Comparable` is fine; generics come in 66 and 68.
- 41 Implementing Interfaces: `implements`, the contract, several interfaces, an interface as an abstraction barrier, using against implementing.
- 42 Practice with Interfaces: implementing `Comparable`, `Iterable` and `Iterator` so an object works in an enhanced `for` loop.
- 43 Anonymous Classes: an object that implements an interface without a named class, capturing effectively final variables, returning one from a method.
- 44 Lambda Expressions: functional interfaces, from anonymous class to lambda, block and expression bodies, passing behavior to a method, counting with a predicate, testing several implementations passed as lambdas.

Week 10
- 45 Agents: Discuss Ideas, Not Implementations: tell a coding agent what should happen and why, say what done looks like, and leave the steps to it.
- 46 Agents: Correct It, Out Loud, Early: say so plainly as soon as you disagree, because a late correction costs more.
- 47 Algorithms and Lists: data structures and algorithm analysis, Big-O and the common categories (constant, logarithmic, linear, linearithmic, quadratic, exponential), an array-backed list with `get`, `set`, `remove`, `add`, the cost of each.
- 48 Linked Lists: nodes joined by references, inner classes, building and walking a chain, `get` by position, `set`, size, cost.
- 49 Lists Review and Performance: adding to and removing from a linked list, first and last positions, array list against linked list for each operation.

Week 11
- 50 Agents: Validate What It Built: find out whether you got what you wanted, and have the agent do much of the checking.
- 51 Agents: Say What You Saw: describe what you saw and what you expected, and let the agent look for the cause.
- 52 Recursion: base case, recursive case, making the problem smaller, call stack tracing, iteration against recursion, `StackOverflowError`, needless repeated work.
- 53 Trees: trees and binary trees, vocabulary, a node class, recursion as the natural way to visit a tree, sum and size, first look at the running time.
- 54 Trees and Recursion: counting nodes that satisfy a condition about their children, searching an unordered tree, analysis of both.

Week 12
- 55 Practice with Tree Recursion: depth, passing extra information down, helper methods, collecting results into a map or list.
- 56 Binary Search Trees: the ordering rule, searching along one path, inserting, balanced against lopsided trees and what that does to the running time.
- 57 Agents: Ask What Would Change: bring your own idea, say why you want it, and ask what would change and what would break before it builds.
- 58 Sorting Algorithms: the sorting problem, checking whether an array is sorted, bubble sort, insertion sort, sorting in place, best and worst cases, sorting `Comparable` values.
- 59 Merge Sort: merging two sorted arrays, recursion on halves, `O(n log n)`, extra memory.

Week 13
- 60 Partitioning and Quicksort: partitioning around a pivot in place, the pivot's final position, quicksort on a range.
- 61 Quicksort Performance and Sorting Review: good and bad pivots, the sorted-input worst case, median of three, comparing all the sorts, stability.
- 62 Agents: Find the Right Level: how much detail to work at, and what to ask when you come back to something the agent built.
- 63 Binary Search: halving a sorted range, `O(log n)`, iterative and recursive versions, off-by-one errors, when sorting first is worth it.
- 64 Implementing a Map: a hash table as an array of linked lists, buckets, `put`, `get`, replacing a value, load and performance.

Weeks 15 and 16
- 65 Hashing: what a hash function is, `hashCode`, the contract with `equals`, collisions, uses such as checking downloads and fingerprinting content. (The course teaches this after 64, which introduces buckets with a ready-made `hashCode`.)
- 66 Using Generics: type parameters on your own classes, one or several, making an earlier class generic, type erasure in brief.
- 67 Agents: Take Responsibility: the agent acts in your name, so what it builds is yours to answer for.
- 68 More Generics: parameterized interfaces such as `Comparable<T>`, why generic arrays are a problem, bounded type parameters, reading generics in documentation.
- 69 Streams: map, filter, reduce; building a pipeline from a collection; `collect` and `toList`; streams against loops; laziness and single use.
- 70 Agents: Keep Learning: stay curious about what it builds, and have it teach you.

When a topic continues over several lessons, do not repeat the same explanation. The later lesson can
open with two or three sentences of recap.

## lesson.md: the tutorial

```
---
summary: One sentence (15-30 words) saying what the lesson teaches. Shown under the title and on the index.
---

## The first section's heading
...
```

No `#` title (the page adds it). Use `##` for main sections and `###` for subsections. The `##`
headings become the page's sidebar, so keep them short (two to six words) and aim for five to nine. The
last section must be `## Recap`.

1. Open with the problem this topic solves, concretely. No "In this lesson we will...".
2. Build up one idea per section. Introduce a term in **bold** the first time and define it in that
   sentence. Follow each idea with a short, complete code example, and say in plain words what the code
   does and why the output is what it is.
3. Call out the mistakes people really make, either inline or in a `!!! warning` box, and show what goes
   wrong.
4. End with `## Recap`: a bullet list of the facts worth remembering.

Length: 1,200 to 2,400 words of prose (code not counted). The verifier rejects anything under 900.

Writing style: plain, direct, second person ("you"). Short paragraphs. Say the specific thing; cut
filler, hype, and rhetorical questions. Prefer one well-chosen example to three similar ones. Use a table
to compare things along the same dimensions. Use a ` ```text ` block for diagrams (memory, linked nodes,
trees). No emoji, no em dashes. When you mention a person in an example, use a name or "they".

Java style follows the course: two-space indent, `camelCase` methods and variables, `PascalCase` classes,
braces on every `if`, `else` and loop body, one statement per line, spaces around operators, `private`
fields, no unused variables.

### Code blocks

The site runs **snippets**: statements, methods and classes with nothing around them, exactly like the
course's own code boxes. Do not wrap examples in `public class Main`, except where a lesson is about that.
In a snippet, methods are written without `static` (before lesson 29) and `public` is optional on them.

| Fence | Use it for | What the verifier does |
| --- | --- | --- |
| ` ```java ` | Java that compiles on its own | Compiles and runs it. If it prints anything, an ` ```output ` block must follow |
| ` ```java ` then ` ```output ` | Code and what it prints | Requires the output to match exactly |
| ` ```java bad ` | Code that must **not** compile | Checks that it is rejected; shown with a "Won't compile" badge |
| ` ```java throws ` | Code that ends with an uncaught exception | Checks that it does; an ` ```output ` block shows what was printed before |
| ` ```java part ` | A fragment that needs code shown elsewhere | Not checked, no Run button. At most a few per lesson |
| ` ```text ` | Diagrams and error messages | Nothing |

The imports must be written out in lesson code (`import java.util.List;`) from lesson 20 on. Readers can
edit and run every block, so prefer complete ones. The Java version is 21. Output must not vary between
runs: no unseeded `Random`, no current time, no printed object addresses, no order of a `HashMap` or
`HashSet` that you did not fix by sorting or by using `TreeMap`.

Callout boxes (the body is indented four spaces):

```
!!! warning "Common mistake: short title"
    Body text.
```

Types: `note`, `tip`, `warning`, `danger`. Use a few per lesson, not one per section.

## p1.md ... p4.md: the problems

Four problems per lesson, easy to hard (typically easy, medium, medium, hard). Each must need something
the tutorial just taught. Give each a concrete task or a small scenario. The student solves them in VS Code,
in a file generated from your `## Starter` with the examples already wired up.

Use exactly these `##` headings (bold text or `###` inside a section if you need structure):

````
---
title: Seat Lookup             # becomes the file name, so letters, digits and spaces only
difficulty: easy               # easy | medium | hard
kind: function                 # function | snippet | concept
---

## Problem
What to write, including what happens in edge cases.

## Input
The meaning of each parameter or variable (bullets).

## Expected output
The meaning of the result.

## Example 1
```input
...
```
```output
...
```
One or two sentences on why this output is right.

## Example 2
(same three parts; an edge case that Example 1 does not show)

## Constraints
- Bullets: ranges, what is guaranteed, what is forbidden.

## Hint
A nudge that does not give the code away.

## Starter
```java
(what the student's file starts with)
```

## Solution
```java
(complete code)
```
A short explanation of the approach and of anything subtle.

## Driver
(kind: function only; never shown on the page)
```java
(statements that produce the examples' output)
```
````

**kind: function** (lesson 10 onward): the student writes methods or classes.

- `## Starter`: the method signatures with a placeholder `return`, or the class skeleton. Include any
  ready-made class the student needs. It must compile together with the driver and give a wrong answer. If
  the task is to repair code that does not compile, add `starter_broken: true` to the front matter.
- `## Solution`: everything the starter has, finished.
- `## Driver`: statements that do exactly what Example 1's `input` shows and print exactly its output, then
  `System.out.println("===");`, then the same for Example 2. Put each example in its own `{ }`. Helper
  methods may be defined in it too.
- Imports go in the starter and the solution (and in the driver if only it needs them).

**kind: snippet** (lessons before 10): the student writes statements.

- Each example's `input` block declares variables, one `type name = value;` per line, the same variables in
  both examples. The student's code uses them. There is no `## Driver`.
- If nothing is given (print this exact text), leave out `## Example 2` and the `input` block of Example 1.
- `## Starter` can be a comment, or a line or two to begin with.

**kind: concept**: for questions answered by reasoning (trace this code, find the flaw in this request).
Adapt what input and output mean, and make `## Solution` a written walk-through. No `## Starter`. If the
answer is something code can print, add a `## Driver` that prints it, so that it is checked. Use this kind
sparingly outside the agent lessons.

## The agent lessons

Lessons 45, 46, 50, 51, 57, 62, 67 and 70 are about working with an AI coding agent. Teach the principle
named in the title as a practical skill, with worked examples: a weak request and a better one, what each
leads to, and how to tell. Stay concrete and tool-neutral ("your agent"), and avoid claims about products,
people, prices, or statistics. Show requests and replies in ` ```text ` blocks. At least two of the four
problems should be `concept` problems with a clearly best answer; the others can be Java that supports the
skill, such as writing the check that catches a wrong result or repairing code an agent produced.

## Verifying

From the site folder:

    .venv/bin/python build.py verify 7 8

It prints `PASS` or `FAIL` with reasons. When an example's stated output disagrees with what the program
prints, work out which one is right before changing either.

Passing is necessary, not sufficient. Reread each lesson as the student would and check that the tutorial
covers its whole scope line, nothing is used before it is taught, each explanation matches its example, and
the hard problem is harder than the easy one.

## Boundaries

Only create or edit files for the lessons you were assigned. Do not edit the scripts, `assets/`, the guides,
or any other lesson, and do not run `build.py` without `verify <your numbers>`: other writers are working in
this folder at the same time. If you think a script has a bug, describe it in your final report.
