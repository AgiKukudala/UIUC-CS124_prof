---
summary: Abstract classes and interfaces let you write code that works with many kinds of objects by stating what they can do, with `Comparable` as the main example.
---

## A superclass with nothing to say

Suppose a city recycling centre charges for what people drop off. Appliances are priced one way, paint cans another way, and every kind of item has a fee. Inheritance lets you handle them together: make a superclass `DropOff`, give it a method `feeCents`, and override that method in each subclass.

The trouble is the superclass itself. What should `DropOff.feeCents` return?

```java
public class DropOff {
  public int feeCents() {
    return 0;
  }
}

public class PaintCans extends DropOff {
  public int feeCents(int howMany) {
    return howMany * 50;
  }
}

DropOff item = new PaintCans();
System.out.println(item.feeCents());
```

```output
0
```

The 0 is a made-up answer. Worse, the author of `PaintCans` tried to override the method but gave it a parameter, which makes it a different method. Nothing complained, and paint is now free. A superclass should be able to say "every subclass has this method, and I have no sensible version of my own". Java has two tools for saying that.

## Abstract classes

An **abstract method** is a method with a header and no body: it ends with a semicolon where the braces would be. A class that has one must itself be declared `abstract`, and an **abstract class** is one that cannot be used to create objects.

```java
public abstract class DropOff {
  public abstract int feeCents();

  public String receipt() {
    return "Fee: " + feeCents() + " cents";
  }
}

public class PaintCans extends DropOff {
  private int cans;

  public PaintCans(int setCans) {
    cans = setCans;
  }

  @Override
  public int feeCents() {
    return cans * 50;
  }
}

DropOff item = new PaintCans(3);
System.out.println(item.receipt());
```

```output
Fee: 150 cents
```

Three things changed:

- `new DropOff()` is now a compile error. There is no such thing as a drop-off that is not some particular kind.
- A subclass that can be instantiated **must** override `feeCents`. If `PaintCans` forgets, or gets the parameters wrong, the class does not compile.
- `receipt` can call `feeCents` even though `DropOff` has no body for it. Whatever object `receipt` runs on is from a concrete subclass, so there is always a real version to run.

An abstract class can still have fields, constructors and ordinary methods. Its subclasses inherit them as usual, and a subclass calls the constructor with `super(...)`. You can also declare variables, parameters and arrays of the abstract type. You just cannot write `new` followed by its name.

## What an object can do

An abstract class says what something **is**: a `PaintCans` is a `DropOff`. A class can extend only one superclass, so this works for one family at a time.

Often you care about something narrower: what an object **can do**. A door, a suitcase and a phone have nothing in common as things, but each can be locked. An **interface** is a named list of methods that a class promises to provide. Here is one:

```java
interface Lockable {
  void lock();

  boolean isLocked();
}
```

It has method headers and no bodies, and no fields that hold an object's state. It describes an ability and does not say how the ability works. The methods in an interface are public without your writing the word.

A class can extend only one superclass, but it can implement many interfaces.

A class that makes the promise says so with `implements` in its header, and then provides every method. Writing such classes is the subject of the next lesson. Here the job is **using** them, which is something you can do knowing only the interface.

!!! note "You cannot create an interface"
    `new Lockable()` is a compile error. An interface has no method bodies and no constructor, so there is nothing to build. You create an object of a class that implements it.

## An interface as a type

An interface name is a type. You can use it for a variable, a parameter, a return type, or the elements of an array, and the variable can refer to an object of **any** class that implements the interface.

```java
interface Lockable {
  void lock();

  boolean isLocked();
}

class Door implements Lockable {
  private boolean locked = false;

  public void lock() {
    locked = true;
  }

  public boolean isLocked() {
    return locked;
  }

  public void knock() {
    System.out.println("Knock knock");
  }
}

class Suitcase implements Lockable {
  private boolean locked = false;

  public void lock() {
    locked = true;
  }

  public boolean isLocked() {
    return locked;
  }
}

void lockAll(Lockable[] things) {
  for (Lockable thing : things) {
    thing.lock();
  }
}

Door front = new Door();
Suitcase bag = new Suitcase();
lockAll(new Lockable[] {front, bag});
System.out.println(front.isLocked() + " " + bag.isLocked());
```

```output
true true
```

`lockAll` has never heard of doors or suitcases. It works today, and it will work for a bicycle class that somebody writes next year, as long as that class implements `Lockable`. This is polymorphism again: the variable's type is the interface, and the method that runs belongs to the object.

