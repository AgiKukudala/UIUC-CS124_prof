---
summary: Choose how much detail to work at with your agent, and learn what to ask when you return to something it built.
---

## Two ways to get lost

Your agent has built a small page that shows when the next bus leaves your stop. It works. Now you can work with it in two bad ways.

In the first, you read every line of every file before you accept anything. A week later you have understood the date formatting code very well and added nothing. In the second, you read nothing and describe wishes: "make it better", "fix the times". The page changes, you are not sure how, and one morning it sends you to a bus that stopped running an hour ago.

The skill between these is choosing a **level of detail**: how close to the code you are working at a given moment. The right level depends on what is at stake, what you already know and what you are trying to decide. You will move between levels many times in one sitting.

## Four levels of detail

It helps to have names for the levels.

| Level | You are talking about | Bus page example |
| --- | --- | --- |
| Goal | What it is for | "I want to know whether to run for the bus" |
| Behavior | What it does, seen from outside | "Show the next two departures, and say when there are no more today" |
| Design | The main parts and how data moves | "Where do the times come from, and what if they can't be fetched?" |
| Code | Particular lines | "Why is this comparison `>` and not `>=`?" |

Most of your requests belong at the goal and behavior levels. They say what you can judge for yourself: you know what you need at the bus stop, and you can check the page against a clock. Design questions are for when the shape of the program affects you, for example whether it still works with no connection. Code questions are for the few places where a small mistake matters a lot.

A request can also be at the wrong level by being too low:

```text
Too low:  In the loop, change i < times.size() to i < times.size() - 1.
Better:   After the last bus of the day, the page shows that bus again.
          It should say that there are no more buses today.
```

The first tells your agent what to type, based on your guess about the cause. If the guess is wrong, you get exactly the wrong line. The second says what you need and leaves the lines to the agent.

## Match the level to the risk

Ask two things about a piece of the program: **what happens if it is wrong**, and **would you notice**. A wrong color is obvious and harmless. A wrong rule for the last bus of the night is rare, hard to see and leaves you standing in the cold.

| Piece | If wrong | Would you notice? | Level to work at |
| --- | --- | --- | --- |
| Page layout | Looks odd | At once | Behavior: look at it |
| Choosing the next departure | You miss a bus | Only at some times of day | Code and tests |
| Removing saved stops | Data is gone | Too late | Code, plus a confirmation |

The second and third rows deserve your attention. Here is the heart of the bus page, with times written as minutes after midnight:

```java
int nextBus(int[] departures, int now) {
  for (int time : departures) {
    if (time >= now) {
      return time;
    }
  }
  return -1;
}

int[] today = {480, 510, 555};
System.out.println(nextBus(today, 500));
System.out.println(nextBus(today, 510));
System.out.println(nextBus(today, 600));
```

```output
510
510
-1
```

It is short and worth reading closely. The `>=` means a bus leaving this very minute still counts. The `-1` means there is nothing left today, and whatever displays the result has to handle it. You would not learn either fact from a screenshot taken at noon.

Notice the three calls. They ask about a normal time, the exact departure minute and after the last bus. Choosing those cases is often faster than reading, and it checks the behavior directly.

!!! warning "Common mistake: one level for everything"
    Reading every line makes you slow on the parts that do not matter. Reading none leaves you blind on the parts that do. Spend your care where a mistake is costly and quiet.

## Talking at the right level

When a reply is too detailed, say which level you want. When it is too vague, ask for more.

```text
Too much detail:  I don't need the code yet. In a few sentences, what
                  are the parts and which one decides the next bus?

Too little:       "It handles the edge cases." Which cases? For each one,
                  what does the page show?
```

You can also set the level before the work starts: "Explain the plan as if I will not read the code" or "Show me only the method that decides which bus is next". Your agent cannot know whether you want a summary or a walk through the lines unless you say.

The level should rise when things are going well and drop when they are not. If the same problem survives two rounds of behavior-level requests, it is time to go lower: ask where in the program the decision is made, and look at it together.

One sign that you are too low is that you are choosing variable names for your agent or arguing about two lines that do the same thing. One sign that you are too high is that you cannot say what you would check to know the work is right. When you notice either, move: ask for a summary in the first case, and for the specific rule in the second.

Level also has a partner, which is **size**. Asking for more at once means there is more to check. "Add a second stop" is something you can try in a minute. "Add a second stop, favorites, alerts and a new layout" comes back as one large change, and when the times look wrong you do not know which part did it. Ask for a piece you can check, check it, then ask for the next.

## Coming back to built code

A month later you return to the bus page to add a second stop. You remember what it does and almost nothing about how. The tempting moves are to type your request straight away or to open the first file and start reading.

Ask for a map first. Three questions are usually enough:

```text
1. What does this program do today, in a few lines, including anything
   I might have forgotten?
2. What are the main parts, and where does the information come from?
3. For adding a second stop, which parts matter, and what is fragile?
```

The first question recovers the behavior, including decisions you made and forgot. The second gives the design. The third points you to the one or two places worth reading. Each question goes a step lower than the one before.

Then check the map against reality. Run the program and try what the summary claims. A description can be out of date or plainly mistaken, and running it takes a minute. If the description and the program disagree, the program is what you have.

Ask your agent to write the map down in a short note inside the project, a few lines on what it does and why the odd choices were made. The next time, you and the agent both start from it.

## Zooming into one method

When you do go down to the code, choose a small target and read it with a question. "Is this right?" is too wide. "What happens when two cards are due on the same day?" is a question a method can answer.

A flash card app decides which card to review first by comparing due days:

```java
class Card implements Comparable {
  private int dueDay;

  Card(int setDueDay) {
    dueDay = setDueDay;
  }

  public int compareTo(Object other) {
    Card card = (Card) other;
    return dueDay - card.dueDay;
  }
}

System.out.println(new Card(3).compareTo(new Card(8)));
System.out.println(new Card(8).compareTo(new Card(8)));
```

```output
-5
0
```

A negative result puts the first card earlier. Equal days give `0`, so neither must come first. If your app should break ties by the card you missed most often, this is the place where that rule is missing, and now you can say so at the behavior level: "when two cards are due the same day, show the one I have missed more often first".

You do not have to understand everything around this method to read it. After you have your answer, go back up: ask for a test of the case you cared about, and return to talking about behavior.

## Recap

- Goal, behavior, design and code are levels of detail. Choose one on purpose.
- Make most requests at the goal and behavior levels, and leave the lines to your agent.
- Go lower where a mistake is costly and hard to notice.
- Asking for more at once means more to check, so ask in pieces you can try.
- Good example inputs, such as the exact boundary, often check more than reading does.
- When a reply is at the wrong level, say which level you want.
- Coming back, ask what it does, how it is arranged and what matters for today's change, then run it.
- At the code level, read one small piece with one question, then climb back up.
