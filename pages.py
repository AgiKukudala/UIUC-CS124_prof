"""Render the site: lesson pages, index, review, playground, and the question data."""
from __future__ import annotations

import html
import json
import re

import build as B
import quiz
import runner

ROOT = B.ROOT
ASSETS = ROOT / "assets"
BANK = ASSETS / "bank"
OUT = ROOT / "lessons"


def esc(s):
    return html.escape(s, quote=True)


def title_html(t):
    return "<code>null</code>" if t == "null" else esc(t)


def md(text):
    body, blocks = B.extract_blocks(text.strip("\n"))
    return B.render_md(body, blocks)


def inline(text):
    out = md(text)
    m = re.fullmatch(r"<p>(.*)</p>", out.strip(), re.S)
    return m.group(1) if m else out


def option(text):
    t = text.strip("\n")
    if "\n" in t:
        return f"<pre>{esc(t)}</pre>"
    return inline(t)


def code_lines(code, lang, numbered):
    """Highlighted code; each line is a span so CSS can number the lines."""
    inner = B.highlight(code, B.lexer_for(lang), B.HtmlFormatter(nowrap=True)).rstrip("\n")
    inner = inner.replace("____", '<span class="blank">____</span>')
    if numbered:
        inner = "\n".join(f'<span class="ln">{ln}</span>' for ln in inner.split("\n"))
    return f'<pre class="qcode{" numbered" if numbered else ""}"><code>{inner}</code></pre>'


