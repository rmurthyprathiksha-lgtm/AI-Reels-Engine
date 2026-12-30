"""Voice a story, one line per beat. Lines are cached, so an edit only re-voices what changed.
  python tts.py synth stories/ID --part 0/3    (parts run side by side)
  python tts.py join  stories/ID               -> voice/narration.wav + voice/beats.json
"""
import argparse, hashlib, json, os
import numpy as np, soundfile as sf
import voicelib as VL
ap = argparse.ArgumentParser(); ap.add_argument("mode", choices=["synth", "join"]); ap.add_argument("story"); ap.add_argument("--part", default="0/1"); ap.add_argument("--threads", type=int, default=3); ap.add_argument("--gap", type=float, default=.16)
a = ap.parse_args(); who = VL.name(); cache = f"{VL.HERE}/work/tts-cache"; out = f"{a.story}/voice"; os.makedirs(cache, exist_ok=True); os.makedirs(out, exist_ok=True)
lines = [l.strip() for l in open(f"{a.story}/script.txt", encoding="utf-8") if l.strip()]
takes = json.load(open(f"{out}/takes.json")) if os.path.exists(f"{out}/takes.json") else {}
say = json.load(open(f"{a.story}/say.json", encoding="utf-8")) if os.path.exists(f"{a.story}/say.json") else {}  # optional respelling for hard words
stamp = who + (str(int(os.path.getmtime(VL.recording()))) if who == "mine" else "")
path = lambda l: f"{cache}/{hashlib.sha1(f'{stamp}|{takes.get(l, 0)}|{spoken(l)}'.encode()).hexdigest()[:16]}.wav"
def spoken(l):
    for k, v in say.items(): l = l.replace(k, v)
    return l
if a.mode == "synth":
    i, n = map(int, a.part.split("/")); todo = [l for k, l in enumerate(lines) if k % n == i and not os.path.exists(path(l))]
    if todo:
        _, v = VL.choose(a.threads)
        for l in todo: sf.write(path(l) + ".tmp", v.say(spoken(l), takes.get(l, 0)), VL.SR, format="WAV"); os.replace(path(l) + ".tmp", path(l)); print("voiced:", l, flush=True)
else:
    parts, beats, t = [], [], 0.0
    for l in lines:
        w, sr = sf.read(path(l), dtype="float32"); w *= .1 / max(1e-4, np.sqrt(np.mean(w[np.abs(w) > .01] ** 2))); loud = np.where(np.abs(w) > .012)[0]
        w = w[max(0, loud[0] - int(.03 * sr)): loud[-1] + int(.06 * sr)]; beats.append({"text": l, "start": round(t, 3), "end": round(t + len(w) / sr, 3)}); parts += [w, np.zeros(int(a.gap * sr), "float32")]; t += len(w) / sr + a.gap
    sf.write(f"{out}/narration.wav", np.concatenate(parts), sr); json.dump({"duration": round(t, 3), "voice": who, "beats": beats}, open(f"{out}/beats.json", "w", encoding="utf-8"), indent=1); print(who, "voice, duration", round(t, 2))
