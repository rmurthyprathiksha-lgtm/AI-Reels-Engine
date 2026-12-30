"""Publisher: posts today's reel, or a backup reel if today's was held.   python publish.py        (practice mode: only says what it would post)
Posts at the time set for today in config.json. --now skips that wait, and is only for when the owner asks to post right away.
Safe to run twice: one post a day, and a half finished attempt is checked against the account before anything is sent again."""
import glob, sys, time
from common import *
import meta
def ready(sid):
    S = f"{STORIES}/{sid}"; g = load(f"{S}/gate.json"); return bool(g and g["pass"] and os.path.exists(f"{S}/reel.mp4") and sha(f"{S}/reel.mp4") == g["video_sha"] and sha(f"{S}/caption.txt") == g["caption_sha"])
def pick():
    done = {e["story"] for e in ledger("posted")}; ids = [os.path.basename(d) for d in sorted(glob.glob(f"{STORIES}/[0-9]*")) + sorted(glob.glob(f"{STORIES}/backup-*")) if os.path.basename(d) not in done]
    for s in ids:
        if s.startswith(today()) and ready(s): return s, "today's reel"
    for s in ids:
        if s.startswith("backup-") and ready(s): return s, "backup reel, because today's did not pass"
    return None, "nothing passed the gate and there is no backup"
def slot():
    """Today's posting time from the timetable in config.json, in minutes after midnight."""
    h, m = cfg["post_times"][("mon", "tue", "wed", "thu", "fri", "sat", "sun")[now().weekday()]].split(":"); return int(h) * 60 + int(m)
def late():
    """True while today's reel may still be on its way, because the laptop was opened late and the morning job is catching up."""
    t = now(); m = [e for e in ledger("making") if e["at"][:10] == today()]
    if m: return (t - dt.datetime.fromisoformat(m[-1]["at"])).total_seconds() < 3 * 3600
    return t.hour * 60 + t.minute > slot() + 30
def main():
    try: instagram()
    finally: youtube()  # also after "already posted": a Short that failed earlier gets another try
def youtube():
    """Whatever is on Instagram goes on YouTube too. A problem here never touches the Instagram post, and the next run tries again."""
    try: import youtube as y; y.run()
    except (Exception, SystemExit) as e: import youtube as y; w = y.scrub(str(e))[:300]; log("error", where="youtube", what=w); print("YouTube failed, the next run tries again:", w)
def instagram():
    if paused(): return print("PAUSED: the PAUSE file is there, nothing posted")
    if sum(e["at"][:10] == today() for e in ledger("posted")) >= cfg["posts_per_day"]: return print("already posted today")
    t = now()
    if t.hour * 60 + t.minute < slot() and "--now" not in sys.argv: return print(f"TOO EARLY: today's time is {slot() // 60:02d}:{slot() % 60:02d}. A later run posts it")
    stuck = [e for e in ledger("sending") if not any(x["kind"] in ("posted", "send_failed") and x.get("container") == e["container"] for x in ledger())]
    live = cfg["mode"] == "live"
    if stuck and live:
        ig, e = meta.IG(), stuck[-1]; st = ig.get(e["container"], fields="status_code")["status_code"]
        if st == "PUBLISHED":
            m = next((m for m in ig.get(f"{ig.me}/media", fields="id,caption,permalink,timestamp", limit=10)["data"] if (m.get("caption") or "")[:80] == e["caption_start"]), {})
            log("posted", story=e["story"], container=e["container"], media=m.get("id"), link=m.get("permalink"), urls=e["urls"], topic=e["topic"], recovered=True); return print("the last attempt had in fact been posted, now recorded")
        log("send_failed", story=e["story"], container=e["container"], why=f"left at {st}")
    sid, why = pick()
    if not sid: print("NOTHING TO POST:", why); sys.exit(2)
    if sid.startswith("backup-") and late(): return print("WAITING: today's reel is still being made. A later run posts it. Nothing posted")
    if not live and any(e["at"][:10] == today() for e in ledger("practice_post")): return print("PRACTICE MODE: already reported today")
    S = f"{STORIES}/{sid}"; cap = open(f"{S}/caption.txt", encoding="utf-8").read().strip(); f = load(f"{S}/facts.json"); info = dict(story=sid, urls=[s["url"] for s in f["sources"]], topic=f["topic"])
    if not live: log("practice_post", **info); return print(f"PRACTICE MODE, not posted. Would post {sid} ({why}):\n\n{cap}")
    ig = meta.IG(); q = ig.get(f"{ig.me}/content_publishing_limit", fields="quota_usage,config")["data"][0]
    if q["quota_usage"] >= q.get("config", {}).get("quota_total", 50) - 2: print("daily Instagram limit nearly used, stopping"); sys.exit(2)
    try: info["followers"] = ig.get(ig.me, fields="followers_count").get("followers_count")  # the first post's number is the starting line for the goal
    except meta.ApiError: pass
    # The AI label is required. If Instagram rejects it, stop rather than post without it.
    c = ig.post(f"{ig.me}/media", media_type="REELS", upload_type="resumable", caption=cap, share_to_feed=True, thumb_offset=1200, is_ai_generated=True); cid = c["id"]; ig.upload(cid, f"{S}/reel.mp4")
    for _ in range(40):
        st = ig.get(cid, fields="status_code,status"); 
        if st["status_code"] == "FINISHED": break
        if st["status_code"] in ("ERROR", "EXPIRED"): log("send_failed", story=sid, container=cid, why=str(st)[:300]); print("Instagram could not process the video:", st); sys.exit(1)
        time.sleep(15)
    else: log("send_failed", story=sid, container=cid, why="processing took over 10 minutes"); sys.exit("Instagram is still processing, will try again next run")
    if paused(): log("send_failed", story=sid, container=cid, why="paused"); return print("PAUSED before publishing")
    log("sending", container=cid, caption_start=cap[:80], **info); r = ig.post(f"{ig.me}/media_publish", creation_id=cid); m = r["id"]; link = None
    try: link = ig.get(m, fields="permalink").get("permalink")
    finally: log("posted", container=cid, media=m, link=link, **info)
    print("POSTED", sid, link)
    try: import reach; reach.story()
    except (Exception, SystemExit) as e: log("error", where="story", what=meta.scrub(str(e))[:300]); print("The reel is up. The Story teaser failed:", meta.scrub(str(e))[:300])  # never let the extra step spoil the post
if __name__ == "__main__":
    if set(sys.argv[1:]) - {"--now"}: sys.exit("Nothing posted. The only option is --now: without options this posts for real when mode is live.")
    try: main()
    except meta.ApiError as e: log("error", where="publish", what=str(e)); print("FAILED:", e); sys.exit(1)
