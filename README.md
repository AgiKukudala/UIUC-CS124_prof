# CS 124 Study Guide and Proficiency Exam Practice (UIUC)

**[Open the study site](https://agikukudala.github.io/UIUC-CS124_prof/)** · **[Proficiency exam guide](https://agikukudala.github.io/UIUC-CS124_prof/proficiency-exam.html)**

An interactive way to learn Java that follows every topic in CS 124 at the University of Illinois, and a way to prepare for the CS 124 proficiency exam (the prof exam or prof test). You read a short lesson, answer questions as you go, write code that runs right on the page, and see the material again later so it sticks.

![A question inside a lesson, with an explanation of the wrong answer](docs/question.png)

## What's inside

| | |
| --- | --- |
| **70 lessons** | One for each lesson of the Fall 2026 course, in the same order |
| **965 multiple-choice questions** | Placed inside the readings, with an explanation for every option, right or wrong |
| **145 coding exercises** | Compiled and tested on the page when you run the site on a Mac |
| **280 practice problems** | Four per lesson, from easy to hard, to solve in VS Code or on paper |
| **Spaced review** | Missed questions return at the end of the lesson, and the rest come back after 1, 3, 7, 16 and 35 days |

## Topics

| Week | Topics |
| --- | --- |
| 1 | First program, variables and types, arithmetic, conditionals |
| 2 | Arrays, loops, first algorithms, functions |
| 3 | Debugging, more about functions, algorithms on arrays |
| 4 | Strings, `null`, multidimensional arrays |
| 5 | Libraries, lists, maps and sets, testing, compilation |
| 6 | Objects, constructors, encapsulation, `static` |
| 7 | Data modeling, inheritance, polymorphism, equality and copying |
| 8 | References, catching and throwing exceptions |
| 9 | Interfaces, anonymous classes, lambda expressions |
| 10 | Big-O, array lists, linked lists |
| 11 | Recursion, trees |
| 12 | Tree recursion, binary search trees, insertion sort, merge sort |
| 13 | Quicksort, binary search, implementing a map |
| 15 | Hashing, generics, streams |
| 10 to 16 | Eight lessons on working with coding agents |

Week 14 is fall break.

## Taking the proficiency exam?

The [proficiency exam guide](https://agikukudala.github.io/UIUC-CS124_prof/proficiency-exam.html) covers the dates and format, matches the course's published topic list to lessons, and has practice questions. These are not real exam questions.

Going on to CS 128? There is a [study site for that](https://github.com/AgiKukudala/UIUC-CS128_prof) too.

## Get started

**In your browser:** open the [study site](https://agikukudala.github.io/UIUC-CS124_prof/). The lessons and questions work on any computer or phone, but code won't run there.

**On your Mac, with the compiler:** you need Python 3 and a Java development kit (JDK), version 21 or newer. If you have [Homebrew](https://brew.sh), `brew install openjdk` installs one.

```bash
git clone https://github.com/AgiKukudala/UIUC-CS124_prof.git
cd UIUC-CS124_prof
python3 server.py --open
```

You can also double-click **Start CS124 Site.command**. Keep its window open while you study.

**To skip that step**, let your Mac keep the site running. It starts when you log in, and the site is always at http://127.0.0.1:8124/:

```bash
python3 server.py --autostart on     # to undo: --autostart off
```

## How a lesson works

1. **Read and answer.** Short checks appear between sections.
2. **Write code on the page.** When a test fails, the site explains what went wrong and points to the line.
3. **Do the drill.** It mixes new questions with the ones you missed.
4. **Solve the four problems.** For the coding ones, **Open in VS Code** creates a starter file, and **Check my file** runs it against the examples.

![A coding exercise with a failing test and an explanation](docs/exercise.png)

## Your progress

Everything you do stays on your computer. The web version keeps your progress in that browser. When you run the site yourself, answers and exercise code are saved in `progress.json`, and your VS Code files in `my-problems/`. Git ignores both. Copy them to back up or move your work.

## How the compiler works

Your code is compiled by your own Mac's `javac`, following the rules of Java 21, and runs with assertions on. You can type statements, methods and classes on their own, without a `main` method. The site puts a program around them and reports errors with your line numbers.

The site is only reachable from your computer. Each program runs in a sandbox with no network access. It can write only to a temporary folder and is stopped after six seconds.

## Contributing

Fixes and better questions are welcome. Lessons are in `_src/` and questions in `_quiz/`, and each folder has an `AUTHORING.md` that explains the format. The exam guide is `_src/proficiency-exam.md`. You need Python 3.11 or newer:

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt

.venv/bin/python build.py              # rebuild every page
.venv/bin/python quiz.py check 6       # compile and check a lesson's questions
.venv/bin/python build.py verify 6     # compile and check its code and problems
```

Please contribute only work you wrote yourself. Don't add text, problems or solutions from the course.

The code editor is [CodeMirror](https://codemirror.net). To rebuild it, run `npm install && npm run build` in `_editor/`.

## Disclaimer

This is an unofficial student project. It is not affiliated with or endorsed by the University of Illinois or the CS 124 staff. Lessons follow the course's published topics and order, but the explanations, questions and problems were written for this site. It contains no course homework, quizzes or solutions. Use it to study, and follow your course's academic integrity rules for graded work.

## License

[MIT](LICENSE). The fonts and the bundled editor keep their own licenses, listed in `assets/fonts/LICENSES.txt` and `assets/editor-LICENSES.txt`.
