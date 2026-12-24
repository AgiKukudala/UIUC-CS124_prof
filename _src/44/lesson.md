---
summary: Write lambda expressions for functional interfaces, pass behavior into methods, and use standard interfaces such as `Predicate` and `Function`.
---

## Too much ceremony

Often what a method needs from you is one small piece of behavior: how to compare, what to keep, how to change a value. In Java, a method is not a value. You cannot put a method in a variable or hand it to another method by writing its name. What you can hand over is an object, so the behavior has to travel inside one.

An anonymous class does that, but look at how much of it is packaging:

```java part
Check isLong = new Check() {
  @Override
  public boolean passes(String word) {
    return word.length() > 5;
  }
};
```

The class name is missing already, yet you still write the interface name twice over, an annotation, a method header and two sets of braces. The reader has to look through all of it to find the rule, and in a program with several small rules the packaging soon outweighs the logic.

Only two things here carry information: there is a parameter called `word`, and the answer is `word.length() > 5`. The compiler can work out the rest from the type `Check`. A **lambda expression** lets you write only those two things.

## Functional interfaces

A lambda can stand for an object only when it is obvious which method it supplies. That is true of a **functional interface**: an interface with exactly one abstract method, one that has no body.

```java
interface Check {
  boolean passes(String word);
}

Check isLong = word -> word.length() > 5;
System.out.println(isLong.passes("lantern"));
System.out.println(isLong.passes("oar"));
```

```output
true
false
```

The line `word -> word.length() > 5` creates an object that implements `Check`. You still call it by the method's name, `passes`. The arrow separates the parameters on the left from the body on the right.

The parameter name in a lambda is yours to choose, and it does not have to match the name in the interface. The types come from the interface, so `word` is known to be a `String` and `word.length()` compiles. The result must fit the return type: `word -> word.length()` would not compile as a `Check`, because it gives an `int` where a `boolean` is promised.

Many interfaces you have met are functional. `Comparator<String>` has one abstract method, `compare`, so a list can be sorted with a lambda such as `words.sort((a, b) -> b.compareTo(a))`.

An interface with two abstract methods cannot be written as a lambda, because there would be no way to say which one you meant. You may put `@FunctionalInterface` above an interface to make the compiler check that it has exactly one.

A lambda also needs a place that tells it its type: a variable, a parameter or a return type that is a functional interface.

## One task, three ways

Here is one task, doubling a number, written as a named class, an anonymous class and a lambda. All three produce an object that implements `Change`.

```java
interface Change {
  int apply(int x);
}

class Doubler implements Change {
  @Override
  public int apply(int x) {
    return x * 2;
  }
}

Change named = new Doubler();

Change anonymous = new Change() {
  @Override
  public int apply(int x) {
    return x * 2;
  }
};

Change lambda = x -> x * 2;

System.out.println(named.apply(21));
System.out.println(anonymous.apply(21));
System.out.println(lambda.apply(21));
```

```output
42
42
42
```

Going from the anonymous class to the lambda, you delete `new Change()`, the braces, the method header and the word `return`, then put `->` between the parameter and the result. The behavior is the same.

Which of the three should you write? A named class suits behavior that has a meaning of its own, needs a constructor, or is used in several places. An anonymous class is still needed when the object must have its own fields, implement an interface with more than one method, or extend a class. A lambda suits the common remainder: one short method, used where it is written. A lambda cannot declare fields.

## Expression and block bodies

The number of parameters changes what goes on the left:

| Parameters | How to write them |
| --- | --- |
| None | `() -> "ready"` |
| One | `n -> n + 1` |
| Two or more | `(a, b) -> a + b` |

You may also write the types, as in `(int a, int b) -> a + b`, but the compiler usually infers them.

Choose names that are short but still readable. With one obvious value, `s` for a string or `n` for a number is normal. When two parameters play different roles, longer names help.

The body comes in two forms. An **expression body** is a single expression, and its value is what the method returns. There is no `return` and no braces. A **block body** is a group of statements in braces, and it follows the normal rules of a method: to give back a value it must say `return`.

```java
interface Join {
  int combine(int a, int b);
}

Join sum = (a, b) -> a + b;
Join bigger = (a, b) -> {
  if (a > b) {
    return a;
  }
  return b;
};
System.out.println(sum.combine(3, 9));
System.out.println(bigger.combine(3, 9));
```

