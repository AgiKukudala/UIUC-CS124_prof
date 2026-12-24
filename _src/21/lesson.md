---
summary: A list holds values in order and grows or shrinks as needed; learn ArrayList, type parameters, wrapper classes, and how to remove items without skipping any.
---

## When an array is too rigid

Suppose your program keeps the names of people waiting for a table. People arrive, people give up and leave, and nobody knows in advance how many there will be. With an array you would have to guess a size, count how many elements are really in use, copy everything into a bigger array when it fills, and shift elements by hand when someone leaves.

A **list** does all of that for you. It holds values in order, numbered from 0 like an array, and it changes size as you add and remove them.

```java
import java.util.ArrayList;
import java.util.List;

List<String> queue = new ArrayList<>();
queue.add("Mira");
queue.add("Devon");
queue.add("Sol");
queue.remove("Devon");
System.out.println(queue);
System.out.println(queue.size());
```

```output
[Mira, Sol]
2
```

Two names are involved in that declaration. `List` describes what a list can do. `ArrayList` is one particular kind of list, built on top of an array that it replaces with a bigger one whenever it runs out of room. Both live in `java.util`.

The convention is to declare the variable as `List` and create it as `ArrayList`. The rest of your code then only depends on list behavior, so you could switch to another kind of list by changing one line.

## Type parameters

The `<String>` in angle brackets is a **type parameter**: it tells the list what type of value it holds. A `List<String>` holds strings and nothing else.

On the right side you can write `<>`, called the **diamond**, and Java fills in the type from the left side.

The compiler enforces the parameter. This is the main reason it exists: a mistake is reported before the program runs, and values come out with their type already known, so no cast is needed.

```java bad
import java.util.ArrayList;
import java.util.List;

List<String> words = new ArrayList<>();
words.add(42);   // error: an int is not a String
```

Type parameters must be class types. `List<int>` does not compile, and you will see how to store numbers shortly.

If you want a list that already has some values, `List.of` builds one. That list cannot be changed, so copy it into an `ArrayList` when you need to add or remove:

```java
import java.util.ArrayList;
import java.util.List;

List<String> days = new ArrayList<>(List.of("Mon", "Tue"));
days.add("Wed");
System.out.println(days);
```

```output
[Mon, Tue, Wed]
```

You may also see `Arrays.asList`, which views an array, or a few values, as a list. Its size cannot change, so wrap it the same way: `new ArrayList<>(Arrays.asList("Mon", "Tue"))`.

Leaving the type parameter off altogether gives a **raw** `List`. It still compiles, with a warning, but it accepts any object, and everything comes back out as `Object`. The mistake then appears far from where it was made:

```java throws
import java.util.ArrayList;
import java.util.List;

List mixed = new ArrayList();
mixed.add("five");
mixed.add(5);
String text = (String) mixed.get(1);   // an Integer is not a String
```

Always write the type parameter.

## The basic operations

| Call | What it does |
| --- | --- |
| `add(value)` | puts the value at the end |
| `add(index, value)` | inserts it there, moving later values up |
| `get(index)` | returns the value at that index |
| `set(index, value)` | replaces the value at that index |
| `remove(index)` | removes it, moving later values down |
| `size()` | how many values the list holds |
| `contains(value)` | whether an equal value is in the list |
| `indexOf(value)` | the first index of an equal value, or -1 |
| `isEmpty()` | whether the size is 0 |

```java
import java.util.ArrayList;
import java.util.List;

List<String> stops = new ArrayList<>();
stops.add("Park");
stops.add("Mill");
stops.add(1, "Bank");
System.out.println(stops);
stops.set(0, "Zoo");
System.out.println(stops.get(0));
stops.remove(1);
System.out.println(stops);
System.out.println(stops.indexOf("Mill"));
```

```output
[Park, Bank, Mill]
Zoo
[Zoo, Mill]
1
```

Notice the difference between `add(1, "Bank")` and `set(1, "Bank")`. The first makes the list longer. The second overwrites what was there.

Three ways to ask "how many" are now in play, and they are easy to mix up: an array has `length` with no parentheses, a `String` has `length()`, and a list has `size()`.

Lists use `[...]` only when printed. To read an element you must call `get`; `stops[0]` does not compile. An index outside `0` to `size() - 1` stops the program with an `IndexOutOfBoundsException`, just as an array would.

`contains`, `indexOf` and `remove(value)` compare with `equals`, so they find a string with the same text even if it is a different object.

To visit every element, use an enhanced `for` loop or an indexed one:

```java
import java.util.List;

List<String> pets = List.of("cat", "newt", "crow");
for (String pet : pets) {
  System.out.print(pet.length() + " ");
}
System.out.println();
```

```output
3 4 4 
```

## Wrapper classes and boxing

A list can only hold objects, and `int`, `double` and `boolean` are not objects. For each primitive type Java has a matching class, called a **wrapper class**, whose objects each hold one value.

| Primitive | Wrapper |
| --- | --- |
| `int` | `Integer` |
| `double` | `Double` |
| `boolean` | `Boolean` |
| `char` | `Character` |
| `long` | `Long` |

So a list of whole numbers is a `List<Integer>`. Java converts for you in both directions. Turning a primitive into its wrapper is called **boxing**, and the reverse is **unboxing**.

```java
import java.util.ArrayList;
import java.util.List;

List<Integer> scores = new ArrayList<>();
scores.add(70);            // boxing
scores.add(85);
int total = 0;
for (int score : scores) { // unboxing
  total += score;
}
System.out.println(total);
```

```output
155
```

