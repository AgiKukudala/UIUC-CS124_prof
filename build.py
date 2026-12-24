#!/usr/bin/env python3
"""Build the CS 124 study site, and verify the lessons.

    .venv/bin/python build.py                 # rebuild every page
    .venv/bin/python build.py verify          # compile and run every code block and solution
    .venv/bin/python build.py verify 6 7      # the same for specific lessons

The questions have their own checker: see quiz.py. Sources: _src/<NN>/ (lesson text and the four
problems; format in _src/AUTHORING.md) and _quiz/<NN>.toml (questions; _quiz/AUTHORING.md).
"""
from __future__ import annotations

import html
import re
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import markdown
from pygments import highlight
from pygments.formatters import HtmlFormatter
from pygments.lexers import TextLexer, get_lexer_by_name
from pygments.util import ClassNotFound

import runner
from runner import norm

ROOT = Path(__file__).resolve().parent
SRC = ROOT / "_src"

# ---------------------------------------------------------------- course map

AGENTS = "Working With Agents: "
WEEKS = [                                                      # (course week, theme, lessons in order)
    (1, "Variables and decisions", [
        "Welcome to CS 124", "Variables and Types", "Operations on Variables",
        "Conditional Expressions and Statements", "Compound Conditionals"]),
    (2, "Arrays, loops, and functions", [
        "Arrays", "Loops", "Algorithms", "Practice with Loops and Algorithms", "Functions"]),
    (3, "Debugging and more functions", [
        "Errors and Debugging", "More About Functions", "Practice with Functions", "Functions and Algorithms"]),
    (4, "Strings, null, and 2D arrays", [
        "Strings", "Algorithms and Strings", "null", "Practice with Strings", "Multidimensional Arrays"]),
    (5, "Libraries, collections, and testing", [
        "Imports and Libraries", "Lists and Type Parameters", "Maps and Sets", "Practice with Collections",
        "Testing and Compilation"]),
    (6, "Objects", [
        "Introduction to Objects", "Objects, Continued", "Constructors", "Encapsulation", "Static"]),
    (7, "Modeling, inheritance, and polymorphism", [
        "Data Modeling 1", "Inheritance", "Polymorphism", "Equality and Object Copying", "Data Modeling 2"]),
    (8, "References and exceptions", [
        "References", "References and Polymorphism", "Catching Exceptions", "Throwing Exceptions",
        "Working with Exceptions"]),
    (9, "Interfaces and lambdas", [
        "Using Interfaces", "Implementing Interfaces", "Practice with Interfaces", "Anonymous Classes",
        "Lambda Expressions"]),
    (10, "Agents, algorithm analysis, and lists", [
        AGENTS + "Discuss Ideas, Not Implementations", AGENTS + "Correct It, Out Loud, Early",
        "Algorithms and Lists", "Linked Lists", "Lists Review and Performance"]),
    (11, "Recursion and trees", [
        AGENTS + "Validate What It Built", AGENTS + "Say What You Saw", "Recursion", "Trees", "Trees and Recursion"]),
    (12, "Search trees and sorting", [
        "Practice with Tree Recursion", "Binary Search Trees", AGENTS + "Ask What Would Change",
        "Sorting Algorithms", "Merge Sort"]),
    (13, "Quicksort, binary search, and maps", [
        "Partitioning and Quicksort", "Quicksort Performance and Sorting Review", AGENTS + "Find the Right Level",
        "Binary Search", "Implementing a Map"]),
    (15, "Hashing, generics, and streams", [                   # week 14 is fall break
        "Hashing", "Using Generics", AGENTS + "Take Responsibility", "More Generics", "Streams"]),
    (16, "Wrapping up", [AGENTS + "Keep Learning"]),
]

TITLES = dict(enumerate((t for _, _, names in WEEKS for t in names), 1))   # lesson number -> title
ORDER = list(TITLES)
_weeks = [w for w, _, names in WEEKS for _ in names]
WEEK_OF = dict(zip(ORDER, _weeks))


def slug(n: int) -> str:
    return f"{n:02d}-" + re.sub(r"[^a-z0-9]+", "-", TITLES[n].lower()).strip("-")


def src_dir(n: int) -> Path:
    return SRC / f"{n:02d}"


def authored(n: int) -> bool:
    return (src_dir(n) / "lesson.md").exists()


