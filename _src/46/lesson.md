---
summary: When you disagree with what a coding agent is doing, say so plainly and at once, because everything built on a mistake has to be redone.
---

## The cost of saying nothing

You ask your agent to add a history screen to your study timer. Before writing anything, it says:

```text
I'll store each session's length in whole hours, then build the daily
and weekly totals on top of that.
```

Your sessions are 25 minutes long. In whole hours, every one of them is 0. You notice this, or half notice it, and think: maybe it has a plan. Or: I will fix it afterwards. Or: it is in the middle of working and I should not interrupt.

Each of those thoughts feels reasonable. Each one ends the same way. The storage, the daily total, the weekly total, the screen and the tests all get built around whole hours, and then you have to say the thing you could have said in one line at the start.

A coding agent works from what you tell it and what it can read. It does not see you frown. If you keep your disagreement to yourself, then as far as the agent knows, you agree. And it works fast: in the few minutes you spend wondering whether to mention something, it can write several files on top of the misunderstanding.

## Say it when you see it

The moment to speak is the moment you notice. You do not need a full argument or a fix. Two things are enough: what you think is wrong, and why.

```text
Stop: whole hours won't work. My sessions are about 25 minutes, so each
one would be stored as 0. I need at least minutes.
```

This takes a few seconds to write. The agent now has a fact it did not have, about how you use the program, and it can change course before a single line depends on the wrong choice.

Disagreeing is not the same as taking over. The reply above does not say which type to use, which method to change or how to convert. It states what is wrong and what has to be true, and leaves the repair to the agent. If every correction turns into a list of steps, you are back to dictating.

Good moments to check are built into the way an agent works:

- when it describes a **plan**, before any code exists
- when it **states an assumption**, such as "I'll assume names are unique"
- when it **asks a question** and offers a default you do not like
- while you watch it **edit**, and a change surprises you
- when it **reports** what it did

The earlier in that list you catch something, the less there is to undo. Half a minute spent skimming a plan is some of the most useful time you can spend.

## Why late costs more

Code is built on other code. A decision made early sits underneath everything written after it.

```text
  store sessions in whole hours        <- the wrong decision
      |
      +-- add up one day
      |       |
      |       +-- add up one week
      |       +-- "daily goal met?" message
      |
      +-- save and load the history file
      +-- tests that expect whole hours
```

Correct the top line early and one decision changes. Correct it at the bottom and every box below has to be found and checked, and the history file you already saved is in the wrong format too.

Late corrections also tend to get patched instead of fixed. The agent, or you, bends the code around the mistake, and the mistake stays inside:

```java
int storedHours(int minutes) {
  return minutes / 60;
}

int shownMinutes(int hours) {
  if (hours == 0) {
    return 25;
  }
  return hours * 60;
}

System.out.println(shownMinutes(storedHours(25)));
System.out.println(shownMinutes(storedHours(10)));
System.out.println(shownMinutes(storedHours(90)));
```

```output
25
25
60
```

The patch makes a 25 minute session look right, which is the only case anyone tried. A 10 minute session is now reported as 25, and 90 minutes as 60. The information was thrown away when the value was stored, and nothing later can bring it back.

!!! warning "Common mistake: let it finish first"
    Waiting until the agent is done does not make the correction cheaper. Everything it writes in the meantime is more to change. If you can interrupt, interrupt.

Suppose you catch the hours decision only after a week of using the timer. The correction now has two parts: the code, and the history already saved in hours. Say both, because the agent may fix the first and never think about the second:

```text
Sessions must be kept in minutes. I also have a week of history saved in
hours, and those numbers are wrong. Tell me what can be recovered from it
before you change the file.
```

Here the honest answer is that the minutes are gone. It is better to hear that than to find a history screen full of made-up numbers.

## Say what is wrong, plainly

Many people soften a disagreement until it no longer says anything.

```text
Hmm, interesting. Are hours maybe a bit coarse? Up to you though.
```

The agent can read this as a small doubt that it may overrule. It might answer "Hours keep the display tidy" and carry on. Compare:

```text
No, don't use hours. Sessions are about 25 minutes and must be kept to
the minute.
```

The second one is not rude. It is clear. It says what is wrong, what is required, and leaves nothing to interpret. You can be friendly and plain at the same time.

| Weak | Plain |
| --- | --- |
| Not sure about that... | That is wrong: a member can sign up for two events. |
| Can you double check the totals? | The total is wrong. It should not include refunds twice. |
| Maybe think about the names? | Treat "ana" and "Ana" as the same person. |
| This isn't quite what I meant. | I meant the weekly total, not the daily one. |

Notice that every plain version gives a **fact** the agent can act on. "No, that's wrong" alone is honest but leaves it guessing which part you mean.

## When it was your mistake

Sometimes the agent did exactly what you asked, and reading its work shows you that you asked for the wrong thing. Say that too, just as quickly.

```text
I asked for the list sorted by name, but now that I see it, I need
sign-up order: that decides who gets the last places. Please keep the
order people signed up in.
```

There is nothing to defend. Requests are often unclear until you see a result. What would be costly is keeping the sorted list because changing your mind feels awkward, and then building the waiting list on top of it.

## Check what was built on it

A correction fixes the thing you named. Other parts may still carry the old idea. After correcting, ask the agent to look for them:

```text
We changed sessions from hours to minutes. List every place that assumed
hours, including saved files and tests, and update them.
```

Then check the list against what you know. The same idea often appears twice, written in two different ways. Here a club limits each event to 3 people, and the number was repeated instead of named:

```java
boolean isFull(int signedUp) {
  return signedUp >= 3;
}

int placesLeft(int signedUp) {
  return 5 - signedUp;
}

System.out.println(isFull(3));
System.out.println(placesLeft(3));
```

```output
true
2
```

The event is full and has 2 places left. Someone corrected the limit from 5 to 3 in one method and not the other. A single constant, such as `static final int LIMIT = 3;` in a class, leaves only one place to change.

## When you are not sure

You may suspect something is wrong without knowing. Raise it anyway, and say how sure you are. A question costs little:

```text
I might be wrong, but if two people are both named Sam, won't removing
one remove the other? Check that before going on.
```

You are a beginner in Java and the agent writes fluent code, which makes it tempting to assume it must be right. But you know things it does not: how your club works, how long your sessions are, who reads the output. When the doubt is about those, you are the expert.

If the agent answers that your worry does not apply, ask it to show you with an example you can run. Then either you learn something or it finds the problem. Both outcomes are worth the one message it took to ask.

## Recap

- Say you disagree as soon as you notice. Silence reads as agreement.
- Read plans and stated assumptions, where a correction is cheapest.
- Disagreeing means saying what is wrong and what must be true, not dictating the steps.
- Everything built on a wrong decision has to be found and redone, so late costs more.
- Say what is wrong and what is required, in plain words.
- If your own request was the mistake, say that just as quickly.
- After a correction, ask what else was built on the old idea, and check it.
- A doubt is worth raising. State it, and say how sure you are.
