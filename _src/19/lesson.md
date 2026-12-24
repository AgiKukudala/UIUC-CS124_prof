---
summary: An array whose elements are arrays gives you rows and columns; learn to index grids, loop over them, and handle rows of different lengths.
---

## A grid of values

A cinema has rows of seats, and each seat in a row has a number. A timetable has days across the top and hours down the side. A photograph is a rectangle of dots. In each case one number is not enough to say which item you mean. You need two: which row, and which position in that row.

You could squeeze a grid into one long array and work out each position with arithmetic. Java offers something clearer. The elements of an array can be of any type, including another array. An **array of arrays**, usually called a **two-dimensional array**, is an array in which each element is a whole row.

The type gets one pair of brackets per level. `int[]` is an array of `int`, and `int[][]` is an array of `int[]`.

## Creating and indexing

`new int[3][4]` creates 3 rows, each with 4 elements. The first number is always the count of rows, and every element starts at the default, here 0.

```java
int[][] grid = new int[3][4];
grid[0][0] = 5;
grid[2][3] = 9;
grid[1][2] = 7;
System.out.println(grid[1][2]);
System.out.println(grid[2][3] + grid[0][0]);
```

```output
7
14
```

Read `grid[r][c]` as "row `r`, then column `c`". Both indices start at 0:

```text
            col 0   col 1   col 2   col 3
          +-------+-------+-------+-------+
  row 0   |   5   |   0   |   0   |   0   |
          +-------+-------+-------+-------+
  row 1   |   0   |   0   |   7   |   0   |
          +-------+-------+-------+-------+
  row 2   |   0   |   0   |   0   |   9   |
          +-------+-------+-------+-------+
```

Here the last row is 2 and the last column is 3. `grid[3][0]` stops the program with an `ArrayIndexOutOfBoundsException`, and so does `grid[0][4]`. The order of the two indices is a choice about meaning that Java does not check. It only knows that the first picks an inner array and the second picks inside it.

Because each row is an array, `grid[1]` on its own is a perfectly good value of type `int[]`. And `grid.length` is the number of rows, while `grid[1].length` is the number of elements in row 1.

```java
int[][] grid = new int[3][4];
System.out.println(grid.length);
System.out.println(grid[1].length);

int[] middle = grid[1];
middle[0] = 8;
System.out.println(grid[1][0]);
```

```output
3
4
8
```

The variable `middle` did not receive a copy of the row. It refers to the very same array, so a change through `middle` shows up in `grid`.

## Writing a grid literal

When you know the values, nest braces: one outer pair for the array, one inner pair for each row.

```java
char[][] board = {
  {'.', '#', '.'},
  {'.', '.', '#'}
};
System.out.println(board.length);
System.out.println(board[0].length);
System.out.println(board[1][2]);
```

```output
2
3
#
```

Writing one row per line makes the code look like the grid it describes. Here there are 2 rows of 3, and `board[1][2]` is the third character of the second row.

## Visiting every cell

To reach every element, put one loop inside another. The outer loop chooses a row, and the inner loop runs along it. For each value of the outer index, the inner loop runs from start to finish.

```java
int[][] grid = {
  {1, 2, 3},
  {4, 5, 6}
};
for (int r = 0; r < grid.length; r++) {
  for (int c = 0; c < grid[r].length; c++) {
    System.out.print(grid[r][c] + " ");
  }
  System.out.println();
}
```

```output
1 2 3 
4 5 6 
```

Notice the two bounds. The outer one is `grid.length`. The inner one is `grid[r].length`, the length of the row you are on. The `println` sits after the inner loop but inside the outer one, so each row ends a line.

When you only need the values and not their positions, enhanced `for` loops read well. The outer variable has type `int[]`, because each element of `grid` is a row:

```java
int[][] grid = {{3, 1}, {4, 1}};
int total = 0;
for (int[] row : grid) {
  for (int value : row) {
    total += value;
  }
}
System.out.println(total);
```

```output
9
```

Use index loops when you need `r` and `c`, for instance to change a cell or to look at a neighbor. Assigning to `value` in an enhanced loop changes only that copy, never the grid. To store something, write to `grid[r][c]`.

When nested loops confuse you, trace them in a small table. For a grid with 2 rows of 3, the pairs are visited in the order (0,0), (0,1), (0,2), then (1,0), (1,1), (1,2). The column index runs through all its values before the row index moves once, and it starts over for every new row. Swapping the two loops would visit the grid column by column instead, which is sometimes exactly what you want.

## Rows of different lengths

Nothing forces the rows to match. Each is a separate array with its own length. A grid with uneven rows is called **non-rectangular**, or **jagged**.

```java
int[][] weeks = {
  {2, 4, 6},
  {5},
  {}
};
for (int[] week : weeks) {
  System.out.println(week.length);
}
```

```output
3
1
0
```

This is why the inner bound should be `grid[r].length`. Using `grid[0].length` for every row works only when all rows happen to be that long. On a jagged grid it either steps past a short row or misses part of a long one.

