---
summary: Merge sort splits an array in half, sorts each half recursively and merges the results, giving O(n log n) time at the cost of extra memory.
---

## A faster way to sort

Bubble sort and insertion sort take `O(n^2)` time on typical input. That is fine for a hundred values and painful for a million, where `n^2` is a million million.

The way to do better starts from an observation. If an algorithm takes `n^2` time, then half as much data takes a **quarter** of the time. Sorting two halves separately therefore costs about half as much as sorting everything at once. The catch is that you then have two sorted halves and need one sorted whole. If combining them is cheap, you win. And the same trick can be used again on each half.

That is **merge sort**: split the array in two, sort each half, and combine the sorted halves. The combining step is called a **merge**, and it is where all the real work happens.

## Merging two sorted arrays

Suppose you have two piles of exam papers, each already in order by student number. To make one ordered pile, you look only at the top paper of each, take the smaller, and repeat. You never have to search, because the smallest remaining paper is always on top of one of the two piles.

In code, "the top of a pile" is an index into that array. Here `i` marks the next unused value of `left`, `j` does the same for `right`, and `k` is the next empty slot of the result.

```java
int[] merge(int[] left, int[] right) {
  int[] result = new int[left.length + right.length];
  int i = 0;
  int j = 0;
  for (int k = 0; k < result.length; k++) {
    if (j >= right.length || (i < left.length && left[i] <= right[j])) {
      result[k] = left[i];
      i++;
    } else {
      result[k] = right[j];
      j++;
    }
  }
  return result;
}

int[] joined = merge(new int[] {2, 7, 9}, new int[] {3, 4, 11, 15});
System.out.println(java.util.Arrays.toString(joined));
```

```output
[2, 3, 4, 7, 9, 11, 15]
```

The result has room for every value from both inputs, and each turn of the loop fills exactly one slot. Only the index of the array you took from moves forward.

```text
step   taken   from     result so far
k=0      2     left     [2]
k=1      3     right    [2, 3]
k=2      4     right    [2, 3, 4]
k=3      7     left     [2, 3, 4, 7]
k=4      9     left     [2, 3, 4, 7, 9]
k=5     11     right    [2, 3, 4, 7, 9, 11]
k=6     15     right    [2, 3, 4, 7, 9, 11, 15]
```

Merging `n` values in total takes `n` turns and fewer than `n` comparisons, so a merge is `O(n)`.

## When one side runs out

One of the two arrays is always used up first, while the other still has values waiting. Those **leftovers** must all be copied into the result. They are already in order, and none of them is smaller than anything already placed.

The long condition handles this. Read it as "take from the left if the right side is empty, or if the left side has a value that is no larger than the right one".

- `j >= right.length`: the right array is used up, so take from the left. `||` short-circuits, and `right[j]` is never read.
- `i < left.length`: only look at `left[i]` if it exists.
- `left[i] <= right[j]`: both sides have a value, so compare them.

Many people write the merge as three loops instead: one that compares while both sides have values, then one that copies the rest of `left`, then one that copies the rest of `right`. Only one of the last two ever does anything. Both styles are correct. Forgetting the leftovers is not:

```java part
while (i < left.length && j < right.length) {
  // take the smaller one
}
// stopping here leaves slots at the end of result still holding 0
```

!!! note "Equal values"
    With `<=`, a tie is won by the left array. Equal values therefore keep the order they had, which matters when you sort objects. Lesson 61 returns to this.

## Splitting in half

Merging needs sorted halves. Where do they come from? From merge sort itself. This is recursion: the same method solves two smaller versions of the problem.

- **Base case:** an array with zero or one element is already sorted.
- **Recursive case:** sort the left half, sort the right half, merge the two results.

`java.util.Arrays.copyOfRange(array, from, to)` makes a new array holding the elements from index `from` up to but not including `to`.