# ------------------------------------------------------------ markdown layer

FENCE = re.compile(r"^([ \t]*)(`{3,})([^\n`]*)\n(.*?)^\1\2[ \t]*$", re.S | re.M)

LANG_LABEL = {"java": "Java", "text": "", "": "", "console": "Terminal", "sh": "Shell"}
IO_LABEL = {"input": "Input", "output": "Output"}


class Block:
    def __init__(self, info: str, code: str, start: int, end: int):
        parts = info.strip().split()
        self.lang = parts[0].lower() if parts else ""
        self.flags = set(p.lower() for p in parts[1:])
        self.code = code
        self.start, self.end = start, end


def extract_blocks(text: str):
    """Replace fenced code blocks with @@CBn@@ tokens. Returns (text, blocks)."""
    blocks: list[Block] = []

    def repl(m):
        indent, body = m.group(1), m.group(4)
        if indent:
            body = "\n".join(
                line[len(indent):] if line.startswith(indent) else line.lstrip()
                for line in body.split("\n")
            )
        body = body.rstrip("\n")
        blocks.append(Block(m.group(3), body, m.start(), m.end()))
        return f"\n{indent}@@CB{len(blocks) - 1}@@\n"

    return FENCE.sub(repl, text), blocks


def lexer_for(lang: str):
    try:
        return get_lexer_by_name(lang) if lang else TextLexer()
    except ClassNotFound:
        return TextLexer()


def shows_something(code: str) -> bool:
    """Is there anything to run: loose statements, or a main method?"""
    return any((c.kind == "stmt" and runner.mask(c.text).strip()) or c.name == "main" for c in runner.split(code)) \
        or runner.is_program(code)


def code_html(code: str, lang: str, flags=()) -> str:
    inner = highlight(code, lexer_for(lang), HtmlFormatter(nowrap=True)).rstrip("\n")
    # Code that does something gets a Run button; code that is meant to fail gets one that shows how.
    bad, throws = "bad" in flags, "throws" in flags
    run = ""
    if lang == "java" and "part" not in flags and (bad or shows_something(code)):
        run = f'<button class="run" type="button" data-run>{"See the error" if bad else "Run"}</button>'
    label = LANG_LABEL.get(lang, lang)
    tag = '<span class="code-flag">Won\'t compile</span>' if bad else \
        '<span class="code-flag">Throws an exception</span>' if throws else ""
    return (
        f'<div class="code{" bad" if bad or throws else ""}">'
        f'<div class="code-bar"><span class="code-lang">{html.escape(label)}</span>{tag}'
        f'{run}<button class="copy" type="button" aria-label="Copy code">Copy</button></div>'
        f"<pre><code>{inner}</code></pre></div>"
    )


def io_html(code: str, label: str, kind: str) -> str:
    return (
        f'<div class="io-block io-{kind}"><div class="io-label">{label}</div>'
        f"<pre>{html.escape(code) if code else '<span class=\"empty\">(empty)</span>'}</pre></div>"
    )


def block_html(b: Block) -> str:
    if b.lang in IO_LABEL:
        return io_html(b.code, IO_LABEL[b.lang], "output" if b.lang == "output" else "input")
    return code_html(b.code, b.lang, b.flags)


def render_md(text: str, blocks: list[Block], toc: bool = False):
    exts = ["tables", "admonition", "attr_list", "sane_lists"]
    cfg = {}
    if toc:
        exts.append("toc")
        cfg["toc"] = {"toc_depth": "2-2"}
    md = markdown.Markdown(extensions=exts, extension_configs=cfg)
    out = md.convert(text)

    def sub(m):
        return block_html(blocks[int(m.group(1))])

    out = re.sub(r"<p>\s*@@CB(\d+)@@\s*</p>", sub, out)
    out = re.sub(r"@@CB(\d+)@@", sub, out)
    out = out.replace("<table>", '<div class="table-wrap"><table>').replace("</table>", "</table></div>")
    return (out, md.toc_tokens) if toc else out


def front_matter(text: str):
    meta = {}
    if text.startswith("---"):
        end = text.find("\n---", 3)
        if end != -1:
            for line in text[3:end].strip().splitlines():
                if ":" in line:
                    k, v = line.split(":", 1)
                    v = v.split(" #")[0].strip()
                    if len(v) >= 2 and v[0] == v[-1] and v[0] in "\"'":
                        v = v[1:-1]
                    meta[k.strip().lower()] = v
            text = text[end + 4:].lstrip("\n")
    return meta, text


