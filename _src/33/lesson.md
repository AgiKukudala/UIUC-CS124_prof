---
summary: Decide when two objects count as equal by overriding `equals`, and make copies that are independent, knowing the difference between shallow and deep copies.
---

## Same contents, different objects

A stamp collector keeps records of stamps: the country and the year of issue. Two programs, or two lines of one program, can easily create two objects that describe the same stamp:

```java
public class Stamp {
  private String country;
  private int year;

  public Stamp(String setCountry, int setYear) {
    country = setCountry;
    year = setYear;
  }
}

Stamp first = new Stamp("Chile", 1962);
Stamp second = new Stamp("Chile", 1962);
System.out.println(first == second);
System.out.println(first.equals(second));
```

```output
false
false
```

Every field matches, yet Java says the two are different, both ways you ask. To fix that you have to tell Java what "equal" means for stamps. The second half of this lesson deals with the related question: if you want a second object with the same contents, how do you make one that really is separate?

## `==` asks which object

A variable of a class type does not contain the object. It holds a **reference**, which says where the object is. Each `new` makes one new object.

```text
first  ────>  [ Stamp: "Chile", 1962 ]

second ────>  [ Stamp: "Chile", 1962 ]
```

For objects, `==` compares the references: it is `true` only when both sides point to the very same object. You already met this with strings. Assigning one variable to another copies the arrow, not the object:

```java
public class Stamp {
}

Stamp first = new Stamp();
Stamp same = first;
Stamp other = new Stamp();
System.out.println(first == same);
System.out.println(first == other);
```

```output
true
false
```

`equals` is meant to ask a different question: do these two stand for the same thing? Every class inherits an `equals` method from `Object`, but that version cannot know which fields matter to you, so it does exactly what `==` does. Until you override it, `equals` is no help.

## Writing `equals`

The method you override has this signature: `public boolean equals(Object other)`. The parameter is an `Object` because anything at all may be passed in. A good `equals` therefore does three things: it checks that the other value is the right kind of object, casts it, and compares the fields that matter.

```java
public class Stamp {
  private String country;
  private int year;

  public Stamp(String setCountry, int setYear) {
    country = setCountry;
    year = setYear;
  }

  @Override
  public boolean equals(Object other) {
    if (!(other instanceof Stamp)) {
      return false;
    }
    Stamp stamp = (Stamp) other;
    return year == stamp.year && country.equals(stamp.country);
  }
}

Stamp first = new Stamp("Chile", 1962);
System.out.println(first.equals(new Stamp("Chile", 1962)));
System.out.println(first.equals(new Stamp("Chile", 1963)));
System.out.println(first.equals("Chile 1962"));
System.out.println(first.equals(null));
```

```output
true
false
false
false
```

The `instanceof` test handles two bad cases at once: another kind of object, and `null`, which is never an instance of anything. Without the test, the cast would throw a `ClassCastException` for a string. Numbers are compared with `==`, and objects such as strings with their own `equals`. This code assumes `country` is never `null`, so a constructor should not accept one.

With pattern matching, the check and the cast fit on one line: `if (!(other instanceof Stamp stamp)) { return false; }`, after which `stamp` is ready to use.

A sensible `equals` also behaves consistently: an object equals itself, and if `a.equals(b)` then `b.equals(a)`. Be careful with subclasses: an `instanceof Stamp` test accepts them too, so if a subclass overrides `equals` to compare an extra field, `a.equals(b)` and `b.equals(a)` can disagree.

!!! note "One more method travels with `equals`"
    Java also has a method called `hashCode`, inherited from `Object`, which should be overridden whenever `equals` is. Sets and maps depend on it. You will write it much later, in the lesson on hashing.

Once `equals` is right, library code uses it. `list.contains(x)` and `list.indexOf(x)` call `equals`, so they can find a stamp that matches even though it is a different object.

### Choosing which fields count

"Equal" is a decision about your program, not something Java can work out. Ask what makes two objects stand for the same thing, and compare only that.

For a stamp, country and year are the whole identity. If the class also recorded which page of the album holds the stamp, the page should not take part: moving a stamp does not turn it into a different stamp. A field such as a running count of how often the object was viewed should be left out for the same reason.

The type of each chosen field decides how to compare it:

| Field type | Compare with |
| --- | --- |
| `int`, `boolean`, `char` | `==` |
| `String` and most other objects | `equals` |
| An array | `Arrays.equals(a, b)` |

Arrays deserve the extra line. They do not override `equals`, so `a.equals(b)` on two arrays is true only when they are one array. `Arrays.equals` compares the elements.

## An overload is not an override

The most common mistake is to write the parameter with the class's own type:

```java
public class Stamp {
  private int year;

  public Stamp(int setYear) {
    year = setYear;
  }

  public boolean equals(Stamp other) {
    return year == other.year;
  }
}

Stamp first = new Stamp(1962);
Stamp second = new Stamp(1962);
Object hidden = second;
System.out.println(first.equals(second));
System.out.println(first.equals(hidden));
```

