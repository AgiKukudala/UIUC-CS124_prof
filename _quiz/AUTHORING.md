# Writing the questions for the CS 124 study site

One student is learning Java from these lessons. While reading, they answer questions in the page:
multiple choice after every section, a couple of typed answers, and short coding exercises that compile
in the browser. Days later the same questions come back in mixed review rounds. The four problems at the
end of each lesson (`_src/NN/p1.md` to `p4.md`) are separate and are solved in VS Code. Do not duplicate
those.

**The multiple-choice questions are the most important part of this site.** The student asked for "the
perfect ones". A lesson with 11 excellent questions beats one with 16 decent ones.

You write one file per lesson: `_quiz/NN.toml`, where `NN` matches `_src/NN/`.

Read these two finished files first. They are the standard to match, in tone and in depth:

- `_quiz/06.toml` (Arrays: an early lesson, before functions, so exercises are snippets)
- `_quiz/28.toml` (Encapsulation: a lesson about classes)

## What each lesson needs

| Part | How many | Where it appears |
| --- | --- | --- |
| `[[mcq]]` with `after` | 7 to 10 | In the reading, right after the named heading's text |
| `[[mcq]]` with `recall = true` | 4 or 5 | In the drill at the end of the tutorial |
| `[[type]]` | 1 or 2 | In the reading: a short typed answer |
| `[[code]]` | 2 (3 if the lesson is code-heavy, 1 is acceptable in an agent lesson) | In the reading: a short exercise with an editor |

Every `##` section except the first and `Recap` needs at least one question after it. Give the sections
that carry the hard ideas two or three. Put the easier question first.

`after` must be the exact heading text, including backticks. It can be a `###` heading. The question appears
just before the next heading, so it may use only what has been taught **up to that point**. Do not rely on
later sections or later lessons. The order of lessons is in `_src/AUTHORING.md`.

## What makes a question good

1. **It tests understanding, not memory of a sentence.** Ask what code prints, which line is
   wrong, which fix works, which declaration fits a need, what happens if one thing changes. At
   most a third may ask for a definition or a fact, and even those should be put as a situation.
   If the answer can be found by matching words with a sentence in the text, rewrite it.
2. **Every wrong option is a real mistake.** Decide first what students get wrong about this
   idea: off by one, thinking a copy is made, `=` for `==`, integer division, `==` on strings,
   forgetting the null check. Each wrong option is the answer you get
   by making one of those mistakes. If you cannot name the mistake behind an option, replace
   it. No jokes, no obviously silly options, no "all/none of the above".
3. **Each `why` teaches.** For a wrong option, name the mistake and say what is true instead,
   in one to three short sentences. For the right option, explain the mechanism. Never start
   with "Correct", "Right", "Incorrect" or "No,". The student reads the `why` of the option
   they picked and the `why` of the right one, so each must make sense by itself.
4. **Exactly one answer is defensible.** Assume Java 21. Check each wrong option by asking "could a
   careful expert argue for this?". Never ask what something prints if it can vary between runs, such
   as the order of a `HashMap`.
5. **The answer cannot be guessed from its shape.** Keep all options about the same length and
   the same grammar. The right one must not usually be the longest or the most carefully
   qualified. The checker enforces this, because it is the most common flaw. Trim the right
   option and move the explanation to its `why`; or make the wrong options as specific.
6. **It stands alone.** Questions come back days later without the lesson around them. Show all
   the code needed. Never write "the example above", "in this lesson", or "the previous
   question".
7. **No repeats.** Two questions in a lesson never test the same thing in the same way. Recall
   questions revisit the lesson's most important ideas from a new side: different code, the
   question turned around, or two ideas combined. Do not reuse the lesson's own examples or
   numbers; write new code.
8. **It is short.** One idea per question. Code of 12 lines or fewer where possible, never more
   than 22. Two-space indent, `camelCase` names, braces on every body.

Write plainly, in second person. No emoji, no em dashes, no hype.

Aim for at least half the questions in a Java lesson to show code.

## Format: TOML

Always use triple single quotes `'''...'''` for text. Inside them nothing is escaped, so Java code and
apostrophes can be written as they are. Text is Markdown: use backticks around code.

### Multiple choice

```toml
[[mcq]]
id = "integer-average"            # kebab-case, unique in the file; never change it later
after = "Dividing whole numbers"  # OR recall = true, never both
ask = '''What does this print?'''
code = '''
int total = 7;
System.out.println(total / 2);
'''
verify = "output"
right = ['''`3`''', '''why it is right''']
wrong = [
  ['''`3.5`''', '''why someone picks it, and what is true'''],
  ['''`4`''', '''...'''],
  ['''`1`''', '''...'''],
]
```

