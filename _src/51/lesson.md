---
summary: When something goes wrong, report what you did, what you saw and what you expected, and let the agent look for the cause.
---

## "It doesn't work"

You try the recipe scaler your agent built, something is off, and you type:

```text
The scaler doesn't work. Fix it.
```

The agent now has to guess what you did, which part misbehaved and what "work" means to you. It may try the case it tried before, find that it is fine, and say so. Or it may change something that was never broken.

You have information it lacks: you were there. You know what you typed, what appeared on the screen and what you thought would appear. That is the most useful thing you can send, and it costs a minute.

It helps to notice the moment a problem appears, while the details are fresh. Before you close the program or try again, note what is on the screen and the last few things you did. Ten minutes later you may remember that something went wrong and not what it was, and a fault that you cannot make happen again is far harder for anyone to find.

## Guesses send it astray

The next temptation is to explain the problem.

```text
The scaler is broken, I think your division is wrong. Use double.
```

This sounds helpful and is often harmful. It states a **cause** that you have not checked, and it replaces what you observed with what you concluded. The agent may take your word for it, change the division, and report that it is fixed. If the real trouble was that the servings box is read as text and only its first character is used, the fault is still there, and now the code has a change it did not need.

An **observation** is something you saw or did. A **conclusion** is what you worked out from it. "The total shows 0" is an observation. "The loop is not running" is a conclusion. Report observations. The agent can draw conclusions from them, and it can read all of the code while doing so.

| Conclusion | Observation |
| --- | --- |
| The saving is broken | I added a name, closed the program, reopened it, and the name was gone |
| The timer lags | A 1 minute timer took 1 minute 20 seconds by my phone |
| It can't handle big lists | With 3 names it is fine; with 12 it shows only 10 |
| Your rounding is off | 1 egg doubled shows 1, and I expected 2 |

## Did, saw, expected

A good report has three parts:

```text
I did:       set servings to 12 on the pancake recipe (written for 4)
             and pressed Scale.
I saw:       eggs: 2
I expected:  eggs: 6, since the recipe has 2 eggs for 4.
```

**What you did** lets the agent repeat it. Include the steps before the failure, even ones that seem unimportant: which file you opened, whether you had already scaled once, whether you restarted.

Give the steps in the order you took them, starting with the first thing you did. A step you consider background, such as removing a name a moment earlier, is often the one that sets the failure up.

**What you saw** is the fact to be explained.

**What you expected** shows why that is a problem. Without it, "eggs: 2" looks like a perfectly good line of output. Sometimes writing the expected value is where you discover that the program is right and you were wrong, which is worth finding out early too.

## Copy, don't retype

Where there is text, paste it exactly. A summary drops the details that matter.

```text
Retyped:   it crashed with some number error

Pasted:    Exception in thread "main" java.lang.NumberFormatException:
           For input string: "4 "
```

The pasted version says which exception it was and shows the string that could not be parsed, including a space at the end. That space is very likely the whole story, and no summary from memory would have kept it. Paste the full message and stack trace, not only the first words. The same goes for output: copy the lines themselves.

## Narrow it down

A report gets much stronger when you can say exactly which input fails. Try a few things and note what changes.

Say a method that totals your expense lines crashes on a long file. You do not have to send all of it. You can find the line:

```java
int amountOf(String line) {
  return Integer.parseInt(line.split(":")[1]);
}

String[] lines = {"food:12", "bus:3", "books: 30", "fun:8"};
for (String line : lines) {
  try {
    amountOf(line);
  } catch (NumberFormatException e) {
    System.out.println("fails on [" + line + "]");
  }
}
```

```output
fails on [books: 30]
```

Now the report is one line long: the total crashes on `books: 30`, with a space after the colon, while `food:12` is fine. A failing case next to a working case that is almost the same points straight at the difference.

The brackets in the output are a useful habit. They make spaces at the ends of a string visible.

To narrow down, remove half the input and see whether it still fails, then repeat with the half that does. Narrowing is worth doing even when you do not know any more Java than you did an hour ago, since it only needs you to try things and watch. Also note whether it happens every time, only the first time, or only after some other action. You can ask the agent to do this narrowing for you: give it the big failing case and ask for the smallest one.

!!! warning "Common mistake: fixing the case away"
    If you delete the awkward line so the program runs, the fault is still there for the next person who types a space. Keep the failing input and report it.

## Share a hunch, labeled

You may well have an idea about the cause, and it can help. Keep it apart from what you saw and call it what it is.

```text
I did:       typed "4 " as the number of servings and pressed Scale.
I saw:       NumberFormatException: For input string: "4 "
I expected:  the recipe scaled for 4.
A guess:     the space at the end might matter. I have not tested it.
```

The agent can now check your idea first and still knows what to fall back on if it is wrong.

## Rewrite a vague report

Most first drafts are vague, and that is fine as long as you do not send them. Improve one by asking yourself a question at a time. Start here:

```text
The sign-up thing is acting weird.
```

**What did I do?** I added some names and removed one.

```text
I removed a name and the sign-up thing acted weird.
```

**Which names, and what did I see?** Run it again and write it down.

```text
The event has 3 places. I added Ana, Ben and Cy, then Dee, who went on
the waiting list. I removed Ben. The list shows Ana, Cy and 1 free
place, and Dee is still waiting.
```

**What did I expect?**

```text
I expected Dee to move into Ben's place.
```

The last two blocks together are a complete report. It has no technical words and no idea about the cause, and it needs neither. Anyone could follow it and watch the same thing happen.

Writing it this way sometimes changes what you think the problem is. You may have started out believing that removing was broken, and find that removing works perfectly and only the waiting list is forgotten. Had you sent the first draft, or your first conclusion, the agent would have gone looking in the wrong place.

## Ask for the cause first

With a good report sent, let the agent investigate. Ask it to explain what is happening before it changes anything:

```text
Reproduce this and tell me the cause before you fix it.
```

**Reproducing** means making the failure happen again on purpose. An agent that has seen the failure can show that its change removes it. One that only imagined the failure can only hope. After the fix, repeat your own steps and compare with what you expected. If you still see the problem, report what you see now, in the same three parts. If it is gone, ask for the failing case to be kept as a test, so that the same fault cannot return without anyone noticing.

It is fine to say how urgent or annoying the problem is, but that is no substitute for the three parts. A calm report with real values gets further than a frustrated one without them.

## Recap

- Say what you did, what you saw and what you expected.
- Report observations, not conclusions about the code.
- Paste error messages and output exactly.
- Narrow the failure to the smallest input you can, next to one that works.
- Offer a hunch if you have one, clearly marked as a guess.
- Rewrite a vague report by asking what you did, what appeared and what you wanted.
- Ask for the cause before the fix, then repeat your steps to confirm it.
