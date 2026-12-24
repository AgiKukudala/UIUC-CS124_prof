---
summary: Use this to name the current object, and static to give a class fields, methods and constants that belong to no single instance.
---

## Naming the current object

In a setter such as `void setCents(int cents) { cents = cents; }`, the parameter hides the field, and both sides of the `=` mean the parameter. So far you have avoided this by giving the parameter a different name. Java has another way.

Inside an instance method or a constructor, the keyword **`this`** refers to the object being worked on: the receiver of the method, or the object being built. So `this.cents` means "the field `cents` of this object", even when a parameter has the same name.

```java
public class GiftCard {
  private int cents;

  public GiftCard(int cents) {
    this.cents = cents;
  }

  public void setCents(int cents) {
    this.cents = cents;
  }

  public int getCents() {
    return cents;
  }
}

GiftCard card = new GiftCard(500);
card.setCents(800);
System.out.println(card.getCents());
```

```output
800
```

Read `this.cents = cents;` from right to left: take the parameter and store it in this object's field. Where nothing hides the field, as in `getCents`, plain `cents` already means `this.cents`, and you can leave `this` out. Most Java code uses the style above in constructors and setters.

`this` is not a variable you declare, and you cannot assign to it. It is supplied by Java on every call: in `card.setCents(800)`, it refers to the same object as `card` for as long as the method runs, and in a call on another card it refers to that one.

Some people write `this.` in front of every field, even where nothing is hidden. That is legal and changes nothing. What matters is that you do not leave it out where a parameter has the field's name, because the compiler will not warn you.

## Passing the object itself

`this` is a reference like any other, so you can do more with it than add a dot. You can store it, pass it to a method, or return it. That is needed when an object has to tell another object about itself.

```java
public class Player {
  private String name;
  private Player rival;

  public Player(String name) {
    this.name = name;
  }

  public void challenge(Player other) {
    this.rival = other;
    other.rival = this;
  }

  public String getRivalName() {
    return rival.name;
  }
}

Player ana = new Player("Ana");
Player ben = new Player("Ben");
ana.challenge(ben);
System.out.println(ana.getRivalName());
System.out.println(ben.getRivalName());
```

```output
Ben
Ana
```

During the call `ana.challenge(ben)`, `this` is Ana's object and `other` is Ben's. The line `other.rival = this;` stores a reference to Ana in Ben's field. No new player is created. Without `this`, the method would have no way to name the object it was called on.

An object can also return `this`. A method that ends with `return this;` hands its caller the very object it was called on, which lets calls be chained one after another, each working on the same object.

## Static methods

Every method you have written inside a class works on an object. Some methods have no use for one. Converting a temperature needs the number you pass in and nothing that any particular object stores.

A method marked **`static`** belongs to the class itself, not to any instance. It is also called a **class method**. You call it with the class name before the dot, and no `new` is needed:

```java
public class Temperature {
  public static double toFahrenheit(double celsius) {
    return celsius * 9 / 5 + 32;
  }
}

System.out.println(Temperature.toFahrenheit(25));
```

```output
77.0
```

You have called static methods many times. In `Math.max(3, 8)` and `Integer.parseInt("42")`, `Math` and `Integer` are class names, and no `Math` object ever exists.

A static method is a good fit when the result depends only on the arguments, or only on information that belongs to the whole class. Such a method is easy to test, since there is nothing to set up first. It can still return objects, call other static methods by name and use `new`.

A class can mix both kinds of method. Some classes, like `Math`, hold nothing but static methods and are never instantiated. Most classes you write will be the other way round, with instance methods and perhaps one or two static helpers.

## Static code has no `this`

A static method is not called on an object, so inside it there is no `this`. It follows that it cannot use an instance field, or call an instance method, by name alone. Which object's field would it be?

```java bad
public class Counter {
  private int count;

  public void add() {
    count++;
  }

  public static void addTwice() {
    add();
    add();
  }
}
```

The compiler rejects both calls in `addTwice` with a message that a non-static method cannot be referenced from a static context. The same happens for `count++` written there.

The rule is about having no object, not about being forbidden to touch objects. A static method that receives one as a parameter, or creates one, can use its instance members through that reference:

```java
public class Counter {
  private int count;

  public void add() {
    count++;
  }

  public int getCount() {
    return count;
  }

  public static void addTwice(Counter target) {
    target.add();
    target.add();
  }
}

Counter clicks = new Counter();
Counter.addTwice(clicks);
System.out.println(clicks.getCount());
```

```output
2
```

The other direction is always fine: an instance method can call a static method of its class by name.

When you meet the "static context" error, decide what you meant before changing anything. If the method is really about one object, remove `static` from it, or give it that object as a parameter. If it is about none, then the field it wants to use is probably in the wrong place.

## Static fields

A field can be static too. An instance field exists once **per object**. A **static field** exists once **per class**, and all the instances share it. It is there before the first object is created.

The usual example is counting, or handing out numbers:

```java
public class Badge {
  private static int issued = 0;
  private int number;

  public Badge() {
    issued++;
    this.number = issued;
  }

  public int getNumber() {
    return number;
  }

  public static int getIssued() {
    return issued;
  }
}

System.out.println(Badge.getIssued());
Badge first = new Badge();
Badge second = new Badge();
System.out.println(first.getNumber() + " " + second.getNumber());
System.out.println(Badge.getIssued());
```

```output
0
1 2
2
```

There is one `issued` and there are two `number` fields. Each constructor call adds 1 to the shared counter and copies its current value into the new object, where it stays.

```text
  Badge (the class)      issued: 2
  first   ---->          [ number: 1 ]
  second  ---->          [ number: 2 ]
```

!!! warning "Common mistake: making every field static"
    Adding `static` can silence the "static context" error, but it changes the meaning. If `number` were static, there would be only one, and making a second badge would change the first badge's number too.

Because it outlives any one object, a static field keeps its value for as long as the program runs. That is useful, and it is also why you should use one sparingly. Any code that creates an object may change it, so two parts of a program can affect each other without ever sharing an object. A test that expects the first badge to be number 1 fails if something else made a badge earlier. Keep such fields `private`, so that only the class itself can change them.

## Constants

The keyword **`final`** on a variable means it can be assigned only once. Put `static` and `final` together and you have a **constant**: one value, shared by the whole class, that never changes. Constants are named in capitals with underscores.

```java
public class Elevator {
  public static final int TOP_FLOOR = 12;
  private int floor = 1;

  public void goTo(int floor) {
    if (floor >= 1 && floor <= TOP_FLOOR) {
      this.floor = floor;
    }
  }

  public int getFloor() {
    return floor;
  }
}

Elevator lift = new Elevator();
lift.goTo(Elevator.TOP_FLOOR);
lift.goTo(40);
System.out.println(lift.getFloor());
```

```output
12
```

A bare `12` in the middle of a method says nothing about what it is. A name explains it, and when the building gets another floor you change one line. A public constant is safe to expose, because no code can assign to it:

```java bad
public class Elevator {
  public static final int TOP_FLOOR = 12;
}

Elevator.TOP_FLOOR = 13;
```

`final` freezes the variable, not necessarily what it refers to. A `final` array can never be replaced with another array, but its elements can still be changed.

`final` also works on its own, without `static`. A `private final` instance field is given its value once for each object, usually in the constructor, and can never be reassigned after that. It fits things such as an account number: different for every object, fixed for its whole life. A local variable or parameter can be `final` too.

## Static or instance

Ask one question: does this depend on which object you mean?

| Member | Belongs to | Call or use it as | Has `this` |
| --- | --- | --- | --- |
| Instance field | each object | `badge.number` | |
| Instance method | each object | `badge.getNumber()` | yes |
| Static field | the class | `Badge.issued` | |
| Static method | the class | `Badge.getIssued()` | no |

A balance differs between accounts, so it is an instance field. A minimum balance that applies to every account is a constant. Java also lets you reach a static member through a variable, as in `first.getIssued()`, but it misleads the reader into thinking the answer depends on `first`. Use the class name.

## Recap

- `this` is a reference to the current object. `this.name = name;` stores a parameter in a field of the same name.
- An object can pass `this` to other code, which is how it shares a reference to itself.
- A static method, or class method, belongs to the class. Call it as `ClassName.method()`.
- Static code has no `this`, so it needs an object reference to use instance fields or methods.
- A static field has one copy, shared by all instances.
- `final` means assigned only once. `static final` makes a named constant.
