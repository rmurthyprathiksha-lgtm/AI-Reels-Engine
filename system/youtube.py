"""Puts each day's reel on YouTube as a Short.   python youtube.py
As soon as the reel has passed its quality check it is uploaded, and YouTube publishes it at the time in youtube_times in config.json, so this PC may be off
by then. Runs from its own job during the day and again after each Instagram post. youtube_mode decides between live and practice. Safe to run again: a reel that is already on YouTube is skipped, and an attempt that broke off is
looked up on the channel before anything is sent twice. Keys are read from youtube.env, made by connect_youtube.py, and never printed."""
import json, os, urllib.error, urllib.parse, urllib.request
from common import *
API, UP = "https://www.googleapis.com/youtube/v3", "https://www.googleapis.com/upload/youtube/v3/videos?uploadType=resumable&part=snippet,status"
class YtError(Exception): pass
def keys():
    p = f"{SYS}/youtube.env"
    if not os.path.exists(p): return None
    d = {k.strip(): v.strip() for k, v in (l.split("=", 1) for l in open(p, encoding="utf-8-sig") if "=" in l and not l.startswith("#"))}
    return d if all(d.get(k) for k in ("CLIENT_ID", "CLIENT_SECRET", "REFRESH_TOKEN")) else None
def scrub(s):
    for v in (keys() or {}).values(): s = s.replace(v, "[hidden]") if len(v) > 8 else s
    return s
def _go(req, timeout=60):
    """One request to Google. Gives back the answer and its headers."""
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r: return json.loads(r.read() or b"{}"), r.headers
    except urllib.error.HTTPError as e:
        b = e.read().decode("utf-8", "replace")
        try: x = json.loads(b); x = x.get("error_description") or x["error"].get("message") if isinstance(x.get("error"), dict) else f"{x.get('error')}: {x.get('error_description')}"
        except Exception: x = b[:200]
        if "invalid_grant" in b: x = "the connection has expired or was removed. Run connect_youtube.py again"
        raise YtError(scrub(f"YouTube said {e.code}: {x}")[:300]) from None
class YT:
    def __init__(s):
        k = keys()
        if not k: raise YtError("NOT CONNECTED: run connect_youtube.py first")
        s.t = _go(urllib.request.Request("https://oauth2.googleapis.com/token", data=urllib.parse.urlencode(dict(client_id=k["CLIENT_ID"], client_secret=k["CLIENT_SECRET"], refresh_token=k["REFRESH_TOKEN"], grant_type="refresh_token")).encode()))[0]["access_token"]
        c = (s.get("channels", part="id,contentDetails", mine="true").get("items") or [{}])[0]  # ask YouTube itself which channel this is
        if c.get("id") != cfg["youtube_channel"]: raise YtError("WRONG CHANNEL: the connection is for another YouTube channel than the one in config.json. Nothing was sent")
        s.uploads = c["contentDetails"]["relatedPlaylists"]["uploads"]
    def get(s, path, **q): return _go(urllib.request.Request(f"{API}/{path}?{urllib.parse.urlencode(q)}", headers={"Authorization": f"Bearer {s.t}"}))[0]
    def find(s, title, since):
        """A video with this title uploaded after an attempt started: that attempt did arrive."""
        t = dt.datetime.fromisoformat(since)
        return next((i["snippet"]["resourceId"]["videoId"] for i in s.get("playlistItems", part="snippet", playlistId=s.uploads, maxResults=20).get("items", []) if i["snippet"]["title"] == title and dt.datetime.fromisoformat(i["snippet"]["publishedAt"].replace("Z", "+00:00")) >= t - dt.timedelta(minutes=5)), None)
    def upload(s, file, body):
        n, h = str(os.path.getsize(file)), {"Authorization": f"Bearer {s.t}"}
        _, r = _go(urllib.request.Request(UP, data=json.dumps(body).encode(), headers={**h, "Content-Type": "application/json; charset=UTF-8", "X-Upload-Content-Length": n, "X-Upload-Content-Type": "video/mp4"}))
        with open(file, "rb") as f: return _go(urllib.request.Request(r["Location"], data=f, method="PUT", headers={**h, "Content-Length": n, "Content-Type": "video/mp4"}), timeout=900)[0]
def words(sid):
    """Title and description, from the caption that already passed the fact review. YouTube does not allow < or >."""
    import reach; k = reach.kit(sid); f = lambda t: t.replace("<", "").replace(">", ""); return f(k["YouTube Shorts title"]), f(k["YouTube Shorts description"])
live = lambda: cfg.get("youtube_mode", cfg["mode"]) == "live"
def slot():
    """Today's YouTube time from the timetable in config.json, or None to post right after Instagram."""
    T = cfg.get("youtube_times")
    if not T: return None
    h, m = T[("mon", "tue", "wed", "thu", "fri", "sat", "sun")[now().weekday()]].split(":"); return now().replace(hour=int(h), minute=int(m), second=0, microsecond=0, tzinfo=None).astimezone()
