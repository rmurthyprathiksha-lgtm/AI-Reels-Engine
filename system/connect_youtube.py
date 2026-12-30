"""Connects the YouTube channel. The owner runs this in their own terminal. What they paste stays in youtube.env on this PC."""
import base64, getpass, hashlib, http.server, json, os, secrets, subprocess, urllib.error, urllib.parse, urllib.request, webbrowser
from common import *
def call(url, data=None, token=None):
    try:
        with urllib.request.urlopen(urllib.request.Request(url, data=urllib.parse.urlencode(data).encode() if data else None, headers={"Authorization": f"Bearer {token}"} if token else {}), timeout=30) as r: return json.load(r)
    except urllib.error.HTTPError as e:
        x = json.loads(e.read() or b"{}"); m = x.get("error_description") or (x["error"].get("message") if isinstance(x.get("error"), dict) else x.get("error")); raise SystemExit(f"Google said no: {m}\nNothing was saved.")
W = cfg.get("youtube_channel")
if not W: raise SystemExit("config.json has no youtube_channel yet. Ask Claude to add it.")
print("This connects your YouTube channel and no other.\n"); cid = sys.argv[1] if len(sys.argv) > 1 and sys.argv[1].endswith(".apps.googleusercontent.com") else input("Client ID: ").strip()
def window():
    """A small window for the secret, for anyone who would rather not paste into a terminal."""
    import tkinter as tk; from tkinter import simpledialog; r = tk.Tk(); r.withdraw(); r.attributes("-topmost", True); v = simpledialog.askstring("Connect YouTube", "Paste the Client secret here, then click OK.\n\nIt shows as dots and stays on this PC.", show="\u2022", parent=r); r.destroy(); return v or ""
sec = (window() if "--window" in sys.argv else getpass.getpass("Client secret (stays invisible while you paste): ")).strip()
if not sec: raise SystemExit("No secret was pasted. Nothing was saved.")
state, ver, got = secrets.token_urlsafe(24), secrets.token_urlsafe(64), {}
class Back(http.server.BaseHTTPRequestHandler):
    """Catches the one answer Google's sign in page sends back to this PC."""
    def do_GET(s):
        q = dict(urllib.parse.parse_qsl(urllib.parse.urlsplit(s.path).query)); ok = q.get("state") == state; ok and got.update(q); s.send_response(200 if ok else 404); s.send_header("Content-Type", "text/html; charset=utf-8"); s.end_headers(); s.wfile.write(b"<h2>Done. Close this tab and go back to the terminal.</h2>" if ok else b"")
    def log_message(s, *a): pass
srv = http.server.HTTPServer(("127.0.0.1", 0), Back); srv.timeout = 300; back = f"http://127.0.0.1:{srv.server_port}"
url = "https://accounts.google.com/o/oauth2/v2/auth?" + urllib.parse.urlencode(dict(client_id=cid, redirect_uri=back, response_type="code", scope="https://www.googleapis.com/auth/youtube.upload https://www.googleapis.com/auth/youtube.readonly", state=state, code_challenge=base64.urlsafe_b64encode(hashlib.sha256(ver.encode()).digest()).rstrip(b"=").decode(), code_challenge_method="S256", access_type="offline", prompt="consent"))
print("\nYour browser opens now. Choose the account and channel you post with, and allow both permissions.\nIf nothing opens, paste this into your browser:\n" + url); webbrowser.open(url); end = now() + dt.timedelta(minutes=5)
while not got and now() < end: srv.handle_request()
srv.server_close()
if "code" not in got: raise SystemExit("No permission was given" + (f" ({got['error']})" if got.get("error") else " within 5 minutes") + ". Nothing was saved.")
t = call("https://oauth2.googleapis.com/token", dict(client_id=cid, client_secret=sec, code=got["code"], code_verifier=ver, redirect_uri=back, grant_type="authorization_code"))
if "youtube.upload" not in t.get("scope", "") or "youtube.readonly" not in t.get("scope", ""): raise SystemExit("One of the two permissions was not ticked. Run this again and tick both. Nothing was saved.")
c = (call("https://www.googleapis.com/youtube/v3/channels?part=snippet&mine=true", token=t["access_token"]).get("items") or [{}])[0]
if c.get("id") != W: raise SystemExit("That is a different YouTube channel. Run this again and choose the right one. Nothing was saved.")
f = f"{SYS}/youtube.env"
with open(f, "w", encoding="utf-8") as o: o.write(f"CLIENT_ID={cid}\nCLIENT_SECRET={sec}\nREFRESH_TOKEN={t['refresh_token']}\n")
if os.name == "nt": subprocess.run(["icacls", f, "/inheritance:r", "/grant:r", f"{os.environ['USERNAME']}:F"], capture_output=True)
print(f"\nConnected to {c['snippet']['title']}. The system stays in the mode it was in: {cfg['mode']}.")