The type of the variable also limits what you may call. Through a `Lockable` variable you can call only the methods of `Lockable` (and those every object has, such as `toString` and `equals`):

```java bad
interface Lockable {
  void lock();
}

class Door implements Lockable {
  public void lock() {}

  public void knock() {}
}

Lockable thing = new Door();
thing.knock();   // error: cannot find symbol
```

The object really is a `Door`, but the compiler checks calls against the type of the variable. If you need `knock`, you have to know that it is a door and say so with a cast or `instanceof`, as with superclasses.

The practical gain is that the set of classes can grow without the code that uses them changing. Each new class only has to keep the promise in the interface.

## Interfaces you already use

You have been using interfaces since lists. `List` is an interface, and `ArrayList` is one class that implements it. That is why you write:

```java
import java.util.ArrayList;
import java.util.List;

List<String> names = new ArrayList<>();
names.add("Noor");
System.out.println(names);
```

```output
[Noor]
```

The left side says what the code needs: something that behaves like a list. The right side chooses which class does the work. `new List<>()` would not compile. `Map` and `Set` are interfaces too, with `HashMap` and `HashSet` as classes that implement them.

A method that takes a `List<String>` accepts any kind of list, which is why parameters are usually declared with the interface and not with `ArrayList`.

## Ordering with `Comparable`

Java cannot use `<` on objects. `"ant" < "bee"` does not compile. Objects that have a **natural ordering**, one obvious way to be sorted such as smallest to largest for numbers, say so by implementing the interface `Comparable`, which has one method:

```text
int compareTo(other)
```

`a.compareTo(b)` answers "where does `a` stand compared with `b`?" with the **sign** of an `int`:

| Result | Meaning |
| --- | --- |
| Negative | `a` comes before `b` (`a` is smaller) |
| Zero | Neither comes first |
| Positive | `a` comes after `b` (`a` is larger) |

`String`, `Integer`, `Double` and many other library classes implement it.

```java
System.out.println("ant".compareTo("bee") < 0);
System.out.println("cat".compareTo("cat"));
Integer ten = 10;
System.out.println(ten.compareTo(3) > 0);
```

```output
true
0
true
```

Test the result with `< 0`, `== 0` or `> 0`. Never test for exactly `-1` or `1`: a class may return any negative or positive number. `"a".compareTo("d")` is `-3`, the distance between the two letters.

Strings are compared character by character using their numeric codes, so every capital letter comes before every small one: `"Zoo"` comes before `"apple"`.

## One method for many types

Because the promise is the same for every class, you can write one method that works for all of them. This one finds the largest value in an array of anything comparable:

```java
Comparable largest(Comparable[] values) {
  Comparable best = values[0];
  for (Comparable value : values) {
    if (value.compareTo(best) > 0) {
      best = value;
    }
  }
  return best;
}

String[] words = {"kite", "yarn", "map"};
Integer[] numbers = {4, 19, 7};
System.out.println(largest(words));
System.out.println(largest(numbers));
```

```output
yarn
19
```

It is the best-so-far pattern, with `compareTo(best) > 0` in place of `>`.

Writing `Comparable` with no angle brackets is called using the **raw** type. It is fine for now and common in older code, but the compiler cannot check that the two values being compared are the same kind of thing. `"ten".compareTo(10)` through raw variables compiles and then throws a `ClassCastException`:

```java throws
Comparable word = "ten";
Comparable number = 10;
System.out.println(word.compareTo(number));
```

Lesson 42 writes a type in angle brackets, as in `Comparable<Book>`, so that the compiler catches this, and lessons 66 and 68 explain such generic types in full. The library also uses `compareTo` itself: `Arrays.sort` puts an array of strings or numbers into order by asking the elements to compare themselves.

## Recap

- An `abstract` class cannot be instantiated. A concrete subclass must implement all of its abstract methods.
- An interface is a list of methods that a class promises to provide. It describes what objects can do.
- A class extends at most one class and can implement many interfaces.
- `Comparable` gives a class its natural ordering.
- An interface name works as a type. A variable of that type can refer to any object whose class implements it.
- The type of the variable decides which methods you may call; the object decides which version runs.
- `List`, `Set` and `Map` are interfaces.
- `a.compareTo(b)` is negative, zero or positive as `a` is before, level with, or after `b`. Check the sign, not for `1` or `-1`.
