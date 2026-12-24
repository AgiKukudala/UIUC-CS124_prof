---
summary: Put values in order yourself: check whether an array is sorted, then sort it in place with bubble sort and insertion sort, and compare their costs.
---

## The sorting problem

A list of race times is much more useful when the fastest is first. A list of names is easier to scan in alphabetical order. You have already let Java do this with `Arrays.sort`, but someone had to write that method, and the ways of writing it are some of the best examples of how two correct programs can have very different speeds.

The **sorting problem** is this: given an array, rearrange its elements so that each one is less than or equal to the one after it. Two parts of that sentence matter.

- **Rearrange** means the result holds exactly the same values as the input, the same number of times. Overwriting everything with zeros would give a tidy array, but it would not be a sort.
- **Less than or equal** means equal values are allowed to sit next to each other. `[2, 4, 4, 9]` is sorted.

Order from smallest to largest is called **ascending** order. Unless something says otherwise, "sorted" means ascending.

## Checking whether it is sorted

Before sorting anything, write the method that tells you whether you succeeded. An array is sorted when **every neighboring pair** is in order. So the method walks along the array and looks for one pair that is not:

```java
boolean isSorted(int[] values) {
  for (int i = 0; i < values.length - 1; i++) {
    if (values[i] > values[i + 1]) {
      return false;
    }
  }
  return true;
}

System.out.println(isSorted(new int[] {2, 4, 4, 9}));
System.out.println(isSorted(new int[] {2, 9, 4}));
System.out.println(isSorted(new int[] {7}));
```

```output
true
false
true
```

Three details are worth a look. The loop stops at `values.length - 1`, because the body reads `values[i + 1]`. The method returns `false` as soon as it finds one bad pair, but it can only return `true` after the loop has seen them all. And an array with zero or one element has no pairs, so it is already sorted.

Checking takes one pass, so it is `O(n)`. Sorting is more work than checking.

## Sorting in place

A sort can build a new array, or it can rearrange the one it was given. The second is called sorting **in place**: it needs only a few extra variables, however long the array is. That is `O(1)` extra memory.

Because a method receives a reference to the caller's array, changes made in the method are visible to the caller. An in-place sort therefore does not need to return anything.

The basic move is a **swap** of two elements, which needs a temporary variable:

```java
void swap(int[] values, int i, int j) {
  int temp = values[i];
  values[i] = values[j];
  values[j] = temp;
}

int[] scores = {30, 10, 20};
swap(scores, 0, 1);
System.out.println(java.util.Arrays.toString(scores));
```

```output
[10, 30, 20]
```

Without `temp`, the first assignment would destroy a value and you would end up with two copies of the other one. A swap never loses or invents values, so a sort built from swaps always keeps the same contents.

## Bubble sort

**Bubble sort** compares neighbors, and swaps them when the left one is larger. One walk along the array doing this is called a **pass**.

```java
void bubbleSort(int[] values) {
  for (int end = values.length - 1; end > 0; end--) {
    boolean swapped = false;
    for (int i = 0; i < end; i++) {
      if (values[i] > values[i + 1]) {
        int temp = values[i];
        values[i] = values[i + 1];
        values[i + 1] = temp;
        swapped = true;
      }
    }
    if (!swapped) {
      return;
    }
  }
}

int[] data = {5, 2, 8, 1, 4};
bubbleSort(data);
System.out.println(java.util.Arrays.toString(data));
```

```output
[1, 2, 4, 5, 8]
```

Here is the array after each pass:

```text
start    [5, 2, 8, 1, 4]
pass 1   [2, 5, 1, 4, 8]
pass 2   [2, 1, 4, 5, 8]
pass 3   [1, 2, 4, 5, 8]
pass 4   [1, 2, 4, 5, 8]    no swaps, stop
```

In pass 1, the 8 is carried all the way to the right: once the pass meets the largest value, every later comparison moves it one step further. That is the "bubbling". After the first pass the largest value is in its final place, after the second the two largest are, and so on. This is why `end` shrinks by one each time: there is no point in looking at the part that is finished.

Notice what moves slowly. The 1 had to travel left, and it moved only **one position per pass**.

The `swapped` flag is an early exit. A pass with no swaps has just checked every remaining neighbor pair and found them all in order, so there is nothing left to do.

## Insertion sort

**Insertion sort** works the way many people sort cards in their hand. The left part of the array is kept sorted. You take the next value and insert it where it belongs in that part.

```java
void insertionSort(int[] values) {
  for (int i = 1; i < values.length; i++) {
    int value = values[i];
    int j = i - 1;
    while (j >= 0 && values[j] > value) {
      values[j + 1] = values[j];
      j--;
    }
    values[j + 1] = value;
  }
}

int[] data = {5, 2, 8, 1, 4};
insertionSort(data);
System.out.println(java.util.Arrays.toString(data));
```

