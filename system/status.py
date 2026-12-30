"""What is ready, what is missing.   python status.py"""
import glob
from common import *
import community, meta, publish, youtube
st = lambda ok, a, b: print(("  OK   " if ok else "  TODO ") + (a if ok else b)); L = ledger(); bk = [os.path.basename(d) for d in glob.glob(f"{STORIES}/backup-*") if publish.ready(os.path.basename(d))]; done = {e["story"] for e in L if e["kind"] == "posted"}; bk = [b for b in bk if b not in done]
days = {e["at"][:10] for e in L if e["kind"] == "practice_post"}; k = meta.secrets(); print(f"MODE: {cfg['mode']}{'  (PAUSED)' if paused() else ''}")
st(os.path.exists(f"{ROOT}/voice/prepared/reference.wav"), "your voice is loaded", "your voice: put a recording in the voice folder"); st(k, f"Instagram connected: @{(k or {}).get('IG_USERNAME')}", "Instagram: run connect.py"); st(youtube.keys(), "YouTube connected", "YouTube: run connect_youtube.py"); st(len(bk) >= 3, f"{len(bk)} backup reels ready", f"backup reels: {len(bk)} of 3"); st(len(days) >= 3, "3 practice days done", f"practice days: {len(days)} of 3")
st(community.proven(), "keyword messages arrive, captions may offer them", "keyword messages: not proven yet, captions must not offer them"); st(cfg.get("watch_pages"), f"{len(cfg.get('watch_pages', []))} bigger pages to comment on", "bigger pages: add watch_pages to config.json"); print(f"  {len(done)} reels posted, {sum(e['kind'] == 'youtube' for e in L)} on YouTube, {sum(e['kind'] == 'reply' for e in L)} replies sent"); [print("  last problem:", e["at"], e.get("where"), e["what"]) for e in L[-1:] if e["kind"] == "error"]
