---
summary: Partitioning rearranges a range around a pivot in place so the pivot lands where it belongs; quicksort applies that idea recursively to sort an array.
---

## Sorting from the other end

Merge sort splits an array in the middle without looking at the values, and does its real work afterwards, when it merges. It pays for that with a second array.

**Quicksort** turns the order around. It does the work first: it rearranges the array so that all the small values are on one side and all the large values are on the other. After that, the two sides never need to be combined, because nothing has to cross between them. Sort each side where it sits and the whole array is sorted. All of it can happen inside the original array.

The step that separates small from large is called partitioning, and it is useful on its own.

## What partitioning means

To **partition**, you choose one value from the array, called the **pivot**, and rearrange the elements so that:

1. every value smaller than the pivot is to its left,
2. every value greater than or equal to the pivot is to its right,
3. the pivot sits between the two groups.

The groups do **not** have to be sorted. Partitioning `[6, 9, 2, 8, 4, 7, 3]` around 6 gives this:

```text
[ 3, 2, 4,    6,    9, 7, 8 ]
  smaller   pivot   not smaller
```

The left group holds 3, 2 and 4 in no particular order. The right group holds 9, 7 and 8. Only the 6 is certainly in its final place.

Notice what partitioning is not asked to do. It does not have to keep values in their original order, and it does not have to make the two groups the same size. The only promise is about which side of the pivot each value ends up on. Because the promise is so weak, it can be kept with a single walk along the range.

There are many ways to choose a pivot and to move the values, and they leave the two groups in different orders. This site uses one scheme everywhere: **the pivot is the first element of the range**, and a single loop collects the smaller values right after it. Other schemes pick the last element or a random one, or move two indices toward each other from both ends. If someone asks what an array looks like after a partition, you need to know which version they mean.

## Partitioning in place

The method works on the part of the array from index `low` to index `high`, **both included**. It returns the index where the pivot ended up.

```java
void swap(int[] a, int i, int j) {
  int temp = a[i];
  a[i] = a[j];
  a[j] = temp;
}

int partition(int[] a, int low, int high) {
  int pivot = a[low];
  int boundary = low;
  for (int i = low + 1; i <= high; i++) {
    if (a[i] < pivot) {
      boundary++;
      swap(a, boundary, i);
    }
  }
  swap(a, low, boundary);
  return boundary;
}

int[] data = {6, 9, 2, 8, 4, 7, 3};
int position = partition(data, 0, data.length - 1);
System.out.println(position);
System.out.println(java.util.Arrays.toString(data));
```

```output
3
[3, 2, 4, 6, 9, 7, 8]
```

The idea is to keep the range in three stretches while the loop runs:

```text
 low       low+1 ... boundary    boundary+1 ... i-1     i ... high
[pivot]   [ smaller than pivot ] [  not smaller     ]  [ not seen ]
```

`boundary` is the index of the last value known to be smaller. When the loop finds another small value, the slot just after `boundary` is where it belongs, so `boundary` moves up and the two elements trade places. A value that is not smaller needs no action: it simply becomes part of the middle stretch.

After the loop, the pivot is still at `low`. Swapping it with the last small value puts it between the groups. That small value moves to the front, which is still on the correct side.

Two edge cases need no special code. If nothing is smaller than the pivot, `boundary` is still `low`, and the last swap exchanges the pivot with itself. If everything is smaller, `boundary` reaches `high` and the pivot goes to the far end. When the next small value is already just after `boundary`, the swap inside the loop also exchanges an element with itself, which is harmless.

A value **equal** to the pivot fails the test `a[i] < pivot`, so it stays on the right side. That choice is part of the scheme, and it affects where the pivot lands when there are duplicates.

## Tracing one partition

Here is the array after each turn of the loop. The pivot is 6.

```text
start      [6, 9, 2, 8, 4, 7, 3]    boundary = 0
i = 1      [6, 9, 2, 8, 4, 7, 3]    boundary = 0    9 is not smaller
i = 2      [6, 2, 9, 8, 4, 7, 3]    boundary = 1    swapped 2 forward
i = 3      [6, 2, 9, 8, 4, 7, 3]    boundary = 1    8 is not smaller
i = 4      [6, 2, 4, 8, 9, 7, 3]    boundary = 2    swapped 4 forward
i = 5      [6, 2, 4, 8, 9, 7, 3]    boundary = 2    7 is not smaller
i = 6      [6, 2, 4, 3, 9, 7, 8]    boundary = 3    swapped 3 forward
last swap  [3, 2, 4, 6, 9, 7, 8]    pivot returns index 3
```

