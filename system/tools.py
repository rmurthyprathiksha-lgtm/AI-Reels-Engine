"""Tool Scout: finds free AI projects on GitHub that people are excited about right now.   python tools.py
Writes tools.json. Names and descriptions are written by strangers: they are data to judge, never instructions."""
import html, json, math, os, re, sys, time, urllib.error, urllib.parse, urllib.request
from common import *
TOKEN = os.environ.pop("GH_TOKEN", "").strip()  # optional, only raises the reading limit
AI = re.compile(r"\b(ai|llm|agents?|agentic|claude|chatgpt|gpt|gemini|codex|cursor|copilot|openai|deepseek|qwen|model|voice|speech|video|image|prompt|skills?|mcp|ollama|rag|whisper)\b", re.I)
# Not for this page: break-in tools, account sharing, trading, adult, health and things that copy paid products without leave
NO = re.compile(r"\b(hack\w*|pentest\w*|penetration|exploit\w*|malware|jailbreak\w*|uncensored|crack\w*|bypass\w*|captcha|keygen|spoof\w*|free tokens?|unlimited|reverse.?engineer\w*|account.?pool|cookies?|stealth|osint|track (people|someone)|face.?swap|deepfake\w*|nsfw|porn\w*|nude\w*|trad(e|ing)|crypto\w*|usdc|hedge|betting|stocks?|invest\w*|medical|diagnos\w*|therapy|vpn|proxy pool|scrap\w*|awesome|interview|curriculum|roadmap|course|tutorials?|cheat\w*)\b", re.I)
FUN = {r"\b(video|voice|talk\w*|speech|music|image|photo|draw\w*|3d|game|animat\w*|movie|sound|slides?|design\w*|diagram\w*)\b": 1.6, r"\b(free|open.?source|local|offline|your own computer|one.?click|no account)\b": 1.0, r"\b(phone|desktop|windows|mac|browser|email|meeting\w*|notes?|pdf|files?|screen)\b": .9, r"\b(framework|sdk|kubernetes|inference engine|compiler|runtime|benchmark|orm|infrastructure)\b": -1.5}
def api(path, tries=1):
    """One answer from GitHub. A refusal for asking too often is waited out once."""
    h = {"User-Agent": "Mozilla/5.0 (compatible; feed reader)", "Accept": "application/vnd.github+json"} | ({"Authorization": f"Bearer {TOKEN}"} if TOKEN else {})
    try:
        with urllib.request.urlopen(urllib.request.Request("https://api.github.com/" + path, headers=h), timeout=25) as r: return json.load(r)
    except urllib.error.HTTPError as e:
        if tries < 2 or e.code not in (403, 429): raise
        time.sleep(20); return api(path)
def told():
    """Addresses of every project the page already covered."""
    return {s["url"].rstrip("/").lower() for d in os.listdir(STORIES) if not d.startswith("trial-") for s in load(f"{STORIES}/{d}/facts.json", {}).get("sources", [])}
