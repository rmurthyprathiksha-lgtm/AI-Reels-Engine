# Running in the cloud

`.github/workflows/reel.yml` runs on GitHub's computers, which are free for a public repo. No PC has to be on.

| Step | Does | Key it can read |
|---|---|---|
| write | Finds the day's AI story, reads at least two outlets, writes and checks the text, chooses the 3D scenes (`system/writer.py`: Claude, with free Gemini as the backup) | `ANTHROPIC_API_KEY`, `GEMINI_API_KEY` |
| voice, draw, make | Voice and sound, then the pictures on eight computers at once, then joining and the quality gate | none |
| send | Uploads to YouTube with the AI label, to go public at the time in `youtube_times` in `config.example.json` | `YOUTUBE_ENV` |
| keep | Saves the story and its link in the repo, so it is never posted twice | none |

**The switch:** `LIVE` near the top of `reel.yml`. While it is "no", the timer only reports that it started and nothing is made or posted. Set it to "yes" once a trial reel is approved and nothing else posts to the same channel.

**The clock:** `system/clock.gs` runs in Google Apps Script, in the owner's personal Google account, and starts the run between 6:00 and 7:00 Paris time, with two more tries from 9:00 and 13:00. GitHub's own timer stays on as a backup, because it often starts hours late. When the day's Short is up, later runs stop at once. If no story passes by the last run, a story called `backup-NN-name` in `engine/stories/` is used, if there is one.

## Set up once

1. Make a free Gemini key at https://aistudio.google.com/apikey with a personal Google account. Do not turn on billing: without it nothing can be charged.
2. In the repo on GitHub: Settings, Environments. Make `writer` with the secret `GEMINI_API_KEY` and, if Claude should write, `ANTHROPIC_API_KEY`. Make `youtube` with the secret `YOUTUBE_ENV`. Under "Deployment branches" choose "Selected branches" and add `main`, for both.
3. For `YOUTUBE_ENV`: connect with `system/connect_youtube.py`, then run `python system/copy_key.py`. It puts the value on the clipboard for two minutes without showing it. Paste it into the secret.
4. Claude costs money for each story, everything else is free. The writer stops using Claude after 1.50 dollars in one run (`LIMIT`) and goes on with Gemini. Also set a monthly limit where the key was made. Without a Claude key it runs on Gemini alone.
5. Actions, Daily reel, Run workflow. With "Trial" ticked it makes a reel and posts nothing; the video is under "reel" at the bottom of the run. Without the tick it is a real run: it posts if everything passes.

## Stop it

Add an empty file called `PAUSE` to the repo, or choose Actions, Daily reel, Disable workflow. A Short that YouTube already holds has to be deleted in YouTube Studio.

## Rules

- Never print a key and never add one to a file. Logs of a public repo can be read by everyone.
- The quality gate decides. Never weaken a check to get a reel through.
- Free Gemini use may be read by Google to improve its products, so nothing private goes in.
