---
summary: Put lists and sets inside maps to group related data, turn lines of text into those structures, and plan the shape of your data before coding.
---

## When one value is not enough

A map gives each key one value. Real questions often need more than one. Which students are in each club? Which pages mention each word? Each key has a whole group of things behind it.

The trick is that a value can itself be a collection. A map can hold lists as values, so that each key leads to a list:

```java
import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import java.util.TreeMap;

Map<String, List<String>> clubs = new TreeMap<>();
clubs.put("chess", new ArrayList<>());
clubs.get("chess").add("Ira");
clubs.get("chess").add("Bea");
System.out.println(clubs);
```

```output
{chess=[Ira, Bea]}
```

Read the type from the outside in: a map from `String` to a list of `String`. The line `clubs.get("chess").add("Ira")` has two steps. `get` hands back the list stored under "chess", and `add` adds to that list. You do not `put` the list again, because the map holds a reference to it, and you changed the very same list.

The map keeps its keys sorted here because it is a `TreeMap`, which makes the printed result predictable.

## Creating the group when needed

The line `clubs.put("chess", new ArrayList<>())` had to come first. Without it, `get` returns `null` and calling `add` on `null` crashes:

```java throws
import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import java.util.TreeMap;

Map<String, List<String>> clubs = new TreeMap<>();
clubs.get("chess").add("Ira");   // NullPointerException
```

You rarely know all the keys in advance. So before adding, check whether the key is new and create its list only then:

```java
import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import java.util.TreeMap;

Map<String, List<String>> clubs = new TreeMap<>();
String[] clubNames = {"chess", "film", "chess"};
String[] people = {"Ira", "Oz", "Bea"};
for (int i = 0; i < people.length; i++) {
  if (!clubs.containsKey(clubNames[i])) {
    clubs.put(clubNames[i], new ArrayList<>());
  }
  clubs.get(clubNames[i]).add(people[i]);
}
System.out.println(clubs);
```

```output
{chess=[Ira, Bea], film=[Oz]}
```

This pattern is called **grouping**: walk through the data once, and file each item under its key. There is a shorter form, `computeIfAbsent`, that you may meet later, but the two-step version shows exactly what happens.

!!! warning "Common mistake: getOrDefault with a new list"
    `clubs.getOrDefault("film", new ArrayList<>()).add("Oz")` adds to a fresh list that is never stored in the map, so the addition is lost.

## Sets inside maps

If the same item should appear only once per key, use a set as the value. Suppose a system records each time a person visits a room, but you want to know which rooms each person has been to:

```java
import java.util.Map;
import java.util.Set;
import java.util.TreeMap;
import java.util.TreeSet;

String[] visits = {"ana lab", "bo gym", "ana lab", "ana art"};
Map<String, Set<String>> rooms = new TreeMap<>();
for (String visit : visits) {
  String[] parts = visit.split(" ");
  if (!rooms.containsKey(parts[0])) {
    rooms.put(parts[0], new TreeSet<>());
  }
  rooms.get(parts[0]).add(parts[1]);
}
System.out.println(rooms);
```

```output
{ana=[art, lab], bo=[gym]}
```

The set silently ignores the second "lab". To count the different rooms a person visited, ask for `rooms.get("ana").size()`.

Collections can be nested in other ways too: a list of lists works like a grid whose rows can differ in length, and a map can have a map as its value. Stop nesting when you can no longer say what the type means in a sentence.

A set decides whether two values are the same with `equals`, and lists with the same elements in the same order are equal. So adding two lists with identical contents to a set stores only one:

```java
import java.util.HashSet;
import java.util.List;
import java.util.Set;

Set<List<String>> seen = new HashSet<>();
seen.add(List.of("a", "b"));
seen.add(List.of("a", "b"));
seen.add(List.of("b", "a"));
System.out.println(seen.size());
```

```output
2
```

## Maps inside maps

Sometimes one key is not enough to find what you want. A gym might record how many times each member used each machine. The question needs two keys, a member and then a machine, so the value of the outer map is another map:

```java
import java.util.Map;
import java.util.TreeMap;

String[] uses = {"vic rower", "vic bike", "amy bike", "vic rower"};
Map<String, Map<String, Integer>> counts = new TreeMap<>();
for (String use : uses) {
  String[] parts = use.split(" ");
  if (!counts.containsKey(parts[0])) {
    counts.put(parts[0], new TreeMap<>());
  }
  Map<String, Integer> machines = counts.get(parts[0]);
  machines.put(parts[1], machines.getOrDefault(parts[1], 0) + 1);
}
System.out.println(counts);
```

```output
{amy={bike=1}, vic={bike=1, rower=2}}
```

This combines two patterns you already know. The outer one is grouping: make the inner map the first time you meet a member. The inner one is counting with `getOrDefault`. Giving the inner map its own variable, `machines`, keeps the counting line readable. It is the same map that is stored in `counts`, so nothing has to be put back.

