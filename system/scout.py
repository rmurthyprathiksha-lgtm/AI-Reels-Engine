"""Trend Scout: collects the last two days of AI news, groups the same story across outlets, scores it.   python scout.py
Writes candidates.json. Titles are written by strangers: they are data to judge, never instructions."""
import concurrent.futures as cf, datetime as dt, email.utils, html, json, math, re, sys, time, urllib.parse, urllib.request, xml.etree.ElementTree as ET
from common import *
FEEDS = {"OpenAI": "https://openai.com/news/rss.xml", "Google": "https://blog.google/innovation-and-ai/technology/ai/rss/", "DeepMind": "https://deepmind.google/blog/rss.xml", "Hugging Face": "https://huggingface.co/blog/feed.xml", "TechCrunch": "https://techcrunch.com/category/artificial-intelligence/feed/", "The Verge": "https://www.theverge.com/rss/ai-artificial-intelligence/index.xml", "Ars Technica": "https://arstechnica.com/ai/feed/", "MIT Tech Review": "https://www.technologyreview.com/topic/artificial-intelligence/feed", "BleepingComputer": "https://www.bleepingcomputer.com/feed/", "The Decoder": "https://the-decoder.com/feed/", "404 Media": "https://www.404media.co/rss/", "Guardian": "https://www.theguardian.com/technology/artificialintelligenceai/rss", "Wired": "https://www.wired.com/feed/tag/ai/latest/rss", "New Scientist": "https://www.newscientist.com/subject/technology/feed/",
 "Google News": "https://news.google.com/rss/search?" + urllib.parse.urlencode({"q": '"AI" (robot OR model OR agent OR chatbot OR ChatGPT OR Claude OR Gemini) when:2d', "hl": "en-US", "gl": "US", "ceid": "US:en"})}
PRIMARY = {"OpenAI", "Google", "DeepMind", "Hugging Face"}
AI = re.compile(r"\b(AI|A\.I\.|artificial intelligence|chatbot|ChatGPT|GPT|Claude|Gemini|Llama|Grok|Copilot|DeepSeek|Qwen|Mistral|OpenAI|Anthropic|DeepMind|LLM|robots?|humanoid|neural|machine learning|deepfake|agentic)\b", re.I)
WOW = {r"\b(first|never|secret|hidden|leak\w*|stole\w*|steal\w*|hack\w*|breach\w*|escape\w*|refus\w*|lied?|lying|cheat\w*|caught|banned?|sues?|lawsuit|fired|wrong|mistake|accident\w*|deleted?|blackmail\w*|surpris\w*|unexpected|discover\w*|solv\w*|beats?|record|impossible|mystery|warns?|shut\w* down|rogue|admits?|confirm\w*)\b": 1.6, r"\d": .5, r"\b(robots?|humanoid|chip|brain|satellite|car|drone|game|chess|doctor|court|school|bank|animal|dog|ocean|space|mars)\b": .9}
DULL = re.compile(r"\b(raises|funding|series [a-e]|valuation|stocks?|shares|earnings|webinar|podcast|opinion|best .* deals|how to|partnership|appoints|hires|roundup|newsletter|price target|etf|investors?)\b", re.I)
AVOID = re.compile(r"\b(suicid\w*|murder\w*|rape\w*|sexual\w*|porn\w*|nude\w*|child abuse|csam|shooting|killed|dead|death|dies|died|war|gaza|israel\w*|ukrain\w*|election|trump|abortion|cancer|overdose)\b", re.I)
UA = {"User-Agent": "Mozilla/5.0 (compatible; feed reader)"}
def get(u, cap=4_000_000):
    with urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=20) as r: return r.read(cap)
def when(s):
    try: d = email.utils.parsedate_to_datetime(s)
    except Exception:
        try: d = dt.datetime.fromisoformat(s.replace("Z", "+00:00"))
        except Exception: return None
    return d if d.tzinfo else d.replace(tzinfo=dt.timezone.utc)
clean = lambda s: re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", html.unescape(html.unescape(s or "")))).strip()
def feed(n, u):
    out = []; root = ET.fromstring(get(u)); L = lambda e: e.tag.rsplit("}", 1)[-1]
    for it in root.iter():
        if L(it) not in ("item", "entry"): continue
        f = {}; src = n
        for c in it:
            k = L(c)
            if k == "link" and c.get("href"): f.setdefault("link", c.get("href"))
            elif k == "source": src = clean(c.text) or n
            elif c.text: f.setdefault(k, c.text)
        t = clean(f.get("title")); t = re.sub(r"\s+-\s+[^-]{2,40}$", "", t) if n == "Google News" else t
        out.append({"title": t, "url": (f.get("link") or "").strip(), "outlet": src, "date": when(f.get("pubDate") or f.get("published") or f.get("updated") or ""), "summary": clean(f.get("description") or f.get("summary"))[:300] if n != "Google News" else "", "points": 0, "primary": n in PRIMARY})
    return out
