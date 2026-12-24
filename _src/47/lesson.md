---
summary: Learn to describe how an algorithm's work grows with Big-O, then build a list on top of an array and work out what each of its operations costs.
---

## Two ways to one answer

Suppose a theater sells seats in numbered rows: row 1 has 1 seat, row 2 has 2 seats, and so on. How many seats are in the first `n` rows? Here are two methods that answer it.

```java
long seatsByAdding(int n) {
  long total = 0;
  for (int row = 1; row <= n; row++) {
    total += row;
  }
  return total;
}

long seatsByFormula(int n) {
  return (long) n * (n + 1) / 2;
}

System.out.println(seatsByAdding(1000));
System.out.println(seatsByFormula(1000));
```

```output
500500
500500
```

Both are correct. The first one goes around its loop 1000 times. The second does one multiplication, one addition and one division, and it would do the same three for a billion rows.

An **algorithm** is a method of solving a problem, step by step. A **data structure** is a way of organizing values so that certain steps are easy. **Algorithm analysis** is the study of how much work an algorithm does, so that you can compare choices before your data gets large. This lesson gives you the vocabulary for that and then applies it to a list.

## Counting steps, not seconds

Timing a program with a stopwatch tells you about one computer on one day. A faster laptop gives different numbers. So instead of seconds, you count **steps**: basic operations such as an assignment, a comparison, some arithmetic or reading one array element. Each takes about the same small time no matter how big the data is.

The number of steps usually depends on how much input there is. By convention the size of the input is called **`n`**. You have to say what `n` stands for: the length of an array, the number of characters in a string, the number of items in a list. In `seatsByAdding`, `n` is the number of rows.

```java
int countEvens(int[] values) {
  int count = 0;
  for (int i = 0; i < values.length; i++) {
    if (values[i] % 2 == 0) {
      count++;
    }
  }
  return count;
}

int[] sample = {4, 7, 10, 3};
System.out.println(countEvens(sample));
```

```output
2
```

Here `n` is `values.length`. Setting up `count` and `i` and returning are a few steps that happen once. Each time around the loop there is a comparison, a remainder, another comparison, an `i++` and sometimes a `count++`: about five steps. The total is roughly `5n + 3`.

The exact 5 and 3 depend on how you count, and nobody agrees on them. What everyone agrees on is that doubling `n` roughly doubles the work. That is the fact worth keeping.

## Big-O keeps the shape

**Big-O notation** describes how the number of steps grows as `n` grows, and ignores everything else. You write `O(...)` with a simple expression in `n` inside. Two rules get you from a step count to a Big-O.

**Drop constant factors.** `5n`, `2n` and `n / 2` are all `O(n)`. A constant factor changes how steep the line is, not the fact that it is a line.

**Drop lower-order terms.** In `n * n + 40n + 500`, keep only `n * n`, the term that grows fastest. So it is `O(n^2)`, where `^` means "to the power of". At `n = 10` the other terms dominate, but at `n = 100,000` the square is ten billion and the rest is about four million, well under one percent.

| Step count | Big-O |
| --- | --- |
| `7` | `O(1)` |
| `3n + 12` | `O(n)` |
| `n / 2` | `O(n)` |
| `2n * n + 100n` | `O(n^2)` |

There is one more choice to make. The same method can do different amounts of work on two inputs of the same size. A search might find its target in the first element or not at all.

```java
boolean contains(int[] values, int target) {
  for (int value : values) {
    if (value == target) {
      return true;
    }
  }
  return false;
}

System.out.println(contains(new int[] {8, 6, 2}, 8));
System.out.println(contains(new int[] {8, 6, 2}, 5));
```

```output
true
false
```

Unless someone says otherwise, you report the **worst case**: the most steps any input of size `n` can force. For `contains` that is a missing target, which checks all `n` elements, so the method is `O(n)`. The lucky case tells you nothing you can rely on.

