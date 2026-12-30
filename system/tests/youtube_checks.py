"""Checks for the YouTube copy of each reel. Run by test_system.py, against a fake YouTube. Nothing real is contacted."""
import youtube; common.cfg.update(mode="live", youtube_channel="UC1"); yc = []; G = {}
def yreset(**k):
    reset(); yc.clear(); G.update(dict(channel="UC1", list=[], crash=None, privacy="public", label=True, expired=False), **k); S = story(D); open(f"{S}/script.txt", "w").write("A hook line.\nMore."); open(f"{S}/caption.txt", "w").write("Comment SOURCES and you get the links.\n\nA fact with a <tag>.\n\nThis reel is AI generated.\n\n#ai")
    json.dump({"pass": True, "video_sha": common.sha(f"{S}/reel.mp4"), "caption_sha": common.sha(f"{S}/caption.txt")}, open(f"{S}/gate.json", "w")); open(f"{Y}/youtube.env", "w").write("CLIENT_ID=cid-123456\nCLIENT_SECRET=YTS3CRET9999\nREFRESH_TOKEN=REFR3SH-9999\n"); return S
def ygo(req, timeout=60):
    u, m = req.full_url, req.get_method(); yc.append((m, u, req.data.read() if hasattr(req.data, "read") else req.data))
    if "oauth2" in u:
        if G["expired"]: raise youtube.YtError(youtube.scrub("bad token YTS3CRET9999"))
        return {"access_token": "t"}, {}
    if "/channels" in u: return {"items": [{"id": G["channel"], "contentDetails": {"relatedPlaylists": {"uploads": "UU1"}}}]}, {}
    if "/videos?part=status" in u: return {"items": [{"status": {"privacyStatus": G["now"]}}] if G.get("now") else []}, {}
    if "/playlistItems" in u: return {"items": G["list"]}, {}
    if m == "POST": return {}, {"Location": "https://up/1"}
    if G["crash"]: raise ConnectionError("network died")
    q = meta_of()[-1]["status"]; return {"id": "V1", "status": {"privacyStatus": G["privacy"] if q["privacyStatus"] == "public" else "private", "containsSyntheticMedia": G["label"], **({"publishAt": q["publishAt"]} if "publishAt" in q and not G.get("no_time") else {})}}, {}
