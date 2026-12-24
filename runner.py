"""Compile and run Java for the study site.

Used by server.py (what the site runs), build.py (what checks the lessons) and quiz.py (what
checks the questions), so everything is verified with exactly the compiler you get on the page.

CS 124 code is mostly written as snippets: statements, methods and classes with no program
around them. `assemble` turns a snippet into a complete Java file and remembers which line came
from where, so errors and stack traces can be reported with the line numbers you typed.

Needs a JDK, version 21 or newer. Standard library only; works on Python 3.9+.
"""
from __future__ import annotations

import os
import re
import shutil
import signal
import subprocess
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor

RELEASE = 21                       # the Java version every page is written for
COMPILE_TIMEOUT = 60
RUN_TIMEOUT = 6
MAX_OUT = 64 * 1024
JAVAC_FLAGS = ["-g", "--release", str(RELEASE), "-Xlint:divzero,empty,finally,-options", "-Xmaxerrs", "12",
               "-encoding", "UTF-8", "-J-XX:TieredStopAtLevel=1", "-J-XX:+UseSerialGC", "-J-Xshare:auto",
               "-J-XX:-UsePerfData"]
JAVA_FLAGS = ["-ea", "-XX:TieredStopAtLevel=1", "-XX:+UseSerialGC", "-Xshare:auto", "-XX:-UsePerfData",
              "-Xmx256m", "-Dfile.encoding=UTF-8", "-Dstdout.encoding=UTF-8", "-Dstderr.encoding=UTF-8"]

# Imported ahead of the short exercises, so a forgotten import never blocks one of them.
PRELUDE = ["import java.util.*;", "import java.util.function.*;", "import java.util.stream.*;"]


# ------------------------------------------------------------- finding a JDK

def _version(home):
    try:
        r = subprocess.run([os.path.join(home, "bin", "javac"), "-version"], capture_output=True, text=True, timeout=30)
        m = re.search(r"javac (\d+)(\S*)", r.stdout + r.stderr)
        return (int(m.group(1)), m.group(1) + m.group(2)) if m else None
    except (OSError, subprocess.SubprocessError):
        return None


def find_jdk():
    """(home, version text) of the first JDK that is new enough, or (None, reason)."""
    homes = [os.environ.get("JAVA_HOME")]
    if os.path.exists("/usr/libexec/java_home"):
        r = subprocess.run(["/usr/libexec/java_home", "-v", f"{RELEASE}+"], capture_output=True, text=True)
        homes.append(r.stdout.strip() if r.returncode == 0 else None)
    homes += ["/opt/homebrew/opt/openjdk", "/usr/local/opt/openjdk"]
    onpath = shutil.which("javac")
    if onpath and onpath != "/usr/bin/javac":          # that one is Apple's stand-in, not a JDK
        homes.append(os.path.dirname(os.path.dirname(os.path.realpath(onpath))))
    old = None
    for h in homes:
        v = _version(h) if h and os.path.exists(os.path.join(h, "bin", "javac")) else None
        if v and v[0] >= RELEASE:
            return h, v[1]
        old = old or (v and v[1])
    return None, f"Java {old} is too old" if old else "no JDK found"


JDK, JDK_VERSION = find_jdk()
NO_JDK = f"This needs a Java development kit (JDK), version {RELEASE} or newer. Install one with: brew install openjdk"


def tool(name):
    return os.path.join(JDK, "bin", name) if JDK else name


def compiler_version():
    return f"javac {JDK_VERSION}" if JDK else JDK_VERSION


def clip(s, n=MAX_OUT):
    return s if len(s) <= n else s[:n] + "\n[output cut here: it was too long]"


def norm(s):
    """Compare output without trailing spaces and blank ends."""
    lines = [ln.rstrip() for ln in s.replace("\r\n", "\n").split("\n")]
    while lines and not lines[0]:
        lines.pop(0)
    while lines and not lines[-1]:
        lines.pop()
    return "\n".join(lines)


