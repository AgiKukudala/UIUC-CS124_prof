---
summary: Before your agent builds a change, say what you want and why, then ask what it would change and what could stop working.
---

## A small idea, a big change

You have been building a workout log with your agent. Each entry has a name and a length in minutes, and the program can add entries, list them, total the week and save them to a file. One evening you think of an improvement: entries should store seconds, because your sprint drills are shorter than a minute.

It sounds like a tiny change, so you type this:

```text
Store workout lengths in seconds instead of minutes.
```

The agent does exactly that. The weekly total now says you trained for 5,400 minutes. The entries you saved last month are read as seconds, so an hour of cycling has become one minute. A chart you liked is sixty times too tall. None of these places was mentioned in your request, and each of them depended on the word "minutes".

The idea was good. The trouble is that you only learned its size after it was built. This lesson is about finding out before: you bring the idea, explain why you want it, and ask what would change and what would break. Then you decide.

## Bring the idea and the reason

A request that carries only the change leaves your agent with nothing to weigh. A request that carries the reason lets it suggest a cheaper way to get what you actually want. Compare these two.

```text
Weak:   Store workout lengths in seconds instead of minutes.
```

```text
Better: My sprint drills last 20 to 40 seconds, and right now they all
        show as 0 or 1 minute. I want the log to record them accurately.
        I was thinking of storing every length in seconds.
```

The second version has three parts: the **problem** you noticed, the **outcome** you want, and your **idea** for getting there. Keeping the idea matters. You are the one who uses the log, so your idea often holds knowledge that your agent does not have. Keeping it separate from the problem matters just as much, because it shows which part is a requirement and which part is a guess.

With only the weak request, the agent has to assume that seconds everywhere is the goal. With the better one, it can answer: keep minutes for ordinary entries and add an optional seconds field for drills. That might touch two places instead of nine.

## Ask before it builds

Add a clear stop to the end of the request. You want an answer, not a change.

```text
Before you edit anything: what would have to change to do this, what
might stop working, and is there a smaller way to get the same result?
Don't change any files yet.
```

Each part of that message does a job:

| What you ask | What it gets you |
| --- | --- |
| What would have to change | The size of the work, as a list of places |
| What might stop working | The things that rely on how the program behaves now |
| Is there a smaller way | Alternatives you had not thought of |
| Don't change any files yet | A chance to say no while saying no is free |

A reply to that might look like this:

```text
Changes: the entry class, the add screen, the weekly total, the chart,
and the file reader and writer.
Risk: your saved file holds bare numbers. After the change, old numbers
would be read as seconds unless the file is converted.
Smaller option: store seconds only for drills, and leave the rest alone.
```

Now you can see the price of the idea. The risk line is worth the whole exchange, because a converted file is easy to plan for and a silently misread one is not.

You do not need to do this for everything. Changing the color of a button or the wording of a message affects one place and is easy to undo. Ask first when a change touches **stored data**, a **method or interface that other code uses**, **behavior that someone is used to**, or anything that would be hard to reverse.

## What could break

"Will anything break?" is easy to answer with "no". It helps to know where breakage comes from, so you can ask about each source by name.

- **Callers.** Other code calls the method you are changing and expects its old parameters and result.
- **Saved data.** Files or records written last week are still in the old shape.
- **Tests.** Some tests describe the old behavior. Each failing one is either a real bug or a test that must be updated on purpose.
- **People.** Someone else reads the screen, shares the list, or has a habit that the old behavior supports.
- **Assumptions.** Code that never mentions your change may rely on it, such as a search that expects no two cards to have the same front.

Here is the last kind. A flash card app keeps its cards in a map from the front of a card to its back:

```java
import java.util.HashMap;
import java.util.Map;

Map<String, String> cards = new HashMap<>();
cards.put("bank", "a place for money");
cards.put("bank", "the side of a river");

System.out.println(cards.size());
System.out.println(cards.get("bank"));
```

```output
1
the side of a river
```

Suppose your idea is "let me have several cards with the same front". No line of the app says "fronts are unique", yet the map relies on it: the second `put` replaced the first card without any complaint. A good question is "what in this program assumes that each front appears once?"

!!! warning "Common mistake: taking silence as safety"
    A reply that lists only the file being edited has not told you that nothing else is affected. It may only mean that nobody looked. Ask what else uses the thing you are changing.

## Reading the answer

The reply is a claim, and you can check it cheaply. A useful answer **names places**: files, methods, saved data, screens. "This is a safe change" names nothing, so you cannot check it. Push for specifics:

```text
Which methods call minutes() today? List them, and say for each one
whether its result would change.
```

Then compare the list with what you know about your own program. You use the app, so you may remember a feature that the list leaves out: "what about the reminder that fires when I have trained under 90 minutes this week?" One question like that is often the most valuable thing you add.

Watch the size too. If you expected two places and the answer names eleven, that is information. Your idea may still be worth it, but now you can choose a smaller version, do it in steps, or drop it.

## Let the compiler find callers

In Java, some breakage is easy to find. Here an interface and one class use minutes:

```java
interface Activity {
  int minutes();
}

class Ride implements Activity {
  public int minutes() {
    return 45;
  }
}

Activity morning = new Ride();
System.out.println(morning.minutes() + " minutes");
```

```output
45 minutes
```

Rename the method in the interface only, and the compiler objects to everything that has not caught up:

```java bad
interface Activity {
  int seconds();
}

class Ride implements Activity {
  public int minutes() {
    return 45;
  }
}
```

`Ride` promised to implement `Activity` and no longer does, so it does not compile. Any call to `morning.minutes()` fails as well. Those errors are a list of places to visit, and you can ask your agent for that list before deciding anything.

The compiler only checks **shape**: names, types and parameters. It says nothing when the shape stays and the **meaning** changes.

```java
int runLength() {
  return 1800;   // used to return 30, meaning minutes
}

int weekly = 0;
for (int day = 0; day < 3; day++) {
  weekly += runLength();
}
System.out.println("Minutes this week: " + weekly);
```

```output
Minutes this week: 5400
```

Everything compiles and the answer is nonsense. When a change alters what a value means, ask for every place that reads it, and consider changing the name as well, such as `runSeconds`, so that old callers stop compiling.

## Decide, then say so

After the answer you have at least four choices: build it as proposed, build a smaller version, do it in two steps, or leave the program alone. Say which one, and repeat the things that must survive.

```text
Go with the smaller option: add an optional seconds value for drills.
Entries already in my file must load with the same totals as today, and
the weekly reminder should still count in minutes.
```

That message turns the risks you found into conditions of the job. If you had skipped the conversation, you would have discovered them one at a time, after the fact.

Let the answer change your plan. If you ask what would break and then send your first request anyway, the question did nothing. Keep the reply as well: once the change is built, its list of places and risks is your **checklist**. Open each place and try each risk, such as loading last week's file, before you call the job finished.

Dropping an idea is a good outcome too. You spent two minutes and learned that the change was not worth its cost, with no code to undo.

## Recap

- A short request can hide a large change. Find out the size before anything is built.
- Say the problem, the outcome you want and your own idea, so the agent can offer a smaller way.
- Ask what would change, what might stop working, and tell it not to edit yet.
- Breakage comes from callers, saved data, tests, people and hidden assumptions.
- A useful answer names places you can check. Add the ones you know about.
- The compiler finds changes of shape. It does not find changes of meaning.
- Let the answer change the plan, and state the choice and what must keep working.
- After the change is built, use the list of places and risks as your checklist.