# ------------------------------------------------------------------ parsing

SECTIONS = ["problem", "input", "expected output", "example 1", "example 2",
            "constraints", "hint", "starter", "solution", "driver"]
DECLARES = re.compile(r"^(?:final\s+)?([A-Za-z_][\w.]*(?:<[\w<>, ]+>)?(?:\[\])*)\s+(\w+)\s*=\s*(.+);\s*(?://.*)?$", re.S)


class Problem:
    def __init__(self, n: int, k: int):
        self.n, self.k = n, k
        self.path = src_dir(n) / f"p{k}.md"
        self.errors: list[str] = []
        self.meta, body = front_matter(self.path.read_text(encoding="utf-8"))
        body, self.blocks = extract_blocks(body)
        self.sections: dict[str, str] = {}
        cur = None
        for line in body.split("\n"):
            m = re.match(r"^##\s+(.+?)\s*$", line)
            if m:
                cur = m.group(1).strip().lower()
                self.sections[cur] = ""
            elif cur is not None:
                self.sections[cur] += line + "\n"
        self.title = self.meta.get("title", "")
        self.difficulty = self.meta.get("difficulty", "").lower()
        self.kind = self.meta.get("kind", "").lower()
        # a snippet that is given nothing (print this exact text) has only one example
        self.count = 1 if self.kind == "snippet" and "example 2" not in self.sections else 2

    def sec_blocks(self, name: str):
        ids = [int(i) for i in re.findall(r"@@CB(\d+)@@", self.sections.get(name, ""))]
        return [self.blocks[i] for i in ids]

    def example(self, i: int):
        """Return dict(input, output, why) for example i."""
        name = f"example {i}"
        ex = {"input": None, "output": None}
        for b in self.sec_blocks(name):
            if b.lang in ex and ex[b.lang] is None:
                ex[b.lang] = b.code
        ex["why"] = re.sub(r"@@CB\d+@@", "", self.sections.get(name, "")).strip()
        return ex

    def examples(self):
        return [self.example(i) for i in range(1, self.count + 1)]

    def java(self, name: str):
        return next((b.code for b in self.sec_blocks(name) if b.lang == "java"), None)

    def variables(self, i: int):
        """[(type, name)] declared by example i's input (kind: snippet)."""
        found = []
        for c in runner.split(self.example(i)["input"] or ""):
            bare = runner.mask(c.text)
            if not bare.strip():
                continue
            m = DECLARES.match(re.sub(r"^(?:\s*//[^\n]*\n)+", "", c.text).strip())
            if not m:
                raise ValueError(f"example {i}: every input line must be `type name = value;`, not {c.text.strip()!r}")
            found.append((m.group(1), m.group(2)))
        return found

    def check_structure(self):
        e = self.errors
        if not self.title:
            e.append("front matter: missing title")
        if self.difficulty not in ("easy", "medium", "hard"):
            e.append("front matter: difficulty must be easy | medium | hard")
        if self.kind not in ("function", "snippet", "concept"):
            e.append("front matter: kind must be function | snippet | concept")
        for s in set(self.sections) - set(SECTIONS):
            e.append(f"unknown section: ## {s}")
        need = [s for s in SECTIONS if s not in ("starter", "driver") and not (s == "example 2" and self.count == 1)]
        for s in need:
            if not self.sections.get(s, "").strip():
                e.append(f"missing or empty section: ## {s.capitalize()}")
        for i, ex in enumerate(self.examples(), 1):
            if ex["output"] is None:
                e.append(f"example {i}: needs an ```output block")
            if ex["input"] is None and self.count == 2:
                e.append(f"example {i}: needs an ```input block")
            if len(ex["why"]) < 15:
                e.append(f"example {i}: add a sentence explaining why the output is right")
        if not re.search(r"^\s*[-*] ", self.sections.get("constraints", ""), re.M):
            e.append("constraints: must be a bullet list")
        if self.kind in ("function", "snippet"):
            for s in ("solution", "starter"):
                if not self.java(s):
                    e.append(f"{s}: needs a ```java block")
        if self.kind == "function" and not self.java("driver"):
            e.append("driver: function problems need a ## Driver section with a ```java block")
        if self.kind == "snippet":
            if self.sections.get("driver", "").strip():
                e.append("driver: snippet problems have none; the examples' input is used")
            try:
                if self.count == 2 and self.variables(1) != self.variables(2):
                    e.append("example 2 must declare the same variables as example 1, in the same order")
            except ValueError as ex:
                e.append(str(ex))
        return not e