# -------------------------------------------------------- splitting a snippet

MODS = r"(?:@\w+(?:\([^)]*\))?\s+|(?:public|private|protected|static|final|abstract|sealed|non-sealed|strictfp|synchronized|default)\s+)*"
TYPE_HEAD = re.compile(MODS + r"(?:class|interface|enum|record|@interface)\s+(\w+)")
METHOD_HEAD = re.compile(MODS + r"(?:<[^(){};=]*>\s*)?(?!(?:new|return|throw|else|case|yield|assert)\b)"
                         r"[A-Za-z_][\w.]*(?:\s*<[^(){};=]*>)?(?:\s*\[\s*\])*\s+([A-Za-z_]\w*)\s*\(")
CONTROL = re.compile(r"(?:if|for|while|do|switch|try|synchronized\s*\(|else|catch|finally)\b|\{|\w+\s*:\s*(?:for|while|do)\b")


class Chunk:
    """One top-level piece of a snippet: kind is import, type, method or stmt."""

    def __init__(self, kind, text, line, col, name=""):
        self.kind, self.text, self.line, self.col, self.name = kind, text, line, col, name


def mask(code):
    """The same text with the insides of comments, strings and characters blanked out."""
    out, i, n = list(code), 0, len(code)

    def blank(a, b):
        for k in range(a, min(b, n)):
            if out[k] != "\n":
                out[k] = " "
    while i < n:
        two = code[i:i + 2]
        if two == "//":
            j = code.find("\n", i)
            j = n if j < 0 else j
            blank(i, j)
        elif two == "/*":
            j = code.find("*/", i + 2)
            j = n if j < 0 else j + 2
            blank(i, j)
        elif code.startswith('"""', i):
            j = i + 3
            while j < n and not code.startswith('"""', j):
                j += 2 if code[j] == "\\" else 1
            blank(i + 1, j + 2)
            j += 3
        elif code[i] in "\"'":
            q, j = code[i], i + 1
            while j < n and code[j] != q and code[j] != "\n":
                j += 2 if code[j] == "\\" else 1
            blank(i + 1, j)
            j += 1
        else:
            i += 1
            continue
        i = max(j, i + 1)
    return "".join(out)


def split(code):
    """Cut a snippet into top-level chunks. Comments go with the code that follows them."""
    bare = mask(code)
    chunks, start, depth, i, n = [], 0, 0, 0, len(code)

    def head(a, b):
        return bare[a:b].strip()

    def kind_of(text):
        if re.match(r"(?:import|package)\b", text):
            return "import", ""
        m = TYPE_HEAD.match(text)
        if m:
            return "type", m.group(1)
        m = METHOD_HEAD.match(text)
        if m and re.search(r"\)\s*(?:throws\s+[\w.,\s]+)?(?:\{|$)", text):
            return "method", m.group(1)
        return "stmt", ""

    def cut(end):
        nonlocal start
        text = code[start:end]
        if text.strip():
            kind, name = kind_of(head(start, end))
            if not head(start, end) and chunks:          # only a comment: keep it with the last chunk
                kind = "stmt"
            line = code.count("\n", 0, start)
            col = start - (code.rfind("\n", 0, start) + 1)
            chunks.append(Chunk(kind, text, line, col, name))
        start = end

    while i < n:
        c = bare[i]
        if c in "({[":
            depth += 1
        elif c in ")}]":
            depth = max(0, depth - 1)
            if c == "}" and depth == 0:
                h = head(start, i + 1)
                rest = bare[i + 1:].lstrip()
                k = kind_of(h)[0]
                if k in ("type", "method"):
                    cut(i + 1)
                elif CONTROL.match(h):
                    follows = re.match(r"(?:else|catch|finally)\b", rest) or (re.match(r"do\b", h) and rest.startswith("while"))
                    if not follows:
                        cut(i + 1)
        elif c == ";" and depth == 0:
            h = head(start, i + 1)
            if not (re.match(r"(?:if|do)\b", h) and re.match(r"(?:else|while)\b", bare[i + 1:].lstrip())):
                cut(i + 1)
        i += 1
    cut(n)
    return chunks


