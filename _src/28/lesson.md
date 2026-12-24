---
summary: Encapsulation means an object looks after its own data; use private fields, getters and setters so that no other code can put an object into a state that makes no sense.
---

## An object anyone can break

You can now write a class with fields, methods and a constructor. Here is one for a coffee shop's gift card:

```java
class GiftCard {
  String owner;
  int cents;

  GiftCard(String setOwner, int setCents) {
    owner = setOwner;
    cents = setCents;
  }
}

GiftCard card = new GiftCard("Priya", 2500);
card.cents = -900;
System.out.println(card.owner + " has " + card.cents + " cents");
```

```output
Priya has -900 cents
```

A gift card with a negative balance makes no sense, but nothing prevented it. Any code that has a `GiftCard` can store anything in its fields, and the class has no say in the matter. In a program with one file you might remember not to do that. In a program with fifty files and six authors, somebody will do it by accident, and the bug will show up far away from the line that caused it.

The fix is to make the object responsible for its own data. Other code is not allowed to touch the fields directly. It has to ask the object, by calling a method, and the object decides what happens. This idea is called **encapsulation**: putting data and the code that manages it together in one place, and controlling access from outside.

## `public` and `private`

Java controls access with **visibility modifiers**, words you write in front of a field, a method, a constructor or a class. Two of them cover nearly everything you need:

- `public` means that any code can use it.
- `private` means that only code inside the same class can use it.

Here is the gift card again with its fields closed off:

```java bad
public class GiftCard {
  private String owner;
  private int cents;

  public GiftCard(String setOwner, int setCents) {
    owner = setOwner;
    cents = setCents;
  }
}

GiftCard card = new GiftCard("Priya", 2500);
card.cents = -900;   // error: cents has private access in GiftCard
```

The last line no longer compiles. That is the point: a mistake that used to corrupt data while the program was running is now caught before it ever runs.

Notice that the constructor still uses `owner` and `cents` freely. Code inside the class can always reach the class's own private fields. The boundary is around the class, not around each method.

If you leave the modifier out, as in the first example, the field is **package-private**: every class in the same package (roughly, the same folder) can still use it. Leaving it out does **not** mean private. A fourth level, `protected`, comes up with inheritance. For now, get into the habit of always writing `public` or `private`.

## Getters: reading a private field

With both fields private, the class is safe but useless. Nobody can even find out how much money is left. The usual answer is a small public method that returns the value of a field. Such a method is called a **getter**, and by convention its name is `get` followed by the name of the field:

```java
public class GiftCard {
  private String owner;
  private int cents;

  public GiftCard(String setOwner, int setCents) {
    owner = setOwner;
    cents = setCents;
  }

  public String getOwner() {
    return owner;
  }

  public int getCents() {
    return cents;
  }
}

GiftCard card = new GiftCard("Priya", 2500);
System.out.println(card.getOwner() + " has " + card.getCents() + " cents");
```

```output
Priya has 2500 cents
```

A getter hands out the value without handing out control. `card.getCents()` gives you the number 2500, and you can do whatever you like with that number, but the field inside the card stays as it was. You cannot write `card.getCents() = 0;` either, because a method call is not something you can assign to.

For a `boolean` field, the convention is `is` instead of `get`, so a field `active` has a getter named `isActive`.

## Setters: changing it on your terms

If other code should be able to change a field, give it a **setter**: a public method that takes the new value as a parameter. Its name is `set` followed by the field's name, and it normally returns nothing.

A setter that only copies its parameter into the field is allowed, but the reason to have one is that it can say no. This thermostat accepts only temperatures that make sense in a home:

```java
public class Thermostat {
  private int target = 68;

  public int getTarget() {
    return target;
  }

  public void setTarget(int setTarget) {
    if (setTarget >= 50 && setTarget <= 85) {
      target = setTarget;
    }
  }
}

Thermostat hall = new Thermostat();
hall.setTarget(72);
System.out.println(hall.getTarget());
hall.setTarget(700);
System.out.println(hall.getTarget());
```

```output
72
72
```

The second call asked for 700 degrees. The setter checked the value, found it out of range, and left the field alone. Every change to `target` has to go through this one method, so there is exactly one place in the whole program where the rule lives. If the limits change next year, you edit one line.

