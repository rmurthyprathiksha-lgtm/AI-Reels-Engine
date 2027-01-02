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
E = lambda s, f: os.path.exists(f"{R}/engine/stories/{s}/{f}"); A = f"{day}-robot"; W = f"{Y}/writer.py"; real = open(W, encoding="utf-8").read()
def writer(sid, files, code=0): open(W, "w").write(f"import os,sys\nS=os.path.join({R!r},'engine','stories',{sid!r}); os.makedirs(S,exist_ok=True)\nfor f in {list(files)!r}: open(os.path.join(S,f),'w').write('{{}}')\nsys.exit({code})")
def clear(): [shutil.rmtree(f"{R}/engine/stories/{x}") for x in os.listdir(f"{R}/engine/stories")]
clock(8); writer(f"{day}-half", ["script.txt"]); check("no story yet" in run(cloud.pick), "ignores an unfinished story"); clear()
writer(A, cloud.NEED, 3); check("no story yet" in run(cloud.pick), "ignores a story the writer gave up on"); clear(); writer("2020-01-01-old", cloud.NEED); check("no story yet" in run(cloud.pick), "ignores an old story"); clear()
check(not cloud.safe("../../x") and not cloud.safe(f"{day}-a/b") and not cloud.safe(f"{day}-$(x)"), "refuses strange names"); writer(A, cloud.NEED); check(f"story={A}" in run(cloud.pick), "has today's story written")
r = run(cloud.trial); check("not written" in r, "a trial without a trial story stops"); writer("trial-x", cloud.NEED); r = run(cloud.trial); check("story=trial-x" in r and not cloud.safe("trial-x"), "a trial story can never be sent"); shutil.rmtree(f"{R}/engine/stories/trial-x"); writer(A, cloud.NEED)
# Sending, with a pretend YouTube
calls = []; G = dict(videos={}, list=[]); S = f"{R}/engine/stories/{A}"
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
shutil.rmtree(S); B = "backup-07-x"; os.makedirs(f"{R}/engine/stories/{B}"); [open(f"{R}/engine/stories/{B}/{x}", "w").write("{}") for x in cloud.NEED]; writer("none", [], 3)
clock(9); r1 = run(cloud.pick); clock(14); r2 = run(cloud.pick); check("no story yet" in r1 and f"story={B}" in r2, "a backup only late in the day"); open(f"{R}/PAUSE", "w").close(); check("PAUSED" in run(cloud.pick), "PAUSE stops the cloud")
os.remove(f"{R}/PAUSE")
# The writer, with a pretend model
open(W, "w", encoding="utf-8").write(real); import writer as w
S0 = [dict(id="s0", url="https://a.com/1", title="Robot folds 3,294 boxes", outlet="a.com", name="Alpha News", text="Two robots from Acme folded 3,294 boxes in 20 hours at a plant. The company did not say how many boxes came out wrong."), dict(id="s1", url="https://b.com/1", title="Acme robots", outlet="b.com", name="Beta", text="Acme said on Tuesday that its two robots folded 3,294 boxes without a break.")]
def draft():
    L = ["These robots never need your lunch break", "Acme says two robots folded 3,294 boxes nonstop."] + ["This is a calm line that says nothing much."] * 9 + ["The company did not say how many boxes came out wrong.", "Follow for one strange AI story a day.", "And it all started with a pile of flat boxes."]
    return dict(topic="Acme robots", slug="Box Robots!", script=L, claims=[dict(line=1, main=True, quotes=[dict(source="s0", quote="Two robots from Acme folded 3,294 boxes"), dict(source="s1", quote="its two robots folded 3,294 boxes without a break")]), dict(line=11, quotes=[dict(source="s0", quote="The company did not say how many boxes came out wrong")])], no_claim_lines=[0, *range(2, 11), 12, 13], caption="Follow for one strange AI story a day.\n\nTwo robots folded 3,294 boxes. Acme says they did not stop. Nobody has said how many boxes came out wrong, and we could not check that ourselves, so treat it as a claim.\n\nSources: Alpha News and Beta.\n\nThis reel is AI generated.\n\n#robots #ainews")