# ----------------------------------------------------------- building a file

class Source:
    """A Java file that remembers where each of its lines came from."""

    def __init__(self):
        self.lines, self.where = [], []                  # where: (label, line, original text) or None

    def add(self, text):
        for ln in text.split("\n"):
            self.lines.append(ln)
            self.where.append(None)

    def add_chunk(self, ch, label, original):
        text = " " * ch.col + ch.text
        if ch.kind == "type":                            # one file holds several types, so none can be public
            bare = mask(text)
            m = TYPE_HEAD.search(bare)
            at = bare.find("public", 0, m.end()) if m else -1
            if at >= 0 and re.match(r"public\s", bare[at:]):
                text = text[:at] + "      " + text[at + 6:]
        for k, ln in enumerate(text.split("\n")):
            no = ch.line + k
            self.lines.append(ln)
            self.where.append((label, no + 1, original[no] if no < len(original) else ln))

    def text(self):
        return "\n".join(self.lines) + "\n"


MAIN_IN_TYPE = re.compile(r"\bstatic\s+(?:final\s+)?void\s+main\s*\(")


def is_program(code):
    """Does this code have a class with a main method of its own?"""
    return any(c.kind == "type" and MAIN_IN_TYPE.search(mask(c.text)) for c in split(code))


def assemble(parts, runs, prelude=True):
    """Build one file. parts: [(label, code)] declared once. runs: [[(label, statements)]], one per run.

    Types become top-level classes, methods become members of Main, and each run becomes a method that
    holds its statements. Returns (Source, wrapper class name).
    """
    src = Source()
    every = [(lab, code, split(code)) for lab, code in parts]
    run_chunks = [[(lab, code, split(code)) for lab, code in run] for run in runs]
    flat = every + [x for i, run in enumerate(run_chunks) for x in run]
    names = {c.name for _, _, cs in flat for c in cs if c.kind == "type"}
    wrap = "Main" if "Main" not in names else "Main_"
    done = set()

    def emit(kind):
        for lab, code, cs in flat:
            for c in cs:
                key = (lab, c.line, c.col, c.text)
                if c.kind == kind and key not in done:   # code shared by several runs is declared once
                    done.add(key)
                    src.add_chunk(c, lab, code.split("\n"))
    emit("import")
    if prelude:
        src.add("\n".join(PRELUDE))
    emit("type")
    src.add(f"class {wrap} {{")
    emit("method")
    methods = {c.name for _, _, cs in flat for c in cs if c.kind == "method"}
    for i, run in enumerate(run_chunks, 1):
        src.add(f"void $run{i}() throws Exception {{")
        some = False
        for lab, code, cs in every + run:
            for c in cs:
                if c.kind == "stmt":
                    some = some or bool(mask(c.text).strip())
                    src.add_chunk(c, lab, code.split("\n"))
        if not some and "main" in methods:               # a bare main method, typed without its class
            args = any(re.search(r"\bmain\s*\(\s*\)", mask(c.text)) for _, _, cs in flat for c in cs if c.name == "main")
            src.add("main();" if args else "main(new String[0]);")
        src.add("}")
    src.add("}")
    src.add("class $Launch {")
    src.add("public static void main(String[] args) throws Exception {")
    src.add("switch (args.length > 0 ? args[0] : \"1\") {")
    for i in range(1, len(runs) + 1):
        src.add(f"case \"{i}\": new {wrap}().$run{i}(); break;")
    src.add("}\n}\n}")
    return src, "$Launch"


def as_program(code, prelude=False):
    """A complete program, compiled as typed. Returns (Source, class to run)."""
    src, original, main, chunks = Source(), code.split("\n"), "", split(code)
    for c in chunks:
        if c.kind != "import" and prelude:
            src.add("\n".join(PRELUDE))
            prelude = False
        src.add_chunk(c, "your code", original)
        if c.kind == "type" and not main and MAIN_IN_TYPE.search(mask(c.text)):
            main = c.name
    return src, main


