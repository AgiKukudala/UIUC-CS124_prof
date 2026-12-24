---
summary: Pass failures on with their cause, clean up with finally, keep objects consistent when something fails, and design exception types that callers can use.
---

## When you cannot finish the job

Catching an exception is only useful if you can do something about it. Often the method that sees a failure is in the middle of a job and cannot decide what happens next. It may still have things to do on the way out: record what went wrong, put something back, or describe the problem in terms its caller understands.

```java
void printLabel(String text) {
  int copies = Integer.parseInt(text);
  System.out.println("printing " + copies);
}

try {
  printLabel("x2");
} catch (NumberFormatException e) {
  System.out.println(e.getMessage());
}
```

```output
For input string: "x2"
```

The message is accurate and unhelpful: it says nothing about labels or copies. The rest of this lesson is about handling the trip from where a failure happens to where it is dealt with.

## Rethrowing

A `catch` block may throw the same exception again. This is **rethrowing**: you take note of the failure and let it continue.

```java
void reserve(String count) {
  try {
    int n = Integer.parseInt(count);
    System.out.println("reserved " + n);
  } catch (NumberFormatException e) {
    System.out.println("log: bad count " + count);
    throw e;
  }
}

try {
  reserve("two");
  System.out.println("next");
} catch (NumberFormatException e) {
  System.out.println("please use digits");
}
```

```output
log: bad count two
please use digits
```

`throw e;` sends the very same object on. `next` is skipped because, from the caller's point of view, `reserve` failed. Leaving the `throw` out would tell the caller that the reservation had worked.

The rules about checked exceptions still apply. If what you rethrow is checked, the method must declare it with `throws`, because catching it for a moment did not get rid of it.

Rethrow when the caller needs to know about the failure and you have something small to do first. If you have nothing to add and nothing to do, leave out the `try` altogether: an uncaught exception already travels to the caller by itself. A `catch` whose whole body is `throw e;` is clutter.

A `catch` only covers its own `try` block. An exception thrown inside one `catch` cannot be caught by another `catch` of the same statement. It leaves the statement and looks for a handler further out.

## Wrapping with a cause

Instead of passing the original on, you can throw a new exception that says more, and attach the original to it. This is **wrapping**, and the attached exception is the **cause**.

```java
class OrderException extends Exception {
  OrderException(String message, Throwable cause) {
    super(message, cause);
  }
}

int copiesFor(String order, String text) throws OrderException {
  try {
    return Integer.parseInt(text);
  } catch (NumberFormatException e) {
    throw new OrderException("order " + order + " has a bad copy count", e);
  }
}

try {
  copiesFor("B17", "x2");
} catch (OrderException e) {
  System.out.println(e.getMessage());
  System.out.println("cause: " + e.getCause().getMessage());
}
```

```output
order B17 has a bad copy count
cause: For input string: "x2"
```

The caller gets an exception about orders, which is what it was dealing with, and `getCause()` still returns the low-level detail. In a stack trace the original appears after `Caused by:`.

Wrapping is also how you keep an abstraction honest. A class that stores orders in an array today and in something else next month should not make its callers catch array exceptions. If callers only ever see `OrderException`, you can change the inside of the class without breaking them.

The two-argument `super(message, cause)` is provided by `Exception` and `RuntimeException`. Your class has to declare a constructor that passes both along, since constructors are not inherited.

Pass the caught exception to the constructor. If you write only a new message, the line where the trouble really started is lost.

## `finally`

Some work must happen whether or not anything fails: unlocking a door, switching off a heater, marking a machine as free. A `finally` block, written after the `try` and its `catch` blocks, runs in every case.

```java
void brew(String cups) {
  System.out.println("heater on");
  try {
    int n = Integer.parseInt(cups);
    System.out.println("brewing " + n);
  } finally {
    System.out.println("heater off");
  }
}

brew("2");
try {
  brew("two");
} catch (NumberFormatException e) {
  System.out.println("bad order");
}
```

```output
heater on
brewing 2
heater off
heater on
heater off
bad order
```

There is no `catch` inside `brew`, which is allowed when there is a `finally`. In the second call, the heater is switched off first and then the exception carries on to the caller. `finally` does not catch anything.

Cleanup written after the statement, without `finally`, would be skipped whenever an exception escaped. Writing it inside `try` and again inside `catch` repeats the code and still misses the exceptions that the `catch` does not name. `finally` states it once and covers every path.