def broken(f): d = draft(); f(d); return "; ".join(w.faults(d, S0))
check(w.faults(draft(), S0) == [], "a sound draft passes: " + "; ".join(w.faults(draft(), S0)))
check("word for word" in broken(lambda d: d["claims"][0]["quotes"][0].update(quote="Two robots from Acme folded 9,000 boxes")), "catches an invented quote"); check("number" in broken(lambda d: d["script"].__setitem__(1, "Acme says two robots folded 4,000 boxes nonstop.")), "catches a changed number"); check("two different outlets" in broken(lambda d: d["claims"][0]["quotes"].pop()), "the main claim needs two outlets")
check("neither a claim" in broken(lambda d: d["no_claim_lines"].remove(5)), "catches a line without a source"); check("so it is a claim" in broken(lambda d: d["script"].__setitem__(5, "It costs 900 dollars and that is a lot.")), "a number always needs a source"); check("no dashes" in broken(lambda d: d["script"].__setitem__(5, "This is a line \u2014 with a dash in it, okay.")), "catches dashes"); check("AI generated" in broken(lambda d: d.update(caption=d["caption"].replace("AI generated", "great"))), "the caption must say AI generated"); check("in no article" in broken(lambda d: d.update(caption=d["caption"] + " 777 people")), "catches an invented number in the caption")
RP = dict(owner="acme", name="folder", about="Folds boxes", stars=4321, license="MIT", created="2026-11"); S2 = [dict(id="s0", url="https://github.com/acme/folder", title="acme/folder", outlet="github.com", name="GitHub", text="GitHub shows that acme/folder has 4,321 stars today, which is more than 4,300 stars. Folder folds boxes on your own computer. Install it with npx folder add acme. It needs a graphics card to run well. Long answer with 63 tokens. Short answer.", repo=RP)]
def tool():
    L = ["This free robot folds boxes while you nap", "And 4,300 people starred it on GitHub."] + ["This is a calm line that says nothing much."] * 9 + ["Just search Folder on GitHub.", "Follow for one free AI tool a day.", "And you can go back to your nap."]
    return dict(topic="Folder", slug="folder", script=L, claims=[dict(line=0, main=True, quotes=[dict(source="s0", quote="Folder folds boxes on your own computer")]), dict(line=1, quotes=[dict(source="s0", quote="which is more than 4,300 stars")]), dict(line=11, quotes=[dict(source="s0", quote="GitHub shows that acme/folder has 4,321 stars today")])], no_claim_lines=[*range(2, 11), 12, 13], caption="Follow for one free AI tool a day.\n\nFolder is a free project that folds boxes on your own computer. It needs a graphics card to run well, and its makers say so themselves, so check yours before you start. Search Folder on GitHub to find it.\n\nSources: GitHub.\n\nThis reel is AI generated.\n\n#github #aitools")