# --------------------------------------------------------------- verification

def clip(s: str, n: int = 2500) -> str:
    s = s.strip()
    return s if len(s) <= n else s[:n] + "\n... (truncated)"


def diff_msg(label: str, want: str, got: str) -> str:
    return f"{label}: output mismatch\n--- page says ---\n{want}\n--- program printed ---\n{got}\n---"


def verify_problem(p: Problem) -> list[str]:
    if not p.check_structure():
        return [f"p{p.k}: {m}" for m in p.errors]
    ex, errs = p.examples(), []
    if p.kind == "concept":
        if not p.java("driver"):
            return []
        r = runner.run_free(p.java("driver"))
        if not r["compiled"]:
            return [f"p{p.k}: driver does not compile:\n{clip(r['log'])}"]
        return compare_split(p, ex, r)

    def run(which):
        """Run the starter or the solution in the file the student gets."""
        return runner.run_free(pages_starter(p, p.java(which)))
    r = run("solution")
    if not r["compiled"]:
        return [f"p{p.k}: solution does not compile:\n{clip(r['log'])}"]
    errs += compare_split(p, ex, r)
    s = run("starter")
    if not s["compiled"] and p.meta.get("starter_broken", "").lower() != "true":
        errs.append(f"p{p.k}: starter does not compile (return a placeholder value, or set starter_broken: true "
                    f"in the front matter if fixing that is the task):\n{clip(s['log'])}")
    elif s["compiled"] and not s["note"] and not compare_split(p, ex, s):
        errs.append(f"p{p.k}: the starter already produces the expected output")
    return errs


def pages_starter(p, code):
    import pages
    return pages.starter_file(p, code)


def compare_split(p: Problem, ex, r) -> list[str]:
    if r["note"]:
        return [f"p{p.k}: did not run cleanly: {r['note']}\n{clip(r['run']['err'], 800)}"]
    parts = re.split(r"^===[ \t]*$", r["run"]["out"], flags=re.M)
    if len(parts) != len(ex):
        return [f"p{p.k}: the driver must print example 1's output, a line with exactly ===, "
                f"then example 2's output (found {len(parts) - 1} separator lines)"]
    return [f"p{p.k}: " + diff_msg(f"example {i}", norm(e["output"]), norm(got))
            for i, (e, got) in enumerate(zip(ex, parts), 1) if norm(e["output"]) != norm(got)]


