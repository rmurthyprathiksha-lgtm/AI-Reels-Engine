"""Reach agent: gives each reel its best chance after it is posted. Never writes to people who did not write first.
  python reach.py story     teaser of today's reel -> Instagram Story (practice mode: only makes the video)
  python reach.py posts     fresh posts from bigger pages in config.json, read through Meta's official Business Discovery -> reach_posts.json
  python reach.py page      checks drafts.json [{"permalink": "...", "comment": "..."}] and writes reels/today.html for the owner, who posts those by hand"""
import html, re, subprocess, sys, tempfile
from common import *
import community, insights, meta, publish
F, D, PAGE = f"{SYS}/reach_posts.json", f"{SYS}/drafts.json", f"{ROOT}/reels/today.html"
txt = lambda sid, n: open(f"{STORIES}/{sid}/{n}", encoding="utf-8").read().strip()
def current():
    """The reel this is about: posted today, or in practice mode the one that would have been."""
    e = [e for e in ledger("posted") if e["at"][:10] == today()] or ([] if cfg["mode"] == "live" else [e for e in ledger("practice_post") if e["at"][:10] == today()]); return e[-1]["story"] if e else None

# 1. Story teaser
def card(sid, out):
    from PIL import Image, ImageDraw, ImageFilter, ImageFont
    f = lambda w, s: ImageFont.truetype(f"{ROOT}/engine/node_modules/@fontsource/sora/files/sora-latin-{w}-normal.woff2", s); im = Image.open(f"{STORIES}/{sid}/cover.jpg").convert("RGB").resize((1080, 1920)).filter(ImageFilter.GaussianBlur(38)).point(lambda v: int(v * .42)); d = ImageDraw.Draw(im)
    for y, t, w, s, c in ((800, "Want the rest?", 800, 104, "#ffffff"), (950, "The full story is", 600, 62, "#ffffff"), (1035, "in the new reel", 800, 72, "#ffa62b"), (1200, "@" + cfg["ig_username"], 600, 46, "#ffffff"), (1420, "This reel is AI generated", 600, 34, "#c9cfdd")): d.text((540, y), t, font=f(w, s), fill=c, anchor="mm")
    im.save(out)
def teaser(sid):
    """The opening lines, cut at the end of a sentence, then a card that points to the reel."""
    S = f"{STORIES}/{sid}"; out = f"{S}/teaser.mp4"; b = load(f"{S}/voice/words.json")["beats"]; cut = min(max([x["end"] for x in b if x["end"] <= 13] or [b[0]["end"]]) + .12, 20)
    with tempfile.TemporaryDirectory() as t:
        card(sid, f"{t}/card.png"); same = "scale=1080:1920,setsar=1,fps=30,format=yuv420p"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-t", f"{cut:.3f}", "-i", f"{S}/reel.mp4", "-loop", "1", "-framerate", "30", "-t", "3", "-i", f"{t}/card.png", "-f", "lavfi", "-t", "3", "-i", "anullsrc=r=48000:cl=stereo", "-filter_complex", f"[0:v]{same}[a];[1:v]{same},fade=in:0:8[b];[0:a]aresample=48000,aformat=channel_layouts=stereo,afade=out:st={cut - .3:.3f}:d=0.3[c];[a][c][b][2:a]concat=n=2:v=1:a=1[v][s]", "-map", "[v]", "-map", "[s]", "-c:v", "libx264", "-preset", "fast", "-crf", "19", "-flags", "+cgop", "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart", out], check=True)
    return out
def story():
    if paused(): return print("PAUSED: no Story posted")
    sid, live = current(), cfg["mode"] == "live"
    if not sid: return print("no reel posted today yet, so no Story")
    if any(e["story"] == sid for e in ledger("teaser")): return print("this reel already had its Story")
    if not publish.ready(sid): return print("the reel changed after its quality check, so no Story")
    f = teaser(sid)
    if not live: return print(f"PRACTICE MODE, Story not posted. The teaser is ready: {f}")
    ig = meta.IG(); cid = ig.post(f"{ig.me}/media", media_type="STORIES", upload_type="resumable", is_ai_generated=True)["id"]; ig.upload(cid, f)  # no label, no Story
    if ig.wait(cid) != "FINISHED": log("error", where="story", what="Instagram could not process the teaser"); return print("Instagram could not process the teaser, no Story posted")
    if paused(): return print("PAUSED before the Story was posted")
    log("teaser", story=sid, container=cid)  # logged first, so a crash can never post it twice
    log("teaser_ok", story=sid, media=ig.post(f"{ig.me}/media_publish", creation_id=cid)["id"]); print("STORY POSTED", sid)