```output
[1, 2, 4, 5, 8]
```

The same input, after each turn of the outer loop:

```text
start    [5, 2, 8, 1, 4]
i = 1    [2, 5, 8, 1, 4]    inserted 2, shifted 1 value
i = 2    [2, 5, 8, 1, 4]    inserted 8, shifted nothing
i = 3    [1, 2, 5, 8, 4]    inserted 1, shifted 3 values
i = 4    [1, 2, 4, 5, 8]    inserted 4, shifted 2 values
```

Read the inner loop carefully. The value being inserted is saved in `value`, which frees its slot. Every larger value to its left is copied one step right, and the loop stops at the first value that is not larger, or when `j` falls off the front. The saved value goes just after that, at `j + 1`.

The condition `j >= 0` has to come first. When `value` is smaller than everything before it, `j` reaches -1, and `&&` short-circuits before `values[-1]` is read.

!!! note "Sorted so far is not finished"
    After turn `i`, the first `i + 1` elements are in order among themselves. They are not necessarily in their final places, because a smaller value may still be waiting further right. Bubble sort is different: what it has finished never moves again.

## Best and worst cases

Both sorts have a loop inside a loop, but how much work they do depends on the input.

The **worst case** for both is an array in descending order. Every pair of values is out of order, so every comparison leads to a swap or a shift. The amount of work is 1 + 2 + ... + (n - 1), which is `n(n - 1) / 2`, and that is `O(n^2)`.

The **best case** is an array that is already sorted. Bubble sort makes one pass, sees no swaps and returns. Insertion sort runs its outer loop `n - 1` times, and each time the inner condition is false immediately. Both are `O(n)`.

In a typical shuffled array, about half of all pairs are out of order. That is about half the shifting or swapping of the worst case, which still grows with `n * n`, so both sorts average `O(n^2)`.

| | Best case | Average | Worst case | Extra memory |
| --- | --- | --- | --- | --- |
| Bubble sort with early exit | `O(n)` | `O(n^2)` | `O(n^2)` | `O(1)` |
| Insertion sort | `O(n)` | `O(n^2)` | `O(n^2)` | `O(1)` |

Without the `swapped` flag, bubble sort would do all its passes even on sorted input, and its best case would be `O(n^2)` too.

In practice insertion sort is usually the faster of the two, because it moves a value with a single assignment where bubble sort needs a whole swap. It is very good on **nearly sorted** arrays, where each value only has to move a short way.

## Sorting `Comparable` values

Nothing about these algorithms is special to numbers. They only need to ask one question: does this value come after that one? You have seen the interface that answers it. `first.compareTo(second)` returns a positive number when `first` is larger, a negative number when it is smaller, and zero when they are equal. `String` and `Integer` both implement `Comparable`.

So to sort objects, replace `values[j] > value` with `values[j].compareTo(value) > 0`:

```java
void insertionSort(Comparable[] values) {
  for (int i = 1; i < values.length; i++) {
    Comparable value = values[i];
    int j = i - 1;
    while (j >= 0 && values[j].compareTo(value) > 0) {
      values[j + 1] = values[j];
      j--;
    }
    values[j + 1] = value;
  }
}

String[] fruit = {"plum", "apple", "fig"};
insertionSort(fruit);
System.out.println(java.util.Arrays.toString(fruit));
```

```output
[apple, fig, plum]
```

Test for `> 0`, not `== 1`. The contract promises only the sign, and `String` often returns other numbers. A `String[]` can be passed where a `Comparable[]` is expected, because every `String` is a `Comparable`. An `int[]` cannot: `int` is a primitive type and implements nothing.

!!! warning "Common mistake: comparing with `>=`"
    With `>= 0` instead of `> 0`, insertion sort would shift equal values past each other. The result would still be sorted, but the sort would do extra work and equal items would come out in a different order from the one they arrived in. Keep the comparison strict.

## Recap

- A sorted array has every neighboring pair in order, and holds the same values as before.
- `isSorted` returns `false` at the first bad pair, and `true` only after checking them all.
- Sorting in place rearranges the original array using `O(1)` extra memory.
- Bubble sort swaps out-of-order neighbors. Each pass puts the largest remaining value at the end.
- Insertion sort grows a sorted left part, shifting larger values right to make room.
- Both are `O(n)` on sorted input and `O(n^2)` on reversed or shuffled input. Bubble sort needs the early exit for that best case.
- To sort objects, use `compareTo` and check the sign of the result.