# ----------------------------------------------------------- compile and run

SANDBOX = "/usr/bin/sandbox-exec"


def boxed(workdir, argv):
    """Let a program write only inside its own temporary folder, with no network."""
    if not os.path.exists(SANDBOX):
        return argv
    profile = ('(version 1)(allow default)(deny network*)(deny file-write*)'
               f'(allow file-write* (subpath "{workdir}") (literal "/dev/null") (literal "/dev/tty"))')
    return [SANDBOX, "-p", profile, *argv]


def run_env(workdir):
    return {"PATH": "/usr/bin:/bin:/usr/sbin:/sbin", "HOME": workdir, "TMPDIR": workdir,
            "LANG": "en_US.UTF-8", "LC_ALL": "en_US.UTF-8", "TZ": "UTC"}


def execute(workdir, argv, stdin="", timeout=RUN_TIMEOUT):
    start = time.monotonic()
    try:
        proc = subprocess.Popen(boxed(workdir, argv), cwd=workdir, env=run_env(workdir),
                                stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                stderr=subprocess.PIPE, start_new_session=True)
    except OSError as ex:
        return {"code": 1, "signal": None, "timeout": False, "out": "", "err": str(ex), "ms": 0}
    timed_out = False
    try:
        out, err = proc.communicate(stdin.encode("utf-8"), timeout=timeout)
    except subprocess.TimeoutExpired:
        timed_out = True
        try:
            os.killpg(proc.pid, signal.SIGKILL)
        except (ProcessLookupError, PermissionError):
            proc.kill()
        out, err = proc.communicate()
    return {"code": proc.returncode, "timeout": timed_out,
            "out": clip(out.decode("utf-8", "replace")), "err": clip(err.decode("utf-8", "replace")),
            "ms": int((time.monotonic() - start) * 1000)}


def compile_java(workdir, src):
    if not JDK:
        return {"ok": False, "log": NO_JDK}
    with open(os.path.join(workdir, "Main.java"), "w", encoding="utf-8") as fh:
        fh.write(src.text())
    cmd = [tool("javac"), *JAVAC_FLAGS, "-d", ".", "Main.java"]
    try:
        r = subprocess.run(cmd, cwd=workdir, env=run_env(workdir), capture_output=True, timeout=COMPILE_TIMEOUT)
    except subprocess.TimeoutExpired:
        return {"ok": False, "log": "The compiler took too long and was stopped."}
    except OSError as ex:
        return {"ok": False, "log": f"Could not start the compiler: {ex}"}
    return {"ok": r.returncode == 0, "log": clip(tidy_log((r.stdout + r.stderr).decode("utf-8", "replace"), src), 12000)}