Always three wrong options (two only if a third would be silly). The page shuffles them. An option that
spans several lines is shown as a block, so write multi-line output as plain lines without backticks.

### `code` and `verify`

`code` is shown as is. Write snippets: statements, methods and classes with nothing around them. You may
leave out imports from `java.util`, `java.util.function` and `java.util.stream`. Every Java `code` needs a
`verify`, and the checker then proves the answer:

| `verify` | What the checker does |
| --- | --- |
| `"output"` | Runs it. The right option, without backticks, must be exactly what it prints. If the right option is a sentence instead, give the real output in `prints = '''...'''`. |
| `"fill"` | The code contains `____`. Each option is put in the blank. The right one must compile and print `prints`; every wrong one must fail to compile or print something else. Excellent for "which line completes this". |
| `"compiles"` | It must compile. |
| `"error"` | It must **not** compile. Add `error_line = 4` (line of the shown code) to prove which line is at fault, or `error_has = '''text'''` for part of the message. |
| `"throws"` | Running it must end with an uncaught exception. Give its class: `throws = "NullPointerException"`. Add `prints` to prove what appears before it. |
| `"none"` | Not checked. Only when code cannot be checked, or for a rewrite question. Avoid it. |

Prefer `output`, `fill`, `error` and `throws`: they make a wrong answer key impossible. For anything that is
not Java (a tree drawing, a request to an agent), set `lang = "text"` and leave out `verify`. Statements in a
snippet may throw checked exceptions freely, so to show that an unhandled one is rejected, put the code in a
method without a `throws` clause.

### Typed answer

```toml
[[type]]
id = "count-from-zero"
after = "Using an index"
ask = '''Fill in the condition so that the loop visits every element.'''
code = '''...'''
verify = "fill"          # or "output": the student types what the program prints
prints = "0"
answers = ["i < a.length", "a.length > i"]  # every answer that should be accepted; spacing is ignored
why = '''...'''
```

Use these for things worth producing from memory: a declaration, an operator, a method name, a printed
result. The answer must be short and unambiguous. List every reasonable variant.

### Coding exercise

Two to ten lines for the student to write, five minutes at most. It practises the idea the section just
taught, in a small concrete situation. Give them the surrounding pieces ready made (`given`: helper methods,
a node class, an interface) so they write only the part that matters. Good shapes: finish a method, write one
method of a given class, fix a bug that a test exposes, add the missing case.

```toml
[[code]]
id = "clamp-value"
after = "Returning a value"
title = "Keep it in range"         # short, about the task
kind = "function"                  # function | snippet
prompt = '''What to write, and exactly what it must do in edge cases.'''
given = '''...'''                  # optional, read-only code the student can use
starter = '''...'''                # what the editor starts with; must compile and must fail a test
solution = '''...'''               # what the finished editor content looks like
hint = '''A nudge, not the code.'''
takeaway = '''One sentence to remember, shown after they pass.'''
[[code.tests]]
run = '''System.out.println(clamp(12, 0, 10));'''
expect = "10"
```

- `kind = "function"` (lesson 10 onward): the student's code defines methods or classes. Each test's `run` is
  statements that print something. Two to five tests, including an edge case. Tests are shown to the student,
  so keep them readable.
- `kind = "snippet"` (before lesson 10, or for a few statements later): the student writes statements. A test
  puts `before` (declarations the student's code uses) in front of them and `after` (statements that print the
  result) behind them; either can be left out.
- Test-writing exercises: give a test `with = '''...'''`, extra declarations that exist only in that test, such
  as one broken version of a method. The student writes `void testMax()` with asserts, and `run` reports whether
  it caught that version: `try { testMax(); System.out.println("missed"); } catch (AssertionError e) {
  System.out.println("caught"); }`. Include a correct version that must not be flagged.
- If the starter cannot compile yet (the task is to declare something, or to fix a compile error), add
  `starter_broken = true`.
- `java.util`, `java.util.function` and `java.util.stream` are already imported. Assertions are on.
- Do not reuse the task of any of the four problems in `_src/NN/p1.md` to `p4.md`.

## Check your work

From the site folder:

    .venv/bin/python quiz.py check 7 8

Fix everything it reports. If the checker disagrees with your answer key, find out which is really right
before changing either one. `PASS` is the minimum. Then run `.venv/bin/python quiz.py dump 7`, reread every
question as the student would, and ask:

- Would someone who only skimmed get this right? If so, make it ask for more.
- Is each wrong option something a real student would pick?
- Is there any reading of the question where another option is also right?
- Does each `why` say something true and specific?

Replace the weakest two questions in each lesson.

## Boundaries

Only create files for your own lessons. Do not edit any other file: others are working in this folder at the
same time. If you think the checker has a bug, say so in your final report.