What should a setter do with a bad value? Here are the choices you have at this point:

| Response | What happens | When it fits |
| --- | --- | --- |
| Ignore it | The field keeps its old value | The caller does not need to know |
| Return a `boolean` | The caller can tell whether it worked | The caller should react |
| `assert` | The program stops | A bad value can only be a programming mistake |

Later you will meet exceptions, which are the usual answer in larger programs.

!!! warning "Common mistake: guarding only one door"
    If the constructor stores its parameter without checking it, `new Thermostat(700)` would slip past the setter's rule. Every place that writes the field has to apply the check: the setters **and** the constructor.

## Choosing what to expose

Not every private field needs a getter and a setter. Decide for each one separately, by asking what other code has a good reason to do.

- **Getter and setter:** the thermostat's target. People read it and change it.
- **Getter only:** the owner of a gift card. It is worth knowing, but it should never change after the card is made. A field like this is called **read-only** from the outside.
- **Neither:** a value that the object keeps only for its own bookkeeping. Nobody else needs to know that it exists.

Very often, the best way to let other code change a field is not a setter at all but a method that says what is really happening. Nobody sets the balance of a gift card. They spend money:

```java
public class GiftCard {
  private int cents;

  public GiftCard(int setCents) {
    cents = setCents;
  }

  public int getCents() {
    return cents;
  }

  public boolean spend(int price) {
    if (price < 0 || price > cents) {
      return false;
    }
    cents = cents - price;
    return true;
  }
}

GiftCard card = new GiftCard(1000);
System.out.println(card.spend(450));
System.out.println(card.spend(800));
System.out.println(card.getCents());
```

```output
true
false
550
```

With this class, a negative balance is impossible. No sequence of calls can produce one, and you can convince yourself of that by reading a single method. That is what encapsulation buys you: to trust the data, you only need to read the class, not the whole program.

Methods can be private too. If two public methods share a calculation, move it into a private helper method. Other code cannot call the helper, so you can rename or remove it later without breaking anything.

## Changing the inside later

There is a second benefit, and it takes a while to appreciate. Because other code only ever sees the public methods, you can change how the class works inside without touching anything else.

Suppose the thermostat should store its temperature in Celsius from now on. The field changes, but the public methods still speak Fahrenheit:

```java
public class Thermostat {
  private double celsius = 20.0;

  public double getTarget() {
    return celsius * 9 / 5 + 32;
  }

  public void setTarget(double fahrenheit) {
    celsius = (fahrenheit - 32) * 5 / 9;
  }
}

Thermostat hall = new Thermostat();
hall.setTarget(77);
System.out.println(hall.getTarget());
```

```output
77.0
```

Code that uses `getTarget` and `setTarget` cannot tell the difference. If the field had been public, every line that mentioned `hall.target` would now be wrong. A getter does not have to return a field at all: it can calculate its answer, and the caller never needs to know.

## Mistakes to watch for

**Making the methods private by reflex.** A private getter compiles, but nobody can call it. The usual pattern is private fields and public methods.

**Expecting `private` to separate two objects of the same class.** It separates classes. A method in `GiftCard` can read the private fields of **another** `GiftCard`, which is useful for comparisons:

```java
public class GiftCard {
  private int cents;

  public GiftCard(int setCents) {
    cents = setCents;
  }

  public boolean hasMoreThan(GiftCard other) {
    return cents > other.cents;
  }
}

GiftCard mine = new GiftCard(700);
GiftCard yours = new GiftCard(300);
System.out.println(mine.hasMoreThan(yours));
```

```output
true
```

**Giving the parameter the same name as the field.** In `void setCents(int cents) { cents = cents; }`, both names refer to the parameter, so the field never changes. That is why the examples here use names like `setCents` for parameters. The next lesson shows another way to tell the two apart.

## Recap

- Encapsulation puts data and the code that manages it in one class, and controls how other code reaches it.
- `private` members can be used only inside their class. `public` members can be used anywhere. Always write one of them.
- A getter returns a field's value. A setter changes it, and can refuse values that make no sense.
- Apply the same checks in the constructor, or bad values get in at the start.
- Do not add a setter out of habit. Prefer methods that describe what happens, such as `spend`.
- With private fields, you can change how a class works inside without changing the code that uses it.
