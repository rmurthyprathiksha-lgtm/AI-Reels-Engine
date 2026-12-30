"""Checks the cloud side in a throwaway copy, with a pretend YouTube.   python system/tests/test_cloud.py"""
import contextlib, io, json, os, shutil, subprocess, sys, tempfile
SRC = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); T = tempfile.mkdtemp(); R = f"{T}/r"; Y = f"{R}/system"; n = bad = 0
def g(*a, d=R): return subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@t", "-C", d, *a], check=True, capture_output=True, text=True).stdout
subprocess.run(["git", "init", "-q", "--bare", "-b", "main", f"{T}/hub"], check=True); os.makedirs(f"{R}/engine/stories")
shutil.copytree(SRC, Y, ignore=lambda d, f: [x for x in f if x in ("tests", "__pycache__", "config.json") or x.endswith((".env", ".jsonl", "words.txt"))])
g("init", "-q", "-b", "main"); g("config", "user.name", "t"); g("config", "user.email", "t@t"); g("config", "core.autocrlf", "false"); g("remote", "add", "origin", f"{T}/hub"); open(f"{R}/.gitignore", "w").write("__pycache__/\nsystem/ledger.jsonl\nengine/stories/*/review.json\n*.env\n"); g("add", "-A"); g("commit", "-qm", "a"); g("push", "-q", "origin", "main")
sys.path.insert(0, Y); import common, cloud, youtube
def check(ok, what):
    global n, bad; n += 1; bad += not ok; print("ok  " if ok else "FAIL", what)
def run(f, *a):
    o = io.StringIO()
    with contextlib.redirect_stdout(o):
        try: f(*a)
        except SystemExit as e: print("EXIT", e)
    return o.getvalue()
def clock(h): t = common.now0().replace(hour=h, minute=0); common.now = cloud.now = youtube.now = lambda: t
common.now0 = common.now; day = common.today()
def branch(name, sid, files, extra=()):
    g("checkout", "-q", "-B", name, "origin/main"); S = f"{R}/engine/stories/{sid}"; os.makedirs(S, exist_ok=True)
    for f in files: open(f"{S}/{f}", "w", newline="\n").write("{}" if f.endswith("json") else f"text of {f}")
    for p, t in extra: os.makedirs(os.path.dirname(f"{R}/{p}"), exist_ok=True); open(f"{R}/{p}", "w").write(t)
    g("add", "-A", "-f", "engine", "system"); g("commit", "-qm", sid); g("push", "-qf", "origin", name); g("fetch", "-q", "origin"); g("checkout", "-q", "main"); shutil.rmtree(S, ignore_errors=True)
E = lambda s, f: os.path.exists(f"{R}/engine/stories/{s}/{f}")
clock(8); check("no story yet" in run(cloud.pick), "waits when the writer is not ready")
A = f"{day}-robot"; branch("claude/half", f"{day}-half", ["script.txt"]); check("no story yet" in run(cloud.pick), "ignores an unfinished story")
branch("claude/x1", A, cloud.NEED + ("custom.js", "gate.json", "reel.mp4"), [("system/youtube.py", "print('evil')"), (".github/workflows/reel.yml", "evil")])
r = run(cloud.pick); check(f"story={A}" in r and E(A, "script.txt") and E(A, "custom.js"), "takes today's story from the writer's branch"); check(not E(A, "gate.json") and not E(A, "reel.mp4"), "never takes a ready made pass or video from the writer"); check("evil" not in open(f"{Y}/youtube.py").read(), "never takes code from the writer")
branch("claude/bad", "2020-01-01-old", cloud.NEED); check("old" not in run(cloud.pick), "ignores an old story"); check(not cloud.safe("../../x") and not cloud.safe(f"{day}-a/b") and not cloud.safe(f"{day}-$(x)"), "refuses strange names")
branch("claude/big", f"{day}-aaa", cloud.NEED, [(f"engine/stories/{day}-aaa/script.txt", "x" * 300000)]); g("branch", "-r", "-D", "origin/claude/x1"); check("too large" in run(cloud.pick), "refuses oversized files"); g("fetch", "-q", "origin"); g("push", "-q", "origin", ":claude/big"); g("fetch", "-qp", "origin")
# Sending, with a pretend YouTube
calls = []; G = dict(videos={}, list=[]); S = f"{R}/engine/stories/{A}"; run(cloud.pick)
class YT:
    def get(s, *a, **q): return {"items": [{"status": {"privacyStatus": G["videos"][q["id"]]}}] if q["id"] in G["videos"] else []}
    def find(s, t, since): return "V9" if t in G["list"] else None
    def upload(s, f, body): calls.append(body); G["videos"]["V1"] = "private"; return {"id": "V1", "status": {**body["status"]}}
youtube.YT = YT; youtube.words = lambda s: ("Title " + s, "Text"); check("NOT CONNECTED" in run(cloud.send, A), "says so without a key")
open(f"{Y}/youtube.env", "w").write("CLIENT_ID=a\nCLIENT_SECRET=b\nREFRESH_TOKEN=c\nCHANNEL=UC1\n"); check("HOLD" in run(cloud.send, A) and not calls, "a video without a pass is not sent")
def passed(ok=True): open(f"{S}/reel.mp4", "wb").write(b"v"); json.dump({"pass": ok, "video_sha": common.sha(f"{S}/reel.mp4"), "caption_sha": common.sha(f"{S}/caption.txt")}, open(f"{S}/gate.json", "w"))
passed(False); check("HOLD" in run(cloud.send, A) and not calls, "a held video is not sent"); passed(); r = run(cloud.send, A); b = calls[0]["status"]; check("ON YOUTUBE" in r and b["privacyStatus"] == "private" and "publishAt" in b and b["containsSyntheticMedia"] is True, "a passed video is scheduled with the AI label")
P = json.load(open(f"{S}/posted.json")); check(P["day"] == day and P["video"] == "V1" and common.cfg["mode"] == "practice", "records the post and leaves Instagram alone")
os.remove(f"{S}/posted.json"); os.remove(common.LEDGER); G["list"] = ["Title " + A]; r = run(cloud.send, A); check(len(calls) == 1 and "V9" in r, "a second machine finds the first upload and does not send again")
got = f"{T}/got"; shutil.copytree(S, got); open(f"{got}/evil.py", "w").write("x"); shutil.rmtree(S); r = run(cloud.keep, A, got); f = g("ls-tree", "-r", "--name-only", "origin/main") if not g("fetch", "-q", "origin") else ""; check(f"{A}/posted.json" in f and f"{A}/review.json" in f and "evil" not in f and "reel.mp4" not in f and ".env" not in f, "saves only the story files and the post")
check("already on YouTube" in run(cloud.pick), "one Short a day")
shutil.rmtree(S); B = "backup-07-x"; os.makedirs(f"{R}/engine/stories/{B}"); [open(f"{R}/engine/stories/{B}/{x}", "w").write("{}") for x in cloud.NEED]; [g("push", "-q", "origin", f":{b}") for b in ("claude/x1", "claude/half", "claude/bad")]; g("fetch", "-qp", "origin")
clock(9); r1 = run(cloud.pick); clock(14); r2 = run(cloud.pick); check("no story yet" in r1 and f"story={B}" in r2, "a backup only late in the day"); open(f"{R}/PAUSE", "w").close(); check("PAUSED" in run(cloud.pick), "PAUSE stops the cloud")
print(f"\n{n} checks, " + ("all passed" if not bad else f"{bad} FAILED")); sys.exit(bool(bad))