# 2. Posts worth a real comment
def posts():
    out, told, bad = [], {e["permalink"] for e in ledger("suggested")}, []; json.dump([], open(F, "w"))
    if not meta.secrets(): return print("NOT CONNECTED: posts on other pages can only be read once Instagram is connected")
    ig = meta.IG()
    for u in cfg.get("watch_pages", []):
        if not re.fullmatch(r"[\w.]{1,30}", u): bad.append(u); continue
        try: b = ig.get(ig.me, fields=f"business_discovery.username({u}){{followers_count,media.limit(8){{caption,permalink,timestamp,like_count,comments_count,media_type}}}}")["business_discovery"]
        except meta.ApiError as e: bad.append(f"{u} ({str(e)[:90]})"); continue
        own = []
        for m in b.get("media", {}).get("data", []):
            h = (now() - dt.datetime.strptime(m["timestamp"], "%Y-%m-%dT%H:%M:%S%z")).total_seconds() / 3600
            if h <= 48 and m["permalink"] not in told: own.append({"permalink": m["permalink"], "page": u, "followers": b.get("followers_count"), "hours_old": round(h, 1), "likes": m.get("like_count"), "comments": m.get("comments_count"), "caption": (m.get("caption") or "")[:700], "heat": ((m.get("like_count") or 0) + 3 * (m.get("comments_count") or 0)) / (h + 2)})
        out += sorted(own, key=lambda x: -x["heat"])[:2]
    out = sorted(out, key=lambda x: -x.pop("heat"))[:15]; json.dump(out, open(F, "w", encoding="utf-8"), indent=1, ensure_ascii=False); print(len(out), "fresh posts found"); bad and print("could not read:", "; ".join(bad))
SALES = re.compile(r"my (page|reel|account|profile|video|channel)|follow (me|us|back|for)|check (out|my)|link in|\bdm me\b|" + re.escape(cfg["ig_username"]), re.I)
def drafts():
    box = {p["permalink"]: p for p in load(F, [])}; L = ledger("suggested"); old = {e["comment"].lower() for e in L}; room = 10 - sum(e["at"][:10] == today() for e in L); ok = []
    for r in load(D, []):
        u, t = r["permalink"], r.get("comment", "").strip(); why = "not a post that was found" if u not in box else "already on the list" if any(u == x["permalink"] for x in ok) else "too short or too long" if not 15 <= len(t) <= 300 else "has a link, tag or hashtag" if re.search(r"https?://|www\.|[#@]", t) else "has a dash" if re.search(r"[\u2013\u2014]|\s-\s", t) else "sounds like an advert" if SALES.search(t) else "used before" if t.lower() in old else "ten a day is enough" if len(ok) >= room else None
        if why: print("dropped:", why, u); continue
        ok.append({**box[u], "comment": t}); old.add(t.lower())
    return ok

# 3. The same reel on other platforms, using only words that already passed the fact review
def kit(sid):
    ps = [p.strip() for p in txt(sid, "caption.txt").split("\n\n") if p.strip() and not community.PROMISE.search(p)]; hook = txt(sid, "script.txt").splitlines()[0].strip(); tags = [p for p in ps if p.startswith("#")]; ps = [p for p in ps if p not in tags]
    th = [hook]  # a thread of whole paragraphs: cutting one short could drop the sentence that keeps a claim fair
    for p in [p for p in ps[1:] if not p.endswith(":")]:
        for q in [p] if len(p) <= 500 else re.split(r"(?<=[.!?])\s+", p):
            if len(th[-1]) + len(q) + 2 <= 500: th[-1] += "\n\n" + q
            else: th.append(q)
    full = "\n\n".join(ps + tags); return {"YouTube Shorts title": hook.rstrip(".")[:100], "YouTube Shorts description": full, "TikTok caption": full, **{f"Threads post {k} of {len(th)}": t for k, t in enumerate(th, 1)}}

