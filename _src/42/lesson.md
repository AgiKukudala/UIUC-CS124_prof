---
summary: Give your own classes a natural ordering with `Comparable`, and make them work in an enhanced `for` loop with `Iterable` and `Iterator`.
---

## Fitting into Java

A class you write starts out as a stranger to the rest of Java. Sorting methods do not know which of two of your objects comes first, and an enhanced `for` loop does not know how to walk through your collection. Both are solved the same way: implement an interface that the library already understands.

You never call these methods yourself in the usual case. You write them, and Java's own code calls them: the sorting method calls `compareTo`, and the `for` loop calls `iterator`, `hasNext` and `next`. That is why the headers must match exactly and why each method has to keep its promise for any object it is given.

This lesson practises three of them:

| Interface | Methods to write | What you get |
| --- | --- | --- |
| `Comparable` | `compareTo` | Objects can be sorted and compared |
| `Iterator` | `hasNext`, `next` | A way to hand out values one at a time |
| `Iterable` | `iterator` | Objects work in an enhanced `for` loop |

## `Comparable` on your own class

`Comparable` takes a **type argument** in angle brackets, as `List<String>` does. `Comparable<Book>` means "can be compared with a `Book`", so `compareTo` receives a `Book` and needs no cast. You will also meet older code with the raw `Comparable`, whose method takes an `Object`.

```java
class Book implements Comparable<Book> {
  private String title;
  private int year;

  Book(String setTitle, int setYear) {
    title = setTitle;
    year = setYear;
  }

  public int year() {
    return year;
  }

  @Override
  public int compareTo(Book other) {
    return Integer.compare(year, other.year);
  }
}

Book older = new Book("Tides", 1998);
Book newer = new Book("Orbit", 2015);
System.out.println(older.compareTo(newer) < 0);
System.out.println(newer.compareTo(older) > 0);
```

```output
true
true
```

The method compares `this` object with `other`. It reads `other.year` directly, which is allowed because `private` separates classes, not objects of the same class. The method changes neither book; comparing is only asking a question.

`Integer.compare(a, b)` returns a negative number, zero or a positive number as `a` is smaller than, equal to or larger than `b`. To sort the other way round, newest first, swap the arguments.

!!! warning "Common mistake: subtracting"
    `return year - other.year;` looks like a neat shortcut and works for small numbers. With numbers far apart, such as a large positive and a large negative value, the subtraction overflows and gives the wrong sign. `Integer.compare` never does.

## Ties and sorting

Most objects have more than one field worth ordering by. Compare the most important one first, and look at the next only when the first is level. Strings already have `compareTo`, so you can pass the question on to them.

Decide on the rule in words before writing it, for example: "higher points first, and names in alphabetical order when the points match". Each part of that sentence becomes one comparison, in the same order. For decimal numbers there is `Double.compare`, which works like `Integer.compare`.

Once a class is comparable, `Collections.sort` puts a list of its objects in order, and `Arrays.sort` does the same for an array.

```java
import java.util.ArrayList;
import java.util.Collections;
import java.util.List;

class Entry implements Comparable<Entry> {
  private String name;
  private int points;

  Entry(String setName, int setPoints) {
    name = setName;
    points = setPoints;
  }

  public String show() {
    return name + " " + points;
  }

  @Override
  public int compareTo(Entry other) {
    if (points != other.points) {
      return Integer.compare(other.points, points);
    }
    return name.compareTo(other.name);
  }
}

List<Entry> board = new ArrayList<>();
board.add(new Entry("Rui", 40));
board.add(new Entry("Ana", 55));
board.add(new Entry("Bea", 40));
Collections.sort(board);
for (Entry entry : board) {
  System.out.println(entry.show());
}
```

```output
Ana 55
Bea 40
Rui 40
```

The points are compared with the arguments swapped, so higher scores come first. The two entries with 40 are level on points, and their names settle the order.

Sorting never looks at your fields itself. It hands pairs of objects to `compareTo` and moves them according to the signs that come back. If the order is wrong, the method is the only place to look.

A `compareTo` should also be consistent: if `a` comes before `b`, then `b` must come after `a`. A method that returns 1 for "larger" and 1 again for "level" breaks this, and sorting gives strange results.

## Handing out values with `Iterator`

An **iterator** is an object that produces a series of values, one per request. The interface `Iterator<Integer>` promises two methods, with the type argument saying what kind of value comes out:

- `hasNext()` returns `true` while there is another value. It must not use one up.
- `next()` returns the next value and moves forward.

The usual way to drive an iterator is a `while` loop that asks `hasNext` and, only if the answer is `true`, calls `next`. An iterator runs in one direction. Once its values are used up, `hasNext` stays `false`, and going through them again takes a new iterator.

