"""Original score and sound effects, synthesised here and mixed under the voice. No samples, so no licences.
  python mix.py stories/ID out/ID/assets/mix.wav      Effects are placed automatically from film.json: a cut, a landing, a tick."""
import json, re, subprocess, sys, zlib
import numpy as np
import soundfile as sf

SR = 48000; story, out = sys.argv[1:3]; T = json.load(open(f"{story}/voice/words.json", encoding="utf-8")); F = json.load(open(f"{story}/film.json", encoding="utf-8")); D = T["duration"] + .5
N = int(D * SR); rng = np.random.default_rng(zlib.crc32(story.encode())); music = np.zeros(N); fx = np.zeros(N); start = lambda i: T["beats"][i]["start"] - .08 if i else 0
def when(s, p):
    if isinstance(p, (int, float)): return start(s["from"]) + p
    b, q = re.match(r"^(?:(\d+):)?(.*)$", p).groups(); return next(w["start"] for w in T["words"] if s["from"] <= w["beat"] <= s.get("to", s["from"]) and (b is None or w["beat"] == int(b)) and re.search(q, w["w"], re.I))
def put(buf, s, t, g=1.0):
    i = int(max(0, t) * SR); s = s[: max(0, N - i)]; buf[i:i + len(s)] += s * g
tt = lambda d: np.arange(int(d * SR)) / SR
def lp(x, fc): f = np.fft.rfftfreq(len(x), 1 / SR); return np.fft.irfft(np.fft.rfft(x) / np.sqrt(1 + (f / fc) ** 4), len(x))
def hp(x, fc): f = np.fft.rfftfreq(len(x), 1 / SR); r = (f / fc) ** 2; return np.fft.irfft(np.fft.rfft(x) * r / np.sqrt(1 + r ** 2), len(x))
hz = lambda m: 440 * 2 ** ((m - 69) / 12)
def bell(m, d=1.6): t = tt(d); return sum(a * np.sin(2 * np.pi * hz(m) * k * t) * np.exp(-t * q) for k, a, q in [(1, .6, 3), (2.76, .28, 5), (5.4, .14, 9)]) * np.minimum(1, t * 400)
def pluck(m, d=.7): t = tt(d); return sum(np.sin(2 * np.pi * hz(m) * k * t) / k ** 1.4 * np.exp(-t * (5 + 2 * k)) for k in range(1, 6)) * np.minimum(1, t * 300)
def keys(m, d=1.4): t = tt(d); return np.sin(2 * np.pi * hz(m) * t + 1.6 * np.exp(-t * 6) * np.sin(2 * np.pi * hz(m) * 2 * t)) * np.exp(-t * 2.6) * np.minimum(1, t * 200)
def kick(d=.42): t = tt(d); return np.sin(2 * np.pi * (46 * t + 9 * (1 - np.exp(-t * 26)))) * np.exp(-t * 9)
def hat(): t = tt(.07); return hp(rng.standard_normal(len(t)), 6000) * np.exp(-t * 70)
def boom(d=1.3): t = tt(d); return np.sin(2 * np.pi * (34 * t + 8 * (1 - np.exp(-t * 14)))) * np.exp(-t * 3.2) + lp(rng.standard_normal(len(t)), 420) * np.exp(-t * 11) * 2.2
def whoosh(d=.42): t = tt(d); return hp(lp(rng.standard_normal(len(t)), 3200), 350) * np.sin(np.pi * t / d) ** 2.5
def riser(d=.6): t = tt(d); return (hp(lp(rng.standard_normal(len(t)), 4000), 500) + .3 * np.sin(2 * np.pi * (220 * t + 400 * t ** 2))) * (t / d) ** 3
def beep(m, d=.12): t = tt(d); return np.sin(2 * np.pi * hz(m) * t) * np.sin(np.pi * t / d) ** .5
def tick(): t = tt(.05); return hp(rng.standard_normal(len(t)), 1800) * np.exp(-t * 90)
def popp(): t = tt(.12); return np.sin(2 * np.pi * (380 * t + 2400 * t ** 2)) * np.exp(-t * 26)

# score: four moods, each with its own chords, speed and lead sound
MOODS = {"mystery": (96, [(38, [62, 65, 69]), (34, [62, 65, 70]), (31, [62, 67, 70]), (33, [61, 64, 69])], bell, .085, [0, 2, 1, 2]),
         "wonder": (92, [(36, [64, 67, 72]), (33, [64, 69, 72]), (41, [65, 69, 72]), (31, [62, 67, 71])], keys, .1, [0, 1, 2, 1]),
         "tension": (108, [(40, [64, 67, 71]), (36, [64, 67, 72]), (33, [64, 69, 72]), (35, [63, 66, 71])], pluck, .12, [0, 0, 2, 1]),
         "playful": (112, [(36, [64, 67, 72]), (43, [62, 67, 71]), (33, [64, 69, 72]), (41, [65, 69, 72])], pluck, .13, [0, 2, 1, 2])}
