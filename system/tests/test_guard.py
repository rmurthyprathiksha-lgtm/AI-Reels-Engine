"""Tries to push fake keys and private files past the upload lock, into a throwaway repo.   python tests/test_guard.py"""
import os, random, shutil, string, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
S = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); T = tempfile.mkdtemp(); W, B = f"{T}/w", f"{T}/b.git"; random.seed(7); R = lambda n: "".join(random.choice(string.ascii_letters + string.digits) for _ in range(n)); bad = 0
def git(*a, ok=True, at=None): r = subprocess.run(["git", "-C", at or W, "-c", "user.name=t", "-c", "user.email=t@localhost", *a], capture_output=True, text=True, encoding="utf-8"); assert r.returncode == 0 or not ok, r.stderr; return r
subprocess.run(["git", "init", "-q", "-b", "main", W], check=True); subprocess.run(["git", "init", "-q", "--bare", B], check=True); os.makedirs(f"{W}/system"); shutil.copy(f"{S}/guard.py", f"{W}/system"); own = R(24)
open(f"{W}/.gitignore", "w").write("system/secrets.env\nsystem/private_words.txt\n"); open(f"{W}/system/secrets.env", "w").write(f"IG_USER_ID=17840000012345\nACCESS_TOKEN={own}\n"); open(f"{W}/system/private_words.txt", "w").write("Jane Example\n")
h = f"{W}/.git/hooks/pre-push"; os.makedirs(os.path.dirname(h), exist_ok=True); open(h, "w", newline="\n").write(f'#!/bin/sh\nexec "{sys.executable.replace(os.sep, "/")}" system/guard.py --hook\n'); os.chmod(h, 0o755); git("remote", "add", "origin", B); git("add", "-A"); git("commit", "-qm", "start"); first = git("push", "-q", "origin", "main", ok=False)
def check(ok, what): global bad; print("ok  " if ok else "FAIL", what); bad += not ok
check(first.returncode == 0, "lets clean work through")
todo = []
def attempt(*a, **k): todo.append((a, k))
def tries(job):
    """Every case gets its own copy of the repo, so four can run side by side."""
    i, (a, k) = job; w, b = f"{T}/w{i}", f"{T}/b{i}.git"; shutil.copytree(W, w); shutil.copytree(B, b); g = lambda *x, **y: git(*x, at=w, **y); g("remote", "set-url", "origin", b); return one(w, g, *a, **k)
def one(w, git, what, name, text, msg="x", later_removed=False):
    p = f"{w}/{name}"; os.makedirs(os.path.dirname(p), exist_ok=True); open(p, "w", encoding="utf-8").write(text); git("add", "-f", name); git("commit", "-qm", msg)
    if later_removed: git("rm", "-q", name); git("commit", "-qm", "remove it")
    r = git("push", "-q", "origin", "main", ok=False); return r.returncode != 0 and "UPLOAD BLOCKED" in r.stderr, "blocks " + what
attempt("an Instagram access token", "a.py", "t = 'EAA" + R(80) + "'"); attempt("a GitHub token", "a.md", "ghp_" + R(36)); attempt("a Google app secret", "g.py", "x = 'GOC" + "SPX-" + R(28) + "'"); attempt("a YouTube key", "y.md", "1/" + "/0" + R(60)); attempt("the YouTube key file", "system/youtube.env", "A=1"); attempt("an AI service key", "a.js", "sk-" + R(40)); attempt("an app secret in a settings line", "a.txt", "APP_SECRET=" + "0123456789abcdef" * 2)
attempt("your exact saved key, even in a normal sentence", "notes.md", f"the thing is {own} ok"); attempt("your account number", "n.md", "id 17840000012345"); attempt("an unknown key type", "x.txt", "value " + R(48)); attempt("a private word", "p.md", "made by jane example"); attempt("a private word in a commit message", "q.md", "fine", msg="for Jane Example")
attempt("a new style Google AI key", "g.md", "AQ" + ".Ab" + R(44)); attempt("the key file itself, even when forced", "system/secrets.env", "A=1"); attempt("the settings file", "system/config.json", "{}"); attempt("a voice recording", "voice/me.m4a", "x"); attempt("a key that was added and then deleted", "old.txt", "EAA" + R(60), later_removed=True)
with ThreadPoolExecutor(4) as ex: [check(*r) for r in ex.map(tries, enumerate(todo))]
shutil.rmtree(T, ignore_errors=True); print("SOME FAILED" if bad else "all passed"); sys.exit(bool(bad))
