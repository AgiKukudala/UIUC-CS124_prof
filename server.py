#!/usr/bin/env python3
"""CS 124 study site: serves the pages, runs the compiler, and saves your progress.

    python3 server.py            start, and print the address
    python3 server.py --open     start, and open the site in your browser
    python3 server.py --autostart on     let macOS keep it running, from login on (or: off)

It uses the Java compiler installed on this computer (see runner.py).

  * It listens on 127.0.0.1 only, so other computers cannot reach it.
  * Every request that does something needs a token that is written into the page, and the Host
    and Origin headers must be this server's own, so other websites cannot use the compiler.
  * Programs run in a fresh temporary folder, can write only there, have no network, and are
    stopped after a few seconds.
  * Progress is kept in progress.json in this folder.
"""
from __future__ import annotations

import argparse
import json
import mimetypes
import os
import plistlib
import re
import secrets
import shutil
import subprocess
import sys
import threading
import time
import traceback
import urllib.request
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import unquote, urlparse

import runner

HERE = Path(__file__).resolve().parent
APP = "cs124-study"
PORT = 8124
TOKEN = secrets.token_urlsafe(24)
TOKEN_MARK = b"__CS124_TOKEN__"
KEEP = Path(os.environ.get("CS124_DATA") or HERE)      # tests point this somewhere else
PROGRESS = KEEP / "progress.json"
MINE = KEEP / "my-problems"
# VS Code opens the my-problems folder. This task makes its build shortcut run the open file.
TASKS = {"version": "2.0.0", "tasks": [{
    "label": "Run this Java file", "type": "shell", "command": "java", "args": ["-ea", "${file}"],
    "group": {"kind": "build", "isDefault": True}, "problemMatcher": [],
    "presentation": {"clear": True, "showReuseMessage": False}}]}
PAGE = re.compile(r"^/(?:(index|review|playground|proficiency-exam)\.html|lessons/[a-z0-9-]+\.html)$")
ASSET = re.compile(r"^/assets/(?:[a-z0-9-]+/)?[A-Za-z0-9._-]+\.(?:js|css|woff2|txt)$")
LABEL = "io.github.agikukudala.cs124-study-site"
AGENT = Path.home() / "Library" / "LaunchAgents" / f"{LABEL}.plist"
LOG = Path.home() / "Library" / "Logs" / "cs124-study-site.log"
MAX_BODY = 4 * 1024 * 1024
MAX_CODE = 200 * 1024
VERSION = runner.compiler_version()

slots = threading.BoundedSemaphore(4)
progress_lock = threading.Lock()
hosts, origins = set(), set()


class Bad(Exception):
    pass


# ------------------------------------------------------------------ progress