bpm, chords, lead, lv, pat = MOODS[F.get("music", "mystery")]; q = 60 / bpm; key = int(rng.integers(-2, 3)); bar = 0
slams = [when(s, s["on"][0] if isinstance(s["on"], list) else s["on"]) for s in F["shots"] if s["type"] == "gate" and s.get("on")]
while bar * q * 4 < D:
    root, ch = chords[bar % 4]; t0 = bar * q * 4; t = tt(q * 4 + .3); env = np.minimum(1, t * 3) * np.minimum(1, (t[-1] - t) * 4)
    put(music, lp(sum(np.sin(2 * np.pi * hz(m + key - 12) * (1 + e) * t + m) for m in ch for e in (0, .003)), 900) * env, t0, .045); put(music, np.sin(2 * np.pi * hz(root + key) * t) * env, t0, .12)
    for i in range(8):
        x = t0 + i * q / 2
        if not any(a < x < a + 1.2 for a in slams): put(music, lead(ch[pat[i % 4]] + key + 12), x, lv if i % 2 == 0 else lv * .65)
        if bar and i % 2: put(music, hat(), x, .035)
    for i in range(4): put(music, kick(), t0 + i * q, .3 if i % 2 == 0 else .16)
    bar += 1
put(fx, boom(), 0, .5)
for s in F["shots"]:
    a = start(s["from"]); k = s["type"]; on = [when(s, p) for p in ([s["on"]] if isinstance(s.get("on"), str) else s.get("on", []))]
    if a: put(fx, whoosh(), a - .2, .3)
    if k == "document" and on: put(fx, boom(1), on[0] + .16, .6)
    elif k == "number":
        h = on[0] if on else a + .5; put(fx, riser(.55), h - .5, .12); put(fx, boom(1), h + .1, .5); [put(fx, tick(), h - .5 + i * .04, .2) for i in range(14)]
    elif k == "gate": put(fx, boom(1.8), (on[0] if on else a + .8) + .19, .9)
    elif k in ("checklist", "screen"): [(put(fx, beep(79, .09), x + .1, .11), put(fx, beep(86, .13), x + .19, .11)) for x in on]
    elif k == "chat": [put(fx, popp(), x + .03, .3) for x in on]
    elif k in ("calendar", "words", "bars", "coins"): [(put(fx, boom(.7), x + .1, .28), put(fx, tick(), x + .1, .4)) for x in on]
    elif k == "badge" and on: put(fx, tick(), on[0] + .1, .6); [put(fx, beep(m, .11), on[0] + .15 + i * .12, .13) for i, m in enumerate((76, 83))]
    elif k in ("robot", "swarm"): [put(fx, beep(m, .07), a + .12 + i * .08, .07) for i, m in enumerate((84, 91, 88))]; [put(fx, boom(.8), x, .4) for x in on[:1]]
    elif k == "questions": [put(fx, bell(62 + i, .9), a + i * .2, .14) for i in range(s.get("count", 3))]
    elif k in ("terminal", "search"): [put(fx, tick(), on[0] + i * .06, .22) for i in range(8 if k == "search" else 15)] if on else None; [(put(fx, beep(79, .09), x, .12), put(fx, beep(86, .13), x + .09, .12)) for x in on[1:2]]
    elif k in ("list", "receipt"): [(put(fx, popp(), x, .3), put(fx, tick(), x + .08, .35)) for x in on]
    elif k == "tiles": [put(fx, popp(), x + i * .07, .14) for x in on for i in range(6)]
    elif k in ("versus", "chips", "answer"): [put(fx, popp(), x + .02, .38) for x in on]
    elif k == "repo" and on: [put(fx, tick(), on[0] - .7 + i * .05, .18) for i in range(14)]; put(fx, bell(83, 1.1), on[0] + .1, .16)
    elif k == "follow" and on: put(fx, tick(), on[0], .6); [put(fx, bell(m, 1), on[0] + .12 + i * .09, .13) for i, m in enumerate((76, 79, 84))]
    elif k == "hero" and on: put(fx, popp(), on[0], .4); put(fx, boom(.8), on[0] + .38, .35)
    elif on: put(fx, boom(.9), on[0], .32)

f = subprocess.run(["ffmpeg", "-v", "error", "-i", f"{story}/voice/narration.wav", "-ar", str(SR), "-ac", "1", "-af", "highpass=f=75,acompressor=threshold=-20dB:ratio=3:attack=6:release=120,equalizer=f=3500:t=q:w=1.2:g=2.5", "-f", "f64le", "-"], capture_output=True, check=True)
voice = np.zeros(N); x = np.frombuffer(f.stdout, "<f8")[:N]; voice[:len(x)] = x; voice *= .8 / np.abs(voice).max()
cs = np.cumsum(np.pad(np.abs(voice), (2400, 2400))); env = (cs[4800:] - cs[:-4800]) / 4800; duck = 1 - .45 * np.clip(env / .09, 0, 1); fade = np.ones(N); fade[-int(.35 * SR):] = np.linspace(1, 0, int(.35 * SR))
m = voice + (music * .9 * duck + fx * (.45 + .55 * duck)) * fade; wide = np.stack([m + .12 * np.roll(music, 380) * duck * fade, m + .12 * np.roll(music, 610) * duck * fade], 1); wide /= max(1, np.abs(wide).max() / .95)
sf.write(f"{story}/voice/mix_raw.wav", wide, SR); subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{story}/voice/mix_raw.wav", "-af", "loudnorm=I=-14:TP=-1.5:LRA=9", "-ar", str(SR), out], check=True); print("mix", round(D, 2), "s")
