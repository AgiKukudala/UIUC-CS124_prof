---
summary: Inheritance lets one class build on another with `extends`, so shared fields and methods are written once and only the differences are added or replaced.
---

## Two classes, mostly the same

A boathouse rents out rowing boats and kayaks. Both kinds of rental record who took the boat and for how many hours. A kayak rental also records how many paddles went out with it. Written as two separate classes, they come out like this:

```java
public class BoatRental {
  private String renter;
  private int hours;

  public BoatRental(String setRenter, int setHours) {
    renter = setRenter;
    hours = setHours;
  }

  public int getHours() {
    return hours;
  }
}

public class KayakRental {
  private String renter;
  private int hours;
  private int paddles;

  public KayakRental(String setRenter, int setHours, int setPaddles) {
    renter = setRenter;
    hours = setHours;
    paddles = setPaddles;
  }

  public int getHours() {
    return hours;
  }
}
```

Most of the second class is a copy of the first. Copies drift apart: you fix a bug in `getHours` in one class and forget the other. What you want to say is "a kayak rental is a boat rental, plus paddles". Java lets you say exactly that.

## `extends`: building on a class

When a class is declared with `extends`, it receives the fields and methods of another class without writing them again. This is **inheritance**. The class being built on is the **superclass**, and the new class is the **subclass**. You will also hear them called the **parent** class and the **child** class.

```java
public class BoatRental {
  private int hours = 2;

  public int getHours() {
    return hours;
  }
}

public class KayakRental extends BoatRental {
  private int paddles = 1;

  public int getPaddles() {
    return paddles;
  }
}

KayakRental rental = new KayakRental();
System.out.println(rental.getHours());
System.out.println(rental.getPaddles());
```

```output
2
1
```

`KayakRental` never mentions `getHours`, yet you can call it on a kayak rental. The method was **inherited**. A `KayakRental` object is one object that holds both `hours` and `paddles`.

The arrangement only goes one way. A plain `BoatRental` has no `getPaddles`:

```java bad
public class BoatRental {
}

public class KayakRental extends BoatRental {
  public int getPaddles() {
    return 1;
  }
}

BoatRental plain = new BoatRental();
System.out.println(plain.getPaddles());   // error: cannot find symbol
```

A good test before writing `extends` is to read it aloud as "is a". A kayak rental is a boat rental, so it fits. A paddle is not a boat rental, so a `Paddle` class should not extend it just to borrow a method. A class can extend only **one** superclass, but that superclass may extend another one, and everything is passed down the whole chain.

### Chains of classes

Because a subclass can be extended too, inheritance can go several levels deep. The classes above yours, all the way up, are its **ancestors**, and the classes below it are its **descendants**. Each class names only one parent, and the chain can never loop back on itself: Java rejects `class A extends B` if `B` already descends from `A`. A method declared at the top is available all the way down:

```java
public class BoatRental {
  public String dock() {
    return "north dock";
  }
}

public class KayakRental extends BoatRental {
}

public class SeaKayakRental extends KayakRental {
}

System.out.println(new SeaKayakRental().dock());
```

```output
north dock
```

Java looks for `dock` in `SeaKayakRental`, does not find it, moves up to `KayakRental`, and then up to `BoatRental`. That search from the object's own class upward is worth remembering, because the same search decides which method runs when several classes in a chain declare one with the same name. The closest one wins.

The relationship is also permanent and applies to the whole class. You cannot inherit some methods and leave others behind. If half of the superclass makes no sense for your new class, that is a sign that it is not really a kind of that thing, and giving it a field of the other type is a better design than extending it.

## Constructors and `super(...)`

Constructors are **not** inherited. Each subclass needs its own way to be created, and part of that job is setting up the fields that belong to the superclass. It does this by calling a superclass constructor with `super(...)`:

```java
public class BoatRental {
  private String renter;

  public BoatRental(String setRenter) {
    renter = setRenter;
    System.out.println("boat part ready");
  }

  public String getRenter() {
    return renter;
  }
}

public class KayakRental extends BoatRental {
  private int paddles;

  public KayakRental(String setRenter, int setPaddles) {
    super(setRenter);
    paddles = setPaddles;
    System.out.println("kayak part ready");
  }
}

KayakRental rental = new KayakRental("Noor", 2);
System.out.println(rental.getRenter());
```

```output
boat part ready
kayak part ready
Noor
```

Read the output from the top. `new KayakRental(...)` enters the `KayakRental` constructor, whose first line runs the whole `BoatRental` constructor. Only then does the rest of the subclass constructor run. The superclass part of an object is always finished before the subclass adds to it.

Two rules come with `super(...)`. It must be the **first statement** in the constructor. And if you leave it out, Java inserts a call to `super()` with no arguments for you. When the superclass has no constructor without parameters, that hidden call fails:

```java bad
public class BoatRental {
  public BoatRental(String renter) {
  }
}

public class KayakRental extends BoatRental {
  public KayakRental() {
    System.out.println("new kayak");   // error: super() does not exist
  }
}
```

The fix is to write `super(...)` yourself and give it the arguments that the superclass asks for. A subclass with no constructor at all has the same problem, because its default constructor also calls `super()`.