!!! warning "Common mistake: a small input is not the best case"
    Best and worst case compare inputs **of the same size**. "It is fast when the array is empty" says nothing about `O`, because Big-O is about what happens as `n` grows.

## The common categories

Almost everything you meet falls into one of these six, listed from slowest growth to fastest. The numbers show roughly how many steps each shape means.

| Big-O | Name | n = 10 | n = 1,000 | n = 1,000,000 |
| --- | --- | --- | --- | --- |
| `O(1)` | constant | 1 | 1 | 1 |
| `O(log n)` | logarithmic | 3 | 10 | 20 |
| `O(n)` | linear | 10 | 1,000 | 1,000,000 |
| `O(n log n)` | linearithmic | 33 | 10,000 | 20,000,000 |
| `O(n^2)` | quadratic | 100 | 1,000,000 | 1,000,000,000,000 |
| `O(2^n)` | exponential | 1,024 | about 10^301 | far beyond that |

**`log n`** here means: how many times can you cut `n` in half before you reach 1? From 1,000 you go 500, 250, 125, 62, 31, 15, 7, 3, 1, which is 9 halvings. The logarithm grows extremely slowly: a thousand times more data adds only about 10 steps.

At the other end, `O(2^n)` doubles the work each time `n` goes up by **one**. It shows up when a program tries every possible combination of `n` things, and it is unusable beyond a few dozen items.

## Reading Big-O from loops

You can usually find the Big-O of a method from the shape of its loops. Constant work inside one loop that runs `n` times is `O(n)`. No loop at all, and no calls that loop, is `O(1)`, as in `seatsByFormula`.

### One loop after another

Loops that run one after the other **add**. Two passes over an array cost `n + n = 2n` steps, which is still `O(n)`.

### Nested loops

Loops inside loops **multiply**. This method looks for two equal values by comparing every pair.

```java
boolean hasDuplicate(int[] values) {
  for (int i = 0; i < values.length; i++) {
    for (int j = i + 1; j < values.length; j++) {
      if (values[i] == values[j]) {
        return true;
      }
    }
  }
  return false;
}

System.out.println(hasDuplicate(new int[] {5, 9, 2, 9}));
```

```output
true
```

The inner loop runs `n - 1` times, then `n - 2`, down to 0. That totals `n * (n - 1) / 2`, about half of `n * n`. The half is a constant, so this is `O(n^2)`. Starting `j` at `i + 1` saves time but does not change the category.

Nested does not automatically mean quadratic. If the inner loop always runs 7 times, say once per day of the week, the total is `7n`, which is `O(n)`.

### Halving loops

A loop that divides what is left by a constant on every pass runs about `log n` times.

```java
int halvings(int n) {
  int count = 0;
  while (n > 1) {
    n = n / 2;
    count++;
  }
  return count;
}

System.out.println(halvings(1000));
System.out.println(halvings(2000));
```

```output
9
10
```

Doubling the input added one pass, the signature of `O(log n)`. A loop whose counter doubles, `i = i * 2`, is logarithmic for the same reason. A halving loop inside a loop over `n` items gives `O(n log n)`.

### Calls that hide a loop

A method call is not automatically one step. It costs whatever the method does.

```java part
for (int i = 0; i < values.length; i++) {
  if (contains(others, values[i])) {
    shared++;
  }
}
```

This looks like a single loop. But `contains` is `O(n)`, and it runs `n` times, so the loop is `O(n^2)` when both arrays have `n` elements. Library methods are the same: `text.contains(...)` and `list.indexOf(...)` have to walk through the data.

## A list as an interface

An array cannot change its size. A **list** is an ordered collection that can: you can insert in the middle and remove, and positions close up around the change. Java's `ArrayList` does this. Building your own shows what each operation costs.

First describe what a list **does**, as an interface. This lesson's list holds `int` values.

```java
interface IntList {
  int size();
  int get(int index);
  void set(int index, int value);
  void add(int index, int value);
  int remove(int index);
}
```