```output
true
false
```

`equals(Stamp)` has a different parameter type from `equals(Object)`, so it is an **overload**: a second method next to the inherited one. Which one is used depends on the type of the **argument variable**. With a `Stamp` variable you get yours. With an `Object` variable you get the inherited one, which compares references. Library methods such as `contains` pass an `Object`, so they never see your overload.

Adding `@Override` turns this silent bug into a compile error, which is the best reason to always write it.

## Copy constructors

Sometimes you want a second object that starts out with the same contents but can change on its own. Assigning the variable does not do that. The usual tool is a **copy constructor**, a constructor whose parameter is another object of the same class:

```java
public class Album {
  private String owner;
  private int pages;

  public Album(String setOwner, int setPages) {
    owner = setOwner;
    pages = setPages;
  }

  public Album(Album other) {
    owner = other.owner;
    pages = other.pages;
  }

  public void addPage() {
    pages++;
  }

  public int getPages() {
    return pages;
  }
}

Album original = new Album("Mara", 10);
Album copy = new Album(original);
copy.addPage();
System.out.println(original.getPages());
System.out.println(copy.getPages());
```

```output
10
11
```

Java has no general copy operation that you can rely on. There is a method called `clone`, but it is awkward and best avoided for your own classes. A copy constructor says plainly what gets copied, one field at a time, and it is the place to decide which parts the new object may share with the old one.

## Shallow and deep copies

Copying fields is enough for numbers and for strings, which cannot be changed. An array field is different. Copying it copies the reference, so both objects end up with **the same array**:

```java
public class Album {
  private int[] counts;

  public Album(int[] setCounts) {
    counts = setCounts;
  }

  public Album(Album other) {
    counts = other.counts;
  }

  public void add(int page) {
    counts[page]++;
  }

  public int get(int page) {
    return counts[page];
  }
}

Album original = new Album(new int[] {4, 7});
Album copy = new Album(original);
copy.add(0);
System.out.println(original.get(0));
```

```output
5
```

```text
original.counts ──┐
                  ├──>  [ 5 | 7 ]
copy.counts ──────┘
```

This is a **shallow copy**: a new outer object whose fields point to the same things as before. A **deep copy** also copies the things that can change, so nothing is shared. For an array of numbers, `Arrays.copyOf` does it:

```java
import java.util.Arrays;

public class Album {
  private int[] counts;

  public Album(int[] setCounts) {
    counts = setCounts;
  }

  public Album(Album other) {
    counts = Arrays.copyOf(other.counts, other.counts.length);
  }

  public void add(int page) {
    counts[page]++;
  }

  public int get(int page) {
    return counts[page];
  }
}

Album original = new Album(new int[] {4, 7});
Album copy = new Album(original);
copy.add(0);
System.out.println(original.get(0));
System.out.println(copy.get(0));
```

```output
4
5
```

`Arrays.copyOf` and `new ArrayList<>(oldList)` copy one level. If the elements are themselves objects that can change, the new array or list still points to the same ones. For a fully deep copy, make a copy of each element in a loop, using its copy constructor.

The same trap appears with a list of changeable objects. Picture an album holding a list of `Sticker` objects and a copy made with `new ArrayList<>(other.stickers)`:

```text
original.stickers ──> [ • | • ]
                        │   │
                        v   v
                     Sticker Sticker
                        ^   ^
                        │   │
copy.stickers ──────> [ • | • ]
```

There are two lists, so adding a sticker to the copy does not affect the original. There are only two stickers, though, so changing one of them through either list is visible through both. Whether that matters depends on whether a sticker can change at all. An object with no methods that modify it can be shared safely, which is why strings never need copying.

To decide how deep a copy must go, follow each field and ask: can the thing at the end of this arrow be changed? If it can, and the two objects should be independent, copy it too.

## What records give you

A record writes `equals`, `toString` and `hashCode` for you, based on all of its components:

```java
public record Stamp(String country, int year) {
}

Stamp first = new Stamp("Chile", 1962);
Stamp second = new Stamp("Chile", 1962);
System.out.println(first == second);
System.out.println(first.equals(second));
System.out.println(first);
```

```output
false
true
Stamp[country=Chile, year=1962]
```

`==` is still `false`, since there are two objects. One limit is worth knowing: a component that is an array is compared by reference, because arrays do not override `equals`.

## Recap

- `==` on objects asks whether both sides are the same object.
- The inherited `equals` does the same. Override `public boolean equals(Object other)` to compare contents.
- Check with `instanceof`, cast, then compare the fields. Objects are compared with `equals`, primitives with `==`.
- `equals(Stamp other)` is an overload, not an override. `@Override` catches it.
- A copy constructor `Album(Album other)` builds a separate object.
- A shallow copy shares arrays and other changeable objects with the original. A deep copy duplicates them.
- Records come with content-based `equals`, but arrays inside them are compared by reference.
