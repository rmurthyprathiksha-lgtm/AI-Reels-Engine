"""Upload lock: refuses a push that contains a key, a private file or a private word. Git runs it before every push.
  python system/guard.py            check everything already saved in git
Private words, one per line, live in system/private_words.txt, which is never uploaded."""
import math, os, re, subprocess, sys
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); Z = "0" * 40
KEYS = {"Meta token": r"EAA[A-Za-z0-9]{30,}|IG(QV|AA)[A-Za-z0-9_-]{30,}", "GitHub token": r"gh[pousr]_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{30,}", "AI service key": r"sk-[A-Za-z0-9_-]{20,}|hf_[A-Za-z0-9]{30,}", "Google key": r"AIza[A-Za-z0-9_-]{30,}|\bAQ\.[A-Za-z0-9_-]{30,}|GOCSPX-[A-Za-z0-9_-]{20,}|ya29\.[A-Za-z0-9_-]{30,}|1//0[A-Za-z0-9_-]{30,}", "AWS key": r"\bA(KIA|SIA)[A-Z0-9]{16}\b", "Slack token": r"xox[abprs]-[A-Za-z0-9-]{10,}", "private key": r"-----BEGIN [A-Z ]*PRIVATE KEY", "login inside a link": r"https?://[^\s/:@\"'{}]+:[^\s/@\"'{}]+@", "written out secret": r"(?i)(secret|token|password|passwd|api_?key)[\"']?\s*[:=]\s*[\"']?(?=[A-Za-z0-9_\-]*\d)[A-Za-z0-9_\-]{20,}"}
FILES = re.compile(r"(^|/)(secrets?\.env|[^/]*\.env|config\.json|PRIVATE\.md|private_words\.txt|ledger\.jsonl|stats\.jsonl|inbox\.json|replies\.json|reach_posts\.json|drafts\.json|id_rsa[^/]*|[^/]*\.(pem|key|pfx|p12|m4a|mp3|wav|mp4|mov))$", re.I); OK = re.compile(r"^engine/(models|node_modules)/.*config\.json$")
def git(*a, inp=None): return subprocess.run(["git", "-C", R, *a], input=inp, capture_output=True, check=True).stdout
def blobs(ids):
    """All file contents in one go, which is much faster than asking git once per file."""
    raw, out, i = git("cat-file", "--batch", inp="".join(f"{b}\n" for b in ids).encode()), {}, 0
    while i < len(raw):
        j = raw.index(b"\n", i); b, _, n = raw[i:j].split(); out[b.decode()] = raw[j + 1:j + 1 + int(n)]; i = j + 2 + int(n)
    return out
def own():
    """The real key values and private words on this PC, so an exact copy is caught whatever it looks like."""
    out = {}
    for n, what in (("secrets.env", "a value from secrets.env"), ("youtube.env", "a value from youtube.env"), ("private_words.txt", "a private word")):
        p = f"{R}/system/{n}"
        if os.path.exists(p):
            for l in open(p, encoding="utf-8-sig"):
                v = (l.split("=", 1)[1] if n.endswith(".env") and "=" in l else l).strip().strip('"')
                if len(v) >= 4 and not l.startswith("#"): out[v.lower()] = what
    return out
def odd(s): return -sum(s.count(c) / len(s) * math.log2(s.count(c) / len(s)) for c in set(s))
def check(commits):
    bad, words, seen, todo = [], own(), set(), []
    for c in commits:
        msg = git("show", "-s", "--format=%an %ae %cn %ce %B", c).decode("utf-8", "replace"); todo.append((f"commit {c[:7]} message", msg))
        for row in git("ls-tree", "-r", "-z", c).split(b"\0"):
            if not row: continue
            meta, name = row.split(b"\t", 1); name = name.decode("utf-8", "replace"); blob = meta.split()[2].decode()
            if (blob, name) in seen: continue
            seen.add((blob, name))
            if FILES.search(name) and not OK.search(name): bad.append(f"{name}: private file")
    data = blobs({b for b, _ in seen}); todo += [(n, n + "\n" + data[b].decode("utf-8", "replace")) for b, n in seen]
    for name, t in todo:
        low = t.lower()
        for k, p in KEYS.items():
            if re.search(p, t): bad.append(f"{name}: looks like a {k}")
        for v, what in words.items():
            if v in low: bad.append(f"{name}: contains {what}")
        if not name.endswith(("package-lock.json", "get_models.py")):
            for m in re.findall(r"(?<![A-Za-z0-9_/.+-])[A-Za-z0-9_+-]{32,}(?![A-Za-z0-9_/.+-])", t):
                if odd(m) > 4 and re.search(r"\d", m) and re.search("[a-z]", m) and re.search("[A-Z]", m): bad.append(f"{name}: long random text, may be a key")
    return sorted(set(bad))
if __name__ == "__main__":
    if "--hook" in sys.argv:
        commits = []
        for l in sys.stdin.read().splitlines():
            _, new, _, old = l.split()
            if new != Z: commits += git("rev-list", new, *([] if old == Z else [f"^{old}"])).decode().split()
    else: commits = git("rev-list", "--all").decode().split()
    bad = check(commits)
    if bad: print("UPLOAD BLOCKED. Remove these first:\n  " + "\n  ".join(bad), file=sys.stderr); sys.exit(1)
    print(f"upload check: {len(commits)} commits clean")
