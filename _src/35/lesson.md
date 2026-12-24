---
summary: Variables of class and array types hold references; learn what assignment and method calls copy, how aliasing changes things, and how to simplify tangled code.
---

## A change that shows up elsewhere

Here is a program that appears to break a basic rule. It changes `b` and then prints `a`:

```java
int[] a = {1, 2, 3};
int[] b = a;
b[0] = 100;
System.out.println(a[0]);
```

```output
100
```

Nothing assigned to `a` after its first line, yet what it shows is different. If `a` and `b` were numbers this could not happen. Arrays and objects work differently from numbers, and most confusing bugs in programs that use objects come from forgetting how. This lesson puts the rule in one place so that you can trace any such program.

## What a variable holds

A variable of a **primitive** type, such as `int`, `double`, `boolean` or `char`, holds the value itself. Copy it and you have two independent values:

```java
int x = 5;
int y = x;
y = 9;
System.out.println(x + " " + y);
```

```output
5 9
```

A variable of any other type, such as a class, an array, a `String` or a `List`, holds a **reference**: a value that says where an object is. The object lives elsewhere. After `int[] a = {1, 2, 3};` memory looks like this:

```text
a  ────────>  [ 1 | 2 | 3 ]
```

A reference variable may also hold `null`, meaning it refers to no object at all.

This gives a way to read any program that uses objects. Draw a box for each variable and write a primitive value inside its box. For a reference, draw the object somewhere else and put an arrow from the box to it. Then run the program one line at a time, and after each line change either a box or an object, never both by accident.

```text
int size = 3;            size  [ 3 ]
int[] a = new int[size]; a     [ •─]───>  [ 0 | 0 | 0 ]
String name = null;      name  [ null ]
```

The variable `size` is the number itself. The variable `a` only leads to the array, and `name` leads nowhere yet.

## What assignment copies

`=` always copies what is **in** the variable on the right. For a primitive that is the value. For a reference type it is the reference, so no new object appears:

```text
int[] b = a;

a  ────────>  [ 1 | 2 | 3 ]
                 ^
b  ──────────────┘
```

Two names for one object is called **aliasing**. A change made through either name is seen through both, because there is only one thing to change. Only `new`, or code that uses `new` for you such as an array literal or `Arrays.copyOf`, creates another object.

Keep two kinds of statement apart. `b[0] = 100` follows the arrow and changes the object. `b = new int[] {7}` moves the arrow and leaves the object alone:

```java
int[] a = {1, 2, 3};
int[] b = a;
b = new int[] {7};
b[0] = 8;
System.out.println(a[0] + " " + b[0]);
```

```output
1 8
```

After the third line `a` and `b` no longer refer to the same array, so the later change cannot reach `a`.

Aliasing is not a mistake in itself. A list of players and a variable for "whoever has the turn" should refer to the same player object, so that points awarded through one are seen through the other. The mistake is aliasing when you wanted a copy, such as saving a "backup" of an array with `int[] backup = data;`. The first change to `data` changes the backup too. For a real backup, use `Arrays.copyOf(data, data.length)`.

## Passing arguments to methods

Calling a method copies each argument into a parameter, exactly as assignment does. The parameter is a new variable that belongs to the method.

So a method can change an object it was given, because its copy of the reference points at the same object:

```java
public class Counter {
  public int count = 0;
}

void bump(Counter c) {
  c.count++;
}

Counter clicks = new Counter();
bump(clicks);
bump(clicks);
System.out.println(clicks.count);
```

```output
2
```

(The field is public here only to keep the example short.)

But a method cannot make the caller's variable refer to something else. Assigning to the parameter moves only the method's own arrow:

```java
public class Counter {
  public int count = 0;
}

void reset(Counter c) {
  c = new Counter();
  System.out.println("inside " + c.count);
}

Counter clicks = new Counter();
clicks.count = 6;
reset(clicks);
System.out.println("outside " + clicks.count);
```

```output
inside 0
outside 6
```

```text
during reset, after c = new Counter():

clicks ───>  [ Counter: count 6 ]
c      ───>  [ Counter: count 0 ]   (discarded when reset returns)
```

