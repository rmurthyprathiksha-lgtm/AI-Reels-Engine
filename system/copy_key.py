"""Puts the YouTube connection on the clipboard for the GitHub secret YOUTUBE_ENV, without showing it.   python copy_key.py
The clipboard is emptied after two minutes. Paste it only into GitHub."""
import subprocess, sys, time
from common import *
import youtube
k = youtube.keys()
if not k: raise SystemExit("Not connected yet: run connect_youtube.py first")
clip = lambda t: subprocess.run(["clip"] if os.name == "nt" else ["pbcopy"], input=t.encode(), check=True)
clip("".join(f"{n}={v}\n" for n, v in {**{n: k[n] for n in ("CLIENT_ID", "CLIENT_SECRET", "REFRESH_TOKEN")}, "CHANNEL": cfg["youtube_channel"]}.items()))
print("Copied, not shown. Paste it into the GitHub secret YOUTUBE_ENV now. The clipboard is emptied in two minutes.", flush=True)
time.sleep(int(sys.argv[1]) if sys.argv[1:] else 120); clip(""); print("Clipboard emptied.")