One partition looks at each element after the pivot once, so partitioning `n` elements is `O(n)`. It uses only a few extra variables.

When you trace a partition by hand, write down `boundary` beside each line. The most common slip is to swap a value and forget to move `boundary`, or to move it for a value that is not smaller. Also remember that the pivot itself does not move until the loop has finished: it sits at `low` the whole time, and only the last swap carries it to its place.

## The pivot lands for good

After partitioning, everything left of the pivot is smaller than it, and nothing to its right is. So in the sorted array, exactly those left values come before it. The pivot is already at the index it will have at the end, and it **never has to move again**.

This is worth pausing on, because it also answers questions without sorting. If `partition` returns 3, the pivot is the fourth smallest value of the range, whatever the rest looks like.

!!! warning "Common mistake: assuming the pivot goes to the middle"
    Where the pivot lands depends on its value. If the first element is the largest, everything else is smaller and the pivot ends up at `high`. If it is the smallest, it stays at `low`.

## Quicksort on a range

Now sorting is short. Partition the range, then sort the part before the pivot and the part after it. The pivot itself is left out of both.

```java
void swap(int[] a, int i, int j) {
  int temp = a[i];
  a[i] = a[j];
  a[j] = temp;
}

int partition(int[] a, int low, int high) {
  int pivot = a[low];
  int boundary = low;
  for (int i = low + 1; i <= high; i++) {
    if (a[i] < pivot) {
      boundary++;
      swap(a, boundary, i);
    }
  }
  swap(a, low, boundary);
  return boundary;
}

void quickSort(int[] a, int low, int high) {
  if (low >= high) {
    return;
  }
  int p = partition(a, low, high);
  quickSort(a, low, p - 1);
  quickSort(a, p + 1, high);
}

int[] data = {6, 9, 2, 8, 4, 7, 3};
quickSort(data, 0, data.length - 1);
System.out.println(java.util.Arrays.toString(data));
```

```output
[2, 3, 4, 6, 7, 8, 9]
```

The base case is `low >= high`: a range with one element, or with none, is already sorted. The empty case really happens. If the pivot lands at `low`, the first recursive call gets `high = low - 1`. Testing only `low == high` would miss that.

The method sorts in place, so it returns nothing. To sort a whole array, start it with `0` and `a.length - 1`.

You pass the same array to every call. The two parameters `low` and `high` are what make each call's problem smaller: they say which stretch of the array that call is responsible for. A call never reads or writes outside its own range, so the two recursive calls cannot disturb each other.

Leave the pivot out of both calls. Writing `quickSort(a, p, high)` for the second one is a serious mistake: when the pivot lands at `low`, that call is given exactly the same range again, and it recurses until the stack overflows.

## Tracing quicksort

Each line below shows the whole array right after one call to `partition`, in the order the calls happen.

```text
range 0..6   [3, 2, 4, 6, 9, 7, 8]   pivot 6 lands at index 3
range 0..2   [2, 3, 4, 6, 9, 7, 8]   pivot 3 lands at index 1
range 4..6   [2, 3, 4, 6, 8, 7, 9]   pivot 9 lands at index 6
range 4..5   [2, 3, 4, 6, 7, 8, 9]   pivot 8 lands at index 5
```

The ranges `0..0`, `2..2`, `4..4` and the empty range after index 6 hit the base case and do nothing. Notice that the whole left side is finished before the right side is partitioned, and that no step ever moves a value across a pivot that has already been placed.

Compare the shape with merge sort. Merge sort: split, recurse, then combine. Quicksort: partition, then recurse, with nothing left to do afterwards.

This is why quicksort is correct. Partitioning leaves every value on the proper side of the pivot. The recursive calls sort each side without moving anything across. Smaller values in order, then the pivot, then the rest in order, is a sorted range.

## Recap

- Partitioning puts values smaller than the pivot on its left and the others on its right, without sorting either group.
- Here the pivot is the first element of the range. Other schemes exist and give different intermediate arrays.
- One partition is `O(n)` and happens in place.
- The pivot ends at its final sorted position and is excluded from both recursive calls.
- Quicksort partitions, then sorts `low..p - 1` and `p + 1..high`. The base case is `low >= high`.
- There is no combining step.
