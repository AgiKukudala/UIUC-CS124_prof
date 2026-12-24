---
summary: Quicksort is fast only when its pivots split well; see the sorted-input worst case, choose better pivots, and compare all four sorts, including stability.
---

## Not every pivot is equal

Quicksort partitions a range around a pivot and then sorts each side. A partition of `n` values costs about `n` comparisons whatever the pivot is. What the pivot changes is **how much smaller the next problems are**.

Everything here uses the same scheme as before: the pivot is the first element of the range, and smaller values are collected right after it before the pivot is swapped into place.

That makes this lesson's question concrete. The partition code is fixed, so the only thing that can differ between a fast run and a slow one is which value happens to be at the front of each range.

## Good splits and bad splits

A **good** pivot lands near the middle. Both sides are about half the size, so the ranges halve from layer to layer. There are about `log2 n` layers, each doing `O(n)` work in total, just as in merge sort: `O(n log n)`.

A **bad** pivot is the smallest or largest value in the range. One side is empty and the other holds everything but the pivot. The problem has shrunk by one.

```text
good pivots                      bad pivots
        n                        n
    n/2    n/2                   n - 1
  n/4 n/4  n/4 n/4               n - 2
   about log2 n layers           about n layers
```

With bad pivots every time, the partitions cost `(n - 1) + (n - 2) + ... + 1`, which is `n(n - 1) / 2`. That is `O(n^2)`.

The good case does not need perfect halves. Even if every pivot left a quarter on one side and three quarters on the other, the number of layers would still grow like `log n`. On values in random order the splits are good often enough that the average is `O(n log n)`.

This is why quicksort has such a good reputation despite its worst case. A pivot does not have to be clever. It only has to avoid being at an extreme over and over, and a value picked from shuffled data rarely is.

## The sorted-input surprise

Which input gives the first element scheme its worst pivots? An array that is **already sorted**. The first element of every range is its smallest.

```java
int partition(int[] a, int low, int high) {
  int pivot = a[low];
  int boundary = low;
  for (int i = low + 1; i <= high; i++) {
    if (a[i] < pivot) {
      boundary++;
      int temp = a[boundary];
      a[boundary] = a[i];
      a[i] = temp;
    }
  }
  a[low] = a[boundary];
  a[boundary] = pivot;
  return boundary;
}

int quickSort(int[] a, int low, int high) {
  if (low >= high) {
    return 0;
  }
  int p = partition(a, low, high);
  int here = high - low;
  return here + quickSort(a, low, p - 1) + quickSort(a, p + 1, high);
}

int[] sorted = new int[1000];
for (int i = 0; i < sorted.length; i++) {
  sorted[i] = i;
}
System.out.println(quickSort(sorted, 0, sorted.length - 1));
```

```output
499500
```

Here `quickSort` returns how many comparisons were made: a partition compares the pivot with each of the `high - low` other values. The total is exactly `1000 * 999 / 2`. The same method needs only around eleven thousand comparisons on a thousand shuffled values. Insertion sort, by comparison, handles this sorted array with 999.

The recursion also becomes about `n` calls deep instead of about `log n`. For a large sorted array that can end in a `StackOverflowError`.

Reversed input is bad too, and so is an array where **all values are equal**: none is smaller than the pivot, so every value lands on the right. Sorted data is common in real programs, which makes this weakness matter.

Notice how the same input can be the best case for one algorithm and the worst case for another. Insertion sort loves a sorted array. This quicksort suffers on one. "Best case" and "worst case" only mean something for a particular algorithm, down to details such as how it picks a pivot.

## Choosing a better pivot

The fix is to pick the pivot more cleverly, without changing the partition. Choose an element, **swap it to the front**, and partition as before.

- **The middle element** is the true middle value of a sorted range.
- **A random element** means no particular arrangement of input is reliably bad. You can still be unlucky, but it is very unlikely to happen again and again.

A pivot cannot be chosen by finding the exact middle value cheaply enough to be worth it, so these are guesses that are usually good.

## Median of three

The **median** of three numbers is the one in the middle when they are put in order. **Median of three** looks at the first, middle and last elements of the range and uses the median of those as the pivot.

```java
int medianIndex(int[] a, int low, int high) {
  int mid = low + (high - low) / 2;
  int first = a[low];
  int middle = a[mid];
  int last = a[high];
  if ((first <= middle && middle <= last) || (last <= middle && middle <= first)) {
    return mid;
  }
  if ((middle <= first && first <= last) || (last <= first && first <= middle)) {
    return low;
  }
  return high;
}

int[] data = {9, 4, 6, 1, 2};
int chosen = medianIndex(data, 0, data.length - 1);
System.out.println(chosen + " " + data[chosen]);
```

