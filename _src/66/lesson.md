---
summary: Give your own classes type parameters, so that one class works with any type while the compiler still catches values of the wrong kind.
---

## A box that holds anything

Sometimes you write a class that only **keeps** values. A box, a pair or a list does the same work whether it holds strings, integers or game pieces. You could write `StringBox`, then `IntegerBox`, then one more for every other type, each a copy of the last.

Since every class extends `Object`, there seems to be a shortcut: store an `Object`.

```java throws
class Box {
  private Object item;

  Box(Object setItem) {
    item = setItem;
  }

  Object get() {
    return item;
  }
}

Box box = new Box("apple");
String word = (String) box.get();
System.out.println(word);

Box other = new Box(42);
String oops = (String) other.get();
System.out.println(oops);
```

```output
apple
```

One class now serves every type, but look at the price. You must cast everything you take out, and the compiler has to believe your cast. The second box holds an `Integer`, so the program compiles cleanly and then stops with a `ClassCastException` while it is running. The mistake was made when 42 went in, and it only surfaced later, when something came out.

## Type parameters

What you want to say is: this box holds one particular type, and whoever creates the box chooses which. Java lets you write that with a **type parameter**, a name in angle brackets after the class name that stands for a type not yet chosen.

```java
class Box<T> {
  private T item;

  Box(T setItem) {
    item = setItem;
  }

  T get() {
    return item;
  }

  void set(T setItem) {
    item = setItem;
  }
}

Box<String> fruit = new Box<>("apple");
Box<Integer> answer = new Box<>(42);
String word = fruit.get();
int number = answer.get();
System.out.println(word.toUpperCase() + " " + (number + 1));
```

```output
APPLE 43
```

Inside the class, `T` is used like any type name: as the type of a field, a parameter or a return value. A class with a type parameter is called a **generic** class. When you write `Box<String>`, you supply the **type argument** `String`, and for that variable every `T` in the class means `String`.

On the right side, `<>` is the **diamond**. It tells Java to work out the type argument from the left side, as you did with `new ArrayList<>()`.

A type argument can differ from one object to the next in the same program. The class is written once, and `fruit` and `answer` are still checked separately, each against its own argument.

No casts appear anywhere. `fruit.get()` is already known to return a `String`. And putting the wrong thing in is now rejected before the program ever runs:

```java bad
class Box<T> {
  private T item;

  void set(T setItem) {
    item = setItem;
  }
}

Box<String> fruit = new Box<>();
fruit.set(42);   // error: an int is not a String
```

That is the point of generics. A failure that happened at run time has become a compile error, on the line that is actually wrong.

A type argument must be a reference type. `Box<int>` does not compile, so use the wrapper class, `Box<Integer>`, and let boxing convert the values. Note also that a `Box<Integer>` is not a kind of `Box<String>`, and you cannot assign one to the other.

## Using a generic type

The complete name of the type includes the argument. A method that accepts a box of strings says so in its parameter, and a method can return a generic type or keep many of them in an array list.

```java
import java.util.ArrayList;
import java.util.List;

class Box<T> {
  private T item;

  Box(T setItem) {
    item = setItem;
  }

  T get() {
    return item;
  }

  boolean holdsSame(Box<T> other) {
    return item.equals(other.item);
  }
}

int totalLength(List<Box<String>> boxes) {
  int total = 0;
  for (Box<String> box : boxes) {
    total += box.get().length();
  }
  return total;
}

List<Box<String>> boxes = new ArrayList<>();
boxes.add(new Box<>("kite"));
boxes.add(new Box<>("drum"));
System.out.println(totalLength(boxes));
System.out.println(boxes.get(0).holdsSame(boxes.get(1)));
```

```output
8
false
```

Read `List<Box<String>>` from the outside in: a list, of boxes, each holding a string. That is why `box.get().length()` needs no cast.

Look at `holdsSame`. Its parameter is a `Box<T>`, the **same** `T` as the box you call it on. A box of strings can therefore be compared with another box of strings, but passing it a box of integers is a compile error. Using one type parameter in two places is how you tell the compiler that two types must match.

## Several type parameters

A class may have more than one type parameter, separated by commas. Each is chosen independently.

```java
class Pair<K, V> {
  private final K key;
  private final V value;

  Pair(K setKey, V setValue) {
    key = setKey;
    value = setValue;
  }

  K getKey() {
    return key;
  }

  V getValue() {
    return value;
  }
}

Pair<String, Integer> age = new Pair<>("Ada", 36);
Pair<Integer, Boolean> seat = new Pair<>(14, true);
System.out.println(age.getKey() + " " + age.getValue());
System.out.println(seat.getKey() + seat.getValue().toString());
```

