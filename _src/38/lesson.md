---
summary: Throw an exception when your code cannot do what was asked; learn which type to use, what throws declares and how to write your own.
---

## Refusing to continue

A method sometimes receives a request it cannot honestly carry out. Suppose a class keeps the balance of a bus card, and someone asks it to add -20 dollars:

```java
class BusCard {
  private int dollars = 10;

  void add(int amount) {
    if (amount > 0) {
      dollars = dollars + amount;
    }
  }

  int getDollars() {
    return dollars;
  }
}

BusCard card = new BusCard();
card.add(-20);
System.out.println(card.getDollars());
```

```output
10
```

The object is safe, but the caller has been misled. Their call looked as if it worked, so whatever bug produced -20 goes unnoticed. Returning `false` or `-1` helps only if the caller remembers to look. A constructor cannot even do that, since it returns nothing. What you want is a failure that cannot be overlooked, and that is what exceptions are for.

## The `throw` statement

An exception is an object, so you create one with `new`. The word `throw` then sends it on its way:

```java
class BusCard {
  private int dollars = 10;

  void add(int amount) {
    if (amount <= 0) {
      throw new IllegalArgumentException("amount must be positive, got " + amount);
    }
    dollars = dollars + amount;
  }

  int getDollars() {
    return dollars;
  }
}

BusCard card = new BusCard();
try {
  card.add(-20);
  System.out.println("added");
} catch (IllegalArgumentException e) {
  System.out.println(e.getMessage());
}
System.out.println(card.getDollars());
```

```output
amount must be positive, got -20
10
```

`throw` ends the method at once, like `return`, except that no value goes back. The line after the `if` does not run, and the exception travels to the caller, where the rules of `try` and `catch` apply. `added` is skipped for the same reason.

No `else` is needed after the `if`, because reaching the line below already means the check passed. Checks written this way, at the top of a method, are often called **guards**.

Creating an exception is not the same as throwing it. The statement `new IllegalArgumentException("bad");` makes an object and then ignores it, and the method carries on as if nothing were wrong.

Write the message for the person who has to find the bug: say what was expected and what arrived.

## Two standard choices

Java has many exception classes ready made. Two of them cover most refusals.

- **`IllegalArgumentException`**: a value passed in is not acceptable. A negative amount, an empty name, a month of 13.
- **`IllegalStateException`**: the values are fine, but the object is not in a condition to do this now. Removing from an empty stack of orders, or starting a machine that is already running.

A good test is to ask whether a different argument could have made the call succeed. If yes, the argument is at fault. If no argument would help, the state is.

```java throws
class Player {
  private boolean playing = false;

  void play() {
    if (playing) {
      throw new IllegalStateException("already playing");
    }
    playing = true;
    System.out.println("started");
  }
}

Player radio = new Player();
radio.play();
radio.play();
```

```output
started
```

The second call is identical to the first. Only the object has changed, so this is a state problem. Nothing catches the exception, and the program ends with a stack trace showing your message.

Both of these classes are unchecked, so you can throw them anywhere without announcing it, a point the next section explains. A constructor can throw them too, and then no object is created at all: the caller never receives a half-made or nonsensical instance.

Throw when the method cannot keep its promise. Do not throw for ordinary results: a search that finds nothing can return `-1` or `null`, as long as that is documented as a normal answer. Check before you change anything, so that a refused call leaves the object as it was.

## Checked and unchecked

All exceptions descend from a class named `Throwable`. Below it, Java sorts failures into three groups:

```text
Throwable
  Error                       serious trouble in the Java machine
    AssertionError
    OutOfMemoryError
    StackOverflowError
  Exception                   checked, except for the branch below
    RuntimeException          unchecked
      IllegalArgumentException
      IllegalStateException
      NullPointerException
```

| Group | Which classes | Usually means | Must you deal with it? |
| --- | --- | --- | --- |
| Unchecked | `RuntimeException` and subclasses | A bug in the program | No |
| Checked | Other subclasses of `Exception` | A failure that can happen even in correct code | Yes |
| Error | `Error` and subclasses | The program is in deep trouble | No, and do not try |

A **checked** exception is one the compiler checks for: code that may throw it has to say what happens to it. An example is a missing file, which a correct program can still run into. An **unchecked** exception, such as the two above, needs no such statement. An `Error` is something like running out of memory, or a `StackOverflowError` from a method that keeps calling itself without end. You do not normally catch those.