This order is not a formality. The subclass is built on top of the superclass, so its constructor may want to use inherited methods, and those methods need the superclass fields to hold their values already. In a chain of three classes, the constructor at the top finishes first, then the middle one, then the one at the bottom, even though `new` named only the bottom one.

## `private` and `protected`

A subclass object contains the superclass's private fields, but the subclass's **code** cannot name them. `private` still means "only inside the class that declares it":

```java bad
public class BoatRental {
  private int hours = 3;
}

public class KayakRental extends BoatRental {
  public int minutes() {
    return hours * 60;   // error: hours has private access in BoatRental
  }
}
```

Usually the right fix is to go through a public method, such as a getter. Java also offers a third visibility modifier. A `protected` field or method can be used inside its own class and inside subclasses:

```java
public class BoatRental {
  protected int hours = 3;
}

public class KayakRental extends BoatRental {
  public int minutes() {
    return hours * 60;
  }
}

System.out.println(new KayakRental().minutes());
```

```output
180
```

| Modifier | Same class | Subclass | Unrelated code far away |
| --- | --- | --- | --- |
| `private` | yes | no | no |
| `protected` | yes | yes | no |
| `public` | yes | yes | yes |

"Far away" means in another package. `protected` also opens the member to other classes in the same package, which includes everything in the small programs on this page. Use it sparingly. A `protected` field can be changed by any subclass without going through your checks, so private fields with a `protected` or public method are usually safer.

## Overriding a method

A subclass can replace an inherited method by declaring one with the same name and the same parameter types. This is called **overriding**.

```java
public class BoatRental {
  public int price(int hours) {
    return hours * 10;
  }
}

public class KayakRental extends BoatRental {
  @Override
  public int price(int hours) {
    return hours * 12;
  }
}

System.out.println(new BoatRental().price(2));
System.out.println(new KayakRental().price(2));
```

```output
20
24
```

Each object uses the version from its own class. The line `@Override` is an **annotation**, a note to the compiler. It says "I mean to replace a method from above", and the compiler checks that you really did. An overriding method also may not be less visible than the one it replaces, so a `public` method stays `public`.

Without the annotation, a small typo goes unnoticed. You end up with a second, unrelated method, and the inherited one keeps running. With the annotation, the typo is an error:

```java bad
public class BoatRental {
  public int price(int hours) {
    return hours * 10;
  }
}

public class KayakRental extends BoatRental {
  @Override
  public int prise(int hours) {   // error: nothing to override
    return hours * 12;
  }
}
```

Changing the parameter types has the same effect as changing the name. `price(double hours)` would be an overload that sits next to `price(int hours)`, not a replacement for it.

## Extending a method with `super`

Often the subclass does not want to throw the old behavior away. It wants the old answer and something more. `super.price(hours)` runs the superclass's version of the method on the same object:

```java
public class BoatRental {
  public int price(int hours) {
    return hours * 10;
  }
}

public class KayakRental extends BoatRental {
  @Override
  public int price(int hours) {
    return super.price(hours) + 5;
  }
}

System.out.println(new KayakRental().price(3));
```

```output
35
```

If the base rate changes to 11, the kayak price follows without an edit.

!!! warning "Common mistake: forgetting `super.`"
    Inside `KayakRental.price`, writing `price(hours) + 5` calls the method that is already running. It calls itself again and again until the program stops with a `StackOverflowError`.

## `Object` and `toString`

A class with no `extends` still has a superclass: `Object`. Every class in Java inherits from it, directly or through a chain. That is why every object has a method called `toString`, even if you never wrote one. `println` calls it when you print an object. Other methods, such as `equals` and `hashCode`, are inherited from `Object` in the same way.

The inherited version gives the class name, an `@`, and a code that identifies the object, something like `BoatRental@5ca881b5`. That is rarely useful, so override it:

```java
public class BoatRental {
  private String renter;

  public BoatRental(String setRenter) {
    renter = setRenter;
  }

  @Override
  public String toString() {
    return "boat for " + renter;
  }
}

public class KayakRental extends BoatRental {
  public KayakRental(String setRenter) {
    super(setRenter);
  }

  @Override
  public String toString() {
    return "kayak, " + super.toString();
  }
}

System.out.println(new BoatRental("Ada"));
System.out.println(new KayakRental("Ben"));
```

```output
boat for Ada
kayak, boat for Ben
```

The method must be exactly `public String toString()`. It **returns** the text and does not print it. Printing happens wherever the object is used.

## Recap

- `class B extends A` gives `B` the fields and methods of `A`. Use it only when a `B` is an `A`. A class has one direct superclass.
- Constructors are not inherited. `super(...)` calls a superclass constructor and must come first. If you omit it, Java calls `super()`.
- The superclass constructor finishes before the rest of the subclass constructor runs.
- A subclass cannot use the superclass's `private` members by name. It can use `protected` and `public` ones.
- Overriding replaces a method with the same name and parameter types. `@Override` makes the compiler check it.
- `super.method()` runs the superclass version.
- Every class descends from `Object`. Override `public String toString()` to control how your objects print.
