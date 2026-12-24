---
summary: Your agent works with your files, accounts and permissions, so whatever it builds or does is yours to answer for.
---

## Your name is on it

You have asked your agent to add a "remind everyone" button to the grocery list you share with two flatmates. It builds the button, you press it to try it, and it sends a message to both of them nine times. They do not receive the messages from "the agent". They receive them from you.

The same is true of everything else. When your agent edits files, they are your files. When it signs in somewhere you have given it access, it is your account that signs in, with whatever **permissions** you have: the things that account is allowed to do. When you hand in, publish or share what it wrote, you are the one putting it forward.

This is not a reason to avoid the help. It is a reason to treat the work as yours from the start, which mostly comes down to a few habits: know what it can do, know what you are releasing, and deal with mistakes as your own.

## Know what it can reach

Before your agent works, think about what it is able to touch. A project folder is a small space. A terminal signed in to your email, your shared drive and a server is a much larger one.

Sort actions by whether you can take them back.

| Action | Can it be undone? | How to handle it |
| --- | --- | --- |
| Editing code in a project with saved versions | Yes | Let it work, review after |
| Deleting files or records | Often not | Ask to see the list first |
| Sending messages or publishing a page | No | You approve the exact content |
| Spending money or changing an account | Hard | You do it yourself or watch closely |

Say where the limits are, in plain words:

```text
Work only inside the workout-log folder. Before you delete anything or
send anything to another person, show me exactly what it would be and
wait for my yes.
```

Give only the access that the task needs. If you are fixing how dates are shown, there is no reason for your agent to hold the password to the server.

Permissions also explain a kind of surprise. You ask for one small fix, and along the way the agent runs a command that updates a shared setting, because that made the error go away. From its side the job is done. From yours, something changed that you never asked about, and other people may meet it first. Ask for a short report of everything it changed or ran outside the files you expected, and read that report before you move on.

## Make risky actions ask first

Your software can carry the same habit. A step that destroys something should be able to say what it **would** do before it does it. In the workout log, one method lists the old entries and another removes them:

```java
import java.util.ArrayList;
import java.util.List;

List<Integer> entryAges = new ArrayList<>(List.of(3, 400, 12, 500));

List<Integer> findOld(List<Integer> ages, int limit) {
  List<Integer> old = new ArrayList<>();
  for (int age : ages) {
    if (age > limit) {
      old.add(age);
    }
  }
  return old;
}

System.out.println("Would delete: " + findOld(entryAges, 365));
System.out.println("Still stored: " + entryAges.size());
```

```output
Would delete: [400, 500]
Still stored: 4
```

Nothing has been removed yet. You can read the list, notice that 400 days ago was your first marathon, and change your mind. A separate step does the deleting, and only after a yes:

```java
import java.util.ArrayList;
import java.util.List;

int removeOld(List<Integer> ages, int limit, boolean confirmed) {
  if (!confirmed) {
    return 0;
  }
  int before = ages.size();
  ages.removeIf(age -> age > limit);
  return before - ages.size();
}

List<Integer> entryAges = new ArrayList<>(List.of(3, 400, 12, 500));
System.out.println(removeOld(entryAges, 365, false));
System.out.println(removeOld(entryAges, 365, true));
System.out.println(entryAges);
```

```output
0
2
[3, 12]
```

`removeIf` takes a lambda and removes every element for which it returns `true`. The `confirmed` parameter is a small thing, but it means no accidental call can wipe the data.

## Know what you release

Before something leaves your hands, you should be able to answer a few questions about it. What does it do? What does it store, and about whom? What can it send or delete? How do you know it works?

Think about the people on the other end. If your bus page records where each visitor is standing, you have collected that information, whether or not you asked for it to be built that way. If your flash card app shows one friend another friend's scores, you did that. Ask your agent directly:

```text
What could this do to someone who uses it? List what it stores, what it
sends elsewhere, and what it can delete.
```

Picture the worst ordinary day as well. A user loses their phone, types something strange, or trusts a number your page shows without checking it. A study app that marks a right answer as wrong teaches the wrong fact to everyone who practises with it. A bus page that keeps showing yesterday's times looks exactly like one that works. You do not have to prevent every possible problem, but you should know which ones would hurt someone, and say plainly what your program does not do: "Times are typed in by hand and may be out of date."

Also know what came from elsewhere. Your agent may copy in code, pictures, sounds or a library that other people made. Each comes with a **license**, the terms under which you may use it. "It was available online" is not a license. Ask what was added, where it came from and what its terms are, and leave out anything you cannot answer for.

!!! warning "Common mistake: code you cannot explain"
    If someone asks why your program deletes entries older than a year and your only answer is that the agent wrote it, you are not ready to share it. Ask until you can explain it, or remove it. The rules of your class or team may also say what help you may use; follow them and be open about it.

## Rules belong in the code

Good intentions in a chat do not protect anyone later. A rule that matters should be enforced by the program. A shared list should not accept an empty name or a negative quantity just because your own screen never sends one:

```java throws
class Item {
  private String name;
  private int quantity;

  Item(String setName, int setQuantity) {
    if (setName == null || setName.isEmpty()) {
      throw new IllegalArgumentException("name is required");
    }
    if (setQuantity < 1) {
      throw new IllegalArgumentException("quantity must be at least 1");
    }
    name = setName;
    quantity = setQuantity;
  }
}

Item good = new Item("eggs", 6);
System.out.println("added");
Item bad = new Item("milk", -2);
```

```output
added
```

The second item is refused with a clear message. Whoever writes the next screen, you, a flatmate or your agent, cannot put nonsense into the list without finding out.

Decide which rules matter before you need them. Good candidates are the ones whose failure would reach another person: how often someone can be messaged, who may delete an item, and what may be shown to whom. Ask your agent where each rule is checked, then try to break it yourself. If the only thing stopping a second reminder is that the button turns gray, the rule lives on the screen and not in the program.

## When it goes wrong

Something will eventually go wrong. Then the question is what you do next, and "the agent did it" does not help the person who was affected.

```text
Weak:    Sorry, my agent sent those, not me.
Better:  I sent you nine reminders while testing my new button. I have
         turned it off. It will ask before it sends from now on.
```

The better message says what happened, what you stopped and what will change. In order: stop the harm, tell the people affected, repair what you can, then fix the cause so it cannot recur. That last step is a good job to do with your agent:

```text
The reminder button sent nine messages. Find out why, make it send at
most one per person per day, and show me a test that proves it.
```

You can ask the agent to find the cause. You cannot hand it the responsibility.

## Recap

- Your agent acts with your files, accounts and permissions, so its actions are yours.
- Give it only the access the task needs, and require approval for anything you cannot undo.
- Let destructive steps in your software show what they would do before doing it.
- Before releasing, know what it does, stores, sends and deletes, and where borrowed parts came from.
- Do not put your name on code you cannot explain.
- Enforce important rules in the program itself.
- When something goes wrong, stop it, tell people, repair it and fix the cause.
