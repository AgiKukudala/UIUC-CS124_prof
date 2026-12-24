---
summary: A class describes a new kind of value made of named fields; create objects with new, reach their fields with a dot, and pass them to methods.
---

## Values that belong together

Suppose a program keeps track of the books you own. Each book has a title, an author and a number of pages. With what you know so far, you might use three arrays and agree that the same index means the same book:

```java
String[] titles = {"Dune", "Emma"};
String[] authors = {"Herbert", "Austen"};
int[] pages = {412, 474};

System.out.println(titles[1] + " by " + authors[1] + ", " + pages[1]);
```

```output
Emma by Austen, 474
```

This works only as long as you keep the three arrays in step. Sort the titles and forget to sort the pages, and every book gets the wrong page count. A method that works with one book needs three parameters, and a method that wants to hand back a book cannot, because it can return only one value.

The trouble is that the program has no idea what a book is. You know that a title, an author and a page count belong together, but nothing in the code says so. Java lets you say it, by defining a new type of your own.

## Classes are templates

The new type describes **objects**. In general an object is data together with behavior: values it holds, and things it can do. A `String` is an example, with its characters and methods such as `length()`. You will start with the data and add behavior in the next lesson.

A **class** is a description of a new kind of thing: what information each one holds. Here is a class for a book:

```java
class Book {
  String title;
  String author;
  int pages;
}
```

The three variables declared inside the braces are called **fields**. A field is a variable that belongs to an object instead of to a method. Notice that there are no values here, only types and names.

That is because a class is a template, like a blank form. The form says that there is a line for the title and a line for the page count. It is not itself any particular book. Writing the class creates no books at all, and running the code above does nothing.

Class names start with a capital letter and use `PascalCase`, such as `Book` or `BusStop`. Field names use `camelCase`, like other variables. You have been using classes already: `String` is a class, and so are `ArrayList` and `Random`. Now you are writing one.

## Creating objects with `new`

To get an actual book, you ask for one with `new`:

```java
class Book {
  String title;
  String author;
  int pages;
}

Book first = new Book();
Book second = new Book();
```

Each time `new Book()` runs, Java creates a fresh **object**, also called an **instance** of the class. The two words mean the same thing here. Every instance gets its own copy of all the fields, so `first` has a title and `second` has another, separate title.

`Book` now works as a type, just like `int` or `String`. The line `Book first = new Book();` declares a variable of type `Book` and stores the new object in it. More exactly, the variable stores a **reference** to the object: a way of finding it. This matters when you assign one variable to another:

```java part
Book first = new Book();
Book same = first;
```

No second `new` ran, so no second book exists. `same` and `first` are two names for one object.

```text
  first  ----\
              >----  Book object  (title, author, pages)
  same   ----/

  second -------->   Book object  (title, author, pages)
```

To count the objects in a program, count the times `new` runs, not the number of variables.

## Fields and dot notation

To reach a field of one particular object, write the variable, a dot, and the field's name. This is **dot notation**. A field reached this way behaves like any variable: you can assign to it, read it and calculate with it.

```java
class Book {
  String title;
  int pages;
}

Book first = new Book();
first.title = "Dune";
first.pages = 412;

Book second = new Book();
second.title = "Emma";
second.pages = 474;

System.out.println(first.title);
System.out.println(second.pages - first.pages);

Book same = first;
same.pages = 500;
System.out.println(first.pages);
```

```output
Dune
62
500
```

The part before the dot chooses the object, and the part after it chooses the field. `first.pages` and `second.pages` are two different variables. The last three lines show the two names at work: changing the pages through `same` changes the one book that `first` also refers to.

A class can only be asked for what it declares. If `Book` has no field called `color`, then `first.color` is a compile error.

```java bad
class Book {
  String title;
}

Book first = new Book();
first.color = "red";
```

!!! warning "Common mistake: using the class instead of an object"
    `Book.title = "Dune";` does not compile. `Book` is the template, not a book. You have to say which object's title you mean.

## What a new object starts with

Right after `new Book()`, before you assign anything, the fields already have values. They get the same default values as array elements:

| Type of field | Default value |
| --- | --- |
| `int`, `long`, `short`, `byte` | `0` |
| `double`, `float` | `0.0` |
| `boolean` | `false` |
| `char` | the character with code 0 |
| `String`, arrays, and any other class | `null` |