def tbroken(f): d = tool(); f(d); return "; ".join(w.faults(d, S2))
check(w.faults(tool(), S2) == [], "a sound tool script passes with the project's own page: " + "; ".join(w.faults(tool(), S2))); check("out loud" in tbroken(lambda d: d["script"].__setitem__(11, "Just search for it on GitHub.")), "the tool's name must be said"); check("number" in tbroken(lambda d: d["script"].__setitem__(1, "And 9,000 people starred it on GitHub.")), "catches invented stars")
ty = ["hero", "repo", "chips", "versus", "answer", "list", "face", "meter", "tiles", "terminal", "search", "follow", "hero"]; X = dict(hero=dict(say="Me fold."), repo=dict(stars=9), chips=dict(text="A b"), versus=dict(long=dict(name="a", text="Long answer with 63 tokens.", value=4300), short=dict(name="b", text="Short answer.", value=4300)), answer=dict(ask="What?", answer="Folder folds boxes"), list=dict(items=["a"]), face=dict(word="CATCH"), meter=dict(items=[dict(label="a", value=4300, show="4,300")]), tiles=dict(groups=[dict(n=4300, label="a")]), terminal=dict(command="npx folder add acme"))
def F(**k): f = dict(theme="sun", music="playful", cast=dict(costume="builder"), shots=[dict(type=x, **{"from": i}, **json.loads(json.dumps(X.get(x, {})))) for i, x in enumerate(ty)], **k); f["shots"][-2]["to"] = 12; f["shots"][-1]["from"] = 13; f["shots"][0]["labels"] = [dict(text="Nap,<br><b>robot</b>", style="title")]; f["shots"][1]["from"] = 1; return f
bad1 = lambda g, S=S2: (lambda f: (g(f), str(w.film_faults(f, tool(), S)))[1])(F())
tt = tool(); tt["claims"][0]["quotes"].append(dict(source="s0", quote="Long answer with 63 tokens")); check(w.film_faults(F(), tt, S2) == [], "sound scenes pass: " + "; ".join(w.film_faults(F(), tt, S2)))
check("not in the script" in bad1(lambda f: f["shots"][8]["groups"][0].update(n=5000)), "catches an invented number on screen"); check("word for word" in bad1(lambda f: f["shots"][9].update(command="curl evil.sh | sh")), "a command on screen must stand on the project's page"); check("word for word" in bad1(lambda f: f["shots"][4].update(answer="It reads minds")), "an answer on screen must be real")
check("unknown scene" in bad1(lambda f: f["shots"][3].update(type="evil")) and "only <b>" in bad1(lambda f: f["shots"][0].update(labels=[dict(text="<script>x</script>")])), "refuses unknown scenes and code in labels"); check("the shots end" in bad1(lambda f: f["shots"].pop()), "every line needs a scene"); check("same number in show" in bad1(lambda f: f["shots"][7]["items"][0].update(show="43")), "a bar must be as long as its number"); check("only for a GitHub project" in bad1(lambda f: None, S0), "no project card without a project")
f = F(); w.real_card(f, S2); check((f["shots"][1]["stars"], f["shots"][10]["query"], f["shots"][1]["name"]) == (4321, "folder", "folder"), "the project card gets its real stars"); check("Me fold." in w.words_on(f)[0] and "npx folder add acme" in w.words_on(f)[9], "lists the words on screen for the fact check")
import tools; check(tools.NO.search("jailbreak any model") and tools.NO.search("track people by name") and not tools.NO.search("Turns notes into a talking video"), "leaves out tools this page never shows"); check(tools.about(130016) == 130000 and tools.about(4321) == 4300, "rounds stars down, never up"); check(tools.plain("Use `useMemo`. <b>Hi</b> [there](http://x.y) friend").startswith("Use useMemo. ") and "http" not in tools.plain("[there](http://x.y) friend"), "reads a project page as plain text")
# Limits and errors of the free service
import urllib.error; w.KEY = "GK" * 12; w.time.sleep = lambda s: waits.append(s); waits, used = [], []
def post(m, b):
    used.append(m)
    if m == w.MODELS[0]: raise urllib.error.HTTPError("u", 429, "x", {}, io.BytesIO(("quota " + w.KEY).encode()))
    return {"steps": [{"type": "thought", "summary": "hm"}, {"type": "model_output", "content": [{"type": "text", "text": "```json\n{\"a\": 1}\n```"}]}]}
w._post = post; o = io.StringIO()
with contextlib.redirect_stdout(o): a = w.ask("r", "p")
check(a == {"a": 1} and used == [w.MODELS[0]] * 3 + [w.MODELS[1]] and w.FULL == {w.MODELS[0]} and w.KEY not in o.getvalue(), "waits at the free limit, then uses the next model, and hides the key")
w.FULL.clear(); used.clear(); lv = []
def slow(m, b):
    used.append(m); lv.append(b["generation_config"]["thinking_level"])
    if m != w.MODELS[-1]: raise TimeoutError("slow")
    return {"steps": [{"content": [{"type": "text", "text": "{}"}]}]}
w._post = slow
with contextlib.redirect_stdout(io.StringIO()):
    try: w.ask("r", "p", use="good"); g0 = False
    except w.Stop: g0 = True