`get` reads the value at a position and `set` replaces it. `add` inserts a value so that it ends up at `index`, moving later values back. `remove` takes the value out, closes the gap and returns what was removed. The interface says nothing about how the values are stored, so you can write more than one class for it, and code that uses `IntList` works with any of them.

## A list backed by an array

An **array-backed list** keeps its values in an array that is often longer than the list. The array's length is the **capacity**. A separate field, `size`, counts how many slots are really in use.

```text
size 3, capacity 5

  index     0    1    2    3    4
          +----+----+----+----+----+
  data    | 10 | 20 | 30 |  0 |  0 |
          +----+----+----+----+----+
          \__ in list __/\_ spare /
```

To insert at index 1, everything from index 1 on has to move one place to the right. You must move the **last** value first, or you overwrite values you still need. If the array is full, you first copy everything into a bigger one.

```java
class ArrayIntList {
  private int[] data = new int[2];
  private int size = 0;

  int size() {
    return size;
  }

  private void check(int index, int limit) {
    if (index < 0 || index >= limit) {
      throw new IllegalArgumentException("bad index " + index);
    }
  }

  int get(int index) {
    check(index, size);
    return data[index];
  }

  void set(int index, int value) {
    check(index, size);
    data[index] = value;
  }

  void add(int index, int value) {
    check(index, size + 1);
    if (size == data.length) {
      int[] bigger = new int[data.length * 2];
      for (int i = 0; i < size; i++) {
        bigger[i] = data[i];
      }
      data = bigger;
    }
    for (int i = size; i > index; i--) {
      data[i] = data[i - 1];
    }
    data[index] = value;
    size++;
  }

  int remove(int index) {
    check(index, size);
    int removed = data[index];
    for (int i = index; i < size - 1; i++) {
      data[i] = data[i + 1];
    }
    size--;
    return removed;
  }
}

ArrayIntList list = new ArrayIntList();
list.add(0, 10);
list.add(1, 30);
list.add(1, 20);
System.out.println(list.get(0) + " " + list.get(1) + " " + list.get(2));
System.out.println(list.remove(0));
System.out.println(list.get(0) + " " + list.size());
```

```output
10 20 30
10
20 2
```

A finished version would say `implements IntList` and mark these methods `public`. Note two details. `add` accepts `index == size`, which means "put it at the end", while `get`, `set` and `remove` do not. And `remove` leaves the old last value in the array, which is harmless because `size` says it is no longer part of the list.

## What each operation costs

Here `n` is the size of the list.

| Operation | Cost | Why |
| --- | --- | --- |
| `get`, `set`, `size` | `O(1)` | Java jumps straight to any array index |
| `add` at the end | `O(1)` usually | nothing has to move |
| `add` at the front | `O(n)` | all `n` values move right |
| `remove` at the end | `O(1)` | only `size` changes |
| `remove` at the front | `O(n)` | the other values move left |

In the worst case, `add` and `remove` are `O(n)`. Appending deserves a closer look. When the array is full, one `add` copies all `n` values. But because the capacity **doubles**, the next `n` or so appends are free of copying. Spread over all of them, the cost per append is constant, which is called **amortized** `O(1)`. Growing by just one slot would force a copy on every append, and building a list of `n` items would become `O(n^2)`.

## Recap

- `n` is the size of the input. Always be able to say what it counts.
- Big-O describes growth. Drop constant factors and lower-order terms: `4n^2 + 9n` is `O(n^2)`.
- Report the worst case unless asked otherwise.
- From slowest growth to fastest: `O(1)`, `O(log n)`, `O(n)`, `O(n log n)`, `O(n^2)`, `O(2^n)`.
- Consecutive loops add, nested loops multiply, a halving loop is logarithmic, and a called method costs what its own loops cost.
- An array-backed list has `O(1)` `get` and `set`, but inserting or removing near the front is `O(n)`.
- Doubling the capacity makes appending amortized `O(1)`.