youtube._go = ygo; puts = lambda: [c for c in yc if c[0] == "PUT"]; meta_of = lambda: [json.loads(c[2]) for c in yc if c[0] == "POST" and "/upload/" in c[1]]
S = yreset(); r = run(publish.main); b = meta_of()[0]; check("POSTED " + D in r and "ON YOUTUBE" in r and puts()[0][2] == open(f"{S}/reel.mp4", "rb").read(), "the reel posted on Instagram goes on YouTube too, same file")
check(b["status"] == {"privacyStatus": "public", "selfDeclaredMadeForKids": False, "containsSyntheticMedia": True} and b["snippet"]["title"] == "A hook line", "the Short is public, has the AI label and is not marked for children"); check("AI generated" in b["snippet"]["description"] and "SOURCES" not in str(b) and "<" not in str(b), "the description keeps the AI line, drops the Instagram offer and has no forbidden signs")
yc.clear(); r = run(publish.main); check("already posted" in r and not yc, "never puts the same reel on YouTube twice")
yreset(crash=True); r = run(publish.main); check("POSTED " + D in r and "next run tries again" in r and len(common.ledger("posted")) == 1, "a YouTube problem never touches the Instagram post"); G["crash"] = None; yc.clear(); r = run(publish.main); check("already posted" in r and "ON YOUTUBE" in r and not published(), "a later run tries YouTube again, without a second Instagram post")
yreset(crash=True); run(publish.main); G.update(crash=None, list=[{"snippet": {"title": "A hook line", "publishedAt": common.now().isoformat(), "resourceId": {"videoId": "V7"}}}]); yc.clear(); r = run(publish.main); check("had arrived" in r and not puts() and common.ledger("youtube")[0]["video"] == "V7", "an upload that did arrive is found, not sent again")
yreset(crash=True); run(publish.main); G.update(crash=None, list=[{"snippet": {"title": "A hook line", "publishedAt": "2026-01-01T00:00:00Z", "resourceId": {"videoId": "V0"}}}]); yc.clear(); run(publish.main); check(len(puts()) == 1, "an old video with the same title is not mistaken for it")
yreset(channel="UC-other"); r = run(publish.main); check("WRONG CHANNEL" in r and not meta_of(), "refuses any other YouTube channel"); yreset(expired=True); r = run(publish.main); check("YouTube failed" in r and "YTS3CRET9999" not in r + open(common.LEDGER).read(), "hides the keys in errors")
yreset(privacy="private", label=None); r = run(publish.main); check("CHECK THIS SHORT" in r and "not public" in r and "AI label" in r, "says so if YouTube hides the Short or drops the label")
S = yreset(crash=True); run(publish.main); G["crash"] = None; open(f"{S}/reel.mp4", "ab").write(b"x"); yc.clear(); r = run(youtube.run); check("changed after" in r and not yc, "a video changed after the quality check is not sent")
yreset(); common.cfg.update(mode="practice", youtube_mode="practice"); r = run(publish.main); check("PRACTICE" in r and "Would post as a Short right away: A hook line" in r and not yc, "practice mode never contacts YouTube"); common.cfg.update(mode="live", youtube_mode="live")
yreset(); open(f"{T}/PAUSE", "w").close(); r = run(youtube.run); check("PAUSED" in r and not yc, "PAUSE stops YouTube too"); yreset(); common.log("posted", story=D); L0 = [dict(e, at=(common.now() - common.dt.timedelta(days=3)).isoformat()) for e in common.ledger()]; open(common.LEDGER, "w").write("".join(json.dumps(e) + "\n" for e in L0)); r = run(youtube.run); check(not yc, "old reels are not sent in bulk")
yreset(); os.remove(f"{Y}/youtube.env"); r = run(publish.main); check("POSTED " + D in r and "NOT CONNECTED" in r and not yc, "Instagram still works while YouTube is not connected")
yreset(); run(publish.main); run(reach.page); h = open(reach.PAGE, encoding="utf-8").read(); check("Already on YouTube" in h and "YouTube Shorts title" not in h and "TikTok" in h, "the page stops asking for a hand made YouTube post")
# Timetable: Instagram in practice, YouTube live
W0 = dict(mon="20:00", tue="20:00", wed="19:00", thu="19:00", fri="16:00", sat="19:00", sun="19:00")
def yat(h, m=0, day=None, keep=False, **k):
    """A fresh day at this time. The clock is moved for every tool."""
    d = common.now0().replace(hour=h, minute=m, second=0, microsecond=0, tzinfo=None); d = (d + common.dt.timedelta(days=(day - d.weekday()) % 7) if day is not None else d).astimezone(); youtube.now = publish.now = common.now = lambda: d; youtube.today = publish.today = common.today = lambda: d.date().isoformat()
    if not keep: globals().__setitem__("D", common.today() + "-x"); yreset(**k); common.cfg.update(mode="practice", youtube_mode="live", youtube_times=W0)
    return d
