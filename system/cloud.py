"""The cloud side, run by .github/workflows/reel.yml on GitHub's computers. The owner's PC is not needed.
  python cloud.py pick          has today's story written, or takes a backup late in the day   -> engine/stories/ID
  python cloud.py trial         writes a real story under the name trial-..., which "send" always refuses
  python cloud.py send ID       put it on YouTube, to go public at the time in the timetable
  python cloud.py keep ID DIR   save what was posted, so it is never posted or covered again
The YouTube key exists only in the step "send", which runs nothing but our own code from main."""
import re, subprocess, sys
from common import *
FILES = ("script.txt", "caption.txt", "facts.json", "film.json", "hooks.txt", "custom.js", "say.json", "review.json"); NEED = FILES[:4] + ("review.json",)
DAY, BACKUP, LAST = r"\d{4}-\d{2}-\d{2}-[a-z0-9-]{1,60}", r"backup-\d{2}-[a-z0-9-]{1,60}", 13  # from 13:00 a backup may take the day
git = lambda *a: subprocess.run(["git", "-C", ROOT, *a], capture_output=True, check=True).stdout
def tell(**k):
    for n, v in k.items():
        print(f"{n}={v}")
        if os.environ.get("GITHUB_OUTPUT"): open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8").write(f"{n}={v}\n")
def done():
    """Everything already posted, by story."""
    import glob; return {os.path.basename(os.path.dirname(p)): load(p) for p in glob.glob(f"{STORIES}/*/posted.json")}
def safe(sid): return bool(re.fullmatch(f"{DAY}|{BACKUP}", sid))
def pick():
    """Is there anything to do? Then have today's story written. If that fails late in the day, use a backup."""
    if paused(): return print("PAUSED"), tell(story="")
    D = done()
    if any(v["day"] == today() for v in D.values()): return print("today's Short is already on YouTube"), tell(story="")
    full = lambda s: s not in D and all(os.path.exists(f"{STORIES}/{s}/{n}") for n in NEED); L = sorted(os.listdir(STORIES)); new = [s for s in L if re.fullmatch(DAY, s) and s.startswith(today()) and full(s)]
    if not new:
        r = subprocess.run([sys.executable, f"{SYS}/writer.py"]).returncode; new = [s for s in sorted(os.listdir(STORIES)) if re.fullmatch(DAY, s) and s.startswith(today()) and full(s)] if r == 0 else []
    if not new and now().hour >= LAST: new = [s for s in L if re.fullmatch(BACKUP, s) and full(s)]; print("no story for today, using a backup" if new else "")
    if not new: print("::warning::no story yet, the next run tries again"); return tell(story="")
    tell(story=new[0])
def trial():
    if paused(): return print("PAUSED"), tell(story="")
    r = subprocess.run([sys.executable, f"{SYS}/writer.py"], env={**os.environ, "STORY_DAY": "trial"}).returncode; L = [s for s in sorted(os.listdir(STORIES)) if s.startswith("trial-") and all(os.path.exists(f"{STORIES}/{s}/{n}") for n in NEED)]
    if r or not L: raise SystemExit("::error::the trial story was not written, see the message above")
    tell(story=L[-1])
def connect():
    import youtube; k = youtube.keys()
    if not k or not k.get("CHANNEL"): raise SystemExit("NOT CONNECTED: the YOUTUBE_ENV secret is missing or incomplete")
    cfg.update(youtube_channel=k["CHANNEL"], youtube_mode="live", mode="practice"); return youtube
def send(sid):
    import publish; yt = connect()
    if not safe(sid) or not publish.ready(sid): raise SystemExit("HOLD: the video did not pass the quality gate")
    if sid not in done(): yt.run(only=sid)
    e = next((e for e in ledger("youtube") if e["story"] == sid), None)
    if not e: raise SystemExit("NOT SENT")
    json.dump({"day": today(), "video": e["video"], "link": e["link"], "publish_at": e.get("publish_at")}, open(f"{STORIES}/{sid}/posted.json", "w", encoding="utf-8"), indent=1); late = []
    for s, v in done().items():  # did the last days' Shorts really become public?
        if v.get("video") and v.get("publish_at") and dt.timedelta(minutes=10) < now() - dt.datetime.fromisoformat(v["publish_at"]) < dt.timedelta(days=3):
            p = (yt.YT().get("videos", part="status", id=v["video"]).get("items") or [{}])[0].get("status", {}).get("privacyStatus"); p == "public" or late.append(f"{s} is {p or 'gone'}")
    if late or any(e["kind"] == "error" for e in ledger()): print("::warning::CHECK IN YOUTUBE STUDIO:", ", ".join(late) or "see the message above")
    print("::notice::ON YOUTUBE", sid, e["link"], "public at", e.get("publish_at") or "once")
def keep(sid, d):
    import shutil; assert safe(sid); S = f"{STORIES}/{sid}"; os.makedirs(S, exist_ok=True)
    for n in FILES + ("posted.json",):
        p = f"{d}/{n}"
        if os.path.isfile(p) and not os.path.islink(p) and os.path.getsize(p) < 200_000: shutil.copyfile(p, f"{S}/{n}")
    git("add", "-f", "--", *[f"engine/stories/{sid}/{n}" for n in FILES + ("posted.json",) if os.path.exists(f"{S}/{n}")])
    if git("diff", "--cached", "--name-only"): git("commit", "-q", "-m", f"Posted {sid}"); git("push", "-q", "origin", "HEAD:main"); print("saved", sid)
if __name__ == "__main__":
    a = sys.argv[1:]
    if len(a) != {"pick": 1, "trial": 1, "send": 2, "keep": 3}.get(a[0] if a else ""): raise SystemExit(__doc__)
    {"pick": pick, "trial": trial, "send": send, "keep": keep}[a[0]](*a[1:])