Put the step that needs undoing **before** the `try`. If switching the heater on is what failed, there is nothing to switch off.

| What happens in `try` | What runs | Afterwards |
| --- | --- | --- |
| No exception | `try`, `finally` | Continues normally |
| Exception that is caught | part of `try`, `catch`, `finally` | Continues normally |
| Exception that is not caught | part of `try`, `finally` | The exception travels on |

If the `catch` block itself throws, `finally` still runs before that exception leaves.

## `finally` and `return`

A `return` does not get past `finally` either. The value to return is worked out first, then `finally` runs, then the method ends.

```java
class Dispenser {
  int count = 0;

  int next() {
    try {
      count++;
      return count;
    } finally {
      count = 100;
      System.out.println("cleanup");
    }
  }
}

Dispenser tickets = new Dispenser();
int got = tickets.next();
System.out.println(got + " " + tickets.count);
```

```output
cleanup
1 100
```

The value 1 was already chosen when `finally` changed `count`. This fixes the value, not any object it refers to: if a method returns an array and `finally` changes an element, the caller sees the change.

!!! danger "Never return from `finally`"
    A `return` inside `finally` replaces whatever was about to happen. It overrides the value from `try`, and it silently discards an exception that was on its way out. Use `finally` for cleanup only.

## Check first, then change

An exception can strike in the middle of a series of changes and leave the data half updated. The pattern that avoids this is to **validate** everything before changing anything. Validating input means checking the arguments. Validating state means checking that the object can do this now.

```java
class Jars {
  private int[] honey = {5, 5};

  void pour(int from, int to, int amount) {
    if (from < 0 || from >= honey.length || to < 0 || to >= honey.length) {
      throw new IllegalArgumentException("no such jar");
    }
    if (amount <= 0) {
      throw new IllegalArgumentException("amount must be positive");
    }
    if (honey[from] < amount) {
      throw new IllegalStateException("not enough honey");
    }
    honey[from] -= amount;
    honey[to] += amount;
  }
}
```

The order of the three checks is deliberate. First the arguments that are wrong on their face, then the question that depends on the object's current contents, which only makes sense once the indices are known to be valid.

Without the first check, `pour(0, 7, 2)` would remove honey from jar 0 and then fail on the missing jar 7. The honey would be gone.

Use exceptions for these checks and not `assert`. Assertions are switched off by default when Java runs, unless it is started with `-ea`, so an `assert` cannot be relied on to protect real data.

## Collecting failures

Stopping at the first problem is not always kind. Someone who uploads forty scores wants to hear about every bad one at once. Catch inside the loop, record each failure, and throw a single exception at the end.

```java
String check(String[] scores) {
  String bad = "";
  for (int i = 0; i < scores.length; i++) {
    try {
      Integer.parseInt(scores[i]);
    } catch (NumberFormatException e) {
      bad = bad + " " + i;
    }
  }
  if (!bad.isEmpty()) {
    throw new IllegalArgumentException("bad entries:" + bad);
  }
  return "all good";
}

try {
  check(new String[] {"7", "a", "9", ""});
} catch (IllegalArgumentException e) {
  System.out.println(e.getMessage());
}
```

```output
bad entries: 1 3
```

This is different from swallowing: every failure ends up in the report. The pattern has three parts: an empty record before the loop, a `try` inside the loop that adds to the record, and one decision after the loop. If the record is empty, the method carries on as normal. Do not use the results for anything until you have made that decision.

## Designing exception types

Create a new class only when some caller would want to treat that failure differently, or needs data from it. Otherwise a standard type with a clear message is enough.

Start from what the caller will do. If the answer to two different failures is "show the message and stop", they do not need two classes. If one means "ask for another card" and the other means "try again later", they do.

- **Name** it after the problem, such as `CardExpiredException`.
- **Carry data** in private fields with getters, so that callers need not pick apart the message.
- **Offer a cause** in a constructor if it may wrap another exception.
- **Group** related failures under a common parent. A caller can then catch the parent, or one child.
- **Choose checked or unchecked** by whether a sensible caller can recover.

## Recap

- `throw e;` rethrows. A sibling `catch` of the same `try` will not receive it.
- Wrapping throws a more meaningful exception and keeps the original as its cause.
- `finally` runs after success, after a `catch`, and while an uncaught exception is leaving.
- A returned value is fixed before `finally` runs. Do not `return` from `finally`.
- Validate input and state before changing anything.
- To report many problems, collect them in a loop and throw once.
