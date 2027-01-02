"""Quality Gate. Decides alone whether a reel may be posted.   python gate.py STORY_ID
Writes stories/ID/gate.json, locked to the exact video and caption by fingerprint: change either and it must pass again."""
import concurrent.futures as cf, re, subprocess, sys, urllib.parse, urllib.request
from common import *
import community
sid = sys.argv[1]; S = f"{STORIES}/{sid}"; bad, note = [], []
def need(ok, msg):
    if not ok: bad.append(msg)
    return ok
txt = lambda n: open(f"{S}/{n}", encoding="utf-8").read().strip() if os.path.exists(f"{S}/{n}") else ""
script, cap, facts, rev, words = txt("script.txt"), txt("caption.txt"), load(f"{S}/facts.json"), load(f"{S}/review.json"), load(f"{S}/voice/words.json"); lines = [l.strip() for l in script.splitlines() if l.strip()]
for n, v in (("script.txt", script), ("caption.txt", cap), ("facts.json", facts), ("review.json", rev), ("voice/words.json", words)): need(v, f"missing {n}")
if bad or not os.path.exists(f"{S}/reel.mp4"): sys.exit("HOLD\n  " + "\n  ".join(bad + ([] if os.path.exists(f"{S}/reel.mp4") else ["missing reel.mp4"])))

# 1. facts: every line is either sourced or marked as carrying no claim, and every number is in the evidence
src = {s["id"]: s for s in facts["sources"]}; dom = lambda u: ".".join(urllib.parse.urlparse(u).hostname.split(".")[-2:]); covered = set(facts.get("no_claim_lines", []))
UNITS = "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen".split(); TENS = "twenty thirty forty fifty sixty seventy eighty ninety".split()
NW = {w: i for i, w in enumerate(UNITS)} | {w: 20 + 10 * i for i, w in enumerate(TENS)} | {f"{t}-{u}": 20 + 10 * i + j for i, t in enumerate(TENS) for j, u in enumerate(UNITS[:10]) if j}
def nums(t): return {float(x.replace(",", "")) for x in re.findall(r"\d[\d,]*\.?\d*", t) if x.strip(",.")} | {float(NW[w]) for w in re.findall(r"[a-z]+(?:-[a-z]+)?", t.lower()) if w in NW and w not in ("one", "zero")}
for c in facts["claims"]:
    covered.add(c["line"]); need(c.get("source_ids") and all(i in src for i in c["source_ids"]), f"line {c['line']}: claim has no valid source"); need(len(c.get("evidence", "")) > 15, f"line {c['line']}: no evidence noted")
for i, l in enumerate(lines):
    need(i in covered, f'line {i} is neither sourced nor marked as no claim: "{l}"'); ev = " ".join(c.get("evidence", "") for c in facts["claims"] if c["line"] == i); miss = nums(l) - nums(ev)
    if i in covered: need(not miss, f"line {i}: number {sorted(miss)} is not in its evidence")
main = next((c for c in facts["claims"] if c.get("main")), None)
tool = facts.get("kind") == "tool"  # a reel about one GitHub project: its own page is the proof that it exists and what its makers say
if need(main, "no claim is marked main"): need(tool and any(src[i]["url"].startswith("https://github.com/") for i in main["source_ids"] if i in src) or len({dom(src[i]["url"]) for i in main["source_ids"] if i in src}) >= 2, "the main claim needs two different outlets")
need(all(s.get("read") for s in facts["sources"]), "a source was listed but not opened")
def alive(u):
    try:
        with urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"}), timeout=15) as r: return r.status < 400
    except urllib.error.HTTPError as e: return e.code in (401, 403, 405, 406, 429, 451)  # exists, but refuses robots
    except Exception: return False
with cf.ThreadPoolExecutor(8) as ex:
    for s, ok in zip(src.values(), ex.map(lambda s: alive(s["url"]), src.values())): need(ok, f"source link does not open: {s['url']}")
need(rev.get("verdict") == "pass" and rev.get("script_sha") == sha(f"{S}/script.txt") and rev.get("caption_sha") == sha(f"{S}/caption.txt"), "the independent fact review is missing, failed, or is for an older script or caption")

# 2. not a repeat, not stale
mine = {s["url"] for s in src.values() if not s.get("background")}  # "background": a page that only explains a word, such as a glossary
if facts.get("evergreen") is not True:
    d = dt.date.fromisoformat(facts["news_date"]); need((now().date() - d).days <= 4, f"news is from {d}, too old to post as news")
for e in ledger("posted"): need(e.get("story") != sid and not (set(e.get("urls", [])) & mine), f"already covered in {e.get('story')}")