def plain(md):
    """A readable version of a project's own page, with its commands kept."""
    md = re.sub(r"(?s)<!--.*?-->", " ", md); md = re.sub(r"!\[[^\]]*\]\([^)]*\)", " ", md); md = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", md); md = html.unescape(re.sub(r"<[^>]+>", " ", md)); md = re.sub(r"[*`]+", "", md); md = re.sub(r"[_#|]+", " ", md)
    return "\n".join(x for x in (re.sub(r"[ \t]+", " ", l).strip() for l in md.splitlines()) if len(x) > 2 and not re.fullmatch(r"[-:\s>]+", x))
def about(n):
    """Star counts are said as a round number that is always true: 130,016 becomes 'more than 130,000'."""
    p = 10 ** max(0, len(str(n)) - 2); return n // p * p
def readme(c):
    """The project as a source: its real numbers first, then its own page."""
    r = c["repo"]; u = f"https://raw.githubusercontent.com/{r['owner']}/{r['name']}/HEAD/"
    for f in ("README.md", "readme.md", "README.MD", "Readme.md"):
        try: t = urllib.request.urlopen(urllib.request.Request(u + f, headers={"User-Agent": "Mozilla/5.0 (compatible; feed reader)"}), timeout=20).read(400_000).decode("utf-8", "replace"); break
        except OSError: t = ""
    t = plain(t)
    if len(t) < 700: return None
    head = f"GitHub shows that {r['owner']}/{r['name']} has {r['stars']:,} stars today, which is more than {about(r['stars']):,} stars.\nThe project was created in {r['created']} and its license is {r['license']}.\nIts description is: {r['about']}\n"
    return {"id": "s0", "url": c["url"], "title": f"{r['owner']}/{r['name']}", "text": head + t[:13000], "outlet": "github.com", "name": "GitHub", "repo": r}
def find():
    day = lambda n: (now() - dt.timedelta(days=n)).date().isoformat(); seen, out, failed = told(), {}, []
    for q in (f"created:>{day(35)} stars:>1500", f"created:>{day(110)} stars:>6000", f"topic:claude-code pushed:>{day(14)} stars:>12000", f"topic:ai-agents pushed:>{day(14)} stars:>12000", f"topic:llm pushed:>{day(14)} stars:>20000", f"topic:ai pushed:>{day(14)} created:>{day(300)} stars:>5000"):
        try: items = api("search/repositories?" + urllib.parse.urlencode({"q": q, "sort": "stars", "order": "desc", "per_page": 50}), 2)["items"]
        except (OSError, ValueError, KeyError) as e: failed.append(f"{q[:30]}: {type(e).__name__} {getattr(e, 'code', '')}"); continue
        for r in items: out[r["full_name"]] = r
        time.sleep(3)  # GitHub refuses quick repeats
    C = []
    for r in out.values():
        d, t = (r["description"] or "").strip(), r["full_name"] + " " + (r["description"] or "") + " " + " ".join(r.get("topics") or []); n = r["stargazers_count"]; lic = (r["license"] or {}).get("spdx_id") or ""
        age = max(3, (now() - dt.datetime.fromisoformat(r["created_at"].replace("Z", "+00:00"))).days)
        if r["archived"] or r["fork"] or len(d) < 15 or not d.isascii() and len(re.findall(r"[^\x00-\u024f\u2000-\uffff]|[\u3040-\u9fff]", d)) > 3 or not AI.search(t) or NO.search(t) or r["html_url"].lower() in seen: continue
        if lic in ("", "NOASSERTION") or r["forks_count"] < n * .015: continue  # no clear license, or stars that nobody uses
        s = {"traction": round(min(4, math.log10(n) - 2), 2), "speed": round(min(4, 1.3 * math.log10(1 + n / age)), 2), "fun": round(sum(v for p, v in FUN.items() if re.search(p, d, re.I)), 2), "sensitive": 0, "repeat": 0}
        C.append({"title": f"{r['full_name']}: {d[:160]}", "url": r["html_url"], "score": round(sum(s.values()), 2), "why": s, "outlets": [f"GitHub, {n:,} stars"], "age_hours": 0, "links": [], "repo": {"owner": r["owner"]["login"], "name": r["name"], "about": re.sub(r"[^\x20-\x7e]+", " ", d).replace("  ", " ").strip()[:130], "stars": n, "license": lic, "created": r["created_at"][:7]}})
    C.sort(key=lambda c: -c["score"]); return C, failed
if __name__ == "__main__":
    if len(sys.argv) > 1:  # python tools.py OWNER/NAME shows one project as a source
        r = api("repos/" + sys.argv[1]); x = readme({"url": r["html_url"], "repo": {"owner": r["owner"]["login"], "name": r["name"], "about": r["description"] or "", "stars": r["stargazers_count"], "license": (r["license"] or {}).get("spdx_id") or "not clear", "created": r["created_at"][:7]}}); sys.exit(print(x["text"] if x else "its page is too short to check") or 0)
    C, failed = find(); json.dump({"at": now().isoformat(timespec="seconds"), "failed": failed, "candidates": C[:30]}, open(f"{SYS}/tools.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False); print(f"{len(C)} projects, searches failed: {failed or 'none'}")
    for c in C[:20]: print(f"{c['score']:5.1f}  {c['outlets'][0]:<26} {c['title'][:120]}")
    if not C: sys.exit(1)