```output
12
9
```

Mixing the two forms does not compile:

```java bad
interface Change {
  int apply(int x);
}

Change twice = x -> {
  x * 2;   // error: not a statement
};
```

## Passing behavior to a method

A method with a functional interface as a parameter lets the caller decide part of what it does. The method writes the loop once, and each call supplies the rule.

```java
interface Check {
  boolean passes(int value);
}

int countMatching(int[] values, Check check) {
  int count = 0;
  for (int value : values) {
    if (check.passes(value)) {
      count++;
    }
  }
  return count;
}

int[] scores = {45, 90, 72, 38};
System.out.println(countMatching(scores, s -> s >= 70));
System.out.println(countMatching(scores, s -> s % 2 == 0));
```

```output
2
3
```

Without lambdas you would need one method to count high scores and another to count even ones, with the same loop copied into both. Here the loop exists once. A third question, such as how many scores are below 50, costs one more call and no new method.

The lambda's body runs inside `countMatching`, once per element, each time `passes` is called. Writing the lambda does not run it.

A lambda can capture local variables under the same rule as an anonymous class: they must be effectively final.

```java bad
interface Check {
  boolean passes(int value);
}

int limit = 10;
limit = 20;
Check big = v -> v > limit;   // error: limit is not effectively final
```

## The standard interfaces

You rarely need to declare your own. The package `java.util.function` has ready-made functional interfaces, with type arguments saying what goes in and out.

| Interface | Method | Takes | Gives |
| --- | --- | --- | --- |
| `Predicate<T>` | `test` | a `T` | `boolean` |
| `Function<T, R>` | `apply` | a `T` | an `R` |
| `Consumer<T>` | `accept` | a `T` | nothing |
| `Supplier<T>` | `get` | nothing | a `T` |
| `BiFunction<T, U, R>` | `apply` | a `T` and a `U` | an `R` |

`T`, `U` and `R` stand for types that you fill in, such as `String` or `Integer`. Primitive types cannot be written there, so use the wrapper classes, and boxing converts the values for you.

Pick the interface by the shape of the behavior: what goes in and what comes out. Then call it by its own method name. A lambda stored in a `Predicate` is run with `test`, and there is no way to call it by writing the variable name followed by parentheses.

```java
import java.util.function.Consumer;
import java.util.function.Function;
import java.util.function.Predicate;
import java.util.function.Supplier;

Predicate<String> isEmpty = s -> s.length() == 0;
Function<String, Integer> length = s -> s.length();
Consumer<String> shout = s -> System.out.println(s + "!");
Supplier<String> greeting = () -> "hello";

System.out.println(isEmpty.test(""));
System.out.println(length.apply("pebble"));
shout.accept(greeting.get());
```

```output
true
6
hello!
```

Programming in which functions are passed around and combined like other data is called **functional programming**. Lambdas are Java's way into it, and lesson 69 builds on them.

## Testing several implementations

Lambdas make it cheap to write many versions of a method, including wrong ones. That is useful for testing: write the test as a method that accepts an implementation, then feed it several.

```java
import java.util.function.Function;

boolean handlesAbsolute(Function<Integer, Integer> abs) {
  return abs.apply(5) == 5 && abs.apply(-5) == 5 && abs.apply(0) == 0;
}

System.out.println(handlesAbsolute(n -> Math.abs(n)));
System.out.println(handlesAbsolute(n -> n));
System.out.println(handlesAbsolute(n -> -n));
```

```output
true
false
false
```

The test never looks inside the implementation. It only calls it and compares the answers, so the same method can judge any version, however it is written.

A good test accepts the correct version and rejects the broken ones. If a broken lambda gets `true`, the test is missing a case. Here, leaving out the negative input would let `n -> n` through.

When you test with lambdas, write at least one broken version for each mistake you can imagine: ignoring an argument, using the wrong comparison, or forgetting a special case. Every one that slips through points to an input your test should add.

## Recap

- A functional interface has exactly one abstract method, and a lambda creates an object that implements it.
- `x -> expression` returns the value of the expression. A block body in braces needs `return` to give a value.
- Zero parameters need `()`, and two or more need parentheses.
- A lambda runs when its method is called, not when it is written.
- Captured local variables must be effectively final.
- `Predicate` tests, `Function` transforms, `Consumer` uses, `Supplier` produces.
