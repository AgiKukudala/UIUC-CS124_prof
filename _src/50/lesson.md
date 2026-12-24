---
summary: A report that the work is done is only a claim; learn to check that you got what you wanted and to make the agent do much of the checking.
---

## Done is a claim

Your agent has added a feature to your budget tracker and replies:

```text
I added the monthly summary. All tests pass.
```

This tells you what the agent believes. It does not tell you that the summary shows the numbers you need. The agent may have misread your request, checked only easy inputs, or written tests that share the same mistake as the code.

To **validate** something is to find out, by evidence, whether it does what you wanted. Two questions are involved, and they are different. Does the code do what it was meant to do? And is what it was meant to do what you actually needed? Tests can help with the first. Only you can answer the second, because only you know what you were after.

The two can come apart. Ask for "the total for the month" and you may get a correct total of the last 30 days, when you meant since the first of the month. Every calculation is right and the answer is still not the one you wanted. Checking against your need is what brings that out, so test with the situation you actually care about, such as an expense dated the last day of the month before.

The time to find out is before anybody else uses it. A wrong total that you catch costs a message. A wrong total that the club treasurer catches, after three people have been asked to pay it, costs much more.

## Try it yourself

The most direct check is to use the feature. Before you run it, decide what the answer should be. If you look at the output first, a wrong number can seem perfectly believable.

Suppose the summary should give the average spent per expense. You pick amounts you can work out in your head, 10, 20 and 45, and expect 25. Here is what the agent wrote:

```java
int average(int[] amounts) {
  int total = 0;
  for (int i = 1; i < amounts.length; i++) {
    total += amounts[i];
  }
  return total / amounts.length;
}

System.out.println(average(new int[] {10, 20, 45}));
```

```output
21
```

21 is a reasonable looking average of those numbers. You only know it is wrong because you knew to expect 25. The loop starts at 1 and skips the first expense.

Choose values that make mistakes visible. Amounts of 10, 10 and 10 give an average that looks fine under many wrong formulas. Different values, in an order that is not already sorted, give bugs fewer places to hide.

## Read what tests check

"All tests pass" is only as strong as the tests. A test can pass because the code is right, or because the test could never fail. Here is one the agent might write for the same method:

```java
int average(int[] amounts) {
  int total = 0;
  for (int i = 1; i < amounts.length; i++) {
    total += amounts[i];
  }
  return total / amounts.length;
}

assert average(new int[] {0, 30, 30}) == 20;
assert average(new int[] {0}) == 0;
System.out.println("all tests pass");
```

```output
all tests pass
```

Both assertions are true, and the method is still broken. The first starts with 0, so skipping the first element changes nothing. The second has a single zero, which almost any method built from adding and dividing would get right.

When you read a test, ask: what wrong version of the code would also pass this? If the answer comes quickly, the test is weak. Be especially careful with a test whose expected value was copied from whatever the program printed. It records what the code does, not what it should do.

!!! warning "Common mistake: counting tests"
    Twenty tests with ordinary inputs can miss what one well chosen test finds. Look at which cases they cover, not at how many there are.

## Choose cases that could fail

A few kinds of input catch a large share of mistakes. For your club sign-up list with a limit on places:

| Kind of case | Example |
| --- | --- |
| Ordinary | a third person joins a list with room for ten |
| Empty | nobody has joined yet |
| Boundary | the last free place, then one more |
| Repeated or tied | the same name twice |
| Invalid | a blank name |
| Order | leave the first person, then the last |

You do not need all of them for everything. Pick the ones where you would be upset to get it wrong. A boundary is worth two checks, one on each side: with ten places, the tenth person should get in and the eleventh should not.

## Make the agent check

You do not have to do all of this by hand. Checking is work the agent can do, often more patiently than you, as long as you ask for evidence and not for reassurance.

```text
Weak:    Are you sure it works?

Better:  Run the summary on expenses 10, 20 and 45 and show me the output.
         Then list the inputs most likely to break it, run them, and show
         what each one printed.
```

The weak question invites a "yes". The better request produces things you can look at. Some other requests that work:

- "Write a test for the average, and show me that it fails on the old code."
- "Compare the new total with a simple loop on a hundred random lists, and print any that differ."
- "Try to break the sign-up list and tell me what you found."

The second idea is useful whenever there is a slow, obvious way to get the answer. The simple version acts as a reference, and any disagreement points at a bug in one of the two.

A useful reply shows cases you can judge:

```text
10, 20, 45   printed 21   expected 25   WRONG
30           printed 0    expected 30   WRONG
10, 10, 10   printed 6    expected 10   WRONG
no expenses  crashed with ArithmeticException
```

You can check each expected value in your head, and the pattern is plain: something is being left out, and an empty month was never considered. Notice the last line. It raises a question only you can answer, which is what the summary should show when there is nothing to average. Say what you want, then have the agent add that case to the tests.

Ask to see the real output. A summary such as "I verified the edge cases" is another claim. You still choose the expected values that matter most, and you still spot check: run one case yourself and see that it matches what you were shown.

## Look beyond the request

Something can do what you asked and also do what you did not. After a change, ask what else was touched:

```text
List every file you changed. Did you change or remove any test? Is there
anything you skipped or could not do?
```

Watch for a test that was edited so that it would pass, a feature that disappeared, and a fixed value where a calculation should be. A method that returns `25` passes a test that expects 25 and helps nobody. Then use one older feature that you care about, to see that it still works.

## Match effort to stakes

You cannot check everything equally, and you do not need to. Decide which moments deserve it. A change to the color of a timer can be judged with one look. Code that deletes saved history, handles money or sends messages to the whole club deserves several cases and a backup first.

Good moments to check are after each feature that stands on its own, before building something on top of it, and before anyone else relies on the result. Checking after ten changes at once leaves you with a fault and ten places it could be.

A change that passed yesterday can also break today, when something next to it is edited. Keep the checks that mattered as tests, and have the agent run all of them after each change. Then the cases you thought about once go on protecting you without any further effort.

## Recap

- A report of success is a claim. Look for evidence.
- Work out the expected answer before you run the program.
- Read tests and ask which wrong code would still pass them.
- Choose boundaries, empty cases, repeats and invalid input.
- Have the agent run checks and show the actual output.
- Ask what else changed, including tests.
- Check before others use it, and put the most effort where a mistake hurts most.
