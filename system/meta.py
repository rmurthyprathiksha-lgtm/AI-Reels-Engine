"""Thin client for Meta's official Instagram API (Facebook Login path). Keys are read from secrets.env and never printed."""
import http.client, json, os, re, time, urllib.error, urllib.parse, urllib.request
from common import *
class ApiError(Exception):
    def __init__(s, code, body): s.code, s.body = code, body; e = body.get("error", {}) if isinstance(body, dict) else {}; super().__init__(f"Instagram API said {code}: {scrub(str(e.get('message') or body))[:300]} (code {e.get('code')}, sub {e.get('error_subcode')})")
def secrets():
    p = f"{SYS}/secrets.env"
    if not os.path.exists(p): return None
    d = dict(l.strip().split("=", 1) for l in open(p, encoding="utf-8-sig") if "=" in l and not l.lstrip().startswith("#")); d = {k.strip(): v.strip().strip('"') for k, v in d.items()}
    return d if d.get("ACCESS_TOKEN") and d.get("IG_USER_ID") else None
def scrub(s):
    k = secrets() or {}
    for v in k.values(): s = s.replace(v, "[hidden]") if len(v) > 20 else s
    return re.sub(r"access_token=[^&\s\"']+", "access_token=[hidden]", s)
def _go(req, timeout=60):
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r: return json.loads(r.read() or b"{}")
    except urllib.error.HTTPError as e:
        b = e.read()
        try: b = json.loads(b)
        except Exception: b = {"error": {"message": b[:200].decode("utf-8", "replace")}}
        raise ApiError(e.code, b) from None
def posts(ig):
    """Every reel this system posted. One posted by hand has a link but no id, so its id is looked up from the link."""
    P = ledger("posted"); hand = [e for e in P if not e.get("media") and e.get("link")]
    if hand:
        code = lambda u: (u or "").rstrip("/").rsplit("/", 1)[-1]; ids = {code(m.get("permalink")): m["id"] for m in ig.get(f"{ig.me}/media", fields="id,permalink", limit=100).get("data", [])}
        for e in hand: e["media"] = ids.get(code(e["link"]))
    return [e for e in P if e.get("media")]
class IG:
    def __init__(s):
        k = secrets()
        if not k: raise SystemExit("NOT CONNECTED: run connect.py first")
        s.t, s.me = k["ACCESS_TOKEN"], k["IG_USER_ID"]; s.base = f"https://graph.facebook.com/{cfg['graph_version']}"
        u = s.get(s.me, fields="username").get("username")  # ask Instagram itself, not the saved file
        if u != cfg["ig_username"]: raise SystemExit(f"WRONG ACCOUNT: connected to @{u}, but this system may only use @{cfg['ig_username']}. Nothing was sent.")
    def get(s, path, **q): return _go(urllib.request.Request(f"{s.base}/{path}?{urllib.parse.urlencode(q)}", headers={"Authorization": f"Bearer {s.t}"}))
    def post(s, path, **d): return _go(urllib.request.Request(f"{s.base}/{path}", data=json.dumps(d).encode(), headers={"Authorization": f"Bearer {s.t}", "Content-Type": "application/json"}))
    def comments(s, media, pages=6):
        """All comments on one reel, newest pages first, up to 300."""
        after = {}
        for _ in range(pages):
            r = s.get(f"{media}/comments", fields="id,text,timestamp,username,like_count,replies{username}", limit=50, **after); yield from r.get("data", []); c = r.get("paging", {}).get("cursors", {}).get("after")
            if not c or len(r.get("data", [])) < 50: return
            after = {"after": c}
    def dm(s, comment, text):
        """The one private message Meta allows per comment. Its two guides name different addresses, so the second is tried only if the first does not exist."""
        b = dict(recipient={"comment_id": comment}, message={"text": text})
        try: return s.post(f"{s.me}/messages", **b)
        except ApiError as e:
            if not isinstance(e.body, dict) or e.body.get("error", {}).get("code") != 100: raise
            return s.post("me/messages", **b)
    def wait(s, cid):
        for _ in range(40):
            st = s.get(cid, fields="status_code")["status_code"]
            if st != "IN_PROGRESS": return st
            time.sleep(15)
        return "TIMEOUT"
    def upload(s, cid, file):
        n = os.path.getsize(file); c = http.client.HTTPSConnection("rupload.facebook.com", timeout=600)
        with open(file, "rb") as f: c.request("POST", f"/ig-api-upload/{cfg['graph_version']}/{cid}", body=f, headers={"Authorization": f"OAuth {s.t}", "offset": "0", "file_size": str(n), "Content-Length": str(n), "Content-Type": "application/octet-stream"}); r = c.getresponse(); b = json.loads(r.read() or b"{}")
        if r.status >= 400 or not b.get("success"): raise ApiError(r.status, b)
