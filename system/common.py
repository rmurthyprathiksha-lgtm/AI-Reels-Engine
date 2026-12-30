"""Shared paths, ledger and the pause switch."""
import datetime as dt, hashlib, json, os, sys
SYS = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(SYS); STORIES = f"{ROOT}/engine/stories"; LEDGER = f"{SYS}/ledger.jsonl"
for s in (sys.stdout, sys.stderr): s.reconfigure(encoding="utf-8", errors="replace")
CONF = next(p for p in (f"{SYS}/config.json", f"{SYS}/config.example.json") if os.path.exists(p)); cfg = json.load(open(CONF, encoding="utf-8")); now = lambda: dt.datetime.now().astimezone(); today = lambda: now().date().isoformat()
paused = lambda: any(os.path.exists(f"{ROOT}/{n}") for n in ("PAUSE", "PAUSE.txt", "pause", "pause.txt"))
def ledger(kind=None): return [e for e in (json.loads(l) for l in open(LEDGER, encoding="utf-8") if l.strip()) if kind in (None, e["kind"])] if os.path.exists(LEDGER) else []
def log(kind, **k):
    e = {"kind": kind, "at": now().isoformat(timespec="seconds"), **k}
    with open(LEDGER, "a", encoding="utf-8") as f: f.write(json.dumps(e, ensure_ascii=False) + "\n"); f.flush(); os.fsync(f.fileno())
    return e
def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""): h.update(b)
    return h.hexdigest()
def load(p, d=None): return json.load(open(p, encoding="utf-8")) if os.path.exists(p) else d
