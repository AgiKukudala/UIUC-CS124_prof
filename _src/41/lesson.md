---
summary: Write classes that implement interfaces, keep every part of the contract, implement several at once, and use an interface to hide how something works.
---

## Getting your class accepted

Using an interface is half of the story. A method that takes a `Greeter` works with any greeter, including ones that did not exist when it was written. This lesson is about being the author of one of those classes, and about writing interfaces of your own.

The difference is a matter of which side you are on:

| Role | What you write | What you need to know |
| --- | --- | --- |
| Using an interface | Code that calls its methods | What the methods promise |
| Implementing an interface | A class that provides the methods | The exact headers, and what is promised |

## Writing `implements`

Declaring an interface looks like declaring a class, with the word `interface` and method headers that end in semicolons. A class takes on the promise by writing `implements` and the interface name after its own name, then defining each method.

```java
interface Greeter {
  String greet(String name);
}

class Formal implements Greeter {
  public String greet(String name) {
    return "Good evening, " + name + ".";
  }
}

class Casual implements Greeter {
  public String greet(String name) {
    return "Hey " + name + "!";
  }
}

void welcome(Greeter greeter) {
  System.out.println(greeter.greet("Amara"));
}

welcome(new Formal());
welcome(new Casual());
```

```output
Good evening, Amara.
Hey Amara!
```

`welcome` was written against `Greeter`. The two classes supply different behavior behind the same method header, and `welcome` needs no `if` to tell them apart.

An implementing class is an ordinary class in every other way. It can have private fields, a constructor, and methods that the interface never mentions.

## Keeping the whole contract

The list of method headers in an interface is called its **contract**, and the compiler holds you to all of it. Leave one method out and the class is rejected:

```java bad
interface Counter {
  void click();

  int count();
}

class Turnstile implements Counter {
  private int clicks = 0;

  public void click() {
    clicks++;
  }
  // error: Turnstile does not override the abstract method count()
}
```

Each method must match: the same name, the same parameter types in the same order, and a compatible return type. A method that differs in its parameters is a separate overload, and the contract is still unfulfilled.

The method must also be **`public`**. Interface methods are public even though you do not write the word there, and a class may not make a promised method less visible than that:

```java bad
interface Counter {
  int count();
}

class Turnstile implements Counter {
  int count() {   // error: attempting to assign weaker access privileges
    return 0;
  }
}
```

!!! warning "Common mistake: forgetting `public`"
    This is a very common error when implementing an interface. The interface line shows no `public`, so it is natural to copy it as it is. In the class you have to add the word.

Write `@Override` above each implementing method. It asks the compiler to confirm that the method really comes from an interface or superclass, so a misspelled name is reported on the line where it happened.

The compiler checks headers, not meaning. An interface usually has rules that Java cannot express, such as "`count` returns the number of clicks so far". Returning `-5` would compile and still break the promise. State such rules in a comment on the interface, and follow them.

## Declaring your own interface

Write an interface when some code needs an ability and more than one class can offer it. Start from the code that will use it, and ask what the smallest set of methods is that it needs. Every method you add is one more thing that every implementer has to write, so a small interface is easier to satisfy and more classes can offer it.

Name an interface after the role it describes. Many names describe an ability, such as `Comparable` or `Lockable`; others are nouns for a job, such as `Listing` or `Greeter`.

Here a report prints anything that has a title and a number of pages, so the interface asks only those two questions:

```java
interface Listing {
  String title();

  int pages();
}

class Comic implements Listing {
  @Override
  public String title() {
    return "Moon Moth";
  }

  @Override
  public int pages() {
    return 32;
  }
}

class Atlas implements Listing {
  private int maps;

  Atlas(int setMaps) {
    maps = setMaps;
  }

  @Override
  public String title() {
    return "Island Atlas";
  }

  @Override
  public int pages() {
    return maps * 2;
  }
}

void report(Listing item) {
  System.out.println(item.title() + ": " + item.pages());
}

report(new Comic());
report(new Atlas(45));
```

```output
Moon Moth: 32
Island Atlas: 90
```

One class stores nothing and the other calculates from a field. The report cannot tell, and does not need to.

### Implementing a library interface

The interface does not have to be yours. `Arrays.sort` can put objects of your own class in order if the class implements `Comparable`, because sorting works by calling `compareTo`. You decide what "comes first" means:

