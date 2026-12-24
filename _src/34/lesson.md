---
summary: Build a model from several classes that work together, deciding what each one is responsible for and whether two classes are related by "has a" or "is a".
---

## One class is not enough

A neighborhood runs a tool shed. People borrow drills, ladders and saws, and bring them back. A program for the shed has to know which tools exist, which are out, who has what, and what a member is allowed to do.

You could try to put all of that in one class with a list of tool names, a list of member names, and a list saying who holds which tool. It works for a day. Then every method has to keep three lists in step, and one forgotten update leaves a drill that is both on the shelf and in somebody's garage.

A better model uses several kinds of objects, each in charge of its own part, which call on each other to get the job done.

## Finding the classes

Start by describing the system in ordinary sentences: "A **member** borrows a **tool** from the **shed**. A member may hold two tools at most." The nouns that have their own data and rules are good candidates for classes. Verbs are candidates for methods.

Then give each class its **responsibility**, the one job it answers for:

| Class | Knows | Decides |
| --- | --- | --- |
| `Tool` | its name, whether it is out | nothing more |
| `Member` | their name, the tools they hold | whether they can take another |
| `Shed` | all the tools | which tool a request gets |

Not every noun needs a class. A tool's name is just a `String`. Make a class when there is data that belongs together, or a rule that someone has to enforce.

The simplest class in this model looks like this:

```java
public class Tool {
  private String name;
  private boolean out = false;

  public Tool(String setName) {
    name = setName;
  }

  public String getName() {
    return name;
  }

  public boolean isOut() {
    return out;
  }

  public void setOut(boolean setIsOut) {
    out = setIsOut;
  }
}

Tool saw = new Tool("saw");
saw.setOut(true);
System.out.println(saw.getName() + " " + saw.isOut());
```

```output
saw true
```

It also helps to ask what would change together. If the shed starts charging a deposit for some tools, the amount is a fact about a tool, so it becomes a field of `Tool`. If it limits how often one person may borrow, that is a fact about a person, so it goes in `Member`. When a new requirement lands cleanly in one class, the split is probably right. When it forces edits in all of them, the responsibilities are tangled.

## Has-a and is-a

Classes can be related in two main ways.

- **Has-a:** one object keeps a reference to another in a field. A member *has* tools. A shed *has* tools. This is called **composition**.
- **Is-a:** one class is a special kind of another and uses `extends`. A power tool *is a* tool.

Say the sentence aloud both ways before choosing. "A member is a list of tools" is wrong, so `Member` must not extend a list. "A member has a list of tools" is right, so the list becomes a field.

Composition is the more common of the two. Inheritance ties a subclass to everything its superclass does, while a field lets you use just what you need. When you are unsure, use a field.

## Giving each class its job

Each rule belongs in the class that has the data to check it. The limit of two tools is about what a member holds, so `Member` enforces it:

```java
import java.util.ArrayList;
import java.util.List;

public class Tool {
  private boolean out = false;

  public boolean isOut() {
    return out;
  }

  public void setOut(boolean setIsOut) {
    out = setIsOut;
  }
}

public class Member {
  private List<Tool> held = new ArrayList<>();

  public boolean borrow(Tool tool) {
    if (tool.isOut() || held.size() == 2) {
      return false;
    }
    tool.setOut(true);
    held.add(tool);
    return true;
  }

  public boolean giveBack(Tool tool) {
    if (!held.remove(tool)) {
      return false;
    }
    tool.setOut(false);
    return true;
  }
}

Member ivy = new Member();
Tool drill = new Tool();
System.out.println(ivy.borrow(drill));
System.out.println(ivy.borrow(drill));
System.out.println(ivy.giveBack(drill));
System.out.println(drill.isOut());
```

```output
true
false
true
false
```

`borrow` changes two things together, the tool's flag and the member's list, so they cannot disagree. `remove` on a list returns `false` when the element was not there, so a member cannot return a tool they never had.

Notice what `Member` does **not** do. It never touches the tool's field directly. It asks the tool.

The methods return a `boolean` rather than printing a message. That keeps the model separate from the way it is shown: a desk program, a test and a web page can each decide what to say about a refusal. It also lets one object react to another's answer, which is how the pieces cooperate.

## Objects that hold many objects

The shed keeps a collection of tools and finds one that fits a request. An array or a list of objects holds references, so the tool the shed hands out is the very same object that is stored in it.