`catch (Exception e)` catches checked and unchecked exceptions but not errors. That is one reason a failed `assert` gets through it.

## Declaring with `throws`

If a method can let a checked exception out, its header must say so with `throws`. Without it, the code does not compile:

```java bad
void admit(int age) {
  if (age < 18) {
    throw new Exception("too young");   // error: unreported exception
  }
}
```

The compiler offers two ways out, often called **catch or declare**. Either surround the code with a `try` that catches it, or announce it in the header:

```java
void admit(int age) throws Exception {
  if (age < 18) {
    throw new Exception("too young");
  }
  System.out.println("welcome");
}

try {
  admit(20);
  admit(15);
} catch (Exception e) {
  System.out.println(e.getMessage());
}
```

```output
welcome
too young
```

The words look alike and do different jobs. `throw` is a statement that throws one object, now. `throws` is part of a method header and only warns callers. The duty then passes to them: any method that calls `admit` must itself catch the exception or declare `throws`. This is true even if the particular argument could never cause the failure, because the compiler reads the header, not your values.

On this site, statements written outside any method may throw checked exceptions freely. Inside your methods the rule applies in full.

## Your own exception classes

The standard types cannot say everything. A caller may need to tell an empty shelf apart from other failures, or to know which title was missing. Make a class that extends an exception type:

```java
class OutOfStockException extends Exception {
  private String title;

  OutOfStockException(String setTitle) {
    super("no copies of " + setTitle);
    title = setTitle;
  }

  String getTitle() {
    return title;
  }
}

void sell(int copies) throws OutOfStockException {
  if (copies == 0) {
    throw new OutOfStockException("Dune");
  }
  System.out.println("sold");
}

try {
  sell(0);
} catch (OutOfStockException e) {
  System.out.println(e.getMessage());
  System.out.println("reorder " + e.getTitle());
}
```

```output
no copies of Dune
reorder Dune
```

`super(...)` hands the message to the parent class, which is what makes `getMessage()` work. Without that call the message is `null`.

The parent you pick decides the rules. Extending `Exception` makes a checked exception, which callers are forced to consider. Extending `RuntimeException` makes an unchecked one. Choose checked when a reasonable caller can recover, and unchecked when the fix is to correct the code that made the call. End the class name in `Exception`.

## Following a throw outward

A thrown exception passes through every method on the way until a `catch` fits. Each method it leaves is abandoned at that point. Methods in between need no code to pass it along:

```java
void check(int weight) {
  if (weight > 20) {
    throw new IllegalArgumentException("too heavy: " + weight);
  }
}

void loadAll(int[] bags) {
  for (int bag : bags) {
    check(bag);
    System.out.println("loaded " + bag);
  }
  System.out.println("all aboard");
}

try {
  loadAll(new int[] {12, 25, 8});
} catch (IllegalArgumentException e) {
  System.out.println(e.getMessage());
}
```

```output
loaded 12
too heavy: 25
```

The second bag makes `check` throw. `check` ends, then `loadAll` ends in the middle of its loop, and only then is a matching `catch` found. The bag of 8 is never looked at, and `all aboard` is not printed.

This lets the two halves of error handling live apart. The method that detects a problem usually does not know what should happen next: whether to ask again, skip the bag or cancel the flight. It only reports, and a caller that does know decides.

A header can list several checked types, separated by commas, as in `throws OutOfStockException, ShopClosedException`. List the specific types instead of writing `throws Exception`. A broad declaration forces every caller to prepare for anything and tells them nothing about what can really go wrong.

Your own exception classes are caught exactly like the built-in ones, and the ordering rule still holds. If `ExpiredCardException` extends `CardException`, then a `catch` for the child has to come before a `catch` for the parent, while a single `catch (CardException e)` handles the whole family.

## Recap

- `throw new SomeException("message");` ends the method and sends the exception to the caller.
- Use `IllegalArgumentException` for a bad argument and `IllegalStateException` for a bad moment.
- Check first, change afterwards.
- `RuntimeException` and `Error` with their subclasses are unchecked. Other exceptions are checked.
- A method that may let a checked exception escape must declare it with `throws`, and its callers must catch or declare it.
- A custom exception extends an exception class and passes its message to `super`.