import glob
for p in glob.glob(f"{STORIES}/*/posted.json"):  # what the cloud posted
    o = os.path.basename(os.path.dirname(p)); need(o == sid or not ({s["url"] for s in load(f"{os.path.dirname(p)}/facts.json", {"sources": []})["sources"]} & mine), f"already covered in {o}")

# 3. words we never post
all_text = script + "\n" + cap
need(not re.search(r"[\u2013\u2014]|\s-\s", all_text), "dash in the script or caption"); need(re.search(r"AI generated", cap, re.I), "caption does not say it is AI generated"); need(any(s["publisher"].lower() in cap.lower() for s in facts["sources"]), "caption does not name a source")
need(not re.search(r"https?://|www\.", cap), "link in the caption"); need(len(cap) <= 2200, "caption too long"); kw = community.PROMISE.search(cap); need(not kw or community.proven(), "caption promises a message for a keyword, but no keyword message has been delivered yet"); need(not kw or kw[1] == community.word(sid), "the keyword in the caption is not the one the system listens for"); need(len(re.findall(r"#\w+", cap)) <= 3, "more than 3 hashtags")
need(not re.search(r"\b(cure[sd]?|diagnos\w+ yourself|buy (the )?(stock|shares|coin)|guaranteed (returns?|profit)|invest now|get rich)\b", all_text, re.I), "medical or money advice wording"); need(not facts.get("private_person"), "story is about a private person"); need(not facts.get("accuses_named_person") or facts.get("accusation_is_official"), "accuses a named person without an official finding")

# 4. sound and picture
need(words["match"] >= .96 and not words.get("misread"), f"voice does not match the script ({words['match']})"); need([b["text"] for b in words["beats"]] == lines, "the voice was made from an older script"); lay = load(f"{ROOT}/engine/out/{sid}/layout.json"); need(lay is not None and not lay["problems"], "text layout problems, or not checked")
R = lambda *a: subprocess.run(a, capture_output=True, text=True, encoding="utf-8", errors="replace"); V = f"{S}/reel.mp4"; P = json.loads(R("ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", V).stdout); v = next(s for s in P["streams"] if s["codec_type"] == "video"); a = next((s for s in P["streams"] if s["codec_type"] == "audio"), None); D = float(P["format"]["duration"])
need((v["width"], v["height"], v["codec_name"], v["r_frame_rate"]) == (1080, 1920, "h264", "30/1"), "wrong video format"); need(a and a["codec_name"] == "aac" and int(a["sample_rate"]) <= 48000, "wrong audio format"); need(25 <= D <= 90, f"length {D:.0f} s is outside 25 to 90"); need(os.path.getsize(V) < 290e6 and int(P["format"]["bit_rate"]) < 24e6, "file too large for Instagram"); need(abs(D - words["duration"] - .5) < .3, "video and voice lengths differ")
with cf.ThreadPoolExecutor(2) as ex:
    fa = ex.submit(R, "ffmpeg", "-hide_banner", "-nostats", "-i", V, "-vn", "-af", "loudnorm=I=-14:TP=-1.5:print_format=json", "-f", "null", "-"); fv = ex.submit(R, "ffmpeg", "-hide_banner", "-nostats", "-i", V, "-an", "-vf", "scale=540:-1,blackdetect=d=0.12:pix_th=0.04:pic_th=0.99,freezedetect=n=-62dB:d=0.5", "-f", "null", "-")
    e = fa.result().stderr; L = json.loads(e[e.rindex("{"):e.rindex("}") + 1]); need(-16 <= float(L["input_i"]) <= -12.5, f"loudness {L['input_i']}"); need(float(L["input_tp"]) <= -.3, f"sound peaks too high {L['input_tp']}"); z = fv.result().stderr; need("black_start" not in z, "black frames"); need("freeze_start" not in z, "frozen picture")
if words["voice"] == "stock": note.append("stock voice, not the owner's")
json.dump({"pass": not bad, "at": now().isoformat(timespec="seconds"), "problems": bad, "notes": note, "video_sha": sha(V), "caption_sha": sha(f"{S}/caption.txt"), "seconds": round(D, 1), "evergreen": facts.get("evergreen") is True}, open(f"{S}/gate.json", "w", encoding="utf-8"), indent=1)
if not bad and not any(e["story"] == sid for e in ledger("made")): log("made", story=sid, topic=facts["topic"], title=lines[0])
if not bad:
    import shutil; [shutil.copy(f"{S}/{n}", f"{ROOT}/reels/{sid}{x}") for n, x in (("reel.mp4", ".mp4"), ("cover.jpg", "-cover.jpg"), ("caption.txt", "-caption.txt")) if os.path.exists(f"{S}/{n}")]
print("PASS" if not bad else "HOLD\n  " + "\n  ".join(bad), *(f"\n  note: {n}" for n in note)); sys.exit(bool(bad))
