"""Original score and sound effects, synthesised here, mixed under the narration. No samples, no licences."""
import json, re, subprocess, sys
import numpy as np
import soundfile as sf

SR = 48000; out = sys.argv[1]; T = json.load(open("work/voice/words.json", encoding="utf-8")); D = T["duration"] + .5
N = int(D * SR); rng = np.random.default_rng(24); music = np.zeros(N); fx = np.zeros(N)
B = [b["start"] - .08 for b in T["beats"]]; B[0] = 0
at = lambda b, p: next((w["start"] for w in T["words"] if w["beat"] == b and re.search(p, w["w"], re.I)), T["beats"][b]["start"])
def put(buf, s, t, g=1.0):
    i = int(max(0, t) * SR); s = s[: max(0, N - i)]; buf[i:i + len(s)] += s * g
tt = lambda d: np.arange(int(d * SR)) / SR
def lp(x, fc, _f=np.fft):  # one pole low pass, applied in the frequency domain
    f = np.fft.rfftfreq(len(x), 1 / SR); return np.fft.irfft(np.fft.rfft(x) / np.sqrt(1 + (f / fc) ** 4), len(x))
def hp(x, fc):
    f = np.fft.rfftfreq(len(x), 1 / SR); r = (f / fc) ** 2; return np.fft.irfft(np.fft.rfft(x) * r / np.sqrt(1 + r ** 2), len(x))
hz = lambda m: 440 * 2 ** ((m - 69) / 12)
bell = lambda m, d=1.6: (lambda t: sum(a * np.sin(2 * np.pi * hz(m) * k * t) * np.exp(-t * q) for k, a, q in [(1, .6, 3), (2.76, .28, 5), (5.4, .14, 9), (8.9, .06, 14)]) * np.minimum(1, t * 400))(tt(d))
def kick(d=.42): t = tt(d); return np.sin(2 * np.pi * (46 * t + 9 * (1 - np.exp(-t * 26)))) * np.exp(-t * 9)
def boom(d=1.5): t = tt(d); return np.sin(2 * np.pi * (34 * t + 8 * (1 - np.exp(-t * 14)))) * np.exp(-t * 3.2) + lp(rng.standard_normal(len(t)), 420) * np.exp(-t * 11) * 2.2
def whoosh(d=.42): t = tt(d); return hp(lp(rng.standard_normal(len(t)), 3200), 350) * np.sin(np.pi * t / d) ** 2.5
def click(): t = tt(.06); return hp(rng.standard_normal(len(t)), 1800) * np.exp(-t * 90)
def beep(m, d=.12): t = tt(d); return np.sin(2 * np.pi * hz(m) * t) * np.sin(np.pi * t / d) ** .5
def glitch(d): return sum((lambda i: np.concatenate([np.zeros(int(i * SR)), beep(rng.integers(84, 103), .03), np.zeros(int(d * SR) - int(i * SR) - int(.03 * SR))]))(x) for x in np.linspace(0, d - .05, int(d * 17)))

# score: D minor, 96 bpm, music box over a low pulse
q = 60 / 96; chords = [(38, [62, 65, 69]), (34, [62, 65, 70]), (31, [62, 67, 70]), (33, [61, 64, 69])]; bar = 0
while bar * q * 4 < D:
    root, ch = chords[bar % 4]; t0 = bar * q * 4; t = tt(q * 4 + .3); env = np.minimum(1, t * 3) * np.minimum(1, (t[-1] - t) * 4)
    put(music, lp(sum(np.sin(2 * np.pi * hz(m - 12) * (1 + e) * t + m) for m in ch for e in (0, .003)), 900) * env, t0, .045)
    put(music, np.sin(2 * np.pi * hz(root) * t) * env, t0, .12)
    for i, s in enumerate([0, 2, 1, 2, 0, 2, 1, 2]):
        if not (B[8] + .4 < t0 + i * q / 2 < B[9]): put(music, bell(ch[s] + 12), t0 + i * q / 2, .085 if i % 2 == 0 else .055)
    for i in range(4): put(music, kick(), t0 + i * q, .3 if i % 2 == 0 else .16)
    bar += 1