def read_progress():
    try:
        data = json.loads(PROGRESS.read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else {}
    except FileNotFoundError:
        return {}
    except ValueError:
        # Never overwrite a file we cannot read: set it aside and start a new one.
        shutil.copy2(PROGRESS, PROGRESS.with_name("progress-unreadable.json"))
        return {}


def merge_progress(patch):
    """Merge {group: {key: record}}; the record with the newer time `t` wins."""
    if not isinstance(patch, dict):
        raise Bad("Progress must be an object.")
    with progress_lock:
        data = read_progress()
        for group, items in patch.items():
            if group not in ("q", "c", "p", "ui") or not isinstance(items, dict):
                continue
            mine = data.setdefault(group, {})
            for key, rec in items.items():
                if isinstance(rec, dict) and rec.get("t", 0) >= mine.get(key, {}).get("t", 0):
                    mine[key] = rec
        tmp = PROGRESS.with_suffix(".tmp")
        tmp.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
        os.replace(tmp, PROGRESS)
        return data


# ------------------------------------------------------------------- actions

def data_file(name):
    return json.loads((HERE / "_data" / name).read_text(encoding="utf-8"))


def text_field(body, name, limit=MAX_CODE, default=None):
    v = body.get(name, default)
    if not isinstance(v, str) or len(v) > limit:
        raise Bad(f"{name} must be text of a reasonable length.")
    return v


def do_run(body):
    return runner.run_free(text_field(body, "code"), text_field(body, "stdin", default=""), prelude=bool(body.get("prelude")))


def do_check(body):
    ex = data_file("exercises.json").get(text_field(body, "id", 200))
    if ex is None:
        raise Bad("There is no exercise with that name.")
    return runner.check_exercise(ex, text_field(body, "code"))


def problem(body):
    p = data_file("problems.json").get(text_field(body, "key", 20))
    if p is None:
        raise Bad("That problem has no code file.")
    return p, MINE / p["dir"] / p["file"]


def do_open(body):
    p, path = problem(body)
    created = not path.exists()
    if created:                      # an existing file is your work: never touch it
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(p["starter"], encoding="utf-8")
    task = MINE / ".vscode" / "tasks.json"
    if not task.exists():
        task.parent.mkdir(parents=True, exist_ok=True)
        task.write_text(json.dumps(TASKS, indent=2) + "\n", encoding="utf-8")
    code = shutil.which("code") or next((c for c in (
        "/usr/local/bin/code", "/opt/homebrew/bin/code",
        "/Applications/Visual Studio Code.app/Contents/Resources/app/bin/code") if os.path.exists(c)), None)
    cmd = [code, str(MINE), "-g", str(path)] if code else ["open", "-a", "Visual Studio Code", str(path)]
    if not body.get("dry"):
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
        if r.returncode:
            raise Bad(f"The file is at {path}, but VS Code did not open: {r.stderr.strip()[:300]}")
    return {"created": created, "path": str(path).replace(str(Path.home()), "~")}


def do_problem_check(body):
    """Compile the saved VS Code file as it is, run it once, and compare each example's part of the output."""
    p, path = problem(body)
    if not path.exists():
        raise Bad("There is no file yet. Press Open in VS Code first.")
    r = runner.run_free(path.read_text(encoding="utf-8", errors="replace"))
    out = {"compiled": r["compiled"], "log": r["log"], "tests": [], "passed": False, "note": ""}
    if r["compiled"]:
        parts = re.split(r"^===[ \t]*$", r["run"]["out"], flags=re.M)
        for i, want in enumerate(p["expect"]):
            got = parts[i] if i < len(parts) else ""
            stopped = bool(r["note"]) and i >= len(parts) - 1          # the example that was running when it failed
            out["tests"].append({"ok": runner.norm(got) == runner.norm(want) and i < len(parts) and not stopped,
                                 "got": runner.norm(got), "expect": want, "note": r["note"] if stopped else "",
                                 "err": r["run"]["err"] if stopped else ""})
        out["passed"] = all(t["ok"] for t in out["tests"]) and len(parts) == len(p["expect"])
    return out


ACTIONS = {"/api/run": do_run, "/api/check": do_check, "/api/open": do_open,
           "/api/problem-check": do_problem_check}
SLOW = {"/api/run", "/api/check", "/api/problem-check"}


class Handler(BaseHTTPRequestHandler):
    server_version = "CS124Study"
    sys_version = ""
    protocol_version = "HTTP/1.1"

    def log_message(self, *args):
        pass

    def send(self, status, data, kind):
        self.send_response(status)
        self.send_header("Content-Type", kind)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-cache")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Referrer-Policy", "no-referrer")
        self.end_headers()
        try:
            self.wfile.write(data)
        except (BrokenPipeError, ConnectionResetError):
            pass

    def reply(self, status, obj):
        self.send(status, json.dumps(obj, ensure_ascii=False).encode("utf-8"), "application/json; charset=utf-8")

    def allowed(self, need_token=True):
        if (self.headers.get("Host") or "").lower() not in hosts:
            self.reply(403, {"error": "Use this server's own address."})
            return False
        if need_token:
            origin = self.headers.get("Origin")
            if (origin is not None and origin not in origins) or \
                    not secrets.compare_digest(self.headers.get("X-CS124-Token", ""), TOKEN):
                self.reply(403, {"error": "The site was restarted. Reload this page."})
                return False
        return True

    def do_GET(self):
        path = unquote(urlparse(self.path).path)
        if path == "/api/ping":
            self.reply(200, {"app": APP})
            return
        if not self.allowed(need_token=path.startswith("/api/")):
            return
        if path == "/api/state":
            with progress_lock:
                state = read_progress()
            self.reply(200, {"state": state, "compiler": VERSION, "java": bool(runner.JDK)})
            return
        if path == "/":
            path = "/index.html"
        if PAGE.match(path) or ASSET.match(path):
            try:
                data = (HERE / path.lstrip("/")).read_bytes()
            except OSError:
                self.send(404, b"Not found.", "text/plain; charset=utf-8")
                return
            if path.endswith(".html"):
                data = data.replace(TOKEN_MARK, TOKEN.encode())
            kind = {"js": "text/javascript; charset=utf-8", "html": "text/html; charset=utf-8",
                    "css": "text/css; charset=utf-8", "woff2": "font/woff2"}.get(
                path.rsplit(".", 1)[-1], mimetypes.guess_type(path)[0] or "text/plain")
            self.send(200, data, kind)
            return
        self.send(404, b"Not found.", "text/plain; charset=utf-8")

    def do_POST(self):
        path = urlparse(self.path).path
        try:
            size = int(self.headers.get("Content-Length") or 0)
        except ValueError:
            size = -1
        if size < 0 or size > MAX_BODY:
            self.close_connection = True
            self.reply(413, {"error": "That request is too large."})
            return
        raw = self.rfile.read(size)
        if not self.allowed():
            return
        try:
            body = json.loads(raw.decode("utf-8"))
            if not isinstance(body, dict):
                raise ValueError
        except ValueError:
            self.reply(400, {"error": "The request was not valid JSON."})
            return
        try:
            if path == "/api/state":
                self.reply(200, {"state": merge_progress(body)})
            elif path in ACTIONS:
                if path in SLOW and not slots.acquire(timeout=30):
                    raise Bad("The compiler is busy. Try again in a moment.")
                try:
                    self.reply(200, ACTIONS[path](body))
                finally:
                    if path in SLOW:
                        slots.release()
            else:
                self.reply(404, {"error": "Not found."})
        except Bad as ex:
            self.reply(400, {"error": str(ex)})
        except Exception:
            traceback.print_exc()
            self.reply(500, {"error": f"Something went wrong in the server. The details are in its Terminal window, or in ~/Library/Logs/{LOG.name}."})


