---
summary: Stay curious about what your agent builds, and have it teach you, so that you grow along with your program.
---

## It works, and you cannot say why

Your agent added a weekly summary to your workout log. You ran it, the numbers were right, and you moved on. A month later you want the summary to skip rest days, and you find that you cannot even guess where to start. The program has grown and you have not.

That is easy to let happen, because nothing fails. A working feature feels like your own achievement. The difference shows only when you have to change it, explain it, judge a suggestion about it or write something like it without help.

You do not need to understand every line. You do need to keep learning on purpose, and your agent is a patient teacher if you ask it to be one. It does not get tired of the fourth explanation, and it can use your own program as the example.

## Ask it to teach

"Explain this" often brings back the code retold in English. Say what you already know, what confuses you and what kind of help you want.

```text
Weak:    Explain the summary code.
Better:  I understand loops and maps, but not this stream. Walk me through
         what each step receives and passes on, using my three test entries.
```

The better request starts from your knowledge, names the confusing part and ties the explanation to data you can check. Here is the code it might be about:

```java
import java.util.List;

List<Integer> minutes = List.of(30, 0, 45);
int active = minutes.stream()
    .filter(m -> m > 0)
    .reduce(0, (a, b) -> a + b);
System.out.println(active);
```

```output
75
```

A good walk-through says that `filter` receives 30, 0 and 45 and passes on 30 and 45. `reduce` starts at 0 and adds them one at a time: 0 and 30 give 30, then 30 and 45 give 75. If any step of the explanation surprises you, stop there and ask about that step only.

You can also turn the direction around: **have it ask you**. "Ask me three questions about this method, one at a time, and tell me what I got wrong" shows you gaps that reading never will. Understanding grows in conversation: you say what you think, it corrects one thing, you try again.

Check the explanation against the program as you go. Ask the agent to add a temporary line that prints what reaches a step, run it, and see whether it matches what you were told. When you can say what comes out of each step before it is printed, remove the line.

## Predict, then run

Reading an explanation and nodding is not the same as knowing. Test yourself cheaply: before you run something, say what you expect.

```java
int countDown(int n) {
  if (n == 0) {
    return 0;
  }
  return n + countDown(n - 1);
}

System.out.println(countDown(4));
```

```output
10
```

If you predicted 10, your picture of recursion holds for this case. If you predicted 4 or 24, you have found precisely what to ask about, which is far more useful than a general sense of being lost. Then change the code and predict again: what if the base case returned 1? Tell your agent your prediction and your reasoning, and ask where the reasoning went wrong.

Pick inputs that could prove you wrong. An ordinary case often comes out as expected even when your picture is faulty, so try the edges: an empty list, a single entry, a tie, a session of 0 minutes. Edge cases are where a vague idea of the code and the real code part ways. If you cannot make any prediction at all, that is useful too. Say so, and ask for a smaller example that you can trace by hand before returning to your own.

## Rewrite it your way

The strongest test is to write it yourself. Close the agent's version, write your own, and compare. It does not matter if yours is longer. This loop does the job of the stream above:

```java
import java.util.List;

int activeMinutes(List<Integer> minutes) {
  int total = 0;
  for (int m : minutes) {
    if (m > 0) {
      total += m;
    }
  }
  return total;
}

System.out.println(activeMinutes(List.of(30, 0, 45)));
```

```output
75
```

Now you have two forms of one idea, and you can ask good questions about the difference. When would the stream be clearer? Which would you rather change to skip short sessions? If your version gives a different result on some input, you have learned something that neither reading nor nodding would have shown.

!!! warning "Common mistake: copying is not rewriting"
    Retyping code while looking at it practises typing. Look away, write it from your understanding, and only then compare.

Start small if a whole method is too much. Rewrite one condition, or the body of one loop, with the rest given. You can also ask your agent to set the exercise: "Give me the signature of this method and three example calls, and do not show the body until I have tried." When your version works, ask for comments on it. A review of code you wrote teaches far more than a tour of code you did not.

## Ask about choices

Code is a set of decisions, and each one had alternatives. Asking about them teaches design, which you cannot pick up from syntax.

```text
Why did you keep the cards in a map and not in a list? What would be
worse with a list, and when would a list be the better choice?
```

The second half matters. Asking only "why did you do this" invites a defense of whatever was done. Asking when the other choice would win gives you the trade-off, and lets you notice if your project is in that other case. A small flash card deck that you only ever shuffle and walk through may not need a map at all.

Keep your own judgment switched on. An explanation can sound smooth and still be wrong. Check a surprising claim by running a small example, the same way you checked your prediction.

## Keep what you bring

Your agent knows a lot of code. You know what the program is for, who uses it, what annoyed you last Tuesday and what you are willing to live without. Those judgments are your part, and they improve as your technical knowledge does, because you can see more of the choices.

What you bring also decides what is worth learning. You do not have to master the drawing code of a chart you will change once a year. The rule that counts your training days is something you will want to adjust often, so it is worth knowing well. Follow your curiosity too: if something your agent built seems clever or strange, that is reason enough to ask how it works.

So make learning a small habit and not a project. After a feature, spend five minutes on one thing you did not understand. Keep a short list of ideas you met and want to practise. Write some code with no help each week, even a tiny method, so that you know what you can do on your own.

It also helps to write down how you like to be taught, in a note your agent reads at the start of each session:

```text
When you teach me: start from what I know. Use my project's data.
Give one idea at a time, then ask me to try it before the next one.
If I ask for a hint, do not give the whole solution.
```

The last line protects your learning when you are tired and tempted to take the answer. You can always ask for the solution on purpose.

## Recap

- A program can grow without you growing. Learning has to be deliberate.
- Ask for teaching that starts from what you know and uses your own data.
- Have the agent ask you questions, and correct your answers one at a time.
- Predict the output before running, and follow up where you were wrong.
- Rewrite without looking, then compare results and choices.
- Ask why a choice was made and when the other one would be better.
- Write down how you like to be taught, and keep your own judgment about what the program is for.
