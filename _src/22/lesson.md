---
summary: A map looks up a value by its key and a set holds each value once; learn HashMap and HashSet, count with a map, and choose the right collection.
---

## Looking things up by name

Imagine you keep the price of every item in a shop. With two lists, one of names and one of prices, finding the price of "soap" means searching the names until you find it and then reading the same position in the other list. You have to keep the two lists in step, and the search takes longer as the shop grows.

What you want is to ask for a price by name. A **map** stores pairs: a **key** and the **value** that belongs to it. You give it a key and it hands you the value.

```java
import java.util.HashMap;
import java.util.Map;

Map<String, Integer> prices = new HashMap<>();
prices.put("soap", 3);
prices.put("rice", 7);
System.out.println(prices.get("rice"));
System.out.println(prices.size());
```

```output
7
2
```

A map has two type parameters: the key type first, then the value type. Here the keys are strings and the values are `Integer`s. `Map` describes what a map can do, and `HashMap` is the usual kind. As with lists, both types must be classes.

### Small fixed maps

When the pairs are known up front, `Map.of` builds a map in one expression, listing key and value in turn. Like `List.of`, it gives a map that cannot be changed: `put` on it throws an `UnsupportedOperationException`. Copy it with `new HashMap<>(...)` if you need to change it. `Set.of` works the same way for sets.

```java
import java.util.HashMap;
import java.util.Map;

Map<String, Integer> fixed = Map.of("north", 1, "south", 2);
Map<String, Integer> editable = new HashMap<>(fixed);
editable.put("east", 3);
System.out.println(fixed.size() + " " + editable.size());
```

```output
2 3
```

Printing `fixed` itself could list the pairs in different orders, which is why this example prints only the sizes.

## Putting and getting

`put` adds a pair. Each key appears at most once, so putting a key that is already there **replaces** its value and does not add a second entry. `put` returns the old value, or `null` if there was none.

```java
import java.util.HashMap;
import java.util.Map;

Map<String, Integer> stock = new HashMap<>();
stock.put("pen", 12);
stock.put("pen", 9);
System.out.println(stock.get("pen"));
System.out.println(stock.size());
System.out.println(stock.get("ink"));
System.out.println(stock.containsKey("ink"));
stock.remove("pen");
System.out.println(stock.isEmpty());
```

```output
9
1
null
false
true
```

Look at the third line of output. Asking for a key that is not in the map does not crash. `get` returns `null`, which means "no value here".

That `null` becomes a crash the moment you treat it as a number. Storing it in an `int` forces Java to unbox it:

```java throws
import java.util.HashMap;
import java.util.Map;

Map<String, Integer> stock = new HashMap<>();
int count = stock.get("ink");   // NullPointerException
```

Two safe ways exist. Check with `containsKey` first, or call `getOrDefault`, which returns the fallback you supply when the key is missing:

```java
import java.util.HashMap;
import java.util.Map;

Map<String, Integer> stock = new HashMap<>();
stock.put("pen", 12);
System.out.println(stock.getOrDefault("pen", 0));
System.out.println(stock.getOrDefault("ink", 0));
System.out.println(stock.containsKey("ink"));
```

```output
12
0
false
```

The last line shows that `getOrDefault` only reads. It does not add the missing key.

Keys are matched with `equals`, so a new string with the same letters finds the same entry. `containsValue` exists too, but it has to look through every entry, while finding a key is fast.

## Counting with a map

One of the most useful patterns is counting how often each thing appears. The key is the thing, and the value is how many you have seen. For each item, take the current count, or 0 if there is none, add one, and put it back.

```java
import java.util.Map;
import java.util.TreeMap;

String[] votes = {"tea", "coffee", "tea", "juice", "tea"};
Map<String, Integer> tally = new TreeMap<>();
for (String vote : votes) {
  tally.put(vote, tally.getOrDefault(vote, 0) + 1);
}
System.out.println(tally);
```

```output
{coffee=1, juice=1, tea=3}
```

Trace the loop for the first three votes. The map is empty, so "tea" gets 0 plus 1. Then "coffee" is new and gets 1. When "tea" comes round again, `getOrDefault` finds 1, so the map now stores 2 for it. Nothing needed to be set up for any key in advance.

The same pattern works for characters, numbers or anything else you want to count. Only the key type changes, and for characters that type is `Character`. A related pattern keeps a running total instead of a count: add the amount of each sale to the value stored for that product.

This example used a `TreeMap` so that the printed order is predictable. A `TreeMap` keeps its keys sorted; a `HashMap` makes no promise about order at all, and you should never write code that relies on it.

