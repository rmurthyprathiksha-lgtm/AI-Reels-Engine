"""Puts every reel that went on Instagram on YouTube too, as a Short.   python youtube.py   (practice mode: only says what it would post)
publish.py runs this by itself after each post. Safe to run again: a reel that is already on YouTube is skipped, and an attempt that broke off is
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
def waiting():
    """Reels from the last two days that are on Instagram but not on YouTube. In practice mode, today's practice post."""
    done = {e["story"] for e in ledger("youtube")}; new = lambda e: now() - dt.datetime.fromisoformat(e["at"]) < dt.timedelta(hours=48)
    E = [e["story"] for e in ledger("posted") if new(e)] + ([] if cfg["mode"] == "live" else [e["story"] for e in ledger("practice_post") if e["at"][:10] == today()]); return [s for s in dict.fromkeys(E) if s not in done]
def run():
    import publish
    if not cfg.get("youtube_channel"): return
    if paused(): return print("PAUSED: nothing sent to YouTube")
    todo = waiting(); yt = None
    if todo and cfg["mode"] == "live" and not keys(): return print("YOUTUBE NOT CONNECTED: run connect_youtube.py. Waiting:", ", ".join(todo))
    for sid in todo:
        if not publish.ready(sid): print(f"YouTube: {sid} changed after its quality check, not sent"); continue
        title, text = words(sid)
        if cfg["mode"] != "live": print(f"PRACTICE MODE, not sent to YouTube. Would post as a Short: {title}"); continue
        yt = yt or YT(); tried = [e for e in ledger("youtube_sending") if e["story"] == sid]; vid = yt.find(title, tried[0]["at"]) if tried else None; link = "https://www.youtube.com/shorts/"
        if vid: log("youtube", story=sid, video=vid, link=link + vid, recovered=True); print("YouTube: the last attempt had arrived, now recorded:", link + vid); continue
        body = {"snippet": {"title": title, "description": text, "categoryId": "28", "defaultLanguage": "en"}, "status": {"privacyStatus": "public", "selfDeclaredMadeForKids": False, "containsSyntheticMedia": True}}
        log("youtube_sending", story=sid); v = yt.upload(f"{STORIES}/{sid}/reel.mp4", body); st = v.get("status", {}); log("youtube", story=sid, video=v["id"], link=link + v["id"], privacy=st.get("privacyStatus"), label=st.get("containsSyntheticMedia")); print("ON YOUTUBE", sid, link + v["id"])
        bad = [w for w, x in (("it is not public", st.get("privacyStatus") != "public"), ("the AI label was not confirmed", st.get("containsSyntheticMedia") is not True)) if x]
        if bad: log("error", where="youtube", what=f"{sid}: " + " and ".join(bad)); print("CHECK THIS SHORT IN YOUTUBE STUDIO:", " and ".join(bad))
if __name__ == "__main__":
    try: run()
    except YtError as e: log("error", where="youtube", what=str(e)); print("FAILED:", e); sys.exit(1)