```java
import java.util.ArrayList;
import java.util.List;

public class Tool {
  private String name;
  private boolean out = false;

  public Tool(String setName) {
    name = setName;
  }

  public String getName() {
    return name;
  }

  public boolean isOut() {
    return out;
  }

  public void setOut(boolean setIsOut) {
    out = setIsOut;
  }
}

public class Shed {
  private List<Tool> tools = new ArrayList<>();

  public void add(Tool tool) {
    tools.add(tool);
  }

  public Tool findFree(String name) {
    for (Tool tool : tools) {
      if (!tool.isOut() && tool.getName().equals(name)) {
        return tool;
      }
    }
    return null;
  }
}

Shed shed = new Shed();
shed.add(new Tool("ladder"));
Tool found = shed.findFree("ladder");
found.setOut(true);
System.out.println(found.getName());
System.out.println(shed.findFree("ladder"));
```

```output
ladder
null
```

Marking `found` as out changes the tool inside the shed, because both refer to one object. That is what you want here. `findFree` returns `null` when nothing fits, so every caller has to check before using the result.

!!! warning "Common mistake: parallel lists"
    Keeping `List<String> names` next to `List<Boolean> out`, matched by position, is a sign that a class is missing. Combine them into objects and keep one list.

## Adding a kind with inheritance

Power tools must come back sooner than hand tools. A power tool is a tool, so it can extend `Tool` and override the one thing that differs:

```java
public class Tool {
  public int loanDays() {
    return 14;
  }
}

public class PowerTool extends Tool {
  @Override
  public int loanDays() {
    return 3;
  }
}

Tool[] loan = {new Tool(), new PowerTool()};
for (Tool tool : loan) {
  System.out.println(tool.loanDays());
}
```

```output
14
3
```

`Member` and `Shed` work with `Tool` variables, so they accept power tools without any edit. That is the payoff of polymorphism in a model.

## Following one request through

With the pieces in place, a request from a person travels through several objects, and each does only its part. Here the desk volunteer asks for a saw on behalf of a member:

```java
import java.util.ArrayList;
import java.util.List;

public class Tool {
  private String name;
  private boolean out = false;

  public Tool(String setName) {
    name = setName;
  }

  public String getName() {
    return name;
  }

  public boolean isOut() {
    return out;
  }

  public void setOut(boolean setIsOut) {
    out = setIsOut;
  }
}

public class Member {
  private List<Tool> held = new ArrayList<>();

  public boolean borrow(Tool tool) {
    if (tool.isOut() || held.size() == 2) {
      return false;
    }
    tool.setOut(true);
    held.add(tool);
    return true;
  }
}

public class Shed {
  private List<Tool> tools = new ArrayList<>();

  public void add(Tool tool) {
    tools.add(tool);
  }

  public boolean lend(String name, Member member) {
    for (Tool tool : tools) {
      if (tool.getName().equals(name) && !tool.isOut()) {
        return member.borrow(tool);
      }
    }
    return false;
  }
}

Shed shed = new Shed();
shed.add(new Tool("saw"));
shed.add(new Tool("saw"));
shed.add(new Tool("rake"));
Member sam = new Member();
System.out.println(shed.lend("saw", sam));
System.out.println(shed.lend("saw", sam));
System.out.println(shed.lend("rake", sam));
System.out.println(shed.lend("kite", sam));
```

```output
true
true
false
false
```

```text
shed.lend("saw", sam)
   │  finds a free tool with that name
   └──> sam.borrow(tool)
           │  checks the member's limit
           └──> tool.setOut(true)
```

The first request takes one saw and the second takes the other. The rake is free, but Sam already holds two tools, so `borrow` says no and the shed passes that answer back. There is no kite at all.

Each method is short because it relies on the next object to do its own job. The shed does not know the limit. If the rule changes to three tools, only `Member` is edited. If the shed later needs to search differently, for instance by preferring the oldest tool, `Member` is not touched.

Notice also the two ways a request can fail here: the shed finds nothing, or the member refuses. Both come back as `false`. If the desk needs to tell the person which one happened, that is a sign that the method should report more than a `boolean`.

## Checking your design

Before writing much code, walk through a few stories: a member borrows, returns, asks for something that is gone. For each step, name the object that does the work. Warning signs:

- One class does everything and the others only store data.
- A method spends its time reading another object's fields to make a decision that the other object could make.
- The same fact is stored in two places and can disagree.
- A subclass overrides a method to refuse to do what the superclass promises.

Start small. A model with three clear classes is easier to extend than one with ten that you guessed you might need.

When two objects must change together, decide which one starts the change and make the other change happen inside that method. If any code can update one side alone, sooner or later some code will, and the model will describe a shed that does not exist. A quick test is to ask, for each fact in your system, which single class is allowed to change it.

## Recap

- Split a system into classes, each with one clear responsibility.
- Nouns with data and rules suggest classes; verbs suggest methods.
- "Has a" means a field. "Is a" means `extends`. Prefer a field when in doubt.
- Put a rule in the class that owns the data it checks, and let other classes ask.
- Arrays and lists of objects hold references, so a change made through one reference is visible through all.
- Parallel lists usually mean that a class is missing.