def js(obj):
    return json.dumps(obj, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")


# ------------------------------------------------------------ question data

def shown_test(kind, t):
    """What the page shows for one test of an exercise."""
    if kind == "function":
        return "\n\n".join(x.strip("\n") for x in (t.get("with", ""), t["run"]) if x)
    parts = [t.get("before", "").strip("\n"), "// your code runs here", t.get("after", "").strip("\n")]
    return "\n".join(x for x in parts if x) if t.get("before") or t.get("after") else ""


def bank_for(n, data, sec_ids):
    """The JSON the page needs for one lesson's questions and exercises."""
    items = {}
    for kind in ("mcq", "type"):
        for q in data[kind]:
            lang = q.get("lang", "java")
            words = q["ask"] + " ".join(o[0] for o in ([q["right"]] if "right" in q else []) + q.get("wrong", []))
            it = {"k": kind, "ask": md(q["ask"])}
            if q.get("code"):
                it["code"] = code_lines(q["code"], lang, bool(re.search(r"\blines? \d", words, re.I)))
                if lang == "java" and q.get("verify", "none") != "none":
                    ans = quiz.plain(q["right"][0]) if kind == "mcq" else quiz.plain(q["answers"][0])
                    it["run"] = q["code"].replace(quiz.BLANK, ans) if q["verify"] == "fill" else q["code"]
                    if q.get("stdin"):
                        it["stdin"] = q["stdin"]
            if q.get("after"):
                it["sec"] = q["after"]
                it["at"] = sec_ids[q["after"]]
            if kind == "mcq":
                it["opts"] = [{"h": option(o[0]), "why": inline(o[1]), **({"ok": 1} if i == 0 else {})}
                              for i, o in enumerate([q["right"], *q["wrong"]])]
            else:
                it["answers"] = [quiz.plain(a) for a in q["answers"]]
                it["why"] = inline(q["why"])
                it["free"] = q.get("verify") == "output"
            items[q["id"]] = it
    code = {}
    for q in data["code"]:
        code[q["id"]] = {
            "title": q["title"], "prompt": md(q["prompt"]),
            "given": code_lines(q["given"], "java", False) if q.get("given") else "",
            "starter": q["starter"].strip("\n") + "\n", "solution": q["solution"].strip("\n") + "\n",
            "hint": md(q["hint"]), "takeaway": inline(q["takeaway"]),
            "tests": [{"run": shown_test(q["kind"], t), "stdin": t.get("stdin", ""), "expect": t["expect"].strip("\n")}
                      for t in q["tests"]],
        }
    return {"n": n, "title": B.TITLES[n], "slug": B.slug(n), "items": items, "code": code}


# ------------------------------------------------------------------- frame

SITE = "https://agikukudala.github.io/UIUC-CS124_prof/"        # the web version, for search engines
REPO = "https://github.com/AgiKukudala/UIUC-CS124_prof"


def plain_text(s):
    """Markdown or HTML -> one line of plain text, for page descriptions."""
    s = re.sub(r"<[^>]+>", "", inline(s))
    return re.sub(r"\s+", " ", html.unescape(s)).strip()


def clip(s, n=158):
    return s if len(s) <= n else s[:n - 1].rsplit(" ", 1)[0].rstrip(",;:") + "…"


def head(title, base, desc="", path="", index=True):
    url = SITE + path
    tags = [f'<meta name="description" content="{esc(clip(desc))}">'] if desc else []
    if index:
        tags += [f'<link rel="canonical" href="{url}">', '<meta property="og:type" content="website">',
                 f'<meta property="og:title" content="{esc(title)}">', f'<meta property="og:url" content="{url}">',
                 f'<meta property="og:image" content="{SITE}docs/question.png">', '<meta name="twitter:card" content="summary_large_image">']
        tags += [f'<meta property="og:description" content="{esc(clip(desc))}">'] if desc else []
    else:
        tags.append('<meta name="robots" content="noindex">')
    extra = "\n".join(tags)
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="cs124-token" content="__CS124_TOKEN__">
<title>{esc(title)}</title>
{extra}
<script>try{{var t=localStorage.getItem('cs124:theme');if(t)document.documentElement.dataset.theme=t}}catch(e){{}}</script>
<link rel="stylesheet" href="{base}assets/site.css">
</head>
"""


def topbar(base, here):
    def link(href, label, key, extra=""):
        cur = ' aria-current="page"' if key == here else ""
        return f'<a href="{base}{href}"{cur}>{label}{extra}</a>'
    return f"""<header class="topbar">
  <a class="brand" href="{base}index.html"><strong>CS 124</strong><span>Study site</span></a>
  <nav aria-label="Site">
    {link("index.html", "Lessons", "index")}
    {link("review.html", "Review", "review", '<span class="badge" data-due hidden></span>')}
    {link("playground.html", "Playground", "playground")}
    {link("proficiency-exam.html", "Prof exam", "exam")}
  </nav>
  <div class="tools">
    <span class="compiler" data-compiler><i></i><span>Compiler</span></span>
    <button class="theme" type="button" data-theme-toggle aria-label="Switch between light and dark mode"><i aria-hidden="true"></i></button>
  </div>
</header>
<div class="offline" data-offline hidden></div>
"""


def scripts(base, *more):
    names = ["manifest.js", "core.js", "quiz.js", "editor.js", "code.js", *more]
    return "\n".join(f'<script src="{base}assets/{s}"></script>' for s in names)


# ----------------------------------------------------------------- lessons

def split_tutorial(n, data):
    """Render the tutorial with a marker after each section that has questions."""
    meta, body = B.front_matter((B.src_dir(n) / "lesson.md").read_text())
    body, blocks = B.extract_blocks(body)
    at = {}
    for kind in ("mcq", "type", "code"):
        for q in data[kind]:
            if q.get("after"):
                at.setdefault(q["after"], []).append((kind, q["id"]))
    lines, out, cur, order = body.split("\n"), [], None, []

    def flush():
        if cur in at:
            order.append(cur)
            out.extend(["", f"@@SPOT{len(order) - 1}@@", ""])

    for ln in lines:
        m = re.match(r"^(#{2,3})\s+(.+?)\s*$", ln)
        if m:
            flush()
            cur = m.group(2)
        out.append(ln)
    flush()
    page, toc = B.render_md("\n".join(out), blocks, toc=True)
    ids = [m.group(1) for m in re.finditer(r'<h[23] id="([^"]+)"', page)]
    heads = [t for _, t in quiz.headings(n)]
    if len(ids) != len(heads):
        raise ValueError(f"lesson {n}: {len(ids)} rendered headings, {len(heads)} in the source")
    sec_ids = dict(zip(heads, ids))

    def spot(m):
        items = at[order[int(m.group(1))]]
        qs = [f"{n:02d}.{i}" for k, i in items if k != "code"]
        html_out = f'<section class="deck" data-deck="{" ".join(qs)}" aria-label="Check yourself"></section>' if qs else ""
        for k, i in items:
            if k == "code":
                html_out += f'<section class="exercise" id="ex-{i}" data-exercise="{n:02d}.{i}" aria-label="Exercise"></section>'
        return html_out

    page = re.sub(r"<p>\s*@@SPOT(\d+)@@\s*</p>", spot, page)
    if "@@SPOT" in page:
        raise ValueError(f"lesson {n}: a question marker was not replaced")
    return meta, page, toc, sec_ids, at


def render_problem(p):
    def sec(name):
        return B.render_md(p.sections.get(name, ""), p.blocks)
    key = f"{p.n:02d}-{p.k}"
    examples = ""
    for i in range(1, p.count + 1):
        ex = p.example(i)
        ins = ""
        if ex["input"] is not None:
            ins += B.io_html(ex["input"], "Input", "input")
        examples += (f'<div class="example"><h4>Example{f" {i}" if p.count > 1 else ""}</h4><div class="example-io"><div>{ins}</div>'
                     f'<div>{B.io_html(ex["output"] or "", "Output", "output")}</div></div>'
                     f'<div class="why">{B.render_md(ex["why"], p.blocks)}</div></div>')
    solution = re.sub(r"\n{3,}", "\n\n", p.sections.get("solution", ""))
    if p.kind == "concept":
        tools = '<p class="muted">Work this one out by hand, then compare with the solution.</p>'
    else:
        tools = (f'<div class="vs" data-vs="{key}"><button class="primary" type="button" data-vs-open>Open in VS Code</button>'
                 f'<button type="button" data-vs-check>Check my file</button><p class="muted" data-vs-note></p>'
                 f'<div data-vs-result></div></div>')
    return f"""
<article class="problem" id="problem-{p.k}" data-key="{key}">
  <header><p class="eyebrow">Problem {p.k} <span class="pill {p.difficulty}">{p.difficulty.title()}</span></p>
    <h3>{esc(p.title)}</h3>
    <label class="solved"><input type="checkbox" data-solved="{key}"><span>Solved</span></label></header>
  <div class="prose">{sec("problem")}</div>
  <div class="io-spec"><section><h4>Input</h4><div class="prose">{sec("input")}</div></section>
    <section><h4>Expected output</h4><div class="prose">{sec("expected output")}</div></section></div>
  {examples}
  <h4>Constraints</h4><div class="prose">{sec("constraints")}</div>
  {tools}
  <details><summary>Hint</summary><div class="prose">{sec("hint")}</div></details>
  <details><summary>Solution</summary><div class="prose">{B.render_md(solution, p.blocks)}</div></details>
</article>"""


def build_lesson(n, built):
    data = quiz.load(n)
    meta, tutorial, toc, sec_ids, at = split_tutorial(n, data)
    BANK.mkdir(parents=True, exist_ok=True)
    (BANK / f"{n:02d}.js").write_text(f'CS124.addBank("{n:02d}",{js(bank_for(n, data, sec_ids))});\n')
    probs = [B.Problem(n, k) for k in range(1, 5)]
    idx = built.index(n)
    prev_n = built[idx - 1] if idx else None
    next_n = built[idx + 1] if idx + 1 < len(built) else None

    # contents: each section carries the ids of its questions, for the progress marks
    under, main = {}, None
    for lvl, text in quiz.headings(n):
        if lvl == 2:
            main = text
            under[main] = []
        under[main] += [f"{'c' if k == 'code' else 'q'}:{n:02d}.{i}" for k, i in at.get(text, [])]
    keys = list(under)
    toc_items = "".join(f'<li><a href="#{t["id"]}" data-marks="{" ".join(under[keys[i]])}"><span>{t["name"]}</span></a></li>'
                        for i, t in enumerate(toc))
    recall = [q["id"] for q in data["mcq"] if q.get("recall")] + [q["id"] for q in data["type"] if q.get("recall")]
    prob_items = "".join(f'<li><a href="#problem-{p.k}" data-pmark="{n:02d}-{p.k}"><span>{esc(p.title)}</span></a></li>' for p in probs)

    def pager(m, label, cls):
        return (f'<a class="{cls}" href="{B.slug(m)}.html"><span>{label}</span><strong>{title_html(B.TITLES[m])}</strong></a>'
                if m else "<span></span>")
    concept = sum(p.kind == "concept" for p in probs)
    where = ("These four need no editor: work them out by hand or on paper." if concept == 4 else
             "Do these in VS Code. <strong>Open in VS Code</strong> creates the file with the starting code and both "
             "examples, and <strong>Check my file</strong> compiles what you saved and compares the output.")
    page = head(f"{B.TITLES[n]}: Java lesson and practice | CS 124 UIUC", "../", plain_text(meta.get("summary", "")), f"lessons/{B.slug(n)}.html") + f"""<body class="lesson" data-lesson="{n:02d}">
{topbar("../", "lesson")}
<div class="layout">
  <aside class="toc" aria-label="On this page">
    <p class="tag">Reading</p><ol>{toc_items}</ol>
    <p class="tag">Then</p><ol><li><a href="#drill" data-marks="{" ".join(f"q:{n:02d}.{i}" for i in recall)}"><span>Drill</span></a></li></ol>
    <p class="tag">In VS Code</p><ol>{prob_items}</ol>
  </aside>
  <main>
    <header class="lesson-head">
      <p class="eyebrow">Week {B.WEEK_OF[n]}, lesson {n} of {len(B.ORDER)}</p>
      <h1>{title_html(B.TITLES[n])}</h1>
      <p class="lede">{inline(meta.get("summary", ""))}</p>
    </header>
    <section class="warmup" data-warmup hidden></section>
    <article class="prose tutorial">
{tutorial}
    </article>
    <section class="drill-section" id="drill">
      <h2>Drill</h2>
      <p>New questions on what you just read, plus anything you missed on the way and a few from earlier lessons. Misses come back at the end.</p>
      <div data-drill="{" ".join(f"{n:02d}.{i}" for i in recall)}"></div>
    </section>
    <section class="problems" id="problems">
      <h2>Four problems</h2>
      <p>{where}</p>
      {"".join(render_problem(p) for p in probs)}
    </section>
    <nav class="pager" aria-label="Previous and next lesson">{pager(prev_n, "Previous", "prev")}{pager(next_n, "Next lesson", "next")}</nav>
  </main>
</div>
{scripts("../", f"bank/{n:02d}.js", "lesson.js")}
</body>
</html>
"""
    (OUT / f"{B.slug(n)}.html").write_text(page)
    return {"n": f"{n:02d}", "week": B.WEEK_OF[n], "title": B.TITLES[n], "slug": B.slug(n),
            "summary": inline(meta.get("summary", "")),
            "q": [q["id"] for k in ("mcq", "type") for q in data[k]],
            "c": [q["id"] for q in data["code"]]}, probs, data


# ------------------------------------------------------------- VS Code files

BELOW = "// ---------- Runs {}. You do not need to change anything below. ----------"


def class_name(p):
    """The class (and file) name of a problem's VS Code file: P2ScoreHistogram."""
    return f"P{p.k}" + "".join(w[:1].upper() + w[1:] for w in re.findall(r"[A-Za-z0-9]+", p.title.replace("'", "")))


def tidy(chunk):
    """A chunk's text without the blank lines around it, moved to the left margin."""
    lines = (" " * chunk.col + chunk.text).split("\n")
    while lines and not lines[0].strip():
        lines.pop(0)
    while lines and not lines[-1].strip():
        lines.pop()
    margin = min((len(ln) - len(ln.lstrip()) for ln in lines if ln.strip()), default=0)
    return "\n".join(ln[margin:] for ln in lines)


def indent(text, by=2):
    return "\n".join((" " * by + ln) if ln.strip() else "" for ln in text.split("\n"))


def as_static(text):
    """Snippets leave out `static`, but a method called from main needs it."""
    bare = runner.mask(text)
    m = re.search(r"^(?=\S)(?!@)" + runner.MODS, bare, re.M)
    if not m or "static" in m.group(0):
        return text
    at = m.start() + len(re.match(r"(?:(?:public|private|protected)\s+)?", bare[m.start():]).group(0))
    return text[:at] + "static " + text[at:]


def not_public(text):
    """One file can have only one public class, and that is the one with main."""
    bare = runner.mask(text)
    m = runner.TYPE_HEAD.search(bare)
    at = bare.find("public ", 0, m.end()) if m else -1
    return text[:at] + text[at + 7:] if at >= 0 else text


def problem_note(p):
    """The problem statement as a comment."""
    shown = iter(p.sec_blocks("problem"))

    def block(_):
        b = next(shown)                                  # the code is in the file already; short output stays here
        return "" if b.lang == "java" or b.code.count("\n") > 14 else "\n" + b.code.strip("\n") + "\n"
    text = re.sub(r"@@CB\d+@@", block, p.sections["problem"]).strip()
    text = re.sub(r"\n{3,}", "\n\n", text)
    note = [f"// {B.TITLES[p.n]}, problem {p.k}: {p.title}", "//"]
    for para in text.replace("**", "").split("\n"):
        while len(para) > 94:
            cut = para.rfind(" ", 0, 94)
            cut = cut if cut > 40 else 94
            note.append("// " + para[:cut])
            para = para[cut:].lstrip()
        note.append(("// " + para).rstrip())
    return "\n".join(note)


def starter_file(p, code=None):
    """The .java file "Open in VS Code" creates. With `code`, the same file holding that code instead."""
    mine = runner.split(code or p.java("starter"))
    of = lambda chunks, kind: [tidy(c) for c in chunks if c.kind == kind]
    examples = "both examples" if p.count > 1 else "the example"
    if p.kind == "snippet":
        names = p.variables(1) if p.example(1)["input"] else []
        call = f"solve({', '.join(v for _, v in names)});"
        runs = []
        for ex in p.examples():
            given = "\n".join(tidy(c) for c in runner.split(ex["input"] or "") if runner.mask(c.text).strip())
            runs.append("{\n" + indent(given + "\n" + call) + "\n}" if given else call)
        body = "\n".join(of(mine, "stmt"))
        top = "// The values of each example arrive in the variables above. Write your code here.\n" if names and not code else ""
        solve = f"static void solve({', '.join(f'{t} {v}' for t, v in names)}) throws Exception {{\n{indent(top + body)}\n}}"
        inside, helpers, imports, types = [*map(as_static, of(mine, "method")), solve], [], of(mine, "import"), of(mine, "type")
        main = '\nSystem.out.println("===");\n'.join(runs)
    else:
        drv = runner.split(p.java("driver"))
        inside = [as_static(t) for t in of(mine, "method")]
        helpers = [as_static(t) for t in of(drv, "method")]
        imports = list(dict.fromkeys(of(mine, "import") + of(drv, "import")))
        types = of(mine, "type")
        shown = {runner.norm(t) for t in types}
        extra = [t for t in of(drv, "type") if runner.norm(t) not in shown]
        main = "\n".join(of(drv, "stmt"))
    out = [problem_note(p), ""]
    if imports:
        out += [*sorted(imports), ""]
    out.append(f"public class {class_name(p)} {{")
    if inside:
        out += [indent("\n\n".join(inside)), ""]
    elif types:
        out += ["  // Your code goes in the class below this one.", ""]
    out += ["  " + BELOW.format(examples) if inside else f"  // This runs {examples}. You do not need to change it.", ""]
    if helpers:
        out += [indent("\n\n".join(helpers)), ""]
    out += ["  public static void main(String[] args) throws Exception {", indent(main, 4), "  }", "}"]
    if types:
        out += ["", "// ---------- Your code ----------", "", "\n\n".join(not_public(t) for t in types)]
    if p.kind == "function" and extra:
        out += ["", "// ---------- Used by the examples ----------", "", "\n\n".join(not_public(t) for t in extra)]
    want = "\n===\n".join(ex["output"] for ex in p.examples())
    out += ["", "// Expected output:"] + [f"//   {ln}".rstrip() for ln in want.split("\n")]
    return "\n".join(out) + "\n"


def problem_data(probs):
    out = {}
    for p in probs:
        if p.kind != "concept":
            out[f"{p.n:02d}-{p.k}"] = {"dir": B.slug(p.n), "file": class_name(p) + ".java", "starter": starter_file(p),
                                       "expect": [ex["output"] for ex in p.examples()]}
    return out


# ------------------------------------------------------------- other pages

INDEX_DESC = ("Free, unofficial CS 124 study site for UIUC students: interactive Java lessons, about 1,000 practice "
              "questions with explanations, and a proficiency exam guide.")
SAMPLES = [(12, "array-both"), (32, "static-var-dynamic-method"), (37, "trace-skip"), (47, "hidden-linear"),
           (52, "string-order"), (56, "leftmost-not-leaf")]


def sample_question(n, qid, number):
    """A question as plain HTML with its answer folded away, so it works without scripts."""
    q = next(q for q in quiz.load(n)["mcq"] if q["id"] == qid)
    opts = sorted([q["right"]] + q["wrong"], key=lambda o: o[0])
    items = "".join(f"<li>{option(o[0])}</li>" for o in opts)
    why = "".join(f"<li>{inline(o[0])}: {inline(o[1])}</li>" for o in q["wrong"])
    code = B.code_html(q["code"], q.get("lang", "java"), {"bad"} if q.get("verify") == "error" else ())
    return (f'<section class="sample"><p class="eyebrow">Question {number}, from <a href="lessons/{B.slug(n)}.html">{title_html(B.TITLES[n])}</a></p>'
            f'<p><strong>{inline(q["ask"])}</strong></p>{code}<ul class="options">{items}</ul>'
            f'<details><summary>Answer</summary><p><strong>{inline(q["right"][0])}</strong> {inline(q["right"][1])}</p><ul>{why}</ul></details></section>')


def build_exam():
    text = (B.SRC / "proficiency-exam.md").read_text()
    text = re.sub(r"\(lesson:(\d+)\)", lambda m: f"(lessons/{B.slug(int(m.group(1)))}.html)", text)
    lede, rest = text.split("\n\n", 1)
    body = B.render_md(rest, []).replace("<p>@@SAMPLES@@</p>", "\n".join(sample_question(n, i, k) for k, (n, i) in enumerate(SAMPLES, 1)))
    if "@@" in body or "lesson:" in body:
        raise ValueError("proficiency-exam.md: a marker was not replaced")
    (ROOT / "proficiency-exam.html").write_text(
        head("CS 124 Proficiency Exam (Prof Test) Study Guide | UIUC", "",
             "Free study guide for the CS 124 proficiency exam (prof test) at UIUC: dates, format, topic list, Java lessons for each topic, and practice questions.",
             "proficiency-exam.html") + f"""<body class="exam">
{topbar("", "exam")}
<main class="narrow">
  <h1>CS 124 proficiency exam study guide</h1>
  <p class="lede">{inline(lede)}</p>
  <article class="prose">
{body}
  </article>
</main>
{scripts("")}
</body>
</html>
""")


def build_sitemap(built):
    paths = ["", "proficiency-exam.html"] + [f"lessons/{B.slug(n)}.html" for n in built]
    urls = "".join(f"<url><loc>{SITE}{p}</loc></url>\n" for p in paths)
    (ROOT / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n'
                                      f'<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{urls}</urlset>\n')
    (ROOT / ".nojekyll").write_text("")                  # serve the files exactly as they are


def build_index(info):
    weeks = ""
    for w, theme, _ in B.WEEKS:
        nums = [n for n in B.ORDER if B.WEEK_OF[n] == w]
        rows = "".join(
            f'<a class="row" href="lessons/{i["slug"]}.html" data-row="{i["n"]}"><span class="num">{int(i["n"])}</span>'
            f'<span class="what"><strong>{title_html(i["title"])}</strong><span>{i["summary"]}</span></span>'
            f'<span class="meter" data-meter></span></a>' for n in nums if n in info for i in [info[n]])
        weeks += f'<section class="week" id="week-{w}"><h2><span>Week {w}</span>{esc(theme)}</h2>{rows}</section>'
    jump = "".join(f'<a href="#week-{w}">{w}</a>' for w, *_ in B.WEEKS)
    page = head("CS 124 Study Guide (UIUC): Java lessons and practice questions", "", INDEX_DESC) + f"""<body class="index">
{topbar("", "index")}
<main class="wide">
  <h1 class="site-title">CS 124 study guide</h1>
  <p class="intro">Free, unofficial Java lessons and practice questions for CS 124 at the University of Illinois (UIUC). Taking the prof exam? <a href="proficiency-exam.html">Read the exam guide</a> first.</p>
  <section class="today" data-today></section>
  <nav class="jump" aria-label="Jump to week"><span>Week</span>{jump}</nav>
  {weeks}
</main>
{scripts("", "index.js")}
</body>
</html>
"""
    (ROOT / "index.html").write_text(page)


def build_review():
    (ROOT / "review.html").write_text(head("Review · CS 124", "", index=False) + f"""<body class="review">
{topbar("", "review")}
<main class="narrow" data-review></main>
{scripts("", "review.js")}
</body>
</html>
""")


def build_playground():
    (ROOT / "playground.html").write_text(head("Playground · CS 124", "", index=False) + f"""<body class="playground">
{topbar("", "playground")}
<main class="wide">
  <h1>Playground</h1>
  <p class="muted" data-flags></p>
  <div data-playground></div>
</main>
{scripts("", "playground.js")}
</body>
</html>
""")


def build_all():
    OUT.mkdir(exist_ok=True)
    built = [n for n in B.ORDER if B.authored(n) and (quiz.QUIZ / f"{n:02d}.toml").exists()]
    info, problems, exercises = {}, {}, {}
    for n in built:
        info[n], probs, data = build_lesson(n, built)
        problems.update(problem_data(probs))
        for q in data["code"]:
            exercises[f"{n:02d}.{q['id']}"] = {k: q[k] for k in ("kind", "given", "tests") if k in q}
    keep = {f"{B.slug(n)}.html" for n in built}
    for f in OUT.glob("*.html"):
        if f.name not in keep:
            f.unlink()
    (ASSETS / "manifest.js").write_text(
        "window.CS124={lessons:" + js([{k: v for k, v in info[n].items() if k != "summary"} for n in built]) + "};\n")
    (ROOT / "_data").mkdir(exist_ok=True)
    (ROOT / "_data" / "exercises.json").write_text(json.dumps(exercises, ensure_ascii=False, indent=1))
    (ROOT / "_data" / "problems.json").write_text(json.dumps(problems, ensure_ascii=False, indent=1))
    build_index(info)
    build_review()
    build_playground()
    build_exam()
    build_sitemap(built)
    return built