# 4. One page with everything the owner does by hand
def page():
    sid, new, e = current(), drafts(), html.escape; ds = [x for x in ledger("suggested") if x["at"][:10] == today()] + new; box = lambda t: f'<div class="copy"><pre>{e(t)}</pre><button>Copy</button></div>'; H = []
    if sid:
        rel = lambda p: e(os.path.relpath(p, os.path.dirname(PAGE)).replace(os.sep, "/")); st = f"{STORIES}/{sid}/teaser.mp4"; done = any(x["story"] == sid for x in ledger("teaser_ok"))
        H.append("<h2>1. Story teaser</h2><p>" + ("Posted automatically." if done else f'Not posted yet. <a href="{rel(st)}">Open the teaser video</a>. You can post it to your Story by hand: turn on the AI label and add a link to the reel.' if os.path.exists(st) else "Not made yet.") + "</p>")
    H.append(f"<h2>2. Comments to post yourself ({len(ds)})</h2>" + ("<p>Read each post first and change the words to sound like you. Skip any you do not agree with.</p>" if ds else "<p>None today. " + ("No fresh posts were found, or no draft was good enough." if meta.secrets() else "These start once Instagram is connected.") + "</p>") + "".join(f'<div class="post"><b>@{e(d["page"])}</b> {d["followers"] or 0:,} followers, {d["hours_old"]:.0f} hours old <a href="{e(d["permalink"])}" target="_blank" rel="noreferrer noopener">Open post</a><p class="q">{e(d["caption"][:160])}</p>{box(d["comment"])}</div>' for d in ds if d["permalink"].startswith("https://www.instagram.com/")))
    yt = next((x["link"] for x in ledger("youtube") if x["story"] == sid), None); on = f'<a href="{e(yt)}">Already on YouTube</a>. ' if yt else ""
    if sid: H.append(f'<h2>3. The same reel elsewhere</h2><p>Video: <a href="{rel(f"{ROOT}/reels/{sid}.mp4")}">{e(sid)}.mp4</a>. {on}On each app, turn on its AI content label before you post.</p>' + "".join(f"<h3>{k} <small>{len(v)} characters</small></h3>{box(v)}" for k, v in kit(sid).items() if not (yt and "YouTube" in k)))
    H.append(f"<h2>4. People reached</h2><p>{e(insights.reached())}</p>")
    css = "body{background:#0f1218;color:#eef1f7;font:16px/1.5 system-ui;max-width:760px;margin:0 auto;padding:24px 16px}h1{margin:0}h2{color:#ffa62b;margin-top:36px}a{color:#8ab8ff}small,.q{color:#9aa4b8}.post,.copy{background:#1a1f2a;border-radius:12px;padding:14px;margin:12px 0}.post .copy{background:#242b39}pre{white-space:pre-wrap;overflow-wrap:anywhere;font:inherit;margin:0 0 10px}button{background:#ffa62b;border:0;border-radius:8px;padding:8px 16px;font-weight:700;cursor:pointer}"
    js = "document.querySelectorAll('.copy button').forEach(b=>b.onclick=()=>{const p=b.previousElementSibling,s=getSelection(),r=document.createRange();r.selectNodeContents(p);s.removeAllRanges();s.addRange(r);let ok=document.execCommand('copy');b.textContent=ok?'Copied':'Selected, press Ctrl C'})"
    os.makedirs(os.path.dirname(PAGE), exist_ok=True); open(PAGE, "w", encoding="utf-8").write(f'<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>Reach today</title><style>{css}</style><h1>Reach today</h1><small>{today()}</small>{"".join(H)}<script>{js}</script></html>')
    [log("suggested", **d) for d in new]; os.path.exists(D) and os.remove(D); print(f"{len(ds)} comments and {'the' if sid else 'no'} reel kit written to {PAGE}")
if __name__ == "__main__":
    try: {"story": story, "posts": posts, "page": page}[sys.argv[1]]()
    except meta.ApiError as e: log("error", where="reach", what=str(e)); print("FAILED:", e); sys.exit(1)
