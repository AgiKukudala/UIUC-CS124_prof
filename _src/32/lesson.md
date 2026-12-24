---
summary: A superclass variable can hold any subclass object; learn which method then runs, what the variable lets you call, and how to cast back safely.
---

## Many kinds, one loop

A smart home app controls lamps, speakers and fans. Every one of them has a name and can report its status, but each reports something different: a lamp talks about brightness, a speaker about volume.

With what you know from inheritance, you can write a `Device` superclass with a subclass for each kind. That removes the repeated code inside the classes. It does not yet help the code that **uses** them. If lamps go in a `List<Lamp>`, speakers in a `List<Speaker>` and fans in a `List<Fan>`, then "print every status" takes three loops, and a new kind of device means a fourth.

What you want is one list of devices and one loop, where each device answers in its own way. Java allows this because of the "is a" relationship: a lamp is a device, so a `Lamp` object is also a `Device` object.

## A superclass variable

A variable declared with a superclass type can hold an object of any subclass:

```java
public class Device {
  public String kind() {
    return "device";
  }
}

public class Lamp extends Device {
  private int brightness = 80;

  public int getBrightness() {
    return brightness;
  }
}

Device thing = new Lamp();
System.out.println(thing.kind());
```

```output
device
```

The variable `thing` has type `Device`, and the object in it is a `Lamp`. This is legal because every `Lamp` is a `Device`: whatever `Device` promises, a lamp can do. Treating a subclass object as its superclass is called **upcasting**. It always works, so you write nothing extra.

The object does not change when you do this. It is still a lamp, with its brightness. Only the label you are using to reach it says something more general. The reverse is rejected, because a plain device need not be a lamp:

```java bad
public class Device {
}

public class Lamp extends Device {
}

Lamp light = new Device();   // error: incompatible types
```

## Which method runs

Now override a method and call it through a superclass variable:

```java
public class Device {
  public String status() {
    return "on standby";
  }
}

public class Lamp extends Device {
  @Override
  public String status() {
    return "glowing";
  }
}

public class Speaker extends Device {
  @Override
  public String status() {
    return "playing";
  }
}

Device thing = new Lamp();
System.out.println(thing.status());
thing = new Speaker();
System.out.println(thing.status());
```

```output
glowing
playing
```

The line `thing.status()` appears twice and runs different code. Java looks at the **object** the variable holds at that moment and runs the version belonging to that object's class. This is **polymorphism**, from the Greek for "many forms": one call, many behaviors.

The same is true when the call is made from inside the superclass:

```java
public class Device {
  public String status() {
    return "on standby";
  }

  public String report() {
    return "I am " + status();
  }
}

public class Lamp extends Device {
  @Override
  public String status() {
    return "glowing";
  }
}

Device thing = new Lamp();
System.out.println(thing.report());
```

```output
I am glowing
```

`report` is written in `Device`, but its call to `status()` means "my own status", and the object is a lamp.

## What the variable allows

The object decides which version runs. The **variable's type** decides something else: which methods you are allowed to call at all.

```java bad
public class Device {
  public String status() {
    return "on standby";
  }
}

public class Lamp extends Device {
  public void dim() {
  }
}

Device thing = new Lamp();
thing.dim();   // error: cannot find symbol
```

You can see that the object is a lamp, but the compiler checks the call using the declared type, `Device`, and `Device` has no `dim`. It has to work this way, since at another point in the program the same variable might hold a speaker.

| Question | Decided by | When |
| --- | --- | --- |
| May I call this method? | The type of the variable | At compile time |
| Which version of it runs? | The class of the object | While the program runs |

Keep these two questions apart and most polymorphism puzzles solve themselves. First check that the variable's type has the method. Then, and only then, ask which class the object is.

### Tracing a call step by step

With three classes in a chain, work through a call in the same order every time:

```java
public class Device {
  public String status() {
    return "on standby";
  }

  public String model() {
    return "basic";
  }
}

public class Speaker extends Device {
  @Override
  public String status() {
    return "playing";
  }
}

public class SmartSpeaker extends Speaker {
  @Override
  public String model() {
    return "voice";
  }
}

Device thing = new SmartSpeaker();
System.out.println(thing.status() + ", " + thing.model());
```

```output
playing, voice
```

```text
variable thing: type Device       object: class SmartSpeaker

  search for status()             search for model()
  SmartSpeaker  not here          SmartSpeaker  found: "voice"
  Speaker       found: "playing"
  Device
```

First, does the variable's type, `Device`, have `status` and `model`? It does, so both calls compile. Second, start at the class of the object, `SmartSpeaker`, and walk up towards `Object` until you meet a declaration of the method. The first one you meet is the one that runs. `Speaker` supplies `status` even though the variable never mentions `Speaker`.

## One type for the whole family

This is where the idea pays off. An array or list of `Device` can hold every kind, and a method with a `Device` parameter accepts every kind:

```java
import java.util.ArrayList;
import java.util.List;

public class Device {
  public String status() {
    return "on standby";
  }
}

public class Lamp extends Device {
  @Override
  public String status() {
    return "glowing";
  }
}

public class Fan extends Device {
}

void show(Device d) {
  System.out.println(d.status());
}

List<Device> home = new ArrayList<>();
home.add(new Lamp());
home.add(new Fan());
for (Device d : home) {
  show(d);
}
```

```output
glowing
on standby
```

`Fan` overrides nothing, so it answers with the inherited method. Add a `Speaker` class next month and neither `show` nor the loop needs to change. Code written for the superclass works with subclasses that did not exist when it was written.

Compare this with a chain of `if` statements that checks what kind of thing you have and picks the text. Every new kind means finding and editing every such chain. With overriding, the new behavior lives in the new class.

The same applies to return types. A method declared to return `Device` may return a `Lamp` or a `Fan`, and the caller treats whatever arrives as a device:

```java
public class Device {
  public String status() {
    return "on standby";
  }
}

public class Lamp extends Device {
  @Override
  public String status() {
    return "glowing";
  }
}

Device pick(boolean dark) {
  if (dark) {
    return new Lamp();
  }
  return new Device();
}

System.out.println(pick(true).status());
System.out.println(pick(false).status());
```

```output
glowing
on standby
```

The caller of `pick` cannot know which class it will get until the program runs, and it does not need to. It only needs the promise made by the return type: whatever comes back can report a status.

## Casting back down

Sometimes you hold a `Device` variable and need something only a lamp has. A **downcast** tells the compiler to treat the value as the subclass. You write the subclass name in parentheses:

```java
public class Device {
}

public class Lamp extends Device {
  public String dim() {
    return "dimmed";
  }
}

Device thing = new Lamp();
Lamp light = (Lamp) thing;
System.out.println(light.dim());
```

```output
dimmed
```

A cast does not convert anything. It is a claim that the object already is a `Lamp`, and Java checks the claim when the line runs. If the object is something else, the program stops with a `ClassCastException`:

```java throws
public class Device {
}

public class Lamp extends Device {
}

public class Fan extends Device {
}

Device thing = new Fan();
System.out.println("casting");
Lamp light = (Lamp) thing;
System.out.println("done");
```

```output
casting
```

The code compiled, because a `Device` variable **could** hold a lamp. The object was a fan, so the claim was false. It helps to picture the two directions on the family tree:

```text
            Device          upcast: towards the top, always safe
           /      \
        Lamp      Fan       downcast: towards the bottom, checked
```

Going up can never go wrong, because a lamp is certainly a device. Going down is a guess about which branch the object is really on, and Java refuses to let a wrong guess continue. Stopping at the cast is a kindness: the alternative would be a `Lamp` variable holding a fan, and a confusing failure somewhere far from the mistake.

A cast that can never succeed, such as casting a `Lamp` variable to `Fan`, is rejected by the compiler.

## Checking with `instanceof`

Before casting, you can ask. The expression `thing instanceof Lamp` is `true` when the object is a `Lamp` or a subclass of `Lamp`. You can add a variable name after the class:

```java
public class Device {
}

public class Lamp extends Device {
  public String dim() {
    return "dimmed";
  }
}

public class Fan extends Device {
}

Device[] home = {new Lamp(), new Fan()};
for (Device d : home) {
  if (d instanceof Lamp light) {
    System.out.println(light.dim());
  } else {
    System.out.println("cannot dim");
  }
}
```

```output
dimmed
cannot dim
```

`light` is a **pattern variable**. When the test succeeds, Java casts for you and stores the result in it. It exists only where the test is known to be true, so you cannot use it in the `else` branch. When the value is `null`, `instanceof` is simply `false`.

The order of tests matters when classes form a chain. If `SmartLamp` extends `Lamp`, then a smart lamp passes `instanceof Lamp` as well, so an `if` that asks about `Lamp` first will catch every smart lamp before a later branch gets a look. Ask about the most specific class first and the more general ones after it.

!!! tip "Prefer overriding to asking"
    If you find yourself writing `instanceof` for one class after another in order to pick a behavior, move that behavior into a method and override it. Save `instanceof` for the times when one kind really does have something the others lack.

## Recap

- A superclass variable can hold any subclass object, because a subclass object **is a** superclass object. This upcast is automatic and does not change the object.
- The variable's type limits which methods you may call.
- The object's class decides which override runs, even for calls made inside superclass methods. This is polymorphism.
- Arrays, lists and parameters of a superclass type work with every subclass, including ones written later.
- `(Lamp) thing` is a downcast. It is checked while running and throws `ClassCastException` if the object is not a `Lamp`.
- `thing instanceof Lamp light` tests and casts in one step, and is `false` for `null`.
