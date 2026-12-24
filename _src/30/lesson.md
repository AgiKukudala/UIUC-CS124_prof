---
summary: Turn a real system into classes by choosing names, state and methods before writing code, then use records for simple bundles of data.
---

## Start with sentences

You now have the tools to write a class. The harder question is which class to write. Give two people the same task and they can produce very different designs, and one of them will be much easier to work with. Choosing how to represent something from the real world in a program is called **data modeling**.

Take a dormitory laundry room. Before writing any Java, describe it in plain sentences:

- The room has a few washers, each with a number.
- A student puts clothes in a free washer and starts it. A cycle takes 30 minutes.
- While it runs, nobody else can use it.
- When it finishes, the clothes stay inside until their owner collects them.
- Students want to know which washer is free.

Writing this down exposes decisions that code would hide. The fourth sentence matters: a finished washer is not a free washer. A design that misses it will happily let a second student start a wash on top of somebody's wet clothes.

A model also leaves things out. The color of the washer, the price of soap and the noise it makes are all real, and none of them changes what this program has to do. Keep what your questions need.

## Classes and names

In a description like this, the **nouns** that have their own information and behavior are candidates for classes, and the **verbs** are candidates for methods.

| Word | In the program | Why |
| --- | --- | --- |
| washer | class `Washer` | it has a number, a condition and actions |
| room | class `LaundryRoom` | it holds washers and answers questions about all of them |
| student | a `String` name | the program only needs to tell owners apart |
| minutes | an `int` field | a single number with no behavior |

Not every noun deserves a class. A student would, if the program had to remember phone numbers or account balances. Here a name is enough, and a class with one field and nothing to do would only add work.

Names are part of the design. `Washer` says what one object is, so class names are singular nouns. `start` and `collect` say what happens. A class called `LaundryManager` or a method called `process` tells a reader almost nothing.

## Choosing the state

Now decide what each washer must **remember**. A first attempt often records every word in the description:

```java part
class Washer {
  boolean free;
  boolean running;
  boolean finished;
  int minutesLeft;
  String owner;
}
```

This stores the same facts several times. What would `free` and `running` both being `true` mean? What about `finished` with 12 minutes left? Every method would have to keep all five fields in agreement, and one forgotten line produces a washer that cannot exist.

Look for the smallest set of facts from which the rest follows. Here two are enough besides the number: who has clothes in the washer, and how many minutes remain.

| `owner` | `minutesLeft` | Meaning |
| --- | --- | --- |
| `null` | 0 | free |
| a name | above 0 | running |
| a name | 0 | finished, waiting for collection |

The other three "fields" become methods that calculate their answer. A value that is calculated on request can never disagree with the data it comes from.

## Choosing the methods

Fields say what a washer is. Methods say what can happen to it. Go through the verbs, and for each one ask who may do it, when, and what happens otherwise:

- `start(student)` works only on a free washer.
- `collect(student)` works only for the owner, after the cycle is done.
- `tick(minutes)` lets time pass.
- `isFree()` and `isDone()` answer questions.

There is no `setOwner` and no `setMinutesLeft`. A setter would let other code skip the rules, such as taking over a running washer. Offering actions from the real system keeps the object in one of the three rows of the table. Each rule lives in the class that owns the data.

Before writing code, test the design on paper by walking through stories. Dee starts a wash and Lou tries to use the same machine: `start` finds an owner and refuses. The cycle ends and Lou tries to collect: the name does not match. Dee never comes back: the washer stays occupied, which is what really happens, and if the room wants a rule for abandoned clothes, that is a new action to design. A story your methods cannot handle is much cheaper to find now than after the code is written.

## The finished class

With the decisions made, the code is short:

