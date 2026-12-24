---
summary: Instance methods live inside a class and work on the fields of the object they are called on, so each object carries both data and behavior.
---

## Data on its own

Your classes so far hold information and nothing else. Anything that happens to an object is done by a method written somewhere outside the class, which receives the object as a parameter:

```java
class Phone {
  int battery;
}

void charge(Phone phone, int amount) {
  phone.battery = Math.min(100, phone.battery + amount);
}

Phone mine = new Phone();
mine.battery = 40;
charge(mine, 25);
System.out.println(mine.battery);
```

```output
65
```

This works. But the rule that a battery stops at 100 is a fact about phones, and it sits apart from the class that says what a phone is. In a large program, someone looking at `Phone` cannot see what can be done with one, and the methods that work on phones may be scattered across many places.

It also gets awkward as the program grows. Every one of these methods needs the object as a parameter, and every line inside it has to repeat that parameter's name: `phone.battery`, `phone.owner`, `phone.screenOn`.

A class can declare methods as well as fields. Then the data and the code that works on it are written together. An object made from such a class does not only hold information; it also comes with the actions that make sense for it.

## Methods inside a class

Here is the same program with `charge` moved inside the braces of the class:

```java
class Phone {
  int battery;

  void charge(int amount) {
    battery = Math.min(100, battery + amount);
  }
}

Phone mine = new Phone();
mine.battery = 40;
mine.charge(25);
System.out.println(mine.battery);
```

```output
65
```

A method declared in a class like this is called an **instance method**, because it works on one instance. Two things changed.

First, the `Phone` parameter is gone. Inside the method you write `battery` with no variable and no dot in front of it.

Second, the call is now `mine.charge(25)` instead of `charge(mine, 25)`. The object goes before the dot. It is the object the method works on, often called the **receiver** of the call.

Read `mine.charge(25)` as a request to one phone: charge yourself by 25. Which phone is chosen by the variable before the dot, and how much is chosen by the argument inside the parentheses.

You have written calls like this before. In `name.length()`, `length` is an instance method of `String`, and `name` is the receiver. In `list.add(4)`, the receiver is the list.

Because the method needs an object to work on, you cannot call it on its own. With no receiver, Java has no way of knowing which phone you mean:

```java bad
class Phone {
  int battery;

  void charge(int amount) {
    battery = battery + amount;
  }
}

charge(25);
```

## Which object's fields

Inside an instance method, a field name means **the field of the receiver**. The method is written once, but each call runs it on a particular object.

```java
class Phone {
  String owner;
  int battery;

  void report() {
    System.out.println(owner + ": " + battery + "%");
  }
}

Phone first = new Phone();
first.owner = "Ana";
first.battery = 80;

Phone second = new Phone();
second.owner = "Ben";
second.battery = 15;

first.report();
second.report();
first.report();
```

```output
Ana: 80%
Ben: 15%
Ana: 80%
```

The first call prints Ana's data because `first` is the receiver. The second runs the very same lines, but now `owner` and `battery` mean Ben's. Calling a method on one object does nothing to the other. The third line shows that `first` is just as it was.

The values an object's fields hold at a given moment are called its **state**. Two instances of a class share the method code, and each has its own state.

```text
  first  ---->  [ owner: "Ana", battery: 80 ]
                                               report() is written once,
  second ---->  [ owner: "Ben", battery: 15 ]  and reads whichever one
                                               it was called on
```

## Changing the state

An instance method can assign to the fields too. The change stays in the object after the method returns, so the next call sees it.

```java
class Turnstile {
  int entries;

  void push() {
    entries++;
  }
}

Turnstile north = new Turnstile();
Turnstile south = new Turnstile();
north.push();
north.push();
south.push();
north.push();
System.out.println(north.entries + " " + south.entries);
```

```output
3 1
```

Compare `entries` with a variable declared inside a method. A local variable is created each time the method is called and disappears when it ends. A field lives as long as its object does.

```java
class Turnstile {
  int entries;

  void push() {
    int recent = 0;
    recent++;
    entries++;
    System.out.println(recent + " " + entries);
  }
}

Turnstile gate = new Turnstile();
gate.push();
gate.push();
```