The same holds for a primitive parameter: changing it inside the method changes nothing outside. To give a caller a new value or a new object, **return** it and let the caller assign it: `clicks = fresh();`.

!!! warning "Common mistake: reassigning a parameter"
    `void clear(List<String> names) { names = new ArrayList<>(); }` leaves the caller's list full. Use `names.clear();`, which changes the object, or return a new list.

When you trace a call, draw the parameters as new boxes beside the caller's variables, pointing at the same objects. Work through the method using only the parameter boxes. When it returns, erase them. Whatever changed inside an object stays changed; whatever changed only in a parameter box is gone.

The same three-step thought answers most questions about methods: which object does this arrow lead to, does the line follow the arrow or move it, and who else has an arrow to the same place?

## Why you cannot just swap

A classic test of all this is a method that tries to exchange two values:

```java
void swap(int[] first, int[] second) {
  int[] held = first;
  first = second;
  second = held;
}

int[] left = {1};
int[] right = {2};
swap(left, right);
System.out.println(left[0] + " " + right[0]);
```

```output
1 2
```

The method swaps its own two parameters, which then vanish. The caller's variables never moved. What a method **can** swap is something stored inside an object it can reach, such as two elements of an array:

```java
void swap(int[] values, int i, int j) {
  int held = values[i];
  values[i] = values[j];
  values[j] = held;
}

int[] scores = {1, 2};
swap(scores, 0, 1);
System.out.println(scores[0] + " " + scores[1]);
```

```output
2 1
```

To swap two variables, write the three lines where the variables are declared. In all cases you need the temporary variable, or the first value is lost.

## References in arrays and fields

Elements of an array of objects are references too, and so are fields. An enhanced `for` loop copies each reference into the loop variable. Calling methods on it changes the real objects, while assigning to it changes nothing:

```java
int[][] rows = {{1}, {2}};
for (int[] row : rows) {
  row[0] = row[0] * 10;
  row = new int[] {0};
}
System.out.println(rows[0][0] + " " + rows[1][0]);
```

```output
10 20
```

Strings are references as well, but a string cannot be changed. Every method that seems to change one returns a new string, so sharing a string is never a surprise.

## `==` compares references

For references, `==` is `true` when both sides point to the same object. `equals` compares contents, for classes that define it. Aliases are `==`; two objects built separately are not, however alike.

```java
String typed = new String("yes");
String stored = "yes";
System.out.println(typed == stored);
System.out.println(typed.equals(stored));
```

```output
false
true
```

Use `==` with `null`, and when you really mean "this very object".

One special case catches people who expect `==` to fail for every pair of strings. Two string literals with the same characters may be shared by Java, so `==` can be `true` for them and `false` for a string built while the program runs. A test with `==` can therefore pass in your examples and fail with real input. Always compare the contents of strings with `equals`.

## Simplifying tangled code

Uncertainty about references often produces code that does more than it needs to. A few patterns to remove:

| Tangled | Simple |
| --- | --- |
| `if (x > 3) { return true; } else { return false; }` | `return x > 3;` |
| `if (done == true)` | `if (done)` |
| `int[] r = new int[0]; r = make();` | `int[] r = make();` |
| `int sum = a + b; return sum;` | `return a + b;` |

The third row deserves a note: the first array is created and immediately dropped. When nothing refers to an object any more, Java reclaims its memory on its own.

Simplifying must keep the behavior. Removing a copy is safe only if nobody relied on the two being separate. Ask what each arrow is for before deleting the line that draws it.

The same eye for references helps with larger code. A method that copies its array, loops to copy it back, and returns a third copy is usually written by someone unsure which of the three the caller will see. Decide that first: change the given object, or return a new one. Do one of the two, name the method to match, such as `sortInPlace` against `sortedCopy`, and most of the extra lines disappear.

## Recap

- Primitive variables hold values. All other variables hold references or `null`.
- Assignment and argument passing copy what is in the variable, never the object.
- Changing an object through any reference is visible through all of them.
- Reassigning a variable or parameter affects only that variable.
- A method can swap array elements or fields, but not the caller's variables.
- `==` compares references; `equals` compares contents where it is defined.
- Simplify code, but keep any copy that protects an object from change.
