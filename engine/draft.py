"""Rough word times from the script alone, so scenes can be checked without any voice model.   python draft.py stories/ID
The real times come later from the real voice. Only for looking at stills: the quality gate refuses a draft."""
import json, os, sys
s = sys.argv[1]; os.makedirs(f"{s}/voice", exist_ok=True); beats, words, t = [], [], 0.0
for i, l in enumerate(x.strip() for x in open(f"{s}/script.txt", encoding="utf-8") if x.strip()):
    a = t
    for w in l.split(): d = .13 + .043 * len(w) + .09 * sum(c.isdigit() for c in w); words.append({"w": w, "beat": i, "start": round(t, 3), "end": round(t + d, 3)}); t += d
    beats.append({"text": l, "start": round(a, 3), "end": round(t, 3)}); t += .16
json.dump({"duration": round(t, 3), "voice": "draft", "beats": beats, "words": words, "match": 0, "misread": []}, open(f"{s}/voice/words.json", "w", encoding="utf-8"), indent=1); print("draft timing,", round(t, 1), "s")
