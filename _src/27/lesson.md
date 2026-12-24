---
summary: A constructor runs when new creates an object, so every instance can start out complete; learn parameters, overloading and the default constructor.
---

## Objects born half finished

Creating an object has taken several lines so far: one `new`, then an assignment for each field.

```java
class Dog {
  String name;
  int age;

  void greet() {
    System.out.println(name + " is " + age);
  }
}

Dog pup = new Dog();
pup.name = "Biscuit";
pup.greet();
```

```output
Biscuit is 0
```

The line that should have set `age` was forgotten. Nothing complained, because the field already had the default value 0. Between the `new` and the last assignment the object is incomplete, and every place in the program that creates a dog has to remember the full list of steps. If `Dog` gets a new field next week, you have to find all of those places.

What you want is to hand over the information at the moment of creation and have the class do the setting up.

## Writing a constructor

A **constructor** is a block of code in a class that runs every time `new` creates an object of that class. It looks much like a method, with two differences: its name is exactly the name of the class, and it has no return type, not even `void`.

```java
class Dog {
  String name;
  int age;

  Dog(String setName, int setAge) {
    name = setName;
    age = setAge;
  }
}

Dog pup = new Dog("Biscuit", 2);
Dog elder = new Dog("Moss", 11);
System.out.println(pup.name + " " + pup.age);
System.out.println(elder.name + " " + elder.age);
```

```output
Biscuit 2
Moss 11
```

The values in the parentheses after `new Dog` are the arguments. Java creates an empty object, then runs the constructor on it with those values. Like an instance method, the constructor works on one particular object, the one being built, so `name` and `age` mean that object's fields.

You do not call a constructor with a dot, and you do not write `return` to give back the object. The `new` expression produces the reference by itself.

The arguments are matched to the parameters by position, as in any method call. `new Dog(2, "Biscuit")` does not compile, because the first parameter is a `String`. When two parameters have the same type, such as a width and a height, swapping them compiles and gives a wrong object, so read the constructor's header before you call it.

A class with a constructor can still declare fields, instance methods and everything else you know. By habit, the fields come first, then the constructors, then the methods, so a reader learns what an object holds, how it is made, and what it does, in that order. Java does not require this order, but following it makes any class easier to scan.

## Parameters and their names

A constructor's parameters are ordinary parameters. They exist only while the constructor runs. To keep a value, copy it into a field.

Because a parameter with the same name as a field would hide the field, the examples here name the parameter `set` plus the field's name: `setAge` for the field `age`. Compare what happens without that:

```java
class Dog {
  int age;

  Dog(int age) {
    age = age;
  }
}

Dog pup = new Dog(2);
System.out.println(pup.age);
```

```output
0
```

Both sides of `age = age;` mean the parameter, so the field keeps its default. The program compiles and runs, and the value is silently lost.

A constructor does not need one parameter for every field. Fields that always start the same way can be given their value in the class or left at the default:

```java
class Account {
  String owner;
  int cents;
  int deposits;

  Account(String setOwner) {
    owner = setOwner;
  }
}

Account mine = new Account("Noor");
System.out.println(mine.owner + " " + mine.cents + " " + mine.deposits);
```

```output
Noor 0 0
```

Parameters can have any type, including arrays and other classes. If a constructor takes an array and stores it in a field, the field holds a reference to the **caller's** array, not a copy. Changing that array later changes what the object sees. When the object should have its own data, create a new array in the constructor and copy the elements into it.

## Running code at creation

A constructor is not limited to copying values. It can use `if`, loops and method calls, like any method body. This is the place to reject or repair a bad argument and to build whatever the object needs.

```java
class SeatRow {
  boolean[] taken;
  int free = 4;

  SeatRow(int setSize) {
    if (setSize > 0) {
      free = setSize;
    }
    taken = new boolean[free];
    System.out.println("row ready");
  }
}

SeatRow front = new SeatRow(6);
SeatRow odd = new SeatRow(-3);
System.out.println(front.taken.length + " " + odd.taken.length);
```