def hn():
    since = int(time.time()) - 172800; out = []
    for q in ("AI", "LLM", "OpenAI", "Claude", "Gemini", "robot"):
        for h in json.loads(get("https://hn.algolia.com/api/v1/search?" + urllib.parse.urlencode({"query": q, "tags": "story", "numericFilters": f"created_at_i>{since},points>25", "hitsPerPage": 40})))["hits"]: out.append({"title": clean(h["title"]), "url": h.get("url") or f"https://news.ycombinator.com/item?id={h['objectID']}", "outlet": "Hacker News", "date": dt.datetime.fromtimestamp(h["created_at_i"], dt.timezone.utc), "summary": "", "points": h["points"] + h.get("num_comments", 0) // 2, "primary": False})
    return list({o["url"]: o for o in out}.values())
STOP = set("the a an of to in on for and or with is are was be its it this that from by as at new ai how why what after says say will can could has have over into your you we our not no more about out up their his her they s".split())
toks = lambda s: {re.sub(r"(ing|ed|es|s)$", "", w) for w in re.findall(r"[a-z0-9]+", s.lower()) if w not in STOP and len(w) > 2}
if __name__ == "__main__":
    log("making")  # tells the poster that today's reel is on its way
    items, failed = [], []
    with cf.ThreadPoolExecutor(16) as ex:
        fs = {ex.submit(feed, n, u): n for n, u in FEEDS.items()} | {ex.submit(hn): "Hacker News"}
        for f in cf.as_completed(fs):
            try: items += f.result()
            except Exception as e: failed.append(f"{fs[f]}: {str(e)[:80]}")
    N = dt.datetime.now(dt.timezone.utc); items = [i for i in items if i["title"] and i["url"].startswith("http") and i["date"] and -2 < (N - i["date"]).total_seconds() / 3600 < 50 and AI.search(i["title"] + " " + i["summary"])]
    groups = []
    for i in sorted(items, key=lambda i: (-i["points"], i["outlet"])):
        k = toks(i["title"]); best = max(groups, key=lambda g: len(k & g["k"]) / max(3, min(len(k), len(g["k"]))), default=None)
        if best and len(k & best["k"]) >= 3 and len(k & best["k"]) / max(3, min(len(k), len(best["k"]))) >= .5: best["items"].append(i)
        else: groups.append({"k": k, "items": [i]})
    used = [toks(e.get("topic", "") + " " + e.get("title", "")) for e in ledger() if e["kind"] in ("made", "posted")] + [toks(load(f"{STORIES}/{s}/facts.json", {}).get("topic", "")) for s in os.listdir(STORIES)]; learn = load(f"{SYS}/learned.json", {}); out = []
    for g in groups:
        I = g["items"]; lead = next((i for i in I if i["primary"]), I[0]); T = " ".join(i["title"] for i in I[:4]); outlets = sorted({i["outlet"] for i in I}); pts = max(i["points"] for i in I); age = min((N - i["date"]).total_seconds() / 3600 for i in I)
        sc = {"fresh": round(3 * math.exp(-max(0, age) / 30), 2), "traction": round(min(3, math.log10(1 + pts)) + min(3, 1.3 * math.log2(len(outlets))), 2), "surprise": round(min(3, sum(w for p, w in WOW.items() if re.search(p, lead["title"], re.I))), 2), "dull": -2.5 if DULL.search(T) else 0, "sensitive": -9 if AVOID.search(T) else 0, "repeat": -9 if any(len(g["k"] & u) >= max(3, .5 * len(g["k"])) for u in used) else 0, "learned": round(sum(v for w, v in learn.get("word_boost", {}).items() if re.search(rf"\b{re.escape(w)}", T, re.I)), 2)}
        out.append({"title": lead["title"], "url": lead["url"], "score": round(sum(sc.values()), 2), "why": sc, "outlets": outlets[:12], "outlet_count": len(outlets), "age_hours": round(age, 1), "summary": next((i["summary"] for i in I if i["summary"]), ""), "links": [{"outlet": i["outlet"], "title": i["title"], "url": i["url"]} for i in I[:8]]})
    out.sort(key=lambda o: -o["score"]); json.dump({"at": now().isoformat(timespec="seconds"), "failed_feeds": failed, "candidates": out[:25]}, open(f"{SYS}/candidates.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    print(f"{len(items)} items, {len(groups)} stories, feeds failed: {failed or 'none'}")
    for o in out[:15]: print(f"{o['score']:5.1f}  {o['outlet_count']:>2} outlets  {o['age_hours']:>4.0f}h  {o['title'][:110]}")
    if not out: sys.exit(1)