def waiting():
    """What still has to go on YouTube: today's reel as soon as it has passed its check, and anything that went on Instagram in the last two days."""
    import glob, publish
    Y = ledger("youtube"); done = {e["story"] for e in Y}; new = lambda e: now() - dt.datetime.fromisoformat(e["at"]) < dt.timedelta(hours=48); E = [e["story"] for e in ledger("posted") if new(e)]
    if slot():
        ids = lambda p: [os.path.basename(d) for d in sorted(glob.glob(f"{STORIES}/{p}")) if publish.ready(os.path.basename(d))]; E += ids(today() + "*")[:1]
        # A backup is only used once today's time has passed, nothing else is up today, and Instagram is not the one choosing it.
        if not E and cfg["mode"] != "live" and now() >= slot() and not publish.late() and not any((e.get("publish_at") or e["at"])[:10] == today() for e in Y): E += [b for b in ids("backup-*") if b not in done][:1]
    elif not live(): E += [e["story"] for e in ledger("practice_post") if e["at"][:10] == today()]
    return [s for s in dict.fromkeys(E) if s not in done]
def check(yt):
    """Looks whether each scheduled Short really became public, once its time has passed."""
    seen = {e["video"] for e in ledger("youtube_ok")}
    for e in ledger("youtube"):
        if not e.get("publish_at") or e["video"] in seen or now() < dt.datetime.fromisoformat(e["publish_at"]) + dt.timedelta(minutes=10): continue
        v = (yt.get("videos", part="status", id=e["video"]).get("items") or [{}])[0].get("status", {}).get("privacyStatus"); log("youtube_ok", video=e["video"], story=e["story"], privacy=v or "gone")
        if v == "public": print("NOW PUBLIC ON YOUTUBE", e["story"], e["link"])
        else: log("error", where="youtube", what=f"{e['story']}: scheduled Short is {v or 'gone'}"); print("CHECK THIS SHORT IN YOUTUBE STUDIO: it should be public but is", v or "gone")
def run(only=None):
    """Sends what is waiting, or only this one story (the cloud, which has no records of its own and so always looks on the channel first)."""
    import publish
    if not cfg.get("youtube_channel"): return
    if paused():
        for e in ledger("youtube"):
            if e.get("publish_at") and dt.datetime.fromisoformat(e["publish_at"]) > now(): print("STILL SCHEDULED: YouTube itself publishes", e["story"], "at", e["publish_at"][:16], "unless the owner deletes it in YouTube Studio")
        return print("PAUSED: nothing sent to YouTube")
    todo = [only] if only else waiting(); yt = None
    if live() and not keys(): return print("YOUTUBE NOT CONNECTED: run connect_youtube.py. Waiting:", ", ".join(todo)) if todo else None
    if live() and any(e.get("publish_at") for e in ledger("youtube")): yt = YT(); check(yt)
    if not todo: return print("YouTube: nothing new to send")
    for sid in todo:
        if not publish.ready(sid): print(f"YouTube: {sid} changed after its quality check, not sent"); continue
        title, text = words(sid); at = slot(); at = at if at and at - now() > dt.timedelta(minutes=20) and sid not in {e["story"] for e in ledger("posted")} else None  # too close, or already on Instagram: publish now
        when = f"at {at:%H:%M}" if at else "right away"
        if not live(): print(f"PRACTICE MODE, not sent to YouTube. Would post as a Short {when}: {title}"); continue
        yt = yt or YT(); tried = [e for e in ledger("youtube_sending") if e["story"] == sid]; vid = yt.find(title, tried[0]["at"] if tried else (now() - dt.timedelta(days=3)).isoformat()) if tried or only else None; link = "https://www.youtube.com/shorts/"
        if vid: log("youtube", story=sid, video=vid, link=link + vid, recovered=True, publish_at=(tried or [{}])[-1].get("publish_at")); print("YouTube: the last attempt had arrived, now recorded:", link + vid); continue
        body = {"snippet": {"title": title, "description": text, "categoryId": "28", "defaultLanguage": "en"}, "status": {"privacyStatus": "private" if at else "public", "selfDeclaredMadeForKids": False, "containsSyntheticMedia": True}}; pub = at and at.isoformat()
        if at: body["status"]["publishAt"] = at.astimezone(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")  # YouTube publishes it by itself, even if this PC is off
        log("youtube_sending", story=sid, publish_at=pub); v = yt.upload(f"{STORIES}/{sid}/reel.mp4", body); st = v.get("status", {}); log("youtube", story=sid, video=v["id"], link=link + v["id"], privacy=st.get("privacyStatus"), label=st.get("containsSyntheticMedia"), publish_at=pub); print("SCHEDULED ON YOUTUBE" if at else "ON YOUTUBE", sid, when, link + v["id"])
        bad = [w for w, x in (("it is not public", not at and st.get("privacyStatus") != "public"), ("the posting time was not confirmed", at and not st.get("publishAt")), ("the AI label was not confirmed", st.get("containsSyntheticMedia") is not True)) if x]
        if bad: log("error", where="youtube", what=f"{sid}: " + " and ".join(bad)); print("CHECK THIS SHORT IN YOUTUBE STUDIO:", " and ".join(bad))
if __name__ == "__main__":
    if sys.argv[1:]: sys.exit("Nothing sent. This script takes no options: run on its own, it posts for real when youtube_mode is live.")
    try: run()
    except YtError as e: log("error", where="youtube", what=str(e)); print("FAILED:", e); sys.exit(1)
