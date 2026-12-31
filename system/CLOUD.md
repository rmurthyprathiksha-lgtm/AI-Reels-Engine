# Running in the cloud, for free

`.github/workflows/reel.yml` runs on GitHub's computers, which are free for a public repo. No PC has to be on.

| Step | Does | Key it can read |
|---|---|---|
| write | Finds the day's AI story, reads at least two outlets, writes and checks the text, chooses the 3D scenes (`system/writer.py`, Gemini free tier) | `GEMINI_API_KEY` |
| make | Voice, video, quality gate | none |
| send | Uploads to YouTube with the AI label, to go public at the time in `youtube_times` in `config.example.json` | `YOUTUBE_ENV` |
| keep | Saves the story and its link in the repo, so it is never posted twice | none |

It starts at about 6:23 Paris time in winter and tries again four times until about 13:23. When the day's Short is up, later runs stop at once. If no story passes by the last run, a story called `backup-NN-name` in `engine/stories/` is used, if there is one.

## Set up once

1. Make a free Gemini key at https://aistudio.google.com/apikey with a personal Google account. Do not turn on billing: without it nothing can be charged.
2. In the repo on GitHub: Settings, Environments. Make `writer` with the secret `GEMINI_API_KEY`, and `youtube` with the secret `YOUTUBE_ENV`. Under "Deployment branches" choose "Selected branches" and add `main`, for both.
3. For `YOUTUBE_ENV`: connect with `system/connect_youtube.py`, then run `python system/copy_key.py`. It puts the value on the clipboard for two minutes without showing it. Paste it into the secret.
4. Actions, Daily reel, Run workflow. This is a real run: it posts if everything passes.

## Stop it

Add an empty file called `PAUSE` to the repo, or choose Actions, Daily reel, Disable workflow. A Short that YouTube already holds has to be deleted in YouTube Studio.

## Rules

- Never print a key and never add one to a file. Logs of a public repo can be read by everyone.
- The quality gate decides. Never weaken a check to get a reel through.
- Free Gemini use may be read by Google to improve its products, so nothing private goes in.