!!! warning "Common mistake: forgetting to put it back"
    `tally.getOrDefault(vote, 0) + 1` computes a new number and changes nothing by itself. An `Integer` cannot be modified, so you must `put` the result.

## Walking through a map

A map has no indices, so you cannot loop from 0 to `size()`. You ask for its keys with `keySet`, and then look each one up:

```java
import java.util.Map;
import java.util.TreeMap;

Map<String, Integer> ages = new TreeMap<>();
ages.put("Noor", 19);
ages.put("Kai", 22);
for (String name : ages.keySet()) {
  System.out.println(name + " " + ages.get(name));
}
```

```output
Kai 22
Noor 19
```

When you need both halves, `entrySet` gives you the pairs themselves. Each is a `Map.Entry` with `getKey` and `getValue`:

```java
import java.util.Map;
import java.util.TreeMap;

Map<String, Integer> ages = new TreeMap<>();
ages.put("Noor", 19);
ages.put("Kai", 22);
String oldest = "";
int best = 0;
for (Map.Entry<String, Integer> entry : ages.entrySet()) {
  if (entry.getValue() > best) {
    best = entry.getValue();
    oldest = entry.getKey();
  }
}
System.out.println(oldest);
```

```output
Kai
```

`values()` gives only the values, which is handy for a total. As with lists, do not add or remove entries while a for-each loop is walking the map.

## Sets

Sometimes you only care whether something has been seen, not how many times or in what order. A **set** holds values with no duplicates. `HashSet` is the usual kind.

```java
import java.util.HashSet;
import java.util.Set;

Set<String> visited = new HashSet<>();
System.out.println(visited.add("Lima"));
System.out.println(visited.add("Oslo"));
System.out.println(visited.add("Lima"));
System.out.println(visited.size());
System.out.println(visited.contains("Oslo"));
visited.remove("Oslo");
System.out.println(visited.contains("Oslo"));
```

```output
true
true
false
2
true
false
```

`add` returns `true` if the value was new and `false` if it was already there, in which case nothing changes. That return value makes duplicate detection easy.

A set has no `get` method and no indices, because its elements have no position. You check membership with `contains` or walk it with a for-each loop. As with maps, a `HashSet` promises no order. Use a `TreeSet` when you want to see the elements sorted:

```java
import java.util.List;
import java.util.Set;
import java.util.TreeSet;

List<Integer> rolls = List.of(4, 2, 4, 6, 2);
Set<Integer> distinct = new TreeSet<>(rolls);
System.out.println(distinct);
```

```output
[2, 4, 6]
```

Passing a list to the constructor adds all of its values, which is the shortest way to remove duplicates.

### When to sort

A tree map or tree set keeps order as you add, so it costs a little more for each operation than the hash version. Use it when you need to show results in order or walk the keys from smallest to largest. If you never care about order, a hash map or hash set is the normal choice. Either way, the methods you call are the same, because both kinds are a `Map` or a `Set`. Only the line that creates the object differs.

Strings sort by the codes of their characters, so every capital letter comes before every lowercase one: `"Zed"` sorts before `"amy"`.

## Choosing a collection

Start from the question your program needs to answer.

| You need to | Use |
| --- | --- |
| keep values in order, with repeats | `List` (`ArrayList`) |
| know whether something is present | `Set` (`HashSet`) |
| keep each value once, in sorted order | `TreeSet` |
| look up a value by a key | `Map` (`HashMap`) |
| the same, visiting keys in sorted order | `TreeMap` |

Work through an example. A music player wants to remember which songs you have skipped: that is membership, so a set. It wants to play your queue in order, with the same song possibly twice: a list. It wants to show how many times each song was played: a value for each key, so a map. One program often uses all three.

A list can answer "is it in here?" with `contains`, but it checks elements one after another. A hash set or hash map goes almost directly to the answer, however many values it holds. A common sign that you want a map is two lists that must stay in step. A common sign that you want a set is a loop that asks `contains` before every `add`.

Changing your mind is cheap when your variables are declared as `Map`, `Set` or `List`. Start with the collection that matches the question, write the code, and switch the creating line if you later find that you need sorted order.

## Recap

- A map pairs keys with values: `Map<String, Integer> m = new HashMap<>();`.
- `put` adds or replaces. `get` returns `null` for a missing key, and unboxing that `null` throws.
- `getOrDefault` and `containsKey` handle missing keys.
- Count with `m.put(x, m.getOrDefault(x, 0) + 1)`.
- Walk a map through `keySet` or `entrySet`.
- A set holds no duplicates; `add` reports whether the value was new. `contains` and `remove` work as you expect.
- `HashMap` and `HashSet` have no guaranteed order. `TreeMap` and `TreeSet` are sorted.