def verify_tutorial(n: int):
    """Check lesson.md. Returns (errors, stats)."""
    meta, body = front_matter((src_dir(n) / "lesson.md").read_text(encoding="utf-8"))
    errs = []
    if len(meta.get("summary", "")) < 20:
        errs.append("lesson.md: front matter needs a one-sentence summary")
    _, blocks = extract_blocks(body)
    prose = FENCE.sub("", body)
    words = len(re.findall(r"\b[\w'’-]+\b", prose))
    if words < 900:
        errs.append(f"lesson.md: tutorial is only {words} words of prose; aim for 1,200-2,400")
    if len(re.findall(r"^## ", prose, re.M)) < 4:
        errs.append("lesson.md: needs at least four ## sections")
    if re.search(r"^# ", prose, re.M):
        errs.append("lesson.md: do not use a top-level # heading (the page adds the title)")
    if not re.search(r"^## Recap\s*$", prose, re.M):
        errs.append("lesson.md: must end with a '## Recap' section")
    if "—" in prose:
        errs.append("lesson.md: em dash; use a comma, colon or full stop")
    parts = sum("part" in b.flags for b in blocks)
    if parts > 6:
        errs.append(f"lesson.md: {parts} code blocks are marked `part`; make most of them complete so they can run")

    jobs = []
    for i, b in enumerate(blocks):
        unknown = b.flags - {"bad", "throws", "part"}
        if unknown:
            errs.append(f"lesson.md: code block #{i + 1} has unknown flags {sorted(unknown)}")
        if b.lang != "java" or "part" in b.flags:
            continue
        stdin, expect, j = "", None, i + 1
        while j < len(blocks) and not body[blocks[j - 1].end:blocks[j].start].strip():
            if blocks[j].lang == "input":
                stdin = blocks[j].code + "\n"
            elif blocks[j].lang == "output":
                expect = blocks[j].code
                break
            else:
                break
            j += 1
        jobs.append((i, b, stdin, expect))

    def check(job):
        i, b, stdin, expect = job
        tag = f"lesson.md: code block #{i + 1} (starts `{b.code.strip().splitlines()[0][:60]}`)"
        r = runner.run_free(b.code, stdin)
        if "bad" in b.flags:
            return f"{tag} is tagged `bad` but it compiles" if r["compiled"] else None
        if not r["compiled"]:
            return (f"{tag} does not compile (tag it ```java bad if that is intentional, or ```java part if it "
                    f"is a fragment of something shown elsewhere):\n{clip(r['log'], 1200)}")
        if "throws" in b.flags:
            if not runner.thrown(r["run"]["err"]):
                return f"{tag} is tagged `throws` but nothing is thrown"
        elif r["note"]:
            return f"{tag} did not run cleanly (tag it ```java throws if that is intentional): {r['note']}"
        if expect is not None and norm(r["run"]["out"]) != norm(expect):
            return "lesson.md: " + diff_msg(tag[11:], norm(expect), norm(r["run"]["out"]))
        if expect is None and "throws" not in b.flags and r["run"]["out"].strip():
            return f"{tag} prints something but has no ```output block after it:\n{clip(r['run']['out'], 300)}"
        return None

    with ThreadPoolExecutor(max_workers=4) as pool:
        errs += [e for e in pool.map(check, jobs) if e]
    return errs, {"words": words, "programs": len(jobs), "ran": sum(1 for j in jobs if j[3] is not None)}


def verify_lesson(n: int):
    d = src_dir(n)
    if not (d / "lesson.md").exists():
        return [f"{d}/lesson.md does not exist"], {}
    errs, stats = verify_tutorial(n)
    probs = []
    for k in range(1, 5):
        if not (d / f"p{k}.md").exists():
            errs.append(f"p{k}.md does not exist (each lesson needs p1.md .. p4.md)")
        else:
            probs.append(Problem(n, k))
    with ThreadPoolExecutor(max_workers=4) as pool:
        for e in pool.map(verify_problem, probs):
            errs += e
    stats["problems"] = len(probs)
    stats["auto"] = sum(1 for p in probs if p.kind != "concept" or p.java("driver"))
    return errs, stats


# ------------------------------------------------------------------------ cli

def main(argv):
    if argv and argv[0] == "verify":
        nums = [int(a) for a in argv[1:]] or [n for n in ORDER if authored(n)]
        failed = 0
        totals = {"problems": 0, "auto": 0, "programs": 0, "ran": 0, "words": 0}

        def one(n):
            try:
                return n, verify_lesson(n)
            except Exception as ex:  # malformed source should fail loudly, not crash the run
                return n, ([f"verifier crashed: {type(ex).__name__}: {ex}"], {})

        with ThreadPoolExecutor(max_workers=3 if len(nums) > 1 else 1) as pool:
            for n, (errs, stats) in pool.map(one, nums):
                for k in totals:
                    totals[k] += stats.get(k, 0)
                if errs:
                    failed += 1
                    print(f"\nFAIL  lesson {n:02d}  {TITLES[n]}")
                    for e in errs:
                        print("  - " + e.replace("\n", "\n    "))
                else:
                    print(f"PASS  lesson {n:02d}  {TITLES[n]}  "
                          f"({stats['words']} words; {stats['auto']}/{stats['problems']} problems "
                          f"machine-checked; {stats['programs']} code blocks checked, "
                          f"{stats['ran']} run against stated output)")
                sys.stdout.flush()
        print(f"\n{len(nums) - failed}/{len(nums)} lessons pass. "
              f"{totals['auto']}/{totals['problems']} problems machine-checked; "
              f"{totals['programs']} code blocks checked ({totals['ran']} output-checked).")
        return 1 if failed else 0
    import pages
    built = pages.build_all()
    print(f"built {len(built)} lessons -> {ROOT / 'index.html'}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
