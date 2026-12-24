---
summary: Create an object that implements an interface without naming its class, let it use local variables that never change, and return it from a method.
---

## A class you only need once

A garden program has an interface for watering schedules, and one corner of the program needs a schedule that nothing else will ever use. Writing it the usual way means inventing a class name, declaring the class somewhere, and then creating one object of it in a different place.

```java
interface Schedule {
  int litres(int day);
}

class CactusSchedule implements Schedule {
  @Override
  public int litres(int day) {
    if (day % 10 == 0) {
      return 1;
    }
    return 0;
  }
}

Schedule cactus = new CactusSchedule();
System.out.println(cactus.litres(20));
```

```output
1
```

Nothing is wrong with this code, and for a schedule used all over the program it is the right shape. The cost shows when there are many such one-off rules. Each needs its own name and its own place in the file, and the names start to sound alike: `CactusSchedule`, `OtherCactusSchedule`, `NewSchedule`.

The name `CactusSchedule` is used once. Someone reading the line that creates the object has to go and find the class to learn what it does.

## Writing an anonymous class

An **anonymous class** is a class with no name, declared and instantiated in a single expression. You write `new`, the interface name, parentheses, and then a class body in braces:

```java
interface Schedule {
  int litres(int day);
}

Schedule cactus = new Schedule() {
  @Override
  public int litres(int day) {
    if (day % 10 == 0) {
      return 1;
    }
    return 0;
  }
};
System.out.println(cactus.litres(20));
System.out.println(cactus.litres(7));
```

```output
1
0
```

Read `new Schedule() { ... }` as "make an object of a new class that implements `Schedule`, and here is that class". It does not create an interface, which is still impossible. It creates an object of the unnamed class.

Compare the two versions. The method inside the braces is exactly the method that was in `CactusSchedule`. What disappeared is the class name and the separate declaration. The behavior now sits on the line where the object is made, so a reader sees both at once.

Two details trip people up:

- The whole thing is an **expression**. When it ends a statement, a semicolon follows the closing brace.
- There is no `implements`. The name after `new` says which interface is being implemented.

A type is still needed for the variable. Here it is `Schedule`, the interface, because there is no class name to write. Everything that accepts a `Schedule` accepts this object, and code that receives it cannot tell whether its class has a name.

The contract is the same as for a named class. Every method of the interface must be there, each one marked `public`.

## What goes inside

The body of an anonymous class can have fields and several methods, like any class body. A field gives the object its own memory between calls.

```java
interface Ticker {
  int tick();
}

Ticker clock = new Ticker() {
  private int count = 0;

  @Override
  public int tick() {
    count++;
    return count;
  }
};
System.out.println(clock.tick());
System.out.println(clock.tick());
System.out.println(clock.tick());
```

```output
1
2
3
```

Nothing runs when the class body is written. The object is created once, when execution reaches the `new`, and each method runs only when somebody calls it. In the example, `tick` runs three times because it is called three times.

There are two things it cannot have or do:

- **No constructor.** A constructor is named after its class, and this class has no name. Give fields their starting values where you declare them.
- **No reuse.** You cannot write `new` for this class again elsewhere, because there is nothing to write.

You may add methods that the interface does not declare, but only code inside the body can call them. The variable's type is the interface, so from outside only the interface's methods are visible.

An anonymous class can also **extend a class**. `new Parent() { ... }` creates an object of an unnamed subclass, which can override methods:

```java
class Sign {
  public String text() {
    return "Open";
  }
}

Sign holiday = new Sign() {
  @Override
  public String text() {
    return "Closed today";
  }
};
System.out.println(holiday.text());
```

```output
Closed today
```

## Capturing local variables

The body of an anonymous class can read local variables and parameters from the method around it. This is called **capturing** the variable, and it is what makes these classes so convenient: no constructor is needed to pass the values in.

There is one rule. A captured local variable must be **effectively final**, which means it is given a value once and never changed afterwards. You do not have to write `final`. It is enough that you could.