```java
import java.util.Arrays;

class Plank implements Comparable {
  private int length;

  Plank(int setLength) {
    length = setLength;
  }

  public int length() {
    return length;
  }

  @Override
  public int compareTo(Object other) {
    Plank plank = (Plank) other;
    return Integer.compare(length, plank.length);
  }
}

Plank[] pile = {new Plank(90), new Plank(30), new Plank(60)};
Arrays.sort(pile);
System.out.println(pile[0].length() + " " + pile[2].length());
```

```output
30 90
```

The raw interface hands `compareTo` an `Object`, so the method casts it first. `Integer.compare(a, b)` returns a negative number, zero or a positive number as `a` is less than, equal to or greater than `b`. The next lesson shows how to avoid the cast.

## Several interfaces at once

A class can extend only one superclass, but it can implement **as many interfaces as it likes**, separated by commas. It then has to provide every method of every one.

```java
interface Chargeable {
  void charge();
}

interface Rideable {
  String ride(int blocks);
}

class Scooter implements Chargeable, Rideable {
  private int battery = 0;

  @Override
  public void charge() {
    battery = 10;
  }

  @Override
  public String ride(int blocks) {
    int moved = Math.min(blocks, battery);
    battery = battery - moved;
    return "Rode " + moved + " blocks";
  }
}

Scooter mine = new Scooter();
Chargeable plug = mine;
Rideable wheels = mine;
plug.charge();
System.out.println(wheels.ride(25));
```

```output
Rode 10 blocks
```

There is only one scooter. `plug` and `wheels` are two views of it, and each view shows the methods of one interface. Calling `plug.ride(25)` would not compile, even though the object behind `plug` can ride. Charging through one view changes the battery that the other view uses, because both lead to the same fields.

Several small interfaces are usually better than one large one. A charging station needs only `Chargeable`, so it can also accept a phone, which has no way to be ridden. A class can also combine both kinds of parent: `class EBike extends Bicycle implements Chargeable`, with `extends` written first.

## The abstraction barrier

A variable typed as an interface works as an **abstraction barrier**: code on one side knows what can be asked for, and code on the other side decides how it is done. Through the barrier, only the interface's methods are visible.

```java bad
interface Greeter {
  String greet(String name);
}

class Robot implements Greeter {
  @Override
  public String greet(String name) {
    return "BEEP " + name;
  }

  public void recharge() {}
}

Greeter helper = new Robot();
helper.recharge();   // error: Greeter has no method recharge
```

The barrier works in both directions. Someone who writes code against `Greeter` does not have to read `Robot` to use it, and someone who rewrites the inside of `Robot` does not have to find the callers, as long as `greet` still does what the interface says.

The barrier is useful because of what it forbids. Code that has only a `Greeter` cannot come to depend on robots, so you can replace the robot with any other greeter by changing the one line that creates it.

You can get back through the barrier with `if (helper instanceof Robot robot)`, after which `robot.recharge()` compiles. Do this rarely. Code full of such checks depends on the particular classes again, and the interface no longer buys anything.

A good test of the design is to imagine a second implementation. If it would be awkward to write because the interface mentions details of the first one, the barrier is leaking those details.

## Using against implementing

It helps to say which job you are doing before you write code.

- **As the implementer**, you write `class X implements Y`, make each method `public`, and keep the promises. You do not know who will call you, so each method has to behave for any legal argument.
- **As the user**, you declare parameters and variables with the interface type and call only its methods. You do not know which class you have, so rely only on what the interface promises.

One program often contains both. `welcome` above is a user of `Greeter`, and `Formal` is an implementer. Neither mentions the other, which is why either can change without the other changing.

An interface is also a good first thing to write when you work with someone else. Agree on the headers, and one person can write the classes while the other writes the code that uses them.

## Recap

- `class Name implements Interface` promises to provide every method of the interface.
- Implementing methods must be `public` and must match the name and parameter types. Use `@Override`.
- The compiler checks the headers. You are responsible for the meaning.
- A class that implements `Comparable` can be sorted by `Arrays.sort`, using your `compareTo`.
- A class can extend one class and implement many interfaces.
- Through an interface-typed variable you can call only what the interface declares.
- Users depend on the interface, implementers fulfil it, and neither needs to know the other.
