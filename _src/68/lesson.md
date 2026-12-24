---
summary: Use generic interfaces and bounded type parameters so that generic code can call methods such as compareTo, and learn why generic arrays are awkward.
---

## The limit of a plain `T`

A generic class can store any type and hand it back, but it cannot do much else with it. Suppose you want one method that returns the larger of two values, whether they are numbers or words. A method can have its own type parameter, written in angle brackets **before the return type**, and Java works out the type from the arguments:

```java
<T> T second(T a, T b) {
  return b;
}

String word = second("left", "right");
int number = second(3, 8);
System.out.println(word + " " + number);
```

```output
right 8
```

That is a **generic method**. It works because it never asks anything of `a` and `b`. Choosing the larger one does:

```java bad
<T> T larger(T a, T b) {
  if (a.compareTo(b) >= 0) {   // error: T has no compareTo
    return a;
  }
  return b;
}
```

The compiler knows nothing about `T`, so only the methods of `Object` are available. You need a way to say "any type, as long as it can be compared". That takes two tools: a generic interface and a bound.

## `Comparable` takes a type

You have used `Comparable` without a type argument, writing `compareTo(Object other)` and casting inside. The interface is in fact generic. In outline, Java declares it like this:

```java part
public interface Comparable<T> {
  int compareTo(T other);
}
```

An interface with a type parameter is a **parameterized interface**. A class that implements it says which type it can be compared with, and that is usually the class itself.

```java
class Version implements Comparable<Version> {
  private final int major;
  private final int minor;

  Version(int setMajor, int setMinor) {
    major = setMajor;
    minor = setMinor;
  }

  @Override
  public int compareTo(Version other) {
    if (major != other.major) {
      return Integer.compare(major, other.major);
    }
    return Integer.compare(minor, other.minor);
  }
}

Version old = new Version(2, 9);
Version next = new Version(3, 1);
System.out.println(old.compareTo(next) < 0);
```

```output
true
```

The parameter is a `Version`, so there is no cast and no chance of a `ClassCastException`. Passing a `String` to it is a compile error. `Integer.compare(x, y)` returns a negative number, zero or a positive number as `x` is less than, equal to or greater than `y`. As always with `compareTo`, only the sign of the result has a meaning.

`String` implements `Comparable<String>`, and `Integer` implements `Comparable<Integer>`. Your own generic interfaces work the same way: `interface Shape<T>` declares the parameter, and `class Circle implements Shape<Circle>` supplies it.

## Bounded type parameters

Now you can state the requirement. Writing `<T extends Comparable<T>>` says that `T` may be any type that implements `Comparable<T>`, meaning a type that can be compared with its own kind.

```java
<T extends Comparable<T>> T larger(T a, T b) {
  if (a.compareTo(b) >= 0) {
    return a;
  }
  return b;
}

System.out.println(larger(17, 4));
System.out.println(larger("pear", "plum"));
```

```output
17
plum
```

This is a **bounded type parameter**, and the part after `extends` is the **bound**. It does two jobs. Inside the method, you may call `compareTo` on a `T`, because every possible `T` has it. Outside, a type that lacks it is rejected:

```java bad
<T extends Comparable<T>> T larger(T a, T b) {
  if (a.compareTo(b) >= 0) {
    return a;
  }
  return b;
}

Object first = new Object();
larger(first, first);   // error: Object is not Comparable
```

Read the declaration in pieces. `<T extends Comparable<T>>` introduces the name `T` and states the rule. The next `T` is the return type, and `(T a, T b)` are the parameters. Because all three use the same letter, the method takes two values of one type and returns that type, so the result of `larger("pear", "plum")` can be stored in a `String` without a cast.

In a bound, the word is always `extends`, even when the bound is an interface and the class says `implements`.

A class can have a bounded parameter too, such as `class SortedPair<T extends Comparable<T>>`. A bound may also be a class: with `<T extends Number>`, the code can call `doubleValue()` on a `T`, and `T` can be `Integer` or `Double`.

```java
<T extends Number> double total(T[] values) {
  double sum = 0;
  for (T value : values) {
    sum += value.doubleValue();
  }
  return sum;
}

System.out.println(total(new Integer[] {2, 3}));
System.out.println(total(new Double[] {0.5, 0.25}));
```

```output
5.0
0.75
```

### Bounds on a whole class

Put the bound on the class when several of its methods need it. This class remembers the greatest value it has been shown, and it works for any comparable type:

```java
import java.util.ArrayList;
import java.util.List;

class Champion<T extends Comparable<T>> {
  private T best = null;

  void offer(T value) {
    if (best == null || value.compareTo(best) > 0) {
      best = value;
    }
  }

  T best() {
    return best;
  }
}

<T extends Comparable<T>> T largestOf(List<T> values) {
  Champion<T> champion = new Champion<>();
  for (T value : values) {
    champion.offer(value);
  }
  return champion.best();
}

Champion<Integer> high = new Champion<>();
high.offer(61);
high.offer(88);
high.offer(70);
System.out.println(high.best());

List<String> birds = new ArrayList<>();
birds.add("wren");
birds.add("ibis");
System.out.println(largestOf(birds));
```

```output
88
wren
```

The bound is written once, after the class name. Inside the class you then use plain `T`, without repeating `extends`. Notice that the method `largestOf` declares a bound of its own. It creates a `Champion<T>`, so it has to promise that its `T` satisfies the requirement of `Champion`; with only `<T>`, that line would not compile.

The first check in `offer` handles the empty record. Calling `compareTo(null)` on a comparable value normally throws a `NullPointerException`, so test for `null` before comparing. The method `largestOf` returns `null` for an empty list, because nothing was ever offered.

A bound is a trade. The more you require of `T`, the more the code can do with it and the fewer types can use it. Ask only for what the code calls. A class that just stores values needs no bound, and adding one would shut out types that have no order, such as a `Box` of game players.

## The trouble with generic arrays

A generic class that stores many values naturally reaches for an array. You cannot create one of type `T`:

```java bad
class Shelf<T> {
  private T[] items;

  Shelf() {
    items = new T[10];   // error: generic array creation
  }
}
```

The reason is a clash between two features. An array remembers its element type while the program runs and checks every value stored in it. A type parameter is erased, so at run time there is no `T` to remember. Java refuses to create an array it could not check.

The usual workaround is to use an `Object[]` inside the class and cast when a value comes out:

```java
class Shelf<T> {
  private Object[] items = new Object[10];
  private int count = 0;

  void add(T item) {
    items[count] = item;
    count++;
  }

  @SuppressWarnings("unchecked")
  T get(int index) {
    return (T) items[index];
  }
}

Shelf<String> shelf = new Shelf<>();
shelf.add("atlas");
System.out.println(shelf.get(0).length());
```

```output
5
```

The cast to `T` cannot be tested at run time, so the compiler warns that it is **unchecked**. The annotation `@SuppressWarnings` hides the warning. That is reasonable here, and only here, because `add` accepts nothing but a `T`, so everything in the array is one. The private array must never be handed to outside code.

You may also see `T[] items = (T[]) new Object[10];`. It works only while the array stays inside the class. An `Object[]` is not a `String[]`, so returning it to code that expects `String[]` throws a `ClassCastException`. An `ArrayList<T>` avoids the whole problem and is usually the better choice.

## Reading generics in documentation

Documentation for Java's libraries is full of angle brackets. Read a signature from left to right and identify each part.

```text
V getOrDefault(Object key, V defaultValue)               in Map<K, V>
public void addFirst(E e)                                in LinkedList<E>
public static <T> void reverse(T[] items)                a generic method
public static <T extends Comparable<? super T>> void sort(List<T> list)
```

The letters declared by the class, such as `K`, `V` and `E`, are replaced by the type arguments of your variable. On a `Map<String, Integer>`, `getOrDefault` returns an `Integer`. A `<T>` before the return type belongs to the method, and Java infers it from what you pass.

When you meet an unfamiliar method, ask three questions. Which letters does the class supply, and what did I declare them to be? Which letters belong to the method, and which of my arguments will decide them? And what does any bound require of the type I am about to pass? For `sort`, passing a list of objects that do not implement `Comparable` fails the third question, and the compiler says so, often in a long message that mentions "inference". Look in that message for the name of the bound.

A `?` is a **wildcard**, meaning some type that is not named. `List<?>` is a list of anything. `? extends Number` means `Number` or a subtype, and `? super T` means `T` or one of its supertypes. So the last line, which is `Collections.sort`, says: give me a list of `T`, where `T` can be compared using a `compareTo` declared for `T` itself or for a parent of `T`. You rarely need to write such a signature, but you should be able to tell what it asks of you.

## Recap

- A generic method declares its parameter before the return type: `<T> T second(T a, T b)`.
- Implement `Comparable<YourClass>` to get a `compareTo` that needs no cast. Only the sign of its result matters.
- `<T extends Comparable<T>>` limits `T` to comparable types and lets the code call `compareTo`.
- A bound always uses `extends`, for classes and interfaces alike.
- `new T[n]` does not compile. Keep an `Object[]` private, or use an `ArrayList<T>`.
- In documentation, `?` stands for an unnamed type, with `extends` or `super` limiting it.