```output
row ready
row ready
6 4
```

The output also shows the order of events. For each `new`, the fields first get their defaults and any values written in the class (here `free` becomes 4). Only then does the constructor body run, so it can overwrite those values. The message appears once per object.

Keep a constructor's job to getting the object ready. Code that belongs to the object's later life, such as printing a report or running a whole simulation, is clearer in a method that the caller asks for explicitly. Someone who writes `new SeatRow(6)` expects to get a row of seats and not much else.

A constructor cannot refuse to finish by returning `false`, because it returns nothing. With a bad argument it has two choices for now: replace the value with a sensible one, as `SeatRow` does, or stop the program with `assert` if the bad value can only be a programming mistake. Exceptions, which you will meet later, give a third.

## The default constructor

The classes in your earlier programs had no constructor, yet `new Dog()` worked. That is because Java adds one for you when a class declares none. This **default constructor** takes no parameters and leaves the fields at their starting values.

The moment you write any constructor of your own, Java stops adding it:

```java bad
class Dog {
  int age;

  Dog(int setAge) {
    age = setAge;
  }
}

Dog stray = new Dog();
```

The only constructor `Dog` has now requires an `int`, so a call with no arguments matches nothing. This is deliberate. By writing that constructor you said what is needed to make a dog, and Java will not let code get around it.

!!! warning "Common mistake: a constructor with a return type"
    If you write `void Dog(int setAge)`, you have written an ordinary method that happens to be called `Dog`. It is not a constructor. The class then still has the default constructor, so `new Dog()` compiles, `new Dog(2)` does not, and your setup code never runs on its own.

So there are three situations to keep apart. A class with no constructor allows `new Dog()` through the default one. A class with only `Dog(int setAge)` does not allow it. A class that declares both `Dog()` and `Dog(int setAge)` allows it again, this time running the one you wrote.

## Overloaded constructors

A class can have several constructors, as long as their parameter lists differ in the number or types of the parameters. This is overloading, as with methods, and Java picks the one that matches the arguments of the `new` expression.

```java
class Timer {
  String label;
  int seconds;

  Timer() {
    label = "timer";
    seconds = 60;
  }

  Timer(int setSeconds) {
    label = "timer";
    seconds = setSeconds;
  }

  Timer(String setLabel, int setSeconds) {
    label = setLabel;
    seconds = setSeconds;
  }
}

Timer a = new Timer();
Timer b = new Timer(90);
Timer c = new Timer("eggs", 420);
System.out.println(a.label + " " + a.seconds);
System.out.println(b.label + " " + b.seconds);
System.out.println(c.label + " " + c.seconds);
```

```output
timer 60
timer 90
eggs 420
```

Note that `Timer()` here is one you wrote. If you want `new Timer()` to keep working alongside other constructors, this is how.

Parameter **names** do not count. Two constructors that each take a single `int`, one meaning seconds and one meaning minutes, cannot exist together, because `new Timer(5)` would fit both.

When several constructors share work, you can put the shared part in a method and call it from each. That way a rule such as "seconds cannot be negative" is written only once.

Arrays of objects work with constructors just as you would expect. `Timer[] timers = new Timer[3];` calls no constructor at all, since it only makes three `null` slots. Each element needs its own `new`, often in a loop such as `timers[i] = new Timer(30);`.

## After construction

A constructor makes sure an object starts out sensible. It says nothing about what happens later. With the classes above, any code can still write `timer.seconds = -5;` a line after creating a perfectly good timer. Closing that gap is the subject of encapsulation, which comes next.

## Recap

- A constructor has the class's name and no return type. It runs on each `new`.
- Arguments given to `new` go to the constructor's parameters. Copy what you need into fields.
- Name parameters so that they do not hide the fields, such as `setAge` for `age`.
- Fields get their starting values first, then the constructor body runs.
- With no constructor written, Java supplies one with no parameters. Writing any constructor removes it.
- Constructors can be overloaded if their parameter types or count differ.
- Writing `void` in front turns a would-be constructor into an ordinary method.
