---
summary: Tell a coding agent what should happen, why you want it and what done looks like, then leave the steps to the agent.
---

## Two ways to ask

A **coding agent** is a program you can ask, in ordinary words, to change code. It reads your project, writes code, runs commands and reports back. You type the request, and the quality of what comes back depends heavily on what you typed.

Suppose you run a small club and have a program with a sign-up list. You want to stop people signing up twice. Many people who have just learned to program write something like this:

```text
In SignUps.java, add a for loop inside add(). Go through the names list.
If names.get(i) == name, set a boolean called found to true. After the
loop, only call names.add(name) if found is false.
```

It is detailed, polite and precise. It is also the wrong kind of detail. It describes **implementation**: the loops, variables and calls that make up one particular solution. It never says what you actually want, which is that one person ends up on the list once.

An agent that follows it will write what you dictated, including `==`, which compares two strings by reference and not by their characters. Here is what that code does when the names arrive as text that was split apart:

```java
import java.util.ArrayList;
import java.util.List;

void add(List<String> names, String name) {
  boolean found = false;
  for (int i = 0; i < names.size(); i++) {
    if (names.get(i) == name) {
      found = true;
    }
  }
  if (!found) {
    names.add(name);
  }
}

List<String> names = new ArrayList<>();
for (String name : "Ana,Ben,Ana".split(",")) {
  add(names, name);
}
System.out.println(names);
```

```output
[Ana, Ben, Ana]
```

Ana is on the list twice. Every step was followed, and the goal was missed. Do not count on an agent to protest. It will often carry out a bad instruction exactly as given, because you gave it. Deciding what to ask for, and judging whether the outcome is any good, stay your job.

## Say what should happen

Describe the **behavior**: what someone using the program should see. Behavior is about inputs and results, not about the code in between.

```text
A person should only appear on the sign-up list once. If someone who is
already on it signs up again, leave the list as it is and tell them
they are already signed up.
```

Notice what is missing. There is no loop, no variable name and no method call. The agent can read your project and choose. It might keep the list and check it, or use a set, or find that the project already has a method for looking up a member.

Notice also what was added. The first request said nothing about telling the person anything. When you think about steps, you think about the code. When you think about behavior, you think about the person at the keyboard, and you remember the things they will run into.

| Describes steps | Describes behavior |
| --- | --- |
| Add an `if` before `names.add` | A second sign-up changes nothing |
| Use a `HashMap` for the expenses | I can see how much I spent in each category |
| Call `trim()` on the input | Stray spaces around a name do not matter |
| Store the time in an `int` of seconds | The timer can be paused and picked up later |

## Say why you want it

A sentence about the purpose does work that no list of steps can do. It lets the agent make the many small decisions you did not think of.

Take a recipe scaler. These two requests ask for the same feature:

```text
Add a way to scale a recipe to a different number of servings.
```

```text
Add a way to scale a recipe to a different number of servings. I use it
to write my shopping list before a club dinner, so I need to know how
much of each thing to buy.
```

A recipe for 4 that uses 3 eggs needs 4.5 eggs for 6 people. With only the first request, `4.5 eggs` is a perfectly good answer. With the second, the agent knows you cannot buy half an egg, and it can round eggs up to 5 while leaving 4.5 cups of flour alone. You did not have to think of the egg problem in advance. You only had to say what the feature was for.

The reply to the second request might read like this:

```text
Done. You can now scale a recipe by giving a new number of servings.
Since you shop from this list, things you buy whole (eggs, cans) are
rounded up, and cups and spoons are left as decimals. Should cans of
different sizes be listed separately?
```

The agent made a choice you never mentioned, told you about it, and asked a question that only makes sense because it knows you are shopping. Read replies like this closely: they show you what it understood.

The same goes for a study timer. "Add a sound when the time is up" could mean a loud alarm or a soft chime. "I study in a library" settles it.

## Say what done looks like

The agent stops when it believes it has finished. If you have not said what finished means, it decides for itself. A **done description** is a short list of results that must be true, and the best ones use real values:

```text
Done means:
- 2 cups of rice for 4 servings becomes 3 cups for 6 servings.
- 3 eggs for 4 servings becomes 5 eggs for 6 servings.
- Scaling to the same number of servings changes nothing.
- Asking for 0 servings shows a message instead of an empty recipe.
```

Each line can be tried and is either true or false. Compare that with "make sure scaling works properly", which the agent can agree with no matter what it built.

Good examples include an ordinary case, a case where something awkward happens, and a case that should be refused. You know the first from using the program. The other two are worth a minute of thought, because they are where two reasonable people would build different things.

Lines like these are close to being tests already, and the agent can turn them into code. You know how to read the result:

```java
double scale(double amount, int fromServings, int toServings) {
  return amount * toServings / fromServings;
}

assert scale(2, 4, 6) == 3;
assert scale(5, 4, 4) == 5;
System.out.println("done checks passed");
```

```output
done checks passed
```

!!! warning "Common mistake: a done line with no value in it"
    "Totals should be correct" cannot be checked. "Expenses of 12, 8 and 5 give a total of 25" can.

## Leave the steps to it

Once the behavior, the purpose and the finish line are clear, stop. Resist adding how.

It can feel risky to leave the steps out, because you know there are many ways to write the code. That is exactly why it is safe: many of them are fine. These two methods have different insides and do the same job.

```java
import java.util.ArrayList;
import java.util.HashSet;
import java.util.List;

int countWithList(String[] names) {
  List<String> seen = new ArrayList<>();
  for (String name : names) {
    if (!seen.contains(name)) {
      seen.add(name);
    }
  }
  return seen.size();
}

int countWithSet(String[] names) {
  return new HashSet<>(List.of(names)).size();
}

String[] signUps = {"Ana", "Ben", "Ana"};
System.out.println(countWithList(signUps));
System.out.println(countWithSet(signUps));
```

```output
2
2
```

If both meet your done description, you do not need to choose between them in advance. When you dictate steps, you limit the agent to the best solution you can think of, and you spend your effort on the part it is able to do for itself. If there is a real reason to prefer one, such as a very long list, say the reason and let it choose.

Asking for behavior does not mean you stop caring about the code. Read what it wrote. Your Java tells you whether it makes sense, and if something looks odd you can ask about it.

## Facts it cannot guess

Some things look like implementation but are really requirements. The agent cannot work them out from the code, so they belong in the request:

- "The club secretary opens the list file in a spreadsheet, so it has to stay one name per line."
- "Another program calls `getTotal()`, so keep that method's name and return type."
- "This has to run on the old lab computer with no extra libraries."

Each is a **constraint**: a limit that any solution has to respect, however it is written inside. The test is to ask what goes wrong if the agent does it another way. If something outside the code breaks, say it. If the only answer is "that is not how I would have written it", it is probably a step you can leave out.

A hunch about the cause or the method is fine to share too, as long as you label it: "I think a set might suit this, but use what fits." That gives information without turning it into an order.

## A request you can reuse

Before you send a request, check that it answers four questions:

```text
What should happen?  People can leave the waiting list by name.
Why?                 Members change plans, and the list goes stale.
Done when?           Leaving removes only that person and keeps the
                     others in order. An unknown name gives a message.
Any limits?          The saved file must stay one name per line.
```

The answers also tell you how to judge the reply. Try each "done when" line yourself, check that the limits still hold, and ask whether the result serves the reason you gave. A result can pass every line and still miss the purpose, which usually means a line was missing: add it and say so.

Four or five sentences are usually enough. If you cannot fill in the second or third line, that is worth knowing: you have not yet decided what you want, and no agent can decide it for you without guessing.

## Recap

- Ask for behavior: what a person using the program should see.
- Say why. The purpose settles details you did not think of.
- Say what done looks like, with real values, including an awkward case and a refused one.
- Leave loops, variables and method calls to the agent unless something outside the code depends on them.
- State constraints it cannot guess, and label hunches as hunches.
- Dictating steps gets you those steps, mistakes included, even when the goal is missed.
