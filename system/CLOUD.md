# Running without a PC

1. **Writer.** A Claude cloud scheduled task clones this repo every morning, writes the day's story and pushes it to a `claude/` branch. It has no keys.
2. **Maker.** `.github/workflows/reel.yml` picks the story up, records the voice, renders the video and runs the quality gate. It has no keys either.
3. **Sender.** A separate job sends the finished video to YouTube with the AI label, to go public at the time in `youtube_times` in `config.example.json`. Only this job can read the `YOUTUBE_ENV` secret, which lives in the GitHub environment `youtube`, limited to the `main` branch.

To stop everything, add an empty file called `PAUSE` to the repo and switch off the scheduled task. A Short that YouTube already holds has to be deleted in YouTube Studio.

## Job for the writer

You run alone and nobody can answer questions. Write one story, check it, push it, stop. Never post anything, never edit files outside your own story folder, never touch `.github` or `system`.

1. **Setup.** From the repo root: `python3 -m pip install -q numpy pillow; (cd engine && npm ci --ignore-scripts --no-audit --no-fund --silent && node node_modules/esbuild/install.js)`. If `ffmpeg` is missing, `sudo apt-get update -qq && sudo apt-get install -y -qq ffmpeg`. `export TZ=Europe/Paris`; the date in the folder name is today's date in Paris. If a folder in `engine/stories/` that starts with today's date has a `posted.json`, stop: the day is done.
2. **Read** `system/PLAYBOOK.md` ("Rules for every job" and "Job 1") and `engine/SCENES.md`, and look at the last two stories in `engine/stories/`. Follow Job 1 with these differences:
   - Find stories with `python3 system/scout.py`. If the feeds cannot be reached, use web search for AI news of the last two days instead.
   - Skip any subject that already has a folder in `engine/stories/`.
   - The hook scorer and caption checker are not here. Judge the hook yourself: concrete, under 3 seconds, true, and something a stranger would stop for.
   - The caption asks people to follow. Never offer a message for a comment.
   - No voice is made here. `cd engine && python3 make.py ID draft` gives rough timing and `stories/ID/stills.jpg`. Look at the picture, fix anything dark, empty, cut off or covered, and repeat until it is good. The words "layout ok" must appear.
   - Skip `make.py voice`, `render` and `gate.py`. They run on GitHub afterwards. Because no person will catch a mistake, spell numbers and names in `script.txt` so that a voice reads them right, and keep the script between 110 and 140 words.
   - Animation times must follow words (`"on": "robots"`), not seconds, because the real voice is timed later.
3. **Review** with a fresh agent as in Job 1, then `python3 system/review.py ID pass "summary"`. If the review finds something you cannot fix, take another topic. After 3 failed topics, stop without pushing.
4. **Push only the story**: `git checkout -B claude/story-DATE`, then `git add -f` on these files in `engine/stories/ID/` only: `script.txt caption.txt facts.json film.json hooks.txt custom.js review.json`, and `say.json` if you made one. Commit as "Story ID" and push that branch. If your session gave you another branch name that starts with `claude/`, use that one. Do not open a pull request.

Finish with two sentences: the story and its hook, or why there is none.
