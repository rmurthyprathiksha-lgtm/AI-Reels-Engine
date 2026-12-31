# AI Reels Engine

Makes one 3D animated AI news reel a day and posts it to Instagram and YouTube Shorts: finds a story, checks the facts, writes, voices, animates, checks quality, posts, answers comments and reads the numbers.

It starts in **practice mode**: nothing is posted until `mode` in `system/config.json` is set to `live`.

| Folder | What is in it |
|---|---|
| `system/` | Story finder, quality gate, posting, comments, numbers. Start with `PLAYBOOK.md` |
| `system/schedule/` | The instructions of the four Claude scheduled tasks |
| `system/tests/` | Safety checks against a fake Instagram and YouTube |
| `engine/` | Voice, 3D scenes, sound and video. Start with `SCENES.md` |
| `engine/stories/` | The source of each reel |

## Run it in the cloud, for free
`.github/workflows/reel.yml` makes a reel every day and schedules it on YouTube without any PC. See [system/CLOUD.md](system/CLOUD.md).

## Not in this repo, on purpose
Instagram and YouTube keys, the real `config.json`, private rules (`system/PRIVATE.md`), voice recordings, finished videos, posting records and the voice models.

## Set up on a new Windows PC
Needs Python 3.11, Node 26, ffmpeg, Google Chrome and the Claude desktop app.

```powershell
cd engine
npm ci
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe get_models.py
.\.venv\Scripts\python.exe ..\system\tests\test_system.py
```

Then:
1. Copy `system/config.example.json` to `system/config.json`, then set `whisper_python` to a Python that has `faster-whisper` installed, and `ig_username` to the account.
2. Put a voice recording in `voice/`, or skip this to use the stock voice.
3. Connect Instagram with `CONNECT-INSTAGRAM.md` and, if you want Shorts too, YouTube with `CONNECT-YOUTUBE.md`. Put your channel ID in `youtube_channel` in `config.json`.
4. Create the four scheduled tasks in Claude from `system/schedule/`. Change the folder path inside them.

## Upload lock
`system/guard.py` refuses any push that contains a key, a private file or a word listed in `system/private_words.txt`. Git does not copy hooks, so on a new PC create `.git/hooks/pre-push` with:

```sh
#!/bin/sh
exec "$(git rev-parse --show-toplevel)/engine/.venv/Scripts/python.exe" "$(git rev-parse --show-toplevel)/system/guard.py" --hook
```

This has only been run on one Windows ARM laptop. The steps above have not been tried on a second PC.
