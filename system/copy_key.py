"""Puts the YouTube connection on the clipboard for the GitHub secret YOUTUBE_ENV, without showing it.   python copy_key.py
The clipboard is emptied after two minutes. Paste it only into GitHub."""
import subprocess, sys, time
from common import *
import youtube
k = youtube.keys()
if not k: raise SystemExit("Not connected yet: run connect_youtube.py first")
T = "".join(f"{n}={v}\n" for n, v in {**{n: k[n] for n in ("CLIENT_ID", "CLIENT_SECRET", "REFRESH_TOKEN")}, "CHANNEL": cfg["youtube_channel"]}.items()); W = os.name == "nt"
clip = lambda t: subprocess.run(["clip"] if W else ["pbcopy"], input=t.encode(), check=True); now_on = lambda: subprocess.run(["powershell", "-NoProfile", "-Command", "Get-Clipboard -Raw"] if W else ["pbpaste"], capture_output=True, text=True).stdout
clip(T); print("Copied, not shown. Now paste it into the GitHub box YOUTUBE_ENV. The clipboard is emptied in two minutes.", flush=True)
time.sleep(float(sys.argv[1]) if sys.argv[1:] else 120)
if now_on().split() == T.split(): clip(""); print("Clipboard emptied.")  # something copied since then is left alone
