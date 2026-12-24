---
summary: Describe work on a collection as a pipeline of steps, using filter, map, reduce and collect, and know when a plain loop is better.
---

## Loops that all look alike

A great deal of code does the same few things to a collection: keep some of the elements, change each one, and combine them into a result. Here is a loop that collects the lengths of the long words:

```java
import java.util.ArrayList;
import java.util.List;

List<String> words = List.of("otter", "ox", "gazelle", "ant");
List<Integer> lengths = new ArrayList<>();
for (String word : words) {
  if (word.length() > 3) {
    lengths.add(word.length());
  }
}
System.out.println(lengths);
```

```output
[5, 7]
```

The loop says **how**: make an empty list, walk, test, add. A **stream** lets you say **what** you want instead. A stream is a sequence of values that you pass through a series of steps, called a **pipeline**:

```java
import java.util.List;

List<String> words = List.of("otter", "ox", "gazelle", "ant");
List<Integer> lengths = words.stream()
    .filter(word -> word.length() > 3)
    .map(word -> word.length())
    .toList();
System.out.println(lengths);
```

```output
[5, 7]
```

Both programs give the same list. The pipeline has no empty list to create and no variable that changes as it goes.

Read it from top to bottom: take the words as a stream, keep the long ones, turn each into its length, and gather the results in a list. (`List.of` makes a fixed list with the values given.)

A pipeline has three parts: a **source** (`words.stream()`), any number of **intermediate operations** that each produce another stream (`filter`, `map`), and one **terminal operation** that produces the result (`toList`).

Each step takes a lambda, which is the part of the loop that differs from one job to the next. The walking, the testing and the adding are done by the library. Put each step on its own line, starting with the dot, so that the pipeline can be read as a list of actions.

You can also start from an array with `Arrays.stream(array)`, or from values listed directly with `Stream.of("a", "b")`. The type is `Stream<T>`, from `java.util.stream`.

## Keeping and changing values

`filter` takes a lambda that returns a `boolean` and lets through only the values for which it is `true`. `map` takes a lambda that turns each value into something else. It keeps the number of values the same, but the type may change.

```java
import java.util.stream.Stream;

Stream.of(8, 3, 10, 5)
    .filter(n -> n % 2 == 0)
    .map(n -> "item " + n)
    .forEach(text -> System.out.println(text));
```

```output
item 8
item 10
```

`forEach` is a terminal operation that runs a lambda on every value and returns nothing. Before the `map`, the stream holds integers. After it, strings.

The order of steps matters. Filtering after mapping would test the strings, which have no remainder.

Two more operations are often useful. `sorted()` is an intermediate operation that puts the values in their natural order, the one `compareTo` defines. `count()` is a terminal operation that returns how many values arrive, as a `long`.

```java
import java.util.List;

List<String> names = List.of("Uma", "Bo", "Kai", "Al");
System.out.println(names.stream().sorted().toList());
System.out.println(names.stream().filter(name -> name.length() == 2).count());
System.out.println(names);
```

```output
[Al, Bo, Kai, Uma]
2
[Uma, Bo, Kai, Al]
```

The last line shows something important: a pipeline **does not change its source**. `sorted` produced a new sequence, and the original list is as it was.

### Method references

When a lambda only calls one method, Java lets you name the method with `::`. This is a **method reference**.

| Lambda | Method reference |
| --- | --- |
| `word -> word.length()` | `String::length` |
| `word -> word.toUpperCase()` | `String::toUpperCase` |
| `text -> System.out.println(text)` | `System.out::println` |

```java
import java.util.stream.Stream;

Stream.of("red", "teal")
    .map(String::toUpperCase)
    .forEach(System.out::println);
```

```output
RED
TEAL
```

There are no parentheses after the method name, because you are naming the method for the stream to call, not calling it yourself.

### The type at each step

When a pipeline does not compile, work out what flows between the steps. `words.stream()` on a `List<String>` is a `Stream<String>`. After `filter` it is still a `Stream<String>`, because filtering never changes the values. After `map(String::length)` it is a `Stream<Integer>`, so a later lambda receives numbers and cannot call `toUpperCase` on them.

```java bad
import java.util.List;

List<String> words = List.of("fern", "moss");
words.stream()
    .map(word -> word.length())
    .map(value -> value.toUpperCase());   // error: value is an Integer
```

To do something with the text and something with its length, do the text work first, while the values are still strings.

## Combining with reduce

`reduce` boils a whole stream down to one value. You give it a starting value and a lambda that combines the result so far with the next element.

