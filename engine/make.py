"""One command from written story to finished reel.
  python make.py ID voice     voice it, listen back, re-record misread lines
  python make.py ID draft     rough timing without a voice, then stills. For the cloud writer
  python make.py ID stills    bundle and make stories/ID/stills.jpg for review
  python make.py ID render    render, mix, join        -> stories/ID/reel.mp4 + cover.jpg
  python make.py ID prepare   voice, bundle and sound, then "part 0/8" ... "part 7/8" on any computer, then "finish 8". For the cloud
  python make.py ID all       the three above, then the quality gate
"""
import json, os, shutil, subprocess, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE); PY = sys.executable; CFG = json.load(open(next(p for p in ("../system/config.json", "../system/config.example.json") if os.path.exists(p)), encoding="utf-8")); WHISPER = CFG["whisper_python"] if os.path.exists(CFG["whisper_python"]) else PY; os.environ["PYTHONUTF8"] = "1"
def sh(*c, ok=(0,)):
    r = subprocess.run(c).returncode
    if r not in ok: sys.exit(f"STOPPED: {' '.join(map(str, c[:4]))} failed with code {r}")
    return r
def voice(s):
    for attempt in range(4):
        ps = [subprocess.Popen([PY, "tts.py", "synth", s, "--part", f"{i}/3", "--threads", "3"]) for i in range(3)]
        if any(p.wait() for p in ps): sys.exit("STOPPED: voice failed")
        sh(PY, "tts.py", "join", s)
        if sh(WHISPER, "align.py", s, ok=(0, 3)) == 0: return
        print(f"re-recording misread lines, try {attempt + 2}")
    sys.exit("STOPPED: some lines are still misread after 4 tries. Reword them, or respell a hard name in say.json")
def bundle(i): sh("node", "bundle.mjs", i)
def render(i, s):
    bundle(i); m = subprocess.Popen([PY, "mix.py", s, f"out/{i}/mix.wav"]); r = draw(i)
    if m.wait(): sys.exit("STOPPED: sound mix failed")
    pack(i, s, r)
def draw(i, *a): return sh("node", "render.mjs", i, str(CFG["render_workers"]), *a, ok=(0, 4))
def pack(i, s, r):
    a = f"out/{i}/mix.wav"
    sh("ffmpeg", "-v", "error", "-y", "-i", f"out/{i}/video.mp4", "-i", a, "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-shortest", "-movflags", "+faststart", f"{s}/reel.mp4"); shutil.copy(f"out/{i}/cover.jpg", f"{s}/cover.jpg")
    if r: sys.exit("STOPPED: fix the layout problems above, then render again")
if __name__ == "__main__":
    i, what = sys.argv[1], sys.argv[2]; s = f"stories/{i}"; t = time.time()
    if what in ("voice", "all"): voice(s)
    if what == "draft": sh(PY, "draft.py", s)
    if what in ("stills", "draft"): bundle(i); sh("node", "stills.mjs", i)
    if what in ("render", "all"): render(i, s)
    if what == "prepare": voice(s); bundle(i); sh(PY, "mix.py", s, f"out/{i}/mix.wav")
    if what == "part": draw(i, sys.argv[3])
    if what == "finish": pack(i, s, draw(i, "join", sys.argv[3]))
    if what == "all": sh(PY, "../system/gate.py", i, ok=(0, 1))
    print(f"{what} finished in {time.time() - t:.0f} s")