def tidy_log(log, src):
    """javac's messages with the reader's own line numbers: "your code:3:12: error: ..."."""
    chunks = []
    for ln in log.split("\n"):
        if re.match(r"Main\.java:\d+: ", ln):
            chunks.append([ln])
        elif re.match(r"(?:Note: |\d+ (?:error|warning)s?$|only showing the first)", ln) or not ln.strip():
            continue
        elif re.match(r"error: ", ln):
            chunks.append([ln])
        elif chunks:
            chunks[-1].append(ln)
    out, seen = [], set()
    for ch in chunks:
        m = re.match(r"Main\.java:(\d+): (?:(warning): )?(?:(error): )?(.*)", ch[0])
        if not m:
            text = "\n".join(ch)
        else:
            at, sev, msg = int(m.group(1)), m.group(2) or "error", m.group(4)
            where = src.where[at - 1] if at <= len(src.where) else None
            if where is None:                            # our own closing lines: point at the last line typed
                where = next((w for w in reversed(src.where[:at]) if w), ("your code", 1, ""))
                caret = len(where[2].rstrip()) + 1
            else:
                caret = next((len(x) - len(x.lstrip()) + 1 for x in ch[1:] if x.strip() == "^"), 1)
            if not where[2].strip():                     # a blank last line: point at the end of the code
                where = next((w for w in reversed(src.where[:at]) if w and w[2].strip()), where)
                caret = len(where[2].rstrip()) + 1
            label, line, original = where
            rest = [x for x in ch[1:] if x.strip() != "^" and not re.match(r"\s*location: class (?:Main_?|\$Launch)$", x)]
            shown = [original, " " * (caret - 1) + "^"]
            source_line = src.lines[at - 1] if at <= len(src.lines) else ""
            rest = [x for x in rest if x.rstrip() != source_line.rstrip()]
            text = "\n".join([f"{label.strip()}:{line}:{caret}: {sev}: {msg}", *shown, *rest])
        if text not in seen:
            seen.add(text)
            out.append(text)
    first = [t for t in out if t.startswith("your code")]
    if not first and out and out[0].startswith("test:"):  # the code is fine by itself, but a test needs something else
        return "\n".join(["Your code compiles by itself, but the test uses something it does not have:", *out[:2]])
    return "\n".join((first or out)[:6]).strip()


def tidy_trace(err, src):
    """A stack trace with the reader's line numbers and without the frames of the runner itself."""
    out = []
    for ln in err.split("\n"):
        m = re.match(r"(\s+at )(.+?)\((\w+)\.java:(\d+)\)$", ln)
        if m and m.group(3) == "Main":
            at = int(m.group(4))
            where = src.where[at - 1] if at <= len(src.where) else None
            if where is None:
                continue
            name = re.sub(r"^(?:Main_?\.)?(?:\$run\d+|lambda\$\$run\d+\$\d+)$", "", m.group(2))
            name = re.sub(r"^Main_?\.", "", name)
            ln = f"{m.group(1)}{name + ' ' if name else ''}({where[0]}:{where[1]})"
        elif re.search(r"\bat (?:Main_?\.\$run|\$Launch|java\.base/jdk\.internal)", ln):
            continue
        ln = re.sub(r"\b(Main_?)\$(\d+)\b", r"an anonymous class", ln) if "$run" not in ln else ln
        out.append(ln)
    text = "\n".join(out)
    if text.count("\n") > 40:                            # endless recursion repeats one line a thousand times
        lines = text.split("\n")
        text = "\n".join(lines[:14] + [f"\t... {len(lines) - 14} more lines"])
    return text.strip("\n") + ("\n" if text.strip() else "")


PLAIN = {
    "NullPointerException": "used a variable that holds null as if it held an object",
    "ArrayIndexOutOfBoundsException": "used an array index that does not exist",
    "StringIndexOutOfBoundsException": "used a string position that does not exist",
    "IndexOutOfBoundsException": "used a position that does not exist",
    "NegativeArraySizeException": "tried to create an array with a negative size",
    "ArithmeticException": "divided an integer by zero",
    "ClassCastException": "cast an object to a type it does not have",
    "NumberFormatException": "tried to turn text into a number, but the text is not a number",
    "StackOverflowError": "kept calling itself until it ran out of stack: check the base case",
    "OutOfMemoryError": "ran out of memory",
    "AssertionError": "failed an assert",
    "NoSuchElementException": "asked for an element that is not there",
    "InputMismatchException": "read input that is not of the expected type",
    "ConcurrentModificationException": "changed a collection while looping over it",
    "UnsupportedOperationException": "tried to change a collection that cannot be changed",
}


def thrown(err):
    """(short class name, message, line of the reader's code) of the uncaught exception, or None."""
    m = re.search(r'^Exception in thread "main" ([\w.$]+)(?:: (.*))?$', err, re.M)
    if not m:
        return None
    where = re.search(r"\(your code:(\d+)\)", err)
    return m.group(1).split(".")[-1], (m.group(2) or "").strip(), int(where.group(1)) if where else 0