```output
2 6
```

The candidates are 9, 6 and 2, and 6 is between the other two. To use it, swap `a[low]` with `a[chosen]` before partitioning.

On sorted input this picks the middle element, so the splits become even. It is a large improvement, not a guarantee. With this simple partition, reversed input still does quadratic work, though much less of it, because the swaps leave the sides badly arranged. All-equal input is not helped at all. Median of three leaves the worst case at `O(n^2)`.

## Stability

A sort is **stable** if elements that compare as equal keep the order they had before. With plain numbers you cannot tell. With records you can:

```java
record Ticket(String name, int priority) {}

void quickSort(Ticket[] a, int low, int high) {
  if (low >= high) {
    return;
  }
  int boundary = low;
  for (int i = low + 1; i <= high; i++) {
    if (a[i].priority() < a[low].priority()) {
      boundary++;
      Ticket temp = a[boundary];
      a[boundary] = a[i];
      a[i] = temp;
    }
  }
  Ticket temp = a[low];
  a[low] = a[boundary];
  a[boundary] = temp;
  quickSort(a, low, boundary - 1);
  quickSort(a, boundary + 1, high);
}

Ticket[] queue = {new Ticket("Ana", 2), new Ticket("Bo", 9), new Ticket("Cy", 9), new Ticket("Dee", 1)};
quickSort(queue, 0, queue.length - 1);
for (Ticket t : queue) {
  System.out.println(t.priority() + " " + t.name());
}
```

```output
1 Dee
2 Ana
9 Cy
9 Bo
```

Bo arrived before Cy, yet Cy is now first. The long-distance swaps in partitioning carry elements past their equals, so **quicksort is not stable**. Bubble sort and insertion sort only move an element past a strictly larger neighbor, so they are stable. Merge sort is stable because a tie takes the value from the left half.

Stability matters when you sort by one thing and want an earlier order to survive: sort orders by time, then stably by customer, and each customer's orders are still in time order.

## The four sorts side by side

These are the costs of the versions written on this site.

| Sort | Best | Average | Worst | Extra memory | Stable |
| --- | --- | --- | --- | --- | --- |
| Bubble (with early exit) | `O(n)` | `O(n^2)` | `O(n^2)` | `O(1)` | yes |
| Insertion | `O(n)` | `O(n^2)` | `O(n^2)` | `O(1)` | yes |
| Merge | `O(n log n)` | `O(n log n)` | `O(n log n)` | `O(n)` | yes |
| Quicksort (first element pivot) | `O(n log n)` | `O(n log n)` | `O(n^2)` | `O(log n)` average, `O(n)` worst | no |

Quicksort uses no second array, but the calls waiting on the stack take memory, which is where its extra memory figure comes from.

## Which one to use

- **Small or nearly sorted data:** insertion sort. It has very little overhead, and on short ranges it often beats the `O(n log n)` sorts.
- **You need a guaranteed time or stability:** merge sort. It is predictable, at the price of memory.
- **Memory is tight and nobody is choosing bad input on purpose:** quicksort with a well chosen pivot. It works in place and is usually very fast in practice.

The last two are a real trade. Merge sort is predictable: you know roughly what it will cost before you see the data. Quicksort needs much less extra memory but carries a small risk of a very slow run. Which matters more depends on the program, for example on whether a stranger gets to choose its input.

Real libraries mix these ideas. Java's `Arrays.sort` uses a form of quicksort for primitive arrays and a stable form of merge sort for object arrays, and both switch to insertion sort on short pieces. In your own programs, call the library. Know the algorithms so that you can predict what it will cost.

## Recap

- Quicksort's speed depends on how evenly the pivots split the ranges.
- Even splits give `O(n log n)`. Pivots at an extreme every time give `O(n^2)`.
- With a first element pivot, sorted, reversed and all-equal arrays are worst cases.
- A middle, random or median of three pivot makes bad splits less likely. The worst case stays `O(n^2)`.
- A stable sort keeps equal elements in their original order. Bubble, insertion and merge sort are stable; quicksort is not.
- Merge sort needs `O(n)` extra memory, quicksort only stack space.
- Insertion sort is a good choice for small or nearly sorted input.