```java
public class Washer {
  public static final int CYCLE_MINUTES = 30;

  private final int number;
  private String owner;
  private int minutesLeft;

  public Washer(int number) {
    this.number = number;
  }

  public int getNumber() {
    return number;
  }

  public boolean isFree() {
    return owner == null;
  }

  public boolean isDone() {
    return owner != null && minutesLeft == 0;
  }

  public boolean start(String student) {
    if (student == null || !isFree()) {
      return false;
    }
    owner = student;
    minutesLeft = CYCLE_MINUTES;
    return true;
  }

  public void tick(int minutes) {
    minutesLeft = Math.max(0, minutesLeft - minutes);
  }

  public boolean collect(String student) {
    if (!isDone() || !owner.equals(student)) {
      return false;
    }
    owner = null;
    return true;
  }
}

Washer washer = new Washer(1);
System.out.println(washer.start("Dee"));
System.out.println(washer.start("Lou"));
washer.tick(45);
System.out.println(washer.isFree() + " " + washer.isDone());
System.out.println(washer.collect("Lou"));
System.out.println(washer.collect("Dee"));
System.out.println(washer.isFree());
```

```output
true
false
false true
false
true
true
```

Notice the choices in the details. `number` is `final` because a washer is never renumbered. The cycle length is a constant, not a 30 buried in `start`. `Math.max` stops the time at 0 without an `if`; using a library method is better than rewriting it. Each method is a few lines long and does one job, which makes a mistake easy to spot.

Each row of the state table is also a test. After `new`, the washer should be free. After `start`, it should be neither free nor done. After enough time it should be done and still not free. A model with few fields has few combinations to check, which is another reason to store no more than you need.

## Objects working together

The room holds the washers and handles questions that no single washer can answer. It does not reach into their fields. It asks each one:

```java part
public class LaundryRoom {
  private Washer[] washers;

  public LaundryRoom(int count) {
    washers = new Washer[count];
    for (int i = 0; i < count; i++) {
      washers[i] = new Washer(i + 1);
    }
  }

  public Washer findFree() {
    for (Washer washer : washers) {
      if (washer.isFree()) {
        return washer;
      }
    }
    return null;
  }

  public void tick(int minutes) {
    for (Washer washer : washers) {
      washer.tick(minutes);
    }
  }
}
```

The room is responsible for the collection, and each washer is responsible for itself. If the rule for being free changes, only `Washer` changes. `findFree` returns `null` when every washer is taken, so its caller has to check for that.

Notice which questions went where. "Is this washer free?" is about one washer. "Which washer is free?" is about all of them, so it belongs to the room. When you are unsure where a method goes, look at what it needs to read. If it needs one object's fields, it belongs to that object's class. If it needs to compare or search many objects, it belongs to whatever holds them.

The program that uses the room never sees the array. Tomorrow the washers could be kept in a `List` instead, and only `LaundryRoom` would need editing.

## Records

Some types are only a bundle of values: a point, a date, one line of a receipt. They are fixed once made and need no rules to change them. For these, Java has the **record**. One line declares the whole thing:

```java
record Wash(String student, int washer) {
}

Wash first = new Wash("Dee", 2);
Wash again = new Wash("Dee", 2);
System.out.println(first.student() + " used " + first.washer());
System.out.println(first);
System.out.println(first.equals(again));
```

```output
Dee used 2
Wash[student=Dee, washer=2]
true
```

From the names in parentheses, Java creates private `final` fields, a constructor that fills them, and an **accessor** method for each, named like the field without `get`. It also makes printing show the contents, and makes `equals` compare the contents, so two records with equal values are equal.

A record cannot be changed. There are no setters, and assigning to a field is a compile error even from inside the record's own methods:

```java bad
record Wash(String student, int washer) {
  void move() {
    washer = 3;
  }
}
```

To get a different value, make a new record. You may add methods that compute from the fields inside the braces, such as a `describe` method that returns a sentence about the wash.

A record also saves you from writing code that is easy to get wrong. The same `Wash` as an ordinary class would need two fields, a constructor, two methods to read them, and more for printing and comparing. Use a record for data that never changes, and a class for something like a washer, whose state changes over time under rules.

## Recap

- Data modeling means choosing classes, state and methods to represent a real system.
- Describe the system in sentences first. Nouns suggest classes and verbs suggest methods.
- Store the fewest facts that determine everything else, and calculate the rest.
- Offer methods for real actions instead of setters, and keep each rule in the class that owns the data.
- Keep methods short, and use library methods instead of rewriting them.
- A record is a short declaration of an unchangeable bundle of data, with a constructor, accessors, printing and `equals` included.