def explain(run):
    """One plain sentence about why a run went wrong, or ''."""
    if run["timeout"]:
        return f"Stopped after {RUN_TIMEOUT} seconds. Look for a loop or a recursion that never ends."
    t = thrown(run["err"])
    if t:
        name, message, line = t
        at = f" Look at line {line} of your code." if line else ""
        if PLAIN.get(name) and not (name == "ArithmeticException" and "zero" not in message):
            extra = f" ({message})" if message and name not in ("StackOverflowError",) else ""
            return f"{name}: the program {PLAIN[name]}{extra}.{at}"
        return f"The program threw {name}{': ' + message if message else ''}, and nothing caught it.{at}"
    if run["code"]:
        return f"The program ended with exit code {run['code']}. Zero means success."
    return ""


def finish(res, src):
    res["err"] = tidy_trace(res["err"], src)
    return res


def run_free(code, stdin="", prelude=False):
    """Compile and run one program or snippet as typed (the Run buttons)."""
    with tempfile.TemporaryDirectory(prefix="cs124-") as d:
        d = os.path.realpath(d)
        src, main = as_program(code, prelude) if is_program(code) else assemble([], [[("your code", code)]], prelude)
        built = compile_java(d, src)
        res = {"compiled": built["ok"], "log": built["log"], "run": None, "note": ""}
        if built["ok"]:
            r = finish(execute(d, [tool("java"), *JAVA_FLAGS, "-cp", ".", main], stdin), src)
            res["run"], res["note"] = r, explain(r)
        return res


# ---------------------------------------------------------------- exercises

def test_run(ex, code, t):
    """The statements one test runs, in order."""
    if ex["kind"] == "snippet":
        run = [("your code", code)]
        if t.get("before"):
            run.insert(0, ("test", t["before"]))
        if t.get("after"):
            run.append(("test ", t["after"]))
        return run
    return [("test", t["run"])]


def check_exercise(ex, code):
    """Run `code` against every test. Returns {compiled, log, tests:[...], passed, note}.

    kind = function: the code defines methods or classes, and each test runs statements that use them.
    kind = snippet:  the code is statements; a test puts its own statements before and after them.
    A test with `with` gets extra declarations of its own, such as one broken version of a method.
    """
    out = {"compiled": True, "log": "", "tests": [], "passed": False, "note": ""}
    given = [("given code", ex["given"])] if ex.get("given") else []
    if ex["kind"] == "function":
        given.append(("your code", code))
    tests = ex["tests"]
    groups = [[t] for t in tests] if any(t.get("with") for t in tests) else [tests]

    def group(ts):
        with tempfile.TemporaryDirectory(prefix="cs124-") as d:
            d = os.path.realpath(d)
            extra = [("version under test", ts[0]["with"])] if ts[0].get("with") else []
            src, main = assemble(given + extra, [test_run(ex, code, t) for t in ts])
            built = compile_java(d, src)
            if not built["ok"]:
                return built, []

            def one(job):
                i, t = job
                r = finish(execute(d, [tool("java"), *JAVA_FLAGS, "-cp", ".", main, str(i)], t.get("stdin", "")), src)
                return grade(t, r)
            with ThreadPoolExecutor(max_workers=4) as pool:
                return built, list(pool.map(one, enumerate(ts, 1)))

    with ThreadPoolExecutor(max_workers=3) as pool:
        results = list(pool.map(group, groups))
    for built, tested in results:
        if not built["ok"]:
            out["compiled"], out["log"], out["tests"] = False, built["log"], []
            return out
        out["log"] = out["log"] or built["log"]
        out["tests"] += tested
    out["passed"] = all(t["ok"] for t in out["tests"])
    return out


def grade(t, r):
    ok = norm(r["out"]) == norm(t["expect"]) and not r["timeout"] and r["code"] == 0
    return {"ok": ok, "got": clip(r["out"], 6000), "expect": t["expect"], "note": "" if ok else explain(r),
            "err": clip(r["err"], 6000) if not ok else ""}