class Server(ThreadingHTTPServer):
    daemon_threads = True
    request_queue_size = 128        # a browser opens many connections at once; the default of 5 drops some


def already_running(port):
    try:
        with urllib.request.urlopen(f"http://127.0.0.1:{port}/api/ping", timeout=1) as r:
            return json.loads(r.read()).get("app") == APP
    except (OSError, ValueError):
        return False


def autostart(on):
    """Ask macOS (launchd) to keep the server running, or to stop doing that."""
    if sys.platform != "darwin":
        sys.exit("Starting by itself only works on a Mac.")
    me = f"gui/{os.getuid()}"

    def launchctl(*args):
        return subprocess.run(["launchctl", *args], capture_output=True, text=True)

    launchctl("bootout", f"{me}/{LABEL}")
    for _ in range(50):                                  # it takes a moment to stop
        if launchctl("print", f"{me}/{LABEL}").returncode:
            break
        time.sleep(0.1)
    if not on:
        if AGENT.exists():
            AGENT.unlink()
        print("Off. The site now runs only when you start it.")
        return
    # Apple's own Python comes with the compiler and does not move when another Python is updated.
    apple = "/usr/bin/python3"
    works = os.path.exists(apple) and not subprocess.run([apple, "--version"], capture_output=True).returncode
    script = str(HERE / "server.py")
    AGENT.parent.mkdir(parents=True, exist_ok=True)
    LOG.parent.mkdir(parents=True, exist_ok=True)
    AGENT.write_bytes(plistlib.dumps({
        "Label": LABEL,
        "ProgramArguments": [apple if works else sys.executable, script, "--service"],
        "WorkingDirectory": str(HERE),
        "RunAtLoad": True,
        "KeepAlive": {"PathState": {script: True}},      # give up if this folder is moved or deleted
        "ProcessType": "Interactive",                    # compile at full speed
        "StandardOutPath": str(LOG), "StandardErrorPath": str(LOG),
    }))
    by_hand = already_running(PORT)
    r = launchctl("bootstrap", me, str(AGENT))
    if r.returncode:
        AGENT.unlink()
        sys.exit(f"macOS did not accept it: {(r.stderr or r.stdout).strip()}")
    url = f"http://127.0.0.1:{PORT}/"
    if by_hand:
        print(f"On. It takes over at {url} when you close the window that is running the site now.")
        return
    for _ in range(100):
        if already_running(PORT):
            print(f"On. The site is always at {url} now, also after a restart.\n"
                  "To turn this off:  python3 server.py --autostart off")
            return
        time.sleep(0.2)
    launchctl("bootout", f"{me}/{LABEL}")
    AGENT.unlink()
    sys.exit(f"The server did not start in the background, so this is off again. Look in {LOG}.\n"
             "macOS may be blocking this folder: move it out of Desktop, Documents or Downloads and try again.")


def main():
    ap = argparse.ArgumentParser(description="CS 124 study site")
    ap.add_argument("--port", type=int, default=PORT)
    ap.add_argument("--open", action="store_true", help="open the site in your browser")
    ap.add_argument("--autostart", choices=["on", "off"], help="start by itself when you log in, and keep running")
    ap.add_argument("--service", action="store_true", help=argparse.SUPPRESS)      # how macOS starts it
    a = ap.parse_args()
    if a.autostart:
        autostart(a.autostart == "on")
        return
    if already_running(a.port) and not a.service:
        print(f"The site is already running at http://127.0.0.1:{a.port}/")
        if a.open:
            webbrowser.open(f"http://127.0.0.1:{a.port}/")
        return
    server = None
    while a.service and server is None:                  # always the same address: wait until it is free
        try:
            port = a.port
            server = Server(("127.0.0.1", port), Handler)
        except OSError:
            time.sleep(3)
    for port in range(a.port, a.port + 20) if server is None else ():
        try:
            server = Server(("127.0.0.1", port), Handler)
            break
        except OSError:
            continue
    if server is None:
        sys.exit("No free port was found.")
    for name in ("127.0.0.1", "localhost"):
        hosts.add(f"{name}:{port}")
        origins.add(f"http://{name}:{port}")
    url = f"http://127.0.0.1:{port}/"
    print(f"CS 124 study site:  {url}")
    print(f"Compiler:  {VERSION}" if runner.JDK else f"No Java compiler: {VERSION}. {runner.NO_JDK}")
    if not a.service:
        print("Keep this window open while you study. Close it, or press Control-C, to stop.")
        if sys.platform == "darwin" and not AGENT.exists():
            print("To have the site start by itself instead:  python3 server.py --autostart on")
    sys.stdout.flush()
    if a.open:
        webbrowser.open(url)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopped.")
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
