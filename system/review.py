"""Stamps the independent review onto the exact script and caption it covered.   python review.py STORY_ID pass|fail "one line summary" """
import sys
from common import *
i, v, s = sys.argv[1:4]; S = f"{STORIES}/{i}"; assert v in ("pass", "fail")
json.dump({"verdict": v, "summary": s, "at": now().isoformat(timespec="seconds"), "script_sha": sha(f"{S}/script.txt"), "caption_sha": sha(f"{S}/caption.txt")}, open(f"{S}/review.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False); print("review stamped:", v)