```output
1 1
1 2
```

`recent` starts over at 0 on every call, while `entries` keeps counting. If you want a value to be remembered from one call to the next, it has to be a field. If it is only needed while one call is working something out, make it a local variable. Turning every temporary value into a field fills the object with leftovers from earlier calls.

## Parameters and return values

Instance methods take parameters and return values like any other method. A method that only reads the fields and computes an answer is very common:

```java
class Garden {
  int width;
  int length;

  int area() {
    return width * length;
  }

  boolean biggerThan(Garden other) {
    return area() > other.area();
  }
}

Garden front = new Garden();
front.width = 3;
front.length = 4;
Garden back = new Garden();
back.width = 5;
back.length = 2;

System.out.println(front.area());
System.out.println(front.biggerThan(back));
System.out.println(back.biggerThan(front));
```

```output
12
true
false
```

`biggerThan` involves two gardens. One is the receiver, and the other arrives as a parameter. Inside the method, a plain `area()` is the receiver's, and `other.area()` is the parameter's. In the first call of `biggerThan`, `front` is the receiver and `back` is `other`. In the second, they trade roles.

A method can return an object as well, including a new one. A `Garden` method could create a second garden with `new Garden()`, set its fields from its own, and return it, leaving the receiver as it was. So there are two styles to choose between: change the object you were called on, or leave it alone and hand back an answer. A method's name should make it clear which one it does. `grow` sounds like a change, and `area` sounds like a question.

Notice that `area` is computed every time it is asked for and is not stored in a field. If `width` changes later, the next call to `area()` gives the new answer without any extra work.

## Methods calling methods

The call to `area()` above had no dot in front of it. Inside a class, a method can call another method of the same class by name, and it runs on the same object. This lets you write a rule once and reuse it:

```java
class Tank {
  int liters;
  int capacity;

  int space() {
    return capacity - liters;
  }

  int fill(int amount) {
    int accepted = Math.min(amount, space());
    liters += accepted;
    return accepted;
  }
}

Tank rain = new Tank();
rain.capacity = 50;
System.out.println(rain.fill(30));
System.out.println(rain.fill(30));
System.out.println(rain.space());
```

```output
30
20
0
```

`fill` asks `space()` how much room is left in **this** tank, takes no more than that, and reports how much went in. The second call offers 30 liters and only 20 fit.

Methods also work well with arrays of objects. If `tanks` is a `Tank[]`, then a loop can call `tanks[i].fill(10)` on each element in turn. The same line runs every time, and the element before the dot decides which tank is filled. Nothing in `fill` has to know that an array is involved.

## Mistakes to watch for

**Using an object that is not there.** A variable or field of a class type may hold `null`. Calling `lamp.dim()` when `lamp` is `null` has no receiver to work on, and the program stops with a `NullPointerException`. Check for `null` before the call when it is possible.

**Declaring a new variable where you meant the field.** Writing a type in front of a name creates a new local variable. The field is left alone.

```java
class Lamp {
  int level;

  void dim() {
    int level = 1;
  }
}

Lamp desk = new Lamp();
desk.level = 8;
desk.dim();
System.out.println(desk.level);
```

```output
8
```

The line should be `level = 1;`.

**Giving a parameter the same name as a field.** Inside the method, the name then means the parameter, and the field is hidden. In `void setLevel(int level) { level = level; }`, the parameter is assigned to itself. Use a different name, such as `newLevel`.

**Forgetting to use the return value.** A method such as `area()` computes an answer and changes nothing. A line that only says `front.area();` compiles and throws the answer away.

!!! tip "Read a call from left to right"
    To trace `a.method(b)`, first note that `a` is the receiver. Then, while reading the method body, take every plain field name to mean `a`'s field, and the parameter to mean `b`.

## Recap

- An instance method is declared inside a class and called on an object: `object.method()`.
- Inside it, a plain field name means the field of the receiver.
- Each instance has its own state. A call on one object leaves the others alone.
- Changes to fields last after the method returns. Local variables do not.
- A method can take another object of the same class as a parameter and read its fields.
- Methods of a class can call each other by name, on the same object.
- A local variable or parameter with a field's name hides the field.
