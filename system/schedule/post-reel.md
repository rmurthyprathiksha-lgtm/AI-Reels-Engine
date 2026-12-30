---
name: ai-page-post-reel
description: Posts the day's reel once it has passed the quality gate. Checks at 18:00, 20:00 and 22:00 in case the laptop was opened late, and never posts twice in a day. In practice mode it only reports.
---

Run the evening posting job for the AI Instagram page.

Work in: <project folder>
Read system\PLAYBOOK.md, follow its "Rules for every job", then do "Job 2: post" only. the owner has decided that reels which pass the quality gate are posted without asking, but only when "mode" in system\config.json is "live". The owner sets that by telling Claude to go live. Never change the mode yourself, never post by any route other than system\publish.py, and never edit gate.json.

Finish with one or two plain sentences: what was posted with its link, or what would have been posted in practice mode, or what went wrong.
