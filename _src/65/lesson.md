---
summary: Understand hash functions, write a hashCode that agrees with equals, and see what goes wrong in a HashSet when the two disagree.
---

## Fingerprints for data

A hash table needs to turn a key into a number before it can choose a bucket. The same trick is useful far beyond maps. Suppose you want to know whether two large files are identical, or whether a download arrived undamaged. Comparing them byte by byte means having both of them in front of you. It would be handy if each file had a short number that acted as its fingerprint.

A **hash function** provides one. It takes data of any size and computes a number of a fixed size, called the **hash** of the data. A useful hash function has two properties:

- It is **deterministic**: the same input always gives the same result.
- It **spreads** its results, so that different inputs, even very similar ones, usually get different numbers.

Here is a tiny one for strings that adds up the character codes:

```java
int sumHash(String text) {
  int total = 0;
  for (int i = 0; i < text.length(); i++) {
    total += text.charAt(i);
  }
  return total;
}

System.out.println(sumHash("tea"));
System.out.println(sumHash("tea"));
System.out.println(sumHash("eat"));
```

```output
314
314
314
```

It is deterministic, but it spreads badly: any two words made of the same letters get the same number, because addition ignores order.

## How `hashCode` computes

In Java the hash function of an object is its method `int hashCode()`. A `String` uses a better recipe than adding. For each character it multiplies the total so far by 31 and then adds the character, so that the position of a letter matters.

```java
int textHash(String text) {
  int hash = 0;
  for (int i = 0; i < text.length(); i++) {
    hash = 31 * hash + text.charAt(i);
  }
  return hash;
}

System.out.println(textHash("tea"));
System.out.println("tea".hashCode());
System.out.println("eat".hashCode());
```

```output
114704
114704
100184
```

Java's documentation specifies this formula for `String`, so your loop and the built-in method agree on every computer. For long strings the total goes past the largest `int` and wraps around. That is harmless here: the calculation still gives the same result every time, and it is the reason a hash code can be negative.

The other wrapper classes have specified hash codes too. An `Integer` simply returns its own value.

```java
Integer count = -8;
System.out.println(count.hashCode());
```

```output
-8
```

Your own classes get `hashCode` from `Object`. That default is based on **which object** it is, not on what its fields hold. Two objects with identical fields will usually have different numbers, and the number can change from one run of the program to the next, so never write code that expects a particular value.

## The contract with `equals`

A hash table finds a key in two steps: `hashCode` picks the place to look, and `equals` confirms the match. The two methods therefore have to agree. Java states the rules for `hashCode` as a **contract**, a promise every class is expected to keep:

1. Calling `hashCode` repeatedly on the same object during one run of a program must return the same `int`, as long as nothing that `equals` uses has changed.
2. If `a.equals(b)` is `true`, then `a.hashCode()` and `b.hashCode()` must be equal.
3. If `a.equals(b)` is `false`, the two hash codes are **not** required to differ. Differing codes do make hash tables faster.

Rule 2 only works in one direction. Equal objects must have equal hash codes, but equal hash codes do not make objects equal.

| You know | You can conclude |
| --- | --- |
| `a.equals(b)` is `true` | The hash codes are the same |
| The hash codes differ | `a.equals(b)` is `false` |
| The hash codes are the same | Nothing: call `equals` to find out |

The compiler does not check any of this. A class that breaks the contract compiles and runs, and then behaves strangely.

## What breaks in a `HashSet`

A `HashSet` is a hash table that holds keys without values. It compares hash codes first, and only objects with matching codes are compared with `equals`.

The class below says that two tickets are equal when they have the same seat. Its `hashCode`, however, uses a serial number that `equals` ignores. That breaks rule 2.

```java
import java.util.HashSet;
import java.util.Set;

public class Ticket {
  private String seat;
  private int serial;

  public Ticket(String setSeat, int setSerial) {
    seat = setSeat;
    serial = setSerial;
  }

  @Override
  public boolean equals(Object other) {
    if (!(other instanceof Ticket t)) {
      return false;
    }
    return seat.equals(t.seat);
  }

  @Override
  public int hashCode() {
    return serial;
  }
}

Ticket first = new Ticket("B7", 1);
Ticket again = new Ticket("B7", 2);
Set<Ticket> sold = new HashSet<>();
sold.add(first);
System.out.println(first.equals(again));
System.out.println(sold.contains(again));
sold.add(again);
System.out.println(sold.size());
```

```output
true
false
2
```

The two tickets are equal, yet the set says it does not contain the second one, and then stores both. A set that holds duplicates has stopped being a set. `equals` was never consulted, because the hash codes already differed.

!!! warning "Common mistake: overriding only `equals`"
    If you override `equals` and leave out `hashCode`, you inherit the version from `Object`, which gives equal objects different numbers almost every time. Lookups in a `HashSet` or `HashMap` then fail. Always override the two methods **together**.