```java
int[] merge(int[] left, int[] right) {
  int[] result = new int[left.length + right.length];
  int i = 0;
  int j = 0;
  for (int k = 0; k < result.length; k++) {
    if (j >= right.length || (i < left.length && left[i] <= right[j])) {
      result[k] = left[i];
      i++;
    } else {
      result[k] = right[j];
      j++;
    }
  }
  return result;
}

int[] mergeSort(int[] values) {
  if (values.length <= 1) {
    return values;
  }
  int middle = values.length / 2;
  int[] left = mergeSort(java.util.Arrays.copyOfRange(values, 0, middle));
  int[] right = mergeSort(java.util.Arrays.copyOfRange(values, middle, values.length));
  return merge(left, right);
}

int[] data = {38, 27, 43, 3, 9, 82, 10};
int[] sorted = mergeSort(data);
System.out.println(java.util.Arrays.toString(sorted));
System.out.println(java.util.Arrays.toString(data));
```

```output
[3, 9, 10, 27, 38, 43, 82]
[38, 27, 43, 3, 9, 82, 10]
```

This version **returns the sorted result** and leaves the original alone, as the second line of output shows. Calling `mergeSort(data);` and ignoring the result would achieve nothing.

With seven elements, `middle` is 3, so the left half gets 3 values and the right half gets 4. When the length is odd, the two halves differ by one.

The base case must use `<= 1`. An array of one element cannot be split into two smaller arrays: one half would be empty and the other would be the same size as before, and the recursion would never end.

## Following the calls

Java finishes the whole left side before it starts on the right. The splitting goes all the way down to single values, and the merging happens on the way back up.

```text
split    [38, 27, 43, 3, 9, 82, 10]
         [38, 27, 43]          [3, 9, 82, 10]
         [38]   [27, 43]       [3, 9]     [82, 10]
                [27]  [43]     [3]  [9]   [82]  [10]

merge           [27, 43]       [3, 9]     [10, 82]
         [27, 38, 43]          [3, 9, 10, 82]
         [3, 9, 10, 27, 38, 43, 82]
```

The very first merge to happen is `[27]` with `[43]`. The last one, which produces the answer, is between the two sorted halves of the whole array. No comparison between values is made while splitting: the split depends only on the length.

It helps to trust the recursion rather than trace every call in your head. When you read `mergeSort(left half)`, assume it comes back with that half sorted. The only things left to check are that the base case is right, that each call is given a shorter array, and that the merge turns two sorted halves into one sorted whole. If those three hold, the method works for every length.

## Why it is `O(n log n)`

Think of the recursion as layers, as in the picture.

- **How much work per layer?** The arrays in one layer together hold at most all `n` values. Merging and copying them is `O(n)` for the whole layer.
- **How many layers?** The length is halved at each step until it reaches 1. The number of times you can halve `n` is about `log2 n`.

The total is `n` work, `log n` times: `O(n log n)`.

| `n` | about `n * n` | about `n log2 n` |
| --- | --- | --- |
| 1,000 | 1,000,000 | 10,000 |
| 1,000,000 | 1,000,000,000,000 | 20,000,000 |

For a million values, that is the difference between waiting many minutes and barely noticing a wait.

The splitting does not depend on the values, so merge sort is `O(n log n)` in the best case, the average case and the worst case. A sorted array is split and merged just like a shuffled one.

That predictability is a real strength. No unlucky arrangement of values can make merge sort slow, so you know ahead of time roughly how long it will take for a given length.

## The price in memory

Insertion sort works inside the array and needs only a few variables. Merge sort cannot merge two halves in place this simply: writing a smaller value from the right half into the front would destroy a value from the left half that has not been used yet. So the merge writes into a separate array.

The extra memory needed at any one time is `O(n)`. The method above allocates many short-lived arrays over the whole run, but Java reclaims the ones that are no longer used, and the ones alive together add up to a small multiple of `n`. The recursion also uses stack frames, only `O(log n)` of them, which is small beside the arrays.

So merge sort trades space for speed. When memory is tight that can matter. Usually it is a very good deal.

## Recap

- Merge sort splits the array in half, sorts each half recursively, and merges the sorted halves.
- A merge repeatedly takes the smaller of the two front values. It takes `O(n)` time.
- When one side runs out, the leftovers of the other side must be copied.
- The base case is a length of 0 or 1.
- There are about `log2 n` layers with `O(n)` work each, so the total is `O(n log n)` for every input.
- It needs `O(n)` extra memory, and this version returns its result instead of changing the original.