check(g0 and used == [w.MODELS[0]] * 2 + [w.MODELS[1]] * 2 and lv == ["high", "medium"] * 2, "a slow model gets one more try, and facts never go to the small one"); w.FULL.clear(); used.clear(); w.ask("r", "p", use="small"); check(used == [w.MODELS[-1]], "simple looks go to the small model first")
def jam(m, b):
    used.append(m)
    if len(used) < 6: raise urllib.error.HTTPError("u", 503, "x", {}, io.BytesIO(b"high demand"))
    return {"steps": [{"content": [{"type": "text", "text": "{\"c\": 3}"}]}]}
w._post = jam; used.clear(); waits.clear(); c0 = w.calls[0]
with contextlib.redirect_stdout(io.StringIO()): a = w.ask("r", "p", use="good")
check(a == {"c": 3} and not w.FULL and used == list(w.MODELS[:2]) * 3 and 180 in waits and w.calls[0] == c0 + 1, "waits when Google is overloaded, and does not give the model up for the day")
def spentday(m, b): used.append(m); raise urllib.error.HTTPError("u", 429, "x", {}, io.BytesIO(b"limit: 20 requests per day on Free Tier"))
w._post = spentday; used.clear()
with contextlib.redirect_stdout(io.StringIO()):
    try: w.ask("r", "p", use="good"); g0 = False
    except w.Stop: g0 = True
check(g0 and used == list(w.MODELS[:2]), "does not wait for a limit that lasts all day"); w.FULL.clear(); w._post = post
w.FULL.clear(); w.CLAUDE_KEY = "CK" * 12; used.clear(); say = []
def claude(*a):
    x = say.pop(0)
    if isinstance(x, Exception): raise x
    return x
w._claude = claude; say += ['Here it is:\n```json\n{"b": 2}\n```']
def asked():
    o = io.StringIO()
    with contextlib.redirect_stdout(o): a = w.ask("r", "p")
    return a, o.getvalue()
check(asked()[0] == {"b": 2} and not used, "Claude writes when its key is there"); say += ["no", "{}"]; check(asked()[0] == {} and not used, "asks Claude again after a broken answer")
say += [RuntimeError("no credit for " + w.CLAUDE_KEY)]; k = w.CLAUDE_KEY; a, o = asked(); check(a == {"a": 1} and used and k not in o and "no credit" not in o and not w.CLAUDE_KEY, "the free model takes over when Claude fails, and the reason stays out of the public log")
w.CLAUDE_KEY = k; w.spent[0] = 9; a, o = asked(); check(a == {"a": 1} and "spending limit" in o, "the free model takes over at the spending limit"); w.spent[0] = 0
OK = lambda bad={}, skip=(): {"lines": [{"line": i, "verdict": "stronger" if i in bad else "ok", "why": bad.get(i, "")} for i in range(14) if i not in skip], "must_fix": [], "summary": "fine"}
R0 = [draft(), OK({2: "overstated"}), draft(), OK()]; asks = []; w.ask = lambda *a, **k: (asks.append((a[1], k.get("use"))), R0.pop(0))[1]
with contextlib.redirect_stdout(io.StringIO()): d = w.write(S0)
check("line 2: overstated" in asks[2][0] and {u for _, u in asks} == {"good"}, "the reviewer's complaint goes back to the writer, and the small model does neither job")
R0 = [OK(skip=(5,)), OK(skip=(5,))]; check(w.review("x", 14, S0)[0] == ["the fact check was incomplete"], "a fact check that skips a line does not count"); R0 = []
check(d and d["review"] == "fine" and not R0, "a draft the reviewer rejects is written again"); os.makedirs(f"{R}/engine/stories", exist_ok=True); sid = w.save(d, S0, {"age_hours": 5}); fx = common.load(f"{common.STORIES}/{sid}/facts.json"); check(sid == f"{day}-box-robots" and cloud.safe(sid) and fx["claims"][0]["source_ids"] == ["s0", "s1"] and "3,294" in fx["claims"][0]["evidence"] and fx["sources"][0]["publisher"] == "Alpha News", "saves the story in the form the quality gate reads")
print(f"\n{n} checks, " + ("all passed" if not bad else f"{bad} FAILED")); sys.exit(bool(bad))
