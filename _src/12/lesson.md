---
summary: Follow a chain of method calls, understand what a method can and cannot change, write the basic array patterns as methods, and reuse a name through overloading.
---

## Methods calling methods

A method takes values in through its parameters and can hand one back with `return`. One method on its own is easy to follow. Real programs are made of many, and they call each other. To read such a program, and to fix it when it misbehaves, you need to know exactly what happens at each call: where execution goes, which variables exist, and what the caller sees afterward.

## Tracing calls

When a method is called, the caller **pauses**. The arguments are worked out, the method runs from its first line, and when it returns, the caller carries on from where it stopped, with the returned value in the place of the call.

```java
int doubled(int n) {
  System.out.println("doubling " + n);
  return n * 2;
}

int doubledPlusOne(int n) {
  int twice = doubled(n);
  return twice + 1;
}

int result = doubledPlusOne(doubled(3));
System.out.println(result);
```

```output
doubling 3
doubling 6
13
```

The inner call happens first, because `doubledPlusOne` cannot start until its argument is known. So `doubled(3)` runs and gives 6. Then `doubledPlusOne(6)` starts, and it pauses to call `doubled(6)`, which gives 12. It adds 1 and returns 13.

Each call gets its own parameters and local variables. Above, there is an `n` in `doubled` and a separate `n` in `doubledPlusOne`, and they never interfere. While `doubled` is running inside `doubledPlusOne`, both calls are unfinished:

```text
doubled          n = 6                    <- running now
doubledPlusOne   n = 6, twice not yet set <- paused
(main code)      result not yet set       <- paused
```

This pile is called the **call stack**, and it is what a stack trace shows you. The newest call is on top and is the first to finish.

When you trace by hand, write down a new set of variables for every call, and cross the set out when the method returns.

A call can sit anywhere a value can: inside a sum, inside a condition, or as the argument of another call. In `doubled(2) + doubled(5)`, the left call runs completely, then the right one, and only then are the two results added. So the order of any printing follows the order in which the calls are made, which is not always the order in which you read the final answer. If a method both prints and returns, keep those two things apart in your trace: printed text appears at once, while a returned value goes back to the caller and is visible only if the caller does something with it.

## Parameters are copies

A parameter is a new variable that starts with a **copy** of the argument's value. Changing the parameter changes only the copy.

```java
void addBonus(int score) {
  score = score + 10;
  System.out.println("inside: " + score);
}

int score = 50;
addBonus(score);
System.out.println("outside: " + score);
```

```output
inside: 60
outside: 50
```

The two variables are both named `score`, but that is a coincidence as far as Java is concerned. The method got the number 50, not the caller's variable. The same is true for `double`, `boolean`, `char` and every other primitive type.

If you want the caller to have a new value, **return** it and let the caller store it:

```java
int withBonus(int score) {
  return score + 10;
}

int score = 50;
score = withBonus(score);
System.out.println(score);
```

```output
60
```

!!! warning "Common mistake: throwing the result away"
    Writing just `withBonus(score);` compiles and calls the method, but the returned 60 is discarded. `score` stays 50.

## Passing arrays

Arrays behave differently, for a reason that follows from the same rule. An array variable does not hold the elements themselves. It holds a **reference**, which you can picture as an arrow pointing to the array. When you pass the variable, the arrow is copied. Both arrows point to the same array.

```text
caller:     prices ---+
                      +--->  [ 4 | 9 | 6 ]
method:     items  ---+
```

So a method that changes an element changes the only array there is, and the caller sees it:

```java
void halveFirst(int[] items) {
  items[0] = items[0] / 2;
}

int[] prices = {4, 9, 6};
halveFirst(prices);
System.out.println(prices[0]);
```

```output
2
```

Making the parameter point at a **different** array is another matter. That moves only the method's arrow:

```java
void replace(int[] items) {
  items = new int[] {0, 0, 0};
  items[0] = 99;
}

int[] prices = {4, 9, 6};
replace(prices);
System.out.println(prices[0]);
```

```output
4
```

This is why an array parameter is useful for methods that sort, fill or repair data in place: the caller does not have to receive anything back, because the work is done on the array they already have. It is also a source of surprises. A method that only needs to read an array should not write to it, not even temporarily, because the caller will find the changes afterward.

Ask which one a line does. `items[i] = ...` reaches through the arrow and changes the shared array. `items = ...` only redirects the local variable. References get a full lesson later in the course.

## Methods that return nothing

A method declared `void` returns no value. It is called for what it does: printing something, or changing an array it was given.

```java
void addToAll(int[] values, int amount) {
  for (int i = 0; i < values.length; i++) {
    values[i] = values[i] + amount;
  }
}

int[] ages = {7, 10};
addToAll(ages, 1);
System.out.println(ages[0] + " " + ages[1]);
```