```java
interface Check {
  boolean passes(int score);
}

int threshold = 70;
Check passing = new Check() {
  @Override
  public boolean passes(int score) {
    return score >= threshold;
  }
};
System.out.println(passing.passes(85));
System.out.println(passing.passes(60));
```

```output
true
false
```

Add an assignment to `threshold` anywhere in that method, even after the object is created, and the program stops compiling:

```java bad
interface Check {
  boolean passes(int score);
}

int threshold = 70;
Check passing = new Check() {
  public boolean passes(int score) {
    return score >= threshold;   // error: must be final or effectively final
  }
};
threshold = 80;
```

Capturing is different from passing an argument. The values that change from call to call arrive as parameters of the method, such as `score`. The values that are fixed when the object is made are captured, such as `threshold`.

The reason is that the object may keep the value and use it after the method has finished and the variable is gone. Java gives the object its own copy, and forbidding changes means the copy and the variable can never disagree.

The rule is about the **variable**. If a captured variable refers to a list or an array, you can still change what is inside it, because the variable keeps referring to the same object. Fields are not affected either: an anonymous class can change its own fields as often as it likes.

## Returning one from a method

An anonymous class is an expression, so a method can return it. The method becomes a small factory: each call creates a new object, and each object remembers the parameters from its own call.

```java
interface Rule {
  boolean allows(String word);
}

Rule startingWith(String prefix) {
  return new Rule() {
    @Override
    public boolean allows(String word) {
      return word.startsWith(prefix);
    }
  };
}

Rule re = startingWith("re");
Rule un = startingWith("un");
System.out.println(re.allows("redo"));
System.out.println(un.allows("redo"));
```

```output
true
false
```

`prefix` is a parameter that is never reassigned, so it can be captured. The method `startingWith` has returned before `allows` is ever called, and the object still knows its prefix. `re` and `un` are two objects with different captured values.

Compare this with a named class that does the same job. It would need a `private` field for the prefix and a constructor to fill it. Capturing does that work for you.

The caller knows only that it has a `Rule`. It could not name the class if it wanted to.

A method like this can only return an object, so its return type is the interface. That keeps the choice of class private to the method, and you can later replace the body with a named class without changing any caller.

## Passing one as an argument

You can also write the object directly where a parameter expects it. A common case is sorting in an order that is not the natural one. The library interface `Comparator<String>` has one method, `compare(a, b)`, whose result has the same sign meaning as `a.compareTo(b)`. A list's `sort` method accepts one.

```java
import java.util.ArrayList;
import java.util.Comparator;
import java.util.List;

List<String> fruit = new ArrayList<>(List.of("fig", "banana", "apple"));
fruit.sort(new Comparator<String>() {
  @Override
  public int compare(String a, String b) {
    return Integer.compare(a.length(), b.length());
  }
});
System.out.println(fruit);
```

```output
[fig, apple, banana]
```

Strings already have a natural order, alphabetical, and the `Comparator` does not change it. It supplies a second order for this one sort. Words that compare as 0, such as two of the same length here, keep the order they had before.

The closing `});` ends three things: the class body, the argument list of `sort`, and the statement.

Use an anonymous class when the code is short and used in one place. If it grows long, or a second place needs it, give it a name.

## Named or anonymous

| Question | Named class | Anonymous class |
| --- | --- | --- |
| Where can objects be created? | Anywhere the class is visible | Only at that one expression |
| Can it have a constructor? | Yes | No |
| How does it get outside values? | Parameters stored in fields | Captured variables |
| How many interfaces can it implement? | Any number | One |

An anonymous class can either implement one interface or extend one class, never both at once, because there is room for only one name after `new`.

## Recap

- `new Interface() { ... }` declares an unnamed class and creates one object of it.
- It must implement every method, as `public`. It can have fields but no constructor.
- It can also extend a class and override its methods.
- It can read local variables and parameters that are effectively final.
- Returned from a method, it keeps the values it captured.
- Only the methods of the declared type can be called from outside.