You can also build a jagged grid yourself. Leave the second size empty, and `new int[3][]` creates an array of three rows that do not exist yet. Each element is `null` until you assign an array to it:

```java
int[][] stairs = new int[3][];
System.out.println(stairs[0] == null);
for (int r = 0; r < stairs.length; r++) {
  stairs[r] = new int[r + 1];
}
System.out.println(stairs[2].length);
```

```output
true
3
```

!!! warning "Common mistake: using a row before it exists"
    Right after `new int[3][]`, the statement `stairs[0][0] = 1;` throws a `NullPointerException`, because `stairs[0]` is `null`. If a grid may contain `null` rows, test `grid[r] != null` before reading its length.

A grid can be passed to a function like any array, with a parameter of type `int[][]`. The function receives a reference to the same grid, so a change it makes to a cell is visible to the caller afterwards. If the original must stay as it was, build a new grid of the same shape, giving each new row the length of the old one, and write into that.

## Row and column totals

A **row sum** is easy: a row is an array, so add up its elements. The total has to start at 0 inside the outer loop, so that each row gets a fresh one.

```java
int[][] sales = {
  {3, 0, 2},
  {1, 4, 1}
};
for (int r = 0; r < sales.length; r++) {
  int sum = 0;
  for (int c = 0; c < sales[r].length; c++) {
    sum += sales[r][c];
  }
  System.out.println("row " + r + ": " + sum);
}
```

```output
row 0: 5
row 1: 6
```

A **column sum** cuts across the rows. There is no array that holds a column, so keep the column index fixed and let the row index move:

```java
int[][] sales = {
  {3, 0, 2},
  {1},
  {4, 4, 4}
};
int column = 2;
int sum = 0;
for (int r = 0; r < sales.length; r++) {
  if (column < sales[r].length) {
    sum += sales[r][column];
  }
}
System.out.println(sum);
```

```output
6
```

The middle row has no column 2, so the `if` skips it. In a rectangular grid you would not need that test.

## Searching and neighbors

Grid problems often ask **where** something is, or what surrounds it. Both need the indices, so use index loops. A function that finds the first matching cell can return from inside both loops at once. Since a position is two numbers, it can hand them back in an array of length 2:

```java
int[] find(char[][] board, char wanted) {
  for (int r = 0; r < board.length; r++) {
    for (int c = 0; c < board[r].length; c++) {
      if (board[r][c] == wanted) {
        return new int[] {r, c};
      }
    }
  }
  return null;
}

char[][] board = {{'.', '.'}, {'.', 'K'}};
int[] spot = find(board, 'K');
System.out.println(spot[0] + " " + spot[1]);
```

```output
1 1
```

A `return` leaves the whole function, so both loops stop. A `break` would end only the inner loop, and the outer one would carry on with the next row.

The **neighbors** of the cell at row `r`, column `c` are found by moving one index by one: above is `[r - 1][c]`, below is `[r + 1][c]`, left is `[r][c - 1]` and right is `[r][c + 1]`. Cells on an edge are missing some of these, so test an index before using it:

```java
int[][] grid = {
  {5, 1, 4},
  {2, 9, 3}
};
int r = 0;
int c = 2;
int sum = 0;
if (r > 0) {
  sum += grid[r - 1][c];
}
if (r < grid.length - 1) {
  sum += grid[r + 1][c];
}
if (c > 0) {
  sum += grid[r][c - 1];
}
if (c < grid[r].length - 1) {
  sum += grid[r][c + 1];
}
System.out.println(sum);
```

```output
4
```

The chosen cell is the top right corner, so only the 3 below it and the 1 to its left are added. These tests assume a rectangular grid. In a jagged one, the row above or below may be too short, so also compare `c` with that row's length.

## Three dimensions

The idea repeats. An `int[][][]` is an array of two-dimensional arrays, and takes three indices. Think of several sheets of squared paper stacked up: sheet, then row, then column.

```java
int[][][] cube = new int[2][3][4];
cube[1][2][3] = 1;
System.out.println(cube.length);
System.out.println(cube[0].length);
System.out.println(cube[0][0].length);
```

```output
2
3
4
```

Visiting every element takes three nested loops. You will meet three levels far less often than two; a color image, with a row, a column and a choice of red, green or blue, is a typical case.

## Recap

- `int[][]` is an array whose elements are `int[]` rows.
- `new int[rows][columns]` fills every cell with the default value.
- `grid[r][c]` picks the row first. `grid.length` counts rows and `grid[r].length` the cells in one row.
- Loop with an outer loop over rows and an inner loop bounded by that row's length.
- Rows may differ in length. After `new int[n][]` they are all `null`.
- Row sums reset inside the outer loop. Column sums fix `c` and vary `r`, checking the row is long enough.
- `grid[r]` refers to the row itself, not a copy.
- Check indices before reading a neighbor, since edge cells have fewer.
- `int[][][]` adds a third index, and a third loop.