```output
8 11
```

A `void` method ends when it reaches its closing brace. A bare `return;` with no value ends it early. Since there is no result, you cannot write `int x = addToAll(ages, 1);`, and the compiler will tell you so.

Before writing a method that changes its argument, be sure the caller wants that. A method named `total` that also zeroes the array would be a nasty surprise. Say in the name what is changed.

## Array patterns as methods

Loops over arrays follow a few patterns. Putting each in a method means you write it once, test it once, and use it anywhere.

### Summing and counting

```java
int sum(int[] values) {
  int total = 0;
  for (int i = 0; i < values.length; i++) {
    total = total + values[i];
  }
  return total;
}

int countOf(int[] values, int target) {
  int count = 0;
  for (int i = 0; i < values.length; i++) {
    if (values[i] == target) {
      count++;
    }
  }
  return count;
}

int[] rolls = {6, 2, 6, 5};
System.out.println(sum(rolls));
System.out.println(countOf(rolls, 6));
```

```output
19
2
```

Both return after the loop, when every element has had its turn. For an empty array the loop does nothing and each returns 0, which is correct.

### Searching

A search usually answers "where is it?" with an index. It needs a special answer for "nowhere", and the usual one is `-1`, because no index is negative.

```java
int indexOf(int[] values, int target) {
  for (int i = 0; i < values.length; i++) {
    if (values[i] == target) {
      return i;
    }
  }
  return -1;
}

int[] rooms = {204, 310, 118};
System.out.println(indexOf(rooms, 310));
System.out.println(indexOf(rooms, 999));
```

```output
1
-1
```

`return` leaves the whole method at once, loop and all, so the first match wins. The `return -1` sits **after** the loop: only when every element has been checked do you know the value is missing.

Once you have `indexOf`, another method is one line: "is it there?" is `indexOf(values, target) >= 0`.

## Comparing position by position

Some questions pair up two arrays: the element at index 0 of one with index 0 of the other, and so on. One index drives both.

```java
int matches(int[] first, int[] second) {
  assert first.length == second.length : "lengths differ";
  int same = 0;
  for (int i = 0; i < first.length; i++) {
    if (first[i] == second[i]) {
      same++;
    }
  }
  return same;
}

int[] guess = {3, 1, 4, 2};
int[] secret = {3, 4, 1, 2};
System.out.println(matches(guess, secret));
```

```output
2
```

Positions 0 and 3 agree. The values 1 and 4 appear in both arrays but in different places, so they do not count. This needs a single loop. A loop inside a loop would compare every element with every other, which answers a different question.

Check the lengths before the loop. If `second` were shorter, `second[i]` would step outside it; if it were longer, the extra elements would be ignored without any sign. An `assert` says that equal lengths are required. When unequal lengths are allowed, an `if` at the top decides what the answer should be.

Do not use `==` on the arrays themselves. `first == second` asks whether both variables point to the very same array, not whether two arrays hold equal values.

## Overloading

Two methods may share a name if their parameter lists differ in the number of parameters or in their types. This is **overloading**. Java picks the version that fits the arguments at each call.

```java
int largest(int a, int b) {
  if (a > b) {
    return a;
  }
  return b;
}

int largest(int a, int b, int c) {
  return largest(largest(a, b), c);
}

double largest(double a, double b) {
  if (a > b) {
    return a;
  }
  return b;
}

System.out.println(largest(3, 8));
System.out.println(largest(9, 2, 5));
System.out.println(largest(2.5, 1.0));
```

```output
8
9
2.5
```

The three-argument version reuses the two-argument one, so the comparison is written in as few places as possible. You have been using overloading since the start: `println` accepts an `int`, a `double`, a `boolean` and text.

The return type and the parameter **names** do not count. Java chooses by looking at the arguments, so these two cannot live together:

```java bad
int half(int n) {
  return n / 2;
}

double half(int value) {
  return value / 2.0;
}
```

A call like `half(7)` would fit both, and the compiler rejects the second definition.

## Recap

- A call pauses the caller, runs the method, and resumes with the returned value. Each call has its own variables.
- A parameter is a copy of the argument. Changing a primitive parameter has no effect outside.
- For an array, the reference is copied: changing elements is visible to the caller, assigning the parameter is not.
- A `void` method returns nothing, so its result cannot be stored. A bare `return;` leaves it early.
- Sum and count return after the loop. A search returns as soon as it finds a match, and `-1` after the loop.
- To compare by position, use one index for both arrays.
- Overloaded methods share a name and differ in their parameter lists, not in their return types.