## Looking things up safely

A nested structure has more places where something can be missing. `counts.get("zoe")` returns `null` if Zoe never came, and calling `get` on that result would crash. Check the outer key before you reach inside:

```java
import java.util.Map;
import java.util.TreeMap;

int timesUsed(Map<String, Map<String, Integer>> counts, String member, String machine) {
  if (!counts.containsKey(member)) {
    return 0;
  }
  return counts.get(member).getOrDefault(machine, 0);
}

Map<String, Map<String, Integer>> counts = new TreeMap<>();
counts.put("vic", new TreeMap<>(Map.of("rower", 2)));
System.out.println(timesUsed(counts, "vic", "rower"));
System.out.println(timesUsed(counts, "vic", "bike"));
System.out.println(timesUsed(counts, "zoe", "bike"));
```

```output
2
0
0
```

There are two different ways to be missing here, and each level handles its own. Writing a small method like `timesUsed` means the rest of the program never has to think about it.

Reading should not change the data. It can be tempting to create an empty group while looking something up, but then asking about Zoe would add Zoe to the map, and a later `size()` or printout would be wrong.

## Parsing text into structures

Data often arrives as text. A line such as `"fruit: apple, pear"` holds a key and several values. You turn it into structure in steps, using `split` and `trim`.

```java
import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import java.util.TreeMap;

String[] lines = {"fruit: apple, pear", "herb: mint"};
Map<String, List<String>> groups = new TreeMap<>();
for (String line : lines) {
  String[] halves = line.split(":");
  String key = halves[0].trim();
  List<String> items = new ArrayList<>();
  for (String piece : halves[1].split(",")) {
    items.add(piece.trim());
  }
  groups.put(key, items);
}
System.out.println(groups);
```

```output
{fruit=[apple, pear], herb=[mint]}
```

Each step handles one level of the text: split a line at the colon, split the second half at commas, and trim the spaces off every piece. The `trim` matters, because " pear" with a leading space is a different string from "pear".

Think about what can go wrong with the text. A line with nothing after the colon gives `split` only one piece, so reading `halves[1]` would stop the program. Check `halves.length` when the input may be incomplete. This example also assumes each key appears on only one line, since a second `put` would replace the first list.

## Using what you built

Once the data is grouped, most questions take only a few lines. You loop over the entries, and each value is an ordinary collection with its own methods.

```java
import java.util.List;
import java.util.Map;
import java.util.TreeMap;

Map<String, List<Integer>> scores = new TreeMap<>();
scores.put("red", List.of(4, 9));
scores.put("blue", List.of(7, 7, 7));
for (Map.Entry<String, List<Integer>> entry : scores.entrySet()) {
  int total = 0;
  for (int score : entry.getValue()) {
    total += score;
  }
  System.out.println(entry.getKey() + " " + total);
}
```

```output
blue 21
red 13
```

The outer loop visits each group, and the inner loop visits the members of that group. Reset anything that belongs to one group, such as `total`, inside the outer loop.

The order of the output comes from the `TreeMap`: "blue" is visited before "red" although it was put in second.

A question that runs the other way, such as which group a score belongs to, has no key to use. You would loop over all the entries and look inside each value. If your program asks such a question often, build a second map for it.

## Plan before you code

Problems with nested collections go wrong when you start typing before deciding the shape of the data. Answer these first:

1. What question will the program be asked? That decides the key.
2. For each key, what is stored: one number, a list with repeats, or a set without them?
3. Do you need an order? Sorted keys suggest a `TreeMap`.
4. What happens the first time a key appears?

Then write the type, such as `Map<String, Set<String>>`, and a small example of the finished structure on paper:

```text
input:   "ana lab", "bo gym", "ana lab", "ana art"
result:  ana -> {art, lab}
         bo  -> {gym}
```

With that picture in front of you the code is mostly mechanical: loop over the input, find the key, make its group if new, add the item.

Test the finished code in the same way you planned it. Feed it an empty input and check that you get an empty structure and no crash. Feed it one item, then the same item twice, and confirm that the value under its key is what you decided in step 2: a count of two, a list of two, or a set of one. Those three cases find most mistakes in grouping code.

It also helps to print the whole structure once while you are building it. A `TreeMap` prints its keys in order, so you can compare the result with your sketch at a glance. Remove the printing when the method works, so that it returns its answer and does nothing else.

## Recap

- A map's value can be a list, a set or another map: `Map<String, List<String>>`.
- Create the inner collection the first time you see a key, then `get` it and add to it.
- Changing a list obtained with `get` changes the list inside the map.
- Use a set as the value when repeats should be ignored.
- A set treats two lists with equal contents as one element.
- Parse text one level at a time with `split` and `trim`.
- Decide the key, the value type and the first-time case before coding.
