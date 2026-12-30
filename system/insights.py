"""Analyst numbers: reads every posted reel's results into stats.jsonl and prints the scoreboard.   python insights.py"""
import statistics, sys
from common import *
import meta
M = "views,reach,viewers,likes,comments,saved,shares,ig_reels_avg_watch_time,reels_skip_rate,follows"
def reached():
    """People reached per day by our reels, from the change between two readings about a day apart."""
    p, goal = f"{SYS}/stats.jsonl", cfg.get("reach_goal_per_day", 1000); S = [json.loads(l) for l in open(p, encoding="utf-8") if l.strip()] if os.path.exists(p) else []
    if not S: return f"No numbers yet. The goal is {goal:,} people a day."
    T = dt.datetime.fromisoformat; who = lambda s: {r["story"]: r["viewers"] if r.get("viewers") is not None else r["reach"] for r in s["reels"] if r.get("viewers") is not None or r.get("reach") is not None}; new, old = S[-1], [s for s in S if T(S[-1]["at"]) - T(s["at"]) >= dt.timedelta(hours=20)]; a = who(new)
    if not a: return "Instagram gave no number of people yet."
    b = who(old[-1]) if old else {}; since = T(old[-1]["at"]) if old else min(T(r["posted"]) for r in new["reels"]); days = max(1, (T(new["at"]) - since).total_seconds() / 86400); per = sum(max(0, v - b.get(k, 0)) for k, v in a.items()) / days
    return f"About {per:,.0f} people a day over the last {days:.0f} day{'s' if days >= 1.5 else ''}, {'at or above' if per >= goal else 'below'} the goal of {goal:,}. Someone who saw two reels counts twice."
def main():
    ig = meta.IG(); P = meta.posts(ig)
    if not P: return print("no posts yet")
    rows = []
    for e in P:
        r = {"story": e["story"], "posted": e["at"], "read_at": now().isoformat(timespec="seconds")}
        for m in M.split(","):  # one by one: a metric Meta retires must not lose the others
            try: d = ig.get(f"{e['media']}/insights", metric=m)["data"]; r[m] = d[0]["values"][0]["value"] if d else None
            except meta.ApiError as x: r[m] = None; r.setdefault("missing", []).append(m); 
        rows.append(r)
    fol = ig.get(ig.me, fields="followers_count").get("followers_count")
    with open(f"{SYS}/stats.jsonl", "a", encoding="utf-8") as f: f.write(json.dumps({"at": now().isoformat(timespec="seconds"), "followers": fol, "reels": rows}, ensure_ascii=False) + "\n")
    day = (now().date() - dt.date.fromisoformat(P[0]["at"][:10])).days + 1; v = [r["views"] or 0 for r in rows]; tot, med = sum(v), statistics.median(v)
    goal, start = cfg["goal_followers"], P[0].get("followers"); known = fol is not None and start is not None; gain = fol - start if known else None
    print(f"DAY {day} of 30 | followers {f'{fol:,}' if fol is not None else 'unknown'} of {goal:,} | " + (f"{gain:+,} since the first post" if known else "starting number unknown") + f" | total views {tot:,} | median {med:,.0f} | best {max(v):,}")
    if known and 3 <= day < 30: print(f"PACE: {gain / day:,.0f} new followers a day. At this speed day 30 ends near {fol + gain / day * (30 - day):,.0f}. The goal needs {max(0, goal - fol) / (30 - day):,.0f} a day from now")
    if known and tot: print(f"FOLLOWS: {gain / tot * 1000:.1f} new followers per 1,000 views. Rough: filmed reels on the same account bring followers too")
    for r in sorted(rows, key=lambda r: -(r["views"] or 0)): w = r["ig_reels_avg_watch_time"]; print(f"  {r['views'] or 0:>8,} views  {r['shares'] or 0:>4} shares  {r['saved'] or 0:>4} saves  watch {(w or 0) / 1000:.1f}s  {r['story']}")
    print("REACH:", reached())
    for e in [e for e in ledger("teaser_ok") if dt.datetime.fromisoformat(e["at"]) > now() - dt.timedelta(hours=23)]:  # Instagram keeps Story numbers for 24 hours
        try: print("STORY:", ig.get(f"{e['media']}/insights", metric="reach")["data"][0]["values"][0]["value"], "people saw the teaser for", e["story"])
        except (meta.ApiError, LookupError): print("STORY: too few viewers for a number yet")
    if day >= 10: print("CHECKPOINT day 10:", "on track" if med > 1500 else "BEHIND: change hooks and the first 2 seconds")
    if day >= 20: print("CHECKPOINT day 20:", "on track" if max(v) > 10000 or tot > 50000 else "BEHIND: change the story type, keep the engine")
    if day >= 30: print("CHECKPOINT day 30:", "unknown, no follower number" if fol is None else "GOAL REACHED" if fol >= goal else "goal missed: the owner decides whether to stop")
if __name__ == "__main__":
    try: main()
    except meta.ApiError as e: log("error", where="insights", what=str(e)); print("FAILED:", e); sys.exit(1)