common.now0, today0 = common.now, common.today; Z = lambda s: common.dt.datetime.fromisoformat(s.replace("Z", "+00:00"))
d = yat(9, 30, day=4); r = run(youtube.run); b = meta_of()[0]["status"]; check("SCHEDULED ON YOUTUBE" in r and "at 16:00" in r and b["privacyStatus"] == "private" and Z(b["publishAt"]) == d.replace(hour=16, minute=0) and b["containsSyntheticMedia"] is True, "a finished reel is scheduled for the day's time, with the AI label, before Instagram is live"); check(not calls, "that never touches Instagram")
yc.clear(); r = run(youtube.run); check("nothing new" in r and not puts(), "is scheduled only once")
T0 = []
for x in range(7): yat(8, 0, day=x); run(youtube.run); T0.append(Z(meta_of()[0]["status"]["publishAt"]).astimezone().strftime("%H:%M"))
check(T0 == list(W0.values()), "uses the right time for each weekday")
yat(9, 30, day=4, now="public"); run(youtube.run); yat(16, 5, day=4, keep=True); r = run(youtube.run); check("PUBLIC" not in r, "does not judge too early"); yat(16, 30, day=4, keep=True); r = run(youtube.run); r2 = run(youtube.run); check("NOW PUBLIC" in r and "PUBLIC" not in r2, "confirms once that it really became public")
yat(9, 30, day=4, now="private"); run(youtube.run); yat(16, 30, day=4, keep=True); r = run(youtube.run); check("should be public but is private" in r, "says so if a scheduled Short did not become public"); yat(9, 30, day=4, no_time=True); r = run(youtube.run); check("time was not confirmed" in r, "says so if YouTube ignores the time")
yat(18, 0, day=4); r = run(youtube.run); check("ON YOUTUBE" in r and meta_of()[0]["status"]["privacyStatus"] == "public" and "publishAt" not in meta_of()[0]["status"], "a reel that is ready late goes up right away"); yat(9, 30, day=4); json.dump({"pass": False}, open(f"{common.STORIES}/{D}/gate.json", "w")); r = run(youtube.run); check(not puts(), "a held reel is not scheduled")
story("backup-01"); open(f"{common.STORIES}/backup-01/script.txt", "w").write("Backup hook."); r = run(youtube.run); check(not puts(), "no backup before today's time"); publish.late = lambda: False; yat(17, 0, day=4, keep=True); r = run(youtube.run); r2 = run(youtube.run); check("ON YOUTUBE backup-01" in r and "nothing new" in r2 and len(puts()) == 1, "one backup, once, when today's reel is held")
yat(9, 30, day=4); common.cfg["youtube_mode"] = "practice"; r = run(youtube.run); check("Would post as a Short at 16:00" in r and not yc, "YouTube practice mode sends nothing"); yat(9, 30, day=4); run(youtube.run); open(f"{T}/PAUSE", "w").close(); r = run(youtube.run); check("STILL SCHEDULED" in r and "PAUSED" in r, "PAUSE warns about a Short YouTube already holds")
yat(9, 30, day=4); run(youtube.run); common.cfg["mode"] = "live"; yc.clear(); r = run(publish.main); check("POSTED " + D in r and not puts(), "a reel already scheduled on YouTube is not sent again after Instagram"); yat(9, 30, day=4, crash=True); run(youtube.run); G.update(crash=None, list=[{"snippet": {"title": "A hook line", "publishedAt": common.now().isoformat(), "resourceId": {"videoId": "V7"}}}]); run(youtube.run); check(common.ledger("youtube")[0].get("publish_at", "")[11:16] == "16:00", "a recovered upload keeps its posting time")
common.now = youtube.now = publish.now = common.now0; common.today = youtube.today = publish.today = today0; D = common.today() + "-x"; common.cfg.update(mode="live", youtube_mode="live", youtube_times=None)
import subprocess
for f in ("youtube.py", "publish.py"):
    q = subprocess.run([sys.executable, "-X", "utf8", os.path.join(os.path.dirname(youtube.__file__), f), "--help"], capture_output=True, text=True, encoding="utf-8"); check(q.returncode == 1 and "Nothing" in q.stderr and not q.stdout, f"{f} --help never posts")
# Connecting, with a pretend sign in page
import threading, webbrowser
def ylink(channel, scope="youtube.upload youtube.readonly", state=None, err=None):
    os.path.exists(f"{Y}/youtube.env") and os.remove(f"{Y}/youtube.env"); real = R.urlopen
    def opened(url):
        q = dict(U.parse_qsl(U.urlsplit(url).query)); G["asked"] = q
        def visit():
            if state:
                try: real(q["redirect_uri"] + "/?" + U.urlencode(dict(code="evil", state=state))).read()
                except R.HTTPError as e: G["forged"] = e.code  # refused, as it should be
            real(q["redirect_uri"] + "/?" + U.urlencode({"state": q["state"], **({"error": err} if err else {"code": "good"})})).read()
        threading.Thread(target=visit).start()
    def fake(rq, timeout=0):
        if rq.data: G["sent"] = dict(U.parse_qsl(rq.data.decode()))
        return io.BytesIO(json.dumps({"access_token": "a", "refresh_token": "RT", "scope": scope} if rq.data else {"items": [{"id": channel, "snippet": {"title": "Mine"}}]}).encode())
    webbrowser.open, R.urlopen, builtins.input, getpass.getpass = opened, fake, lambda *a: "cid", lambda *a: "hush-hush"
    r = run(lambda: exec(open(f"{Y}/connect_youtube.py", encoding="utf-8").read(), {"__name__": "x"})); R.urlopen = real; return r, os.path.exists(f"{Y}/youtube.env") and open(f"{Y}/youtube.env").read()
r, f = ylink("UC1"); check("Connected to Mine" in r and "REFRESH_TOKEN=RT" in f and "hush-hush" not in r and "RT" not in r and G["asked"]["code_challenge_method"] == "S256" and G["sent"]["code"] == "good", "connecting saves the key on this PC and shows no secret")
r, f = ylink("UC2"); check("different YouTube channel" in r and not f, "connecting the wrong channel saves nothing"); r, f = ylink("UC1", scope="youtube.upload"); check("not ticked" in r and not f, "a missing permission saves nothing"); r, f = ylink("UC1", err="access_denied"); check("access_denied" in r and not f, "saying no at Google saves nothing")
r, f = ylink("UC1", state="forged"); check(G.get("forged") == 404 and G["sent"]["code"] == "good" and bool(f), "ignores an answer that did not come from this sign in"); common.cfg["youtube_channel"] = ""