```java
class Book {
  String title;
  int pages;
  boolean finished;
}

Book blank = new Book();
System.out.println(blank.title);
System.out.println(blank.pages);
System.out.println(blank.finished);
```

```output
null
0
false
```

The `String` field is `null`, not an empty string. Printing it shows the word `null`, but calling a method on it, as in `blank.title.length()`, stops the program with a `NullPointerException`.

If you want a different starting value, write it in the class. Every new object then begins with that value:

```java
class Game {
  int lives = 3;
  String player = "guest";
}

Game round = new Game();
System.out.println(round.player + " has " + round.lives);
```

```output
guest has 3
```

Arrays can hold objects too. `Book[] shelf = new Book[5];` makes room for five references, and each one starts as `null`. No `Book` objects exist until you run `new Book()` and store the results in the array.

## Passing objects to methods

An object can be a parameter, and it can be a return value. One `Book` parameter replaces the three you needed before:

```java
class Book {
  String title;
  int pages;
}

void readAloud(Book book) {
  System.out.println(book.title + ", " + book.pages + " pages");
}

Book thicker(Book left, Book right) {
  if (left.pages >= right.pages) {
    return left;
  }
  return right;
}

Book dune = new Book();
dune.title = "Dune";
dune.pages = 412;
Book emma = new Book();
emma.title = "Emma";
emma.pages = 474;

readAloud(thicker(dune, emma));
```

```output
Emma, 474 pages
```

`thicker` does not create a book. It returns a reference to one of the two it was given.

You learned that a parameter is a copy of the argument. That is still true, but here the thing copied is the reference. The method ends up with a second way of finding the **same** object, so a change to a field is visible to the caller:

```java
class Book {
  int bookmark;
}

void turnPages(Book book, int count) {
  book.bookmark = book.bookmark + count;
}

void swapOut(Book book) {
  book = new Book();
  book.bookmark = 99;
}

Book novel = new Book();
turnPages(novel, 30);
System.out.println(novel.bookmark);
swapOut(novel);
System.out.println(novel.bookmark);
```

```output
30
30
```

`turnPages` follows its reference and changes the object. `swapOut` points its own parameter at a brand new object. That changes only the parameter, so `novel` still refers to the old book.

## Dead code

**Dead code** is code that does nothing for the program: either it can never run, or it runs and its result is never used. Objects make the second kind easy to write.

```java
class Book {
  String title;
  int pages;
  int shelfCode;
}

String size(Book book) {
  if (book.pages > 300) {
    return "long";
  } else if (book.pages > 600) {
    return "huge";
  }
  return "short";
}

Book atlas = new Book();
atlas.pages = 900;
atlas.shelfCode = 17;
System.out.println(size(atlas));
```

```output
long
```

There are two pieces of dead code here. The `"huge"` branch can never run, because any book with more than 600 pages also has more than 300 and takes the first branch. And `shelfCode` is assigned but never read, so removing the field and that assignment would change nothing.

The compiler catches only the plainest cases. A statement placed directly after a `return` in the same block is rejected as unreachable:

```java bad
int double1(int value) {
  return value * 2;
  System.out.println("done");
}
```

A value can also be dead. If you write `atlas.shelfCode = 4;` and then `atlas.shelfCode = 17;` with nothing reading the field in between, the first assignment achieves nothing. The same goes for a line that is only `new Book();`: it builds an object that no variable refers to, so no later line can ever reach it.

An impossible condition, an unused field or a wasted assignment compiles without complaint. Dead code deserves to be fixed or deleted: a reader assumes that every line has a purpose, and often a line that can never run is a sign that the conditions around it are wrong, as the order of the two tests is above.

## Recap

- A class is a template that declares fields. It is not itself an object.
- `new Book()` creates one instance. Each instance has its own fields.
- Reach a field with dot notation: `first.pages`.
- A variable of a class type holds a reference. Assigning it does not copy the object.
- New fields start at `0`, `0.0`, `false` or `null`, unless the class gives another value.
- A method that receives an object can change its fields, and the caller sees the change. Assigning a new object to the parameter does not affect the caller.
- Dead code can never run, or produces something nobody uses. Fix it or remove it.