put(fx, boom(), 0, .55); put(fx, bell(86, 2.4), 0, .12)
for b in (1, 2, 3, 4, 5, 6, 8, 9, 11, 15, 16): put(fx, whoosh(), B[b] - .2, .3)
put(fx, boom(1), at(1, "confirm") + .16, .65)
for p in ("24", "25"): put(fx, beep(81, .08), at(2, p), .12)
put(fx, whoosh(.3), at(2, "opening") - .05, .3); [put(fx, bell(m, 1.4), at(2, "opening") + .1 + i * .06, .11) for i, m in enumerate((74, 78, 81, 86))]
o = tt(.9); put(fx, lp(np.sign(np.sin(2 * np.pi * (52 * o + 14 * o ** 2))), 500) * np.sin(np.pi * o / .9), at(3, "opening"), .12)
put(fx, boom(1), at(4, "separate"), .35); put(fx, click(), at(5, "credential") + .1, .6); [put(fx, beep(m, .11), at(5, "credential") + .15 + i * .12, .14) for i, m in enumerate((76, 83))]
put(fx, glitch(1.4), at(6, "copied"), .05); put(fx, whoosh(.5), at(7, "hydrogen") - .6, .25); put(fx, whoosh(.5), at(7, "carbon") - .6, .25)
put(fx, glitch(max(.3, at(8, "^cut") - B[8])), B[8], .035); put(fx, boom(1.9), at(8, "^cut") + .19, 1.0)
for b, p in ((9, "customer"), (9, "^user"), (10, "unreleased")): put(fx, beep(79, .09), at(b, p) + .1, .12); put(fx, beep(86, .14), at(b, p) + .19, .12)
for i in range(3): put(fx, bell(62 + i, .9), B[11] + i * .22, .15)
for b in (12, 13, 14): put(fx, whoosh(.36), B[b] - .22, .32); put(fx, boom(.9), B[b] + .08, .3)
s = tt(max(.5, B[16] - B[15])); put(fx, np.sin(2 * np.pi * (520 * s + 60 / (2 * np.pi * .75) * np.sin(2 * np.pi * .75 * s))) * np.sin(np.pi * s / s[-1]), B[15], .02)

v, sr = sf.read("work/voice/narration.wav"); f = subprocess.run(["ffmpeg", "-v", "error", "-i", "work/voice/narration.wav", "-ar", str(SR), "-ac", "1", "-af", "highpass=f=75,acompressor=threshold=-20dB:ratio=3:attack=6:release=120,equalizer=f=3500:t=q:w=1.2:g=2.5", "-f", "f64le", "-"], capture_output=True, check=True)
voice = np.zeros(N); x = np.frombuffer(f.stdout, "<f8")[:N]; voice[:len(x)] = x; voice *= .8 / np.abs(voice).max()
cs = np.cumsum(np.pad(np.abs(voice), (2400, 2400))); env = (cs[4800:] - cs[:-4800]) / 4800; duck = 1 - .45 * np.clip(env / .09, 0, 1)
fade = np.ones(N); fade[-int(.35 * SR):] = np.linspace(1, 0, int(.35 * SR))
mix = voice + (music * .95 * duck + fx * (.45 + .55 * duck)) * fade
wide = np.stack([mix + .12 * np.roll(music, 380) * duck * fade, mix + .12 * np.roll(music, 610) * duck * fade], 1); wide /= max(1, np.abs(wide).max() / .95)
sf.write("work/mix_raw.wav", wide, SR)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", "work/mix_raw.wav", "-af", "loudnorm=I=-14:TP=-1.5:LRA=9", "-ar", str(SR), out], check=True); print("mix", round(D, 2), "s")