```java
import java.util.List;

List<Integer> prices = List.of(4, 9, 2);
int total = prices.stream().reduce(0, (sum, price) -> sum + price);

int same = 0;
for (int price : prices) {
  same = same + price;
}
System.out.println(total + " " + same);
```

```output
15 15
```

The lambda has two parameters. The first is the result built so far, and the second is the next element of the stream. Whatever the lambda returns becomes the first argument of the next call.

The two do the same thing. `0` is the starting value of the variable, and the lambda is the loop body. The values of `sum` are 0, then 4, then 13, and the result is 15. On an empty stream, `reduce` returns the starting value.

Choose a starting value that changes nothing: 0 for adding, 1 for multiplying, `""` for joining strings. For finding a maximum, 0 would be wrong if all the numbers are negative.

```java
import java.util.List;

List<Integer> depths = List.of(-7, -2, -9);
int wrong = depths.stream().reduce(0, (best, d) -> Math.max(best, d));
int right = depths.stream().reduce(Integer.MIN_VALUE, (best, d) -> Math.max(best, d));
System.out.println(wrong + " " + right);
```

```output
0 -2
```

## Collecting results

Turning a stream back into a collection is called **collecting**. `toList()` is the short way. The list it returns cannot be changed: calling `add` on it throws an `UnsupportedOperationException`.

The general method is `collect`, which takes a description of the container from the class `Collectors`. Use it when you want something else, such as a set, one joined string or a map of groups.

```java
import java.util.List;
import java.util.Set;
import java.util.stream.Collectors;

List<String> pets = List.of("cat", "dog", "cat", "eel");
Set<String> kinds = pets.stream().collect(Collectors.toSet());
String line = pets.stream().collect(Collectors.joining(", "));
System.out.println(kinds.size());
System.out.println(line);
```

```output
3
cat, dog, cat, eel
```

`Collectors.toList()` also works with `collect`, and you will see it in older code.

## Laziness and single use

Intermediate operations do no work by themselves. They only describe a step. Nothing happens until a terminal operation asks for results. This is called **laziness**.

```java
import java.util.stream.Stream;

Stream<Integer> plan = Stream.of(1, 2, 3)
    .filter(n -> {
      System.out.println("test " + n);
      return n != 2;
    })
    .map(n -> {
      System.out.println("times " + n);
      return n * 10;
    });
System.out.println("built");
System.out.println(plan.toList());
```

```output
built
test 1
times 1
test 2
test 3
times 3
[10, 30]
```

`built` appears first, although it comes after the pipeline in the code. Look also at the order that follows: each value goes through **all** the steps before the next one starts. The stream does not filter everything and then map everything.

A stream can be used **once**. After a terminal operation it is finished, and using it again throws an `IllegalStateException`.

```java throws
import java.util.stream.Stream;

Stream<String> letters = Stream.of("a", "b");
System.out.println(letters.count());
System.out.println(letters.count());
```

```output
2
```

To go through the data again, build a new stream from the source. That costs little, since a stream holds no copy of the data. It reads the source while the terminal operation runs, so think of a stream as a plan for one trip through a collection, and keep the collection, not the stream, in a variable or field.

Laziness can also save work. If a terminal operation such as `findFirst`, which returns the first value that arrives, is satisfied early, the remaining elements are never processed.

## Streams or loops

Anything a stream does, a loop can do. A pipeline is usually clearer for filtering, transforming and combining, since each step is named. A loop is usually clearer when you need the index, must compare neighboring elements, change several variables at once, or stop in a complicated way.

Neither form is faster in a way you will notice in ordinary programs. Choose the one a reader understands at once. A pipeline of three or four short steps is easy to follow. One with long block lambdas is often better written as a loop, or with each block moved into a method with a good name.

Do not change outside data from inside a `filter` or `map`. The lambdas cannot even reassign a local variable, and hidden changes make a pipeline hard to follow. Get the result from the terminal operation.

You may also see `parallelStream()`, which splits the work across several processor cores. It can help with very large jobs, but the lambdas must be independent of each other and of the order they run in. Use an ordinary `stream()` unless you have measured a need.

## Recap

- A pipeline has a source, intermediate operations and one terminal operation.
- `filter` keeps values, `map` transforms them, `sorted` orders them.
- `reduce(start, combine)` folds the values into one result; `count` counts them; `forEach` acts on each.
- `toList()` and `collect(...)` gather results. The source is never changed.
- `Type::method` can replace a lambda that only calls that method.
- Streams are lazy and can be used only once.
