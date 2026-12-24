---
summary: Binary search finds a value in a sorted array by halving the remaining range, in O(log n) time, provided the bounds are updated with care.
---

## Searching a sorted array

To find a value in an array, you have been checking the elements one by one. That is **linear search**. For an array of a million values it may look at all million, which is `O(n)`, and there is no way to do better if the values are in no particular order: any element you skip might be the one you want.

A sorted array is different. Think of looking for a word in a paper dictionary. You do not read from page one. You open somewhere in the middle, see whether your word comes earlier or later, and ignore the other part entirely. One look rules out a huge number of words.

**Binary search** is that idea made exact. It works on a sorted array, and every look at one element throws away about half of what is left.

## Halving the range

Keep track of the part of the array where the target could still be. At the start that is all of it. Then repeat:

1. Look at the element in the middle of the range.
2. If it is the target, you are done.
3. If it is **smaller** than the target, everything up to and including it is too small. Keep only what is to the right.
4. If it is **larger**, keep only what is to the left.

Here is a search for 31 in a sorted array of nine values.

```text
index    0   1   2   3   4   5   6   7   8
value    4   9  12  17  23  31  38  44  50

low=0 high=8 mid=4   a[4]=23 < 31, keep the right part
low=5 high=8 mid=6   a[6]=38 > 31, keep the left part
low=5 high=5 mid=5   a[5]=31, found
```

Three looks instead of six. Notice that the last line has `low` equal to `high`: a range of one element is still a range, and it still has to be checked. Step 3 is only valid because the array is sorted: if `a[4]` is 23, then nothing at index 4 or earlier can be 31. On an unsorted array that reasoning is false, and binary search gives wrong answers without any error.

## Writing it with a loop

The range is described by two indices, `low` and `high`, **both included**. The method returns the index of the target, or -1 when it is not there.

```java
int binarySearch(int[] a, int target) {
  int low = 0;
  int high = a.length - 1;
  while (low <= high) {
    int mid = low + (high - low) / 2;
    if (a[mid] == target) {
      return mid;
    } else if (a[mid] < target) {
      low = mid + 1;
    } else {
      high = mid - 1;
    }
  }
  return -1;
}

int[] values = {4, 9, 12, 17, 23, 31, 38, 44, 50};
System.out.println(binarySearch(values, 31));
System.out.println(binarySearch(values, 4));
System.out.println(binarySearch(values, 20));
```

```output
5
0
-1
```

The search for 20 ends without finding it. The range shrinks until `low` passes `high`, which means there is nowhere left to look.

The middle index is `low + (high - low) / 2`: start at `low` and go half the width of the range. When the range has an even number of elements there are two middles, and integer division picks the left one. You will often see `(low + high) / 2`. It means the same, except that for enormous arrays `low + high` can exceed the largest `int` and become negative.

## Getting the bounds right

Binary search is short and famously easy to get slightly wrong. Three details matter.

**The condition is `low <= high`.** When `low == high` the range still holds one element, and it has not been examined. Stopping at `low < high` misses it.

**Use `mid + 1` and `mid - 1`.** You have just checked `a[mid]`, so leave it out. If you write `low = mid` instead, then on a range of two elements `mid` equals `low`, nothing changes, and the loop runs forever.

**Start `high` at `a.length - 1`.** It is an index that is part of the range. With `a.length`, a search for a large value can read past the end.

| Mistake | What goes wrong |
| --- | --- |
| `while (low < high)` | Sometimes reports -1 for a value that is there |
| `low = mid` | Can loop forever |
| `int high = a.length` | Can throw `ArrayIndexOutOfBoundsException` |

One rule prevents all three: decide what `low` and `high` mean, and keep every line true to that meaning. Here they mean "the target, if present, is somewhere from `low` to `high`, ends included". Some people write binary search with `high` just past the range. That works too, but then the condition and the updates all change together. Mixing the two styles is where bugs come from.

When you test a binary search, try the first element, the last element, a value smaller than everything, a value larger than everything, a value that falls in a gap, an array of one element and an empty array. The empty array needs no special code: `high` starts at -1 and the loop never runs.

!!! warning "Common mistake: searching unsorted data"
    Binary search does not check that the array is sorted, and checking would cost `O(n)`, which would waste the speed. Sorting is the caller's promise.

## How fast it is

Each step at least halves the number of candidates. The question is how many times you can halve `n` before nothing is left, and that is about `log2 n`. So binary search is `O(log n)`.

| Values | Most elements examined by linear search | By binary search |
| --- | --- | --- |
| 15 | 15 | 4 |
| 1,000 | 1,000 | 10 |
| 1,000,000 | 1,000,000 | 20 |
| 1,000,000,000 | 1,000,000,000 | 30 |

A million values take at most **20** looks, because 2 to the power 20 is just over a million. Doubling the array adds only one more step.

The best case is `O(1)`: the target happens to be at the first middle. The worst case is a value that is not there, or is found only when one element remains.

If the target occurs several times, this method returns one of them, whichever it meets first. That is not necessarily the first in the array.

## The recursive version

The same algorithm is naturally recursive: after one comparison, what remains is a smaller search of the same kind. The bounds become parameters.

```java
int search(int[] a, int target, int low, int high) {
  if (low > high) {
    return -1;
  }
  int mid = low + (high - low) / 2;
  if (a[mid] == target) {
    return mid;
  }
  if (a[mid] < target) {
    return search(a, target, mid + 1, high);
  }
  return search(a, target, low, mid - 1);
}

int[] values = {4, 9, 12, 17, 23, 31, 38};
System.out.println(search(values, 9, 0, values.length - 1));
System.out.println(search(values, 40, 0, values.length - 1));
```

```output
1
-1
```

There are two base cases: the range is empty, or the middle is the target. Each recursive call must have its `return`, so that the answer travels back to the first caller. The loop uses `O(1)` extra memory and the recursion `O(log n)` stack frames, which is so few that either is fine.

Do not copy the array for each half. `Arrays.copyOfRange` would cost `O(n)` and throw away the whole advantage. Passing bounds costs nothing.

## When sorting first pays off

Binary search needs sorted data, and sorting costs `O(n log n)`. That is more than a single linear search. So for **one** search of unsorted data, just search linearly.

Sorting pays off when you search many times. With `k` searches, linear search costs about `k * n`. Sorting once and then binary searching costs about `n log n + k log n`. For a million values, `n log n` is about 20 million, so sorting first starts to win somewhere around a few dozen searches.

A good habit is to ask two questions before reaching for binary search: is the data already sorted, and how many times will it be searched? If the answer to the first is yes, binary search is free speed. If not, the second decides whether sorting is worth paying for.

It also matters whether the data changes. Keeping an array sorted while adding values means shifting elements, which is `O(n)` per addition.

The library has `java.util.Arrays.binarySearch(array, target)`. It returns an index when the target is found and **some negative number** when it is not, not necessarily -1. Test for `< 0`.

## Recap

- Binary search works only on sorted data, and halves the candidate range with each comparison.
- With inclusive bounds: start at `0` and `length - 1`, loop while `low <= high`, move to `mid + 1` or `mid - 1`.
- It is `O(log n)`: about 20 steps for a million values.
- The recursive version passes bounds, never copies of the array.
- Sorting first is worth it when you will search many times.