```output
Ada 36
14true
```

You have used this shape already in `Map<K, V>`. The names are ordinary identifiers, but Java programmers follow a convention of single capital letters:

| Letter | Usual meaning |
| --- | --- |
| `T` | any type |
| `E` | element of a collection |
| `K` | key |
| `V` | value |
| `N` | number |

!!! warning "Common mistake: angle brackets in the wrong place"
    The class header declares the parameter: `class Box<T>`. The constructor does not repeat it: write `Box(T item)`, not `Box<T>(T item)`.

## Making a linked list generic

A linked list built to hold `Object` values has the casting problem in every method that hands a value back. Making it generic takes a small change: add `<T>` after the class name, and write `T` wherever a stored value's type appeared.

```java
public class Chain<T> {
  private class Node {
    private T value;
    private Node next;

    Node(T setValue, Node setNext) {
      value = setValue;
      next = setNext;
    }
  }

  private Node start = null;
  private int size = 0;

  public void addFirst(T value) {
    start = new Node(value, start);
    size++;
  }

  public T get(int index) {
    Node node = start;
    for (int i = 0; i < index; i++) {
      node = node.next;
    }
    return node.value;
  }

  public int size() {
    return size;
  }
}

Chain<String> names = new Chain<>();
names.addFirst("Lin");
names.addFirst("Omar");
String first = names.get(0);
System.out.println(first + " " + names.size());
```

```output
Omar 2
```

The inner class `Node` sits inside `Chain<T>`, so it can use `T` without declaring it. The index and the size stay `int`: they count positions and have nothing to do with what is stored. Change only the types that describe the stored values.

A generic class knows very little about `T`. It can store a `T`, pass it around, and call the methods every object has, such as `equals` and `toString`. It cannot call `length()` on it, because `T` might be `Integer`.

```java bad
class Label<T> {
  private T item;

  int width() {
    return item.length();   // error: T has no method length
  }
}
```

When you turn an ordinary class into a generic one, go through it and ask about each type: is this the thing the user stores, or part of the class's own bookkeeping? Fields that hold stored values, parameters that bring them in and return types that hand them out become `T`. Counters, indexes and `boolean` answers keep the types they had. Methods such as `size` then need no change at all, and code that searches the list can go on comparing stored values with `equals`, which every type has.

## Raw types

A generic class used without any type argument is called a **raw type**. Java allows it so that code written before generics existed still compiles. It switches the checking off.

```java throws
class Box<T> {
  private T item;

  void set(T setItem) {
    item = setItem;
  }

  T get() {
    return item;
  }
}

Box<String> words = new Box<>();
Box raw = words;
raw.set(7);
System.out.println("stored");
String text = words.get();
System.out.println(text);
```

```output
stored
```

The compiler gives only a warning for this, so the program runs. A number goes into a box of strings, and the failure comes later, at `words.get()`, on a line that looks perfectly correct. A raw `List` misbehaves the same way. Always write the type argument.

## Type erasure

Generics are checked by the compiler and then mostly removed. In the compiled program there is just one class `Box`, whose field is an `Object`, and the compiler has inserted the casts you would otherwise have written. This is called **type erasure**. It is why the raw example could store a number: at run time nothing remembers that the box was meant for strings.

Erasure also explains some rules that look odd. Since `T` is not known while the program runs, inside a generic class you cannot write:

- `new T()`, because there is no way to know which constructor to call
- `value instanceof Box<String>`, when `value` is an `Object`, because the `String` part cannot be tested
- a `static` field of type `T`, because one static field is shared by every `Box`, whatever its type argument

```java bad
class Maker<T> {
  T make() {
    return new T();   // error: T is unknown at run time
  }
}
```

These limits rarely matter for a class that only stores and returns values, which is the most common kind of generic class. You meet them when the class tries to do something that depends on exactly which type `T` turned out to be.

If a generic class needs new values of type `T`, the code that uses it has to pass them in, or pass in a lambda that creates them.

Creating an array of `T` runs into the same problem. A later lesson deals with it.

## Recap

- A type parameter, as in `class Box<T>`, stands for a type chosen by the user of the class.
- Generics turn a `ClassCastException` at run time into a compile error where the wrong value goes in, and remove your casts.
- A class can take several parameters, such as `<K, V>`. Common letters are `T`, `E`, `K`, `V` and `N`.
- Type arguments must be reference types: `Box<Integer>`, not `Box<int>`.
- Without knowing more about `T`, a class can only use methods every object has.
- Raw types turn checking off and postpone failures.
- Because of type erasure, type arguments are unknown at run time, so you cannot write `new T()`.