```java
import java.util.Iterator;

class Evens implements Iterator<Integer> {
  private int upcoming = 2;
  private int limit;

  Evens(int setLimit) {
    limit = setLimit;
  }

  @Override
  public boolean hasNext() {
    return upcoming <= limit;
  }

  @Override
  public Integer next() {
    int result = upcoming;
    upcoming = upcoming + 2;
    return result;
  }
}

Iterator<Integer> evens = new Evens(6);
while (evens.hasNext()) {
  System.out.println(evens.next());
}
```

```output
2
4
6
```

The field `upcoming` is how the iterator remembers its place. `next` saves the current value, moves on, and returns what it saved. Returning after the change would skip the first value.

By convention, `next` throws `NoSuchElementException` when nothing is left. Library iterators do this, and so can yours, with a check at the top of `next`:

```java throws
import java.util.Iterator;
import java.util.NoSuchElementException;

class Once implements Iterator<String> {
  private boolean used = false;

  @Override
  public boolean hasNext() {
    return !used;
  }

  @Override
  public String next() {
    if (!hasNext()) {
      throw new NoSuchElementException("nothing left");
    }
    used = true;
    return "only";
  }
}

Iterator<String> once = new Once();
System.out.println(once.next());
System.out.println(once.next());
```

```output
only
```

The first call returns the value. The second finds nothing left and throws, which is far easier to debug than an iterator that quietly repeats a value or returns `null`. Notice that `next` asks `hasNext` instead of repeating the condition, so the two methods cannot disagree.

## `Iterable` and the `for` loop

The enhanced `for` loop does not accept an iterator. It accepts arrays and objects that implement **`Iterable`**, an interface with one method, `iterator()`, which returns a fresh iterator. The loop calls it once, then keeps calling `hasNext` and `next`.

So there are usually two classes: the collection, which is `Iterable`, and its iterator, which holds a position. A loop written as `for (String song : mix)` does the same work as this:

```java part
Iterator<String> it = mix.iterator();
while (it.hasNext()) {
  String song = it.next();
  System.out.println(song);
}
```

The `ArrayList` you already use works the same way: it is `Iterable`, and that is why you can loop over it.

```java
import java.util.Iterator;

class Playlist implements Iterable<String> {
  private String[] songs;

  Playlist(String[] setSongs) {
    songs = setSongs;
  }

  @Override
  public Iterator<String> iterator() {
    return new PlaylistIterator(songs);
  }
}

class PlaylistIterator implements Iterator<String> {
  private String[] songs;
  private int index = 0;

  PlaylistIterator(String[] setSongs) {
    songs = setSongs;
  }

  @Override
  public boolean hasNext() {
    return index < songs.length;
  }

  @Override
  public String next() {
    String song = songs[index];
    index++;
    return song;
  }
}

Playlist mix = new Playlist(new String[] {"Dawn", "Noon"});
for (String song : mix) {
  System.out.println(song);
}
```

```output
Dawn
Noon
```

`Iterable` needs no import. `Iterator` does.

Writing the loop against `Iterable` also means that whoever uses your collection does not need to know how it stores things. You could replace an array inside it with a list, and every loop over it would keep working.

## Why two objects

You could try to keep the position inside the collection itself and have `iterator()` return `this`. Then the collection can be walked only once, because the position never goes back to the start, and two loops over it at the same time would disturb each other.

This mistake is easy to miss, because the first loop behaves perfectly. It shows up only when some later part of the program loops again and finds nothing.

With a new iterator on every call, each loop has its own position:

```java part
for (String first : mix) {
  for (String second : mix) {
    System.out.println(first + " then " + second);
  }
}
```

With the `Playlist` above, this prints all four pairs, starting with `Dawn then Dawn`. The outer and inner loops each asked for their own iterator.

An iterator also does not have to read from an array. It can calculate its values, as `Evens` does, or skip over entries it should not show. When it skips, make sure `hasNext` gives an honest answer: it must return `true` only if `next` really has something to return.

## Checking your work

When one of these classes misbehaves, test the interface methods directly before blaming the sort or the loop.

For `compareTo`, try three pairs: a smaller value with a larger one, the same two swapped, and two that should be level. The signs should be negative, positive and zero.

For an iterator, try an empty source first, then a single element, then several. Call `hasNext` twice in a row somewhere and confirm that nothing was skipped. Finally, loop over the collection two times and check that the second loop prints the same values as the first.

## Recap

- `Comparable<T>` requires `compareTo`, which returns negative, zero or positive. It makes objects sortable.
- Use `Integer.compare` for numbers and the field's own `compareTo` for strings. Compare further fields only on a tie.
- `Iterator<T>` requires `hasNext`, which only looks, and `next`, which returns a value and advances.
- `Iterable<T>` requires `iterator`, and is what an enhanced `for` loop needs.
- Return a new iterator on each call so that every loop starts at the beginning.
