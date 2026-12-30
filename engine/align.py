"""Listen back to the narration, time every word, and check it matches the script.   python align.py stories/ID
Exit 3 = some lines were misread; their take number is raised so the next tts.py run records them again."""
import difflib, json, os, re, sys
from faster_whisper import WhisperModel
d = sys.argv[1] + "/voice"; data = json.load(open(f"{d}/beats.json", encoding="utf-8")); beats = data["beats"]
segs, _ = WhisperModel("small", device="cpu", compute_type="float32", cpu_threads=8).transcribe(f"{d}/narration.wav", language="en", word_timestamps=True, beam_size=2, condition_on_previous_text=False, initial_prompt=" ".join(sorted({w.strip(".,?!") for b in beats for w in b["text"].split()[1:] if w[:1].isupper()})) or None)
heard = [w for s in segs for w in s.words]
NUM = {w: str(i) for i, w in enumerate("zero one two three four five six seven eight nine ten eleven twelve".split())}
norm = lambda s: (lambda x: NUM.get(x, x))(re.sub(r"[^a-z0-9]", "", s.lower()))
words, bad = [], []
for i, b in enumerate(beats):
    mine = b["text"].split(); h = [w for w in heard if b["start"] - .12 <= (w.start + w.end) / 2 <= b["end"] + .12]
    A, B = "".join(norm(x) for x in mine), "".join(norm(w.word) for w in h); r = difflib.SequenceMatcher(None, A, B, autojunk=False).ratio()
    if r < .86: bad.append((b["text"], round(r, 2), " ".join(w.word.strip() for w in h)))
    times = [None] * len(mine)
    for m in difflib.SequenceMatcher(None, [norm(x) for x in mine], [norm(w.word) for w in h], autojunk=False).get_matching_blocks():
        for k in range(m.size): times[m.a + k] = max(b["start"], h[m.b + k].start)
    times[0] = b["start"]; known = [k for k, x in enumerate(times) if x is not None] + [len(mine)]
    for p, q in zip(known, known[1:]):
        end = b["end"] if q == len(mine) else times[q]
        for k in range(p + 1, q): times[k] = times[p] + (end - times[p]) * (k - p) / (q - p)
    for k, w in enumerate(mine): words.append({"w": w, "beat": i, "start": round(times[k], 3), "end": round(times[k + 1] if k + 1 < len(mine) else b["end"], 3)})
S, G = "".join(norm(x) for b in beats for x in b["text"].split()), "".join(norm(w.word) for w in heard)
data |= {"words": words, "heard": " ".join(w.word.strip() for w in heard), "match": round(difflib.SequenceMatcher(None, S, G, autojunk=False).ratio(), 3), "misread": bad}
json.dump(data, open(f"{d}/words.json", "w", encoding="utf-8"), indent=1); print("match", data["match"], "| misread lines:", len(bad))
for x in bad: print("  ", x)
if bad:
    p = f"{d}/takes.json"; t = json.load(open(p)) if os.path.exists(p) else {}
    for l, *_ in bad: t[l] = t.get(l, 0) + 1
    json.dump(t, open(p, "w"), indent=1); sys.exit(3)
