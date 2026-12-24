---
summary: A variable and the object it refers to each have a type; learn what each one decides when references are passed, stored in arrays and copied.
---

## One object, two types

A library program keeps every loan in one list, whatever was borrowed. A DVD is one kind of item, so the same DVD can be held by a variable meant for any item and by a variable meant for DVDs only:

```java
class Item {
  private int renewals = 0;

  void renew() {
    renewals++;
  }

  int getRenewals() {
    return renewals;
  }
}

class Dvd extends Item {
  int minutes() {
    return 110;
  }
}

Dvd movie = new Dvd();
Item loan = movie;
loan.renew();
System.out.println(movie.getRenewals());
System.out.println(loan == movie);
```

```output
1
true
```

There is one object here. `Item loan = movie;` copies a reference, not the DVD, so renewing through `loan` shows up when you ask through `movie`, and `==` reports that both refer to the same thing.

The two variables still differ. You have met both halves of this: a variable holds a reference, and a superclass variable may refer to a subclass instance. Put together, they mean that every time you work with a reference there are two types in play, the **declared type** of the variable and the **actual type** of the object.

```text
  Dvd movie  ----+
                 +---->  one object, actual type Dvd
  Item loan  ----+           renewals = 1
```

## What each type decides

The declared type is fixed when you write the variable, and the compiler knows it. The actual type is fixed when the object is created with `new`, and it never changes afterwards, no matter which variables refer to it.

| Question | Answered by | When |
| --- | --- | --- |
| Which methods may I call? | Declared type of the variable | Compile time |
| Which version of an overridden method runs? | Actual type of the object | While running |
| Will a cast succeed? | Actual type of the object | While running |

So a variable is like a remote control with a certain set of buttons. The declared type says which buttons exist. The object decides what happens when you press one.

```java bad
class Item {
}

class Dvd extends Item {
  int minutes() {
    return 110;
  }
}

Item loan = new Dvd();
System.out.println(loan.minutes());
```

The object really is a `Dvd` and really has `minutes()`, but the compiler only looks at the declared type, `Item`, which promises no such method. It is not allowed to guess what the variable will hold when the program runs, because the same variable could be given a plain `Item` a line later.

Casting gives you a second reference with a different declared type. It does not convert or change the object. After `Dvd again = (Dvd) loan;`, `again` and `loan` refer to the same instance, and `again` simply offers more buttons.

The same rule applies to the methods every object inherits from `Object`. If a class overrides `toString` or `equals`, its version runs even when the variable is declared as `Object`:

```java
class Stamp {
  @Override
  public String toString() {
    return "a stamp";
  }
}

Object thing = new Stamp();
System.out.println(thing);
```

```output
a stamp
```

`println` accepts any `Object` and calls its `toString`. It was written without knowing that `Stamp` would ever exist, yet it prints the right text, because the object brings its own method with it.

## What a method receives

Java always **passes by value**: the parameter is a new variable that receives a copy of the argument's value. When the argument refers to an object, that value is the reference, so the parameter gets a copy of the reference and the object itself is not copied. The parameter has its own declared type, which may be more general than the type of the variable you passed in. Two consequences follow.

People often say that "Java passes objects by reference", but that is not accurate. In a language with pass by reference, the parameter stands for the caller's variable itself, so assigning to the parameter changes that variable. In Java it never does.

First, changes made to the object through the parameter are visible to the caller, but assigning a new object to the parameter is not:

```java
class Tally {
  int count = 0;
}

void change(Tally t) {
  t.count = 5;
  t = new Tally();
  t.count = 99;
}

Tally mine = new Tally();
change(mine);
System.out.println(mine.count);
```

```output
5
```

The first line of `change` follows the reference to the caller's object. The second points the local parameter somewhere else, so the 99 goes into an object that the caller never sees.

Second, when a method name is **overloaded**, the compiler picks the version using the declared type of the argument. Overriding is chosen by the object while the program runs, but overloading is settled earlier:

```java
class Item {
}

class Dvd extends Item {
}

String shelf(Item item) {
  return "general shelf";
}

String shelf(Dvd dvd) {
  return "film shelf";
}

Dvd movie = new Dvd();
Item loan = movie;
System.out.println(shelf(movie));
System.out.println(shelf(loan));
```

```output
film shelf
general shelf
```

Both calls pass the same object. The difference is entirely in the type written next to the variable.

!!! warning "Common mistake: expecting overloads to behave like overrides"
    If you want behavior that depends on what the object really is, put a method in the superclass and override it. Writing several overloads and passing a superclass variable will always reach the superclass overload.

## Arrays of references

An array of objects is an array of references. `new Item[3]` creates three empty slots, each holding `null`, and no `Item` objects at all. You fill the slots yourself, and each may hold an instance of `Item` or of any subclass:

```java
class Pet {
  String sound() {
    return "...";
  }
}

class Cat extends Pet {
  @Override
  String sound() {
    return "meow";
  }
}

class Dog extends Pet {
  @Override
  String sound() {
    return "woof";
  }
}

Pet[] pets = new Pet[3];
pets[0] = new Cat();
pets[1] = new Dog();
for (Pet p : pets) {
  if (p == null) {
    System.out.println("empty");
  } else {
    System.out.println(p.sound());
  }
}
```

```output
meow
woof
empty
```

The loop variable `p` is declared as `Pet`, yet each call runs the code belonging to the object in that slot. This is the main reason to use a superclass type: one loop serves every kind of pet, including kinds written next year.

Because slots hold references, two slots can refer to one object, and a variable outside the array can refer to it too. Changing the object through any of them changes what all of them see.

## Shallow copies

`Arrays.copyOf` makes a new array and copies the values in the slots. For objects, those values are references, so the new array refers to the **same objects**. This is a **shallow copy**.

```java
import java.util.Arrays;

class Plant {
  int height;

  Plant(int setHeight) {
    height = setHeight;
  }
}

Plant[] bed = {new Plant(3), new Plant(4)};
Plant[] copy = Arrays.copyOf(bed, bed.length);
copy[0].height = 30;
copy[1] = new Plant(40);
System.out.println(bed[0].height + " " + bed[1].height);
```

```output
30 4
```

The two lines after the copy do different things. `copy[0].height = 30` follows a shared reference and changes the object both arrays see. `copy[1] = new Plant(40)` changes a slot in the new array, which the old array does not share.

A **deep copy** creates new objects as well. A tempting way is `copy[i] = new Plant(bed[i])` with a copy constructor. With subclasses that goes wrong: `new Plant(...)` always builds a plain `Plant`, even if `bed[i]` is a `Cactus`. Let each object copy itself with an overridden method instead:

```java
class Plant {
  Plant copy() {
    return new Plant();
  }

  String name() {
    return "plant";
  }
}

class Cactus extends Plant {
  @Override
  Plant copy() {
    return new Cactus();
  }

  @Override
  String name() {
    return "cactus";
  }
}

Plant original = new Cactus();
Plant twin = original.copy();
System.out.println(twin.name());
System.out.println(twin == original);
```

```output
cactus
false
```

The actual type decides which `copy()` runs, so a cactus produces a cactus.

Lists behave the same way as arrays here. `new ArrayList<>(plants)` builds a new list, so adding to it or removing from it leaves `plants` alone, but both lists refer to the same plant objects until you copy those too.

How deep you need to go depends on what can change. Objects that never change after they are created, such as strings, are safe to share. Copying is only worth the trouble for objects that somebody might modify through one of the two arrays.

## General or capable

When you choose the type of a parameter, array or return value, you trade **generality** against **capability**. A more general type accepts more objects but lets you do less with them. A more specific type lets you do more but accepts fewer.

| Parameter type | Accepts | You can call |
| --- | --- | --- |
| `Object` | Any object | `toString`, `equals` and the few others every object has |
| `Item` | `Item` and its subclasses | Everything in `Item` |
| `Dvd` | `Dvd` and its subclasses | Everything in `Item`, plus what `Dvd` adds |

Return types involve the same trade from the other side. A method that returns `Item` leaves its author free to return any subclass later, while the caller can use only what `Item` offers. A method that returns `Dvd` gives the caller more, and commits the author to it.

A good rule is to ask for the most general type that still has every method you need. A method that only renews things should take an `Item`. A method that needs `minutes()` should take a `Dvd`.

A subclass object can stand in wherever its parent type is expected: as an argument, as a return value or as an element of an array. Passing it needs no cast. Going the other way does:

```java
class Item {
}

class Dvd extends Item {
  int minutes() {
    return 110;
  }
}

int runningTime(Item[] loans) {
  int total = 0;
  for (Item loan : loans) {
    if (loan instanceof Dvd d) {
      total = total + d.minutes();
    }
  }
  return total;
}

Item[] loans = {new Dvd(), new Item(), new Dvd()};
System.out.println(runningTime(loans));
```

```output
220
```

This works, but if you find a method full of `instanceof` tests, the general type is probably missing a method that each subclass should override.

## Recap

- A variable has a declared type; the object it refers to has an actual type that never changes.
- The declared type decides which calls compile and which overload is chosen. The actual type decides which override runs.
- A cast gives a new view of the same object. It never changes the object.
- Java always passes by value. For an object the value is a reference: a method can change the object, but not which object the caller's variable refers to.
- An array of objects holds references, starting at `null`.
- A shallow copy shares the objects. A deep copy that keeps subclasses needs each object to copy itself.
- Prefer the most general type that offers what you need.