## Writing `hashCode`

The safest way to keep the contract is to compute the hash from the same fields that `equals` compares, or from some of them. Never use a field that `equals` ignores.

To combine several fields, use the same multiply-and-add idea as `String`:

```java
import java.util.HashSet;
import java.util.Set;

public class Square {
  private final String file;
  private final int rank;

  public Square(String setFile, int setRank) {
    file = setFile;
    rank = setRank;
  }

  @Override
  public boolean equals(Object other) {
    if (!(other instanceof Square s)) {
      return false;
    }
    return file.equals(s.file) && rank == s.rank;
  }

  @Override
  public int hashCode() {
    return 31 * file.hashCode() + rank;
  }
}

Set<Square> visited = new HashSet<>();
visited.add(new Square("e", 4));
visited.add(new Square("e", 4));
System.out.println(visited.size());
System.out.println(visited.contains(new Square("e", 4)));
```

```output
1
true
```

The library can do the combining for you. `Objects.hash(file, rank)`, imported from `java.util.Objects`, takes any number of values and returns one hash for them. And a `record` gets matching `equals` and `hashCode` methods automatically, which is one more reason to use one for plain data.

Writing `return 1;` also keeps the contract: equal objects certainly get equal codes. It is a terrible hash all the same, because every object lands in one bucket.

### Keys that change

The fields `file` and `rank` above are `final`, and that is deliberate. A set files each object according to its hash code at the moment you add it. If a field used by `hashCode` changes afterwards, the object stays where it was, but lookups now search somewhere else.

```java
import java.util.ArrayList;
import java.util.HashSet;
import java.util.List;
import java.util.Set;

List<String> tags = new ArrayList<>();
tags.add("red");
Set<List<String>> seen = new HashSet<>();
seen.add(tags);
System.out.println(seen.contains(tags));
tags.add("blue");
System.out.println(seen.contains(tags));
System.out.println(seen.size());
```

```output
true
false
1
```

A list computes its hash code from its elements, so adding an element changed it. The object is still in the set, and the set can no longer find it. Do not change a key while it is inside a `HashSet` or `HashMap`.

## Collisions

Two different inputs with the same hash are called a **collision**. Collisions are not a bug. There are only about four billion `int` values and far more possible strings, so some strings have to share. Short examples exist:

```java
System.out.println("Aa".hashCode());
System.out.println("BB".hashCode());
System.out.println("Aa".equals("BB"));
```

```output
2112
2112
false
```

Collisions also arrive sooner than people expect. A few thousand keys will rarely collide, but among about 77,000 random `int` hash codes, the chance that **some** two are equal is already about one half, although that is a tiny part of the four billion possible values. The reason is that every new key can match any of the earlier ones, so the number of pairs grows much faster than the number of keys. The same effect makes it likely that in a room of 23 people, two share a birthday.

A hash table handles this by keeping several keys in a bucket and asking `equals` which one you meant. Code of your own must do the same: matching hashes mean "possibly equal", never "certainly equal".

Separately, two keys with different hash codes can still share a bucket, since the code is reduced to the size of the array.

## Other uses of hashing

**Checking a download.** A publisher computes a hash of a file and lists it next to the download link. After downloading, you compute the hash of your copy. If the two differ, your copy is certainly not the same file. If they match, it is almost certainly intact.

**Fingerprinting content.** A photo library can store a hash for each picture. To find duplicates, it compares the short hashes and looks closely only at pictures whose hashes match. Version control tools such as Git go further and name each piece of stored content by its hash, so identical content is stored only once and any change produces a new name.

**Proof of work.** Some systems ask a computer to find extra text which, added to a message, gives a hash with a special form, such as starting with many zeros. With a cryptographic hash, the only known way is to try one value after another, which takes a great deal of computing. Anyone can check the answer by hashing once. Cryptocurrencies such as Bitcoin rely on this idea.

Some of these jobs need protection against someone who **wants** a collision, for example to swap a harmful file for a real one. `hashCode` gives none. As `"Aa"` and `"BB"` show, inputs with the same code are easy to construct. It exists to fill hash tables, and it is not a security tool. Security work uses **cryptographic** hash functions such as SHA-256, which are designed so that finding a collision is not practical.

## Recap

- A hash function turns data of any size into a number of fixed size, the same one every time for the same input.
- `String` and `Integer` have hash codes that Java specifies. The default from `Object` depends on which object it is.
- The contract: equal objects must have equal hash codes. Unequal objects may share one.
- Override `equals` and `hashCode` together, using the same fields.
- Changing a key while it is in a `HashSet` or `HashMap` makes it impossible to find.
- Collisions are normal, so confirm with `equals`. `hashCode` is not secure.