Boxing works on single values, not on whole arrays. An `int[]` never turns into an `Integer[]`, so `Arrays.asList` on an `int[]` gives a list with one element, the array itself. To get a list of its numbers, add them one at a time in a loop.

```java bad
int[] raw = {1, 2};
Integer[] boxed = raw;   // error: incompatible types
```

One difference from primitives: a wrapper variable can be `null`, meaning no value at all. Unboxing `null` stops the program with a `NullPointerException`, even though no method call is visible:

```java throws
Integer missing = null;
int value = missing;
```

## Comparing boxed values

Because wrappers are objects, `==` between two of them asks whether they are the same object, not whether they hold the same number.

Java keeps one shared object for each small `Integer` from -128 to 127 and reuses it when boxing. So `==` happens to give `true` for small numbers. For larger numbers you generally get two different objects. Code that uses `==` can therefore pass every test with small numbers and fail later with big ones.

```java
Integer small = 100;
Integer alsoSmall = 100;
System.out.println(small == alsoSmall);

Integer big = 5000;
Integer alsoBig = 5000;
System.out.println(big.equals(alsoBig));
int plain = 5000;
System.out.println(big == plain);
```

```output
true
true
true
```

The last line is safe for a different reason: when one side of `==` is a primitive, the wrapper is unboxed and the numbers are compared.

!!! warning "Common mistake: == between two Integer values"
    `list.get(i) == list.get(j)` compares objects. Use `list.get(i).equals(list.get(j))`, or store one of them in an `int` first.

## Remove by index or value

A list has two methods named `remove`. One takes an `int` index. The other takes a value and removes the first element equal to it, returning `true` if it found one.

With a list of strings there is no confusion. With a `List<Integer>` there is, and Java's rule is strict: an `int` argument means an index.

```java
import java.util.ArrayList;
import java.util.List;

List<Integer> numbers = new ArrayList<>(List.of(10, 20, 30, 1));
numbers.remove(1);
System.out.println(numbers);
numbers.remove(Integer.valueOf(1));
System.out.println(numbers);
```

```output
[10, 30, 1]
[10, 30]
```

The first call removed the element at index 1, which was 20. `Integer.valueOf(1)` makes a boxed value, so the second call removed the number 1.

## Removing while looping

When you remove an element, everything after it moves down one index. A loop that then moves forward skips an element:

```java
import java.util.ArrayList;
import java.util.List;

List<Integer> nums = new ArrayList<>(List.of(3, -1, -2, 5));
for (int i = 0; i < nums.size(); i++) {
  if (nums.get(i) < 0) {
    nums.remove(i);
  }
}
System.out.println(nums);
```

```output
[3, -2, 5]
```

After -1 was removed at index 1, -2 slid into index 1, and `i++` moved on to index 2. There are two good fixes. Loop from the end, so that only elements you have already checked move:

```java
import java.util.ArrayList;
import java.util.List;

List<Integer> nums = new ArrayList<>(List.of(3, -1, -2, 5));
for (int i = nums.size() - 1; i >= 0; i--) {
  if (nums.get(i) < 0) {
    nums.remove(i);
  }
}
System.out.println(nums);
```

```output
[3, 5]
```

Or leave the original alone and build a new list of the values you want to keep. This is often the clearest.

Removing during an enhanced `for` loop is worse. The loop notices that the list changed underneath it and, in most cases, throws a `ConcurrentModificationException`:

```java throws
import java.util.ArrayList;
import java.util.List;

List<String> tasks = new ArrayList<>(List.of("a", "b", "c"));
for (String task : tasks) {
  if (task.equals("a")) {
    tasks.remove(task);
  }
}
```

Do not rely on the exception to protect you. In a few positions it is not thrown and elements are silently skipped. Never add to or remove from a list inside a for-each loop over that list.

## Arrays or lists

Lists do not make arrays obsolete. Choose by what the program needs.

| Question | Array | List |
| --- | --- | --- |
| Can the size change? | no | yes |
| How do you read position `i`? | `a[i]` | `list.get(i)` |
| Can it hold `int` directly? | yes | no, it holds `Integer` |
| What does printing it show? | not the elements | the elements |

Use an array when the number of values is known and fixed, such as the twelve months, or when you work with a great many primitive values. Use a list when values come and go, or when you cannot count them before you start collecting. Most programs that gather data as they run want a list.

A list is also an object that methods can share. If you pass a list to a method and the method adds to it, the caller sees the new value, because both refer to the same list. That is the same behavior you saw with arrays, with one difference: the list can also come back longer or shorter than it went in. Say clearly in your code whether a method changes the list it is given or builds a new one, and do not mix the two by accident.

```java
import java.util.ArrayList;
import java.util.List;

void addTwice(List<String> list, String word) {
  list.add(word);
  list.add(word);
}

List<String> echoes = new ArrayList<>();
addTwice(echoes, "hey");
System.out.println(echoes);
```

```output
[hey, hey]
```

## Recap

- `List<String> names = new ArrayList<>();` declares a list that grows and shrinks.
- The type parameter must be a class. Use `Integer`, `Double`, `Boolean` or `Character` for primitives.
- `add`, `get`, `set`, `remove`, `size`, `contains` and `indexOf` are the everyday methods.
- A list from `List.of` cannot be changed; copy it into an `ArrayList`.
- Compare boxed numbers with `equals`, not `==`. Unboxing `null` throws.
- In a `List<Integer>`, `remove(2)` removes index 2 and `remove(Integer.valueOf(2))` removes the value 2.
- Removing shifts later elements. Loop backwards or build a new list, and never remove inside a for-each loop.
