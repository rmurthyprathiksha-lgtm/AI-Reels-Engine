# Scene library

Every daily reel uses **the tool look** below. The older 3D story scenes further down are only for backup reels.

<!-- tool look -->
## The tool look

A cartoon host stands at the bottom and talks. Beside her is our robot in a costume that plays the tool. Above them a live screen shows the real thing. `stories/2027-01-02-caveman/film.json` is the worked example.

- Top level: `theme` (sun, ocean, grape, leaf, candy, ink), `music` (playful, wonder, mystery, tension), `cast` `{ "costume": "...", "color": "...", "shirt": "..." }`, `shots`.
- `costume`: caveman, detective, wizard, boss, builder, artist, agent, king, none. Pick the one that plays the tool. Colours: ice, amber, red, mint, cream.
- Every shot: `type`, `from`, `to` (script line numbers from 0, `to` only for more than one line), `on` (words really spoken in that shot, lower case, or seconds such as 0.15).
- `pose`: a list. The first is how the host starts, each next one begins at the matching `on`. rest, point, open, wow, think, wave, shrug, up. `mood`: happy, wow, hmm.
- `look`: another theme for one shot. Use it for the catch, so the colour change says "but".
- Only the first shot has `labels`: one title, `[{ "text": "Claude,<br><b>but caveman</b>", "style": "title" }]`.

| Scene | Shows | Options |
|---|---|---|
| hero | The robot in costume on a set, with a speech bubble. First and last shot | set (cave, stage, desk), say (up to 14 letters), on [word that makes it jump] |
| repo | The project card, stars counting up | owner, name, about, stars, on [word when the count lands] |
| search | A search box, then the project found | query, owner, name, about, on [typing starts, result shows] |
| terminal | One real command being typed | command, lines (up to 3 short results), on [typing starts, done] |
| versus | Long answer against short answer | long {name, text, value}, short {name, text, value}, unit, on [long, short] |
| answer | One question, one answer | who, ask, answer, badge, mono (true for code), on [answer lands] |
| chips | A sentence breaking into coloured pieces | head, text, on [breaks] |
| list | Up to 4 rows with a tick or a cross | head, items, marks [check, cross], on [one word per row] |
| meter | 2 or 3 bars, always true to scale | head, items [{label, value, show, color}], max, note, on [one word per bar] |
| tiles | One small tile for each real case, up to 120 | head, groups [{n, label, color}], note, on [one word per group] |
| receipt | Prices being crossed out | head, items [{name, price}], total, on [one word per item, then the total] |
| face | The host close up, for the turn in the story | word (up to 12 letters), pose, mood, on [word shows] |
| follow | The follow button being pressed | on [follow] |

- 9 to 14 shots, something new every 2 to 4 seconds, never the same scene twice in a row, at least 7 different ones.
- Shot 1 is `hero`. The project card comes within the first 4 shots. `follow` goes on the follow line, `hero` on the last line.
- Everything on a screen is real: the command, the answers and the prices stand on the project's page or in the article. Say whose number it is in the label ("Measured by JetBrains", "Their own test").
- Never a company's logo or a real person's face.
<!-- end of tool look -->

## Older 3D story scenes, for backups

A reel is `stories/ID/film.json`. The shots must cover every script line in order. Look at `stories/_gallery/stills.jpg` to see each scene.

```json
{ "theme": "night", "music": "tension",
  "shots": [ { "type": "robot", "from": 0, "to": 0, "on": ["caught"], "mood": "calm", "moodOn": "alarm",
               "labels": [ { "text": "The hidden<br><b>scanner</b>", "style": "title", "color": "red" } ] } ] }
```

- `from`, `to`: script line numbers, starting at 0. `to` can be left out for one line.
- `on`: words that trigger the action, matched inside the shot's own lines. `"4:scan"` means the word on line 4. A number means seconds after the shot starts. A word that is not found stops the build.
- `labels`: extra text. `style`: `title` (first shot only), `tag`, `side`, `small`, `follow`. Options `x`, `y`, `on`, `off`, `color`.
- `theme`: night, ember, deep, violet, steel. `music`: mystery, wonder, tension, playful. Change both from the previous reel.
- Colours: ice, amber, red, mint, cream.
- Text safe area: x 40 to 1040, y 230 to 1440. Keep text left of x 900 below y 1040.

| Scene | Shows | Options |
|---|---|---|
| robot | Our robot character | mood, moodOn (calm, happy, alarm, sly), prop (code, core, chip, coin), color, count 1 to 5, talk |
| swarm | 15 robots | mood, moodOn, color, on, only (one robot number changes) |
| case | Glass dome, a hand takes the glowing core | color, take, rewind (closes the loop) |
| document | Page from the source with a stamp | source, date, title [lines], stamp, on |
| calendar | Up to 3 dates | month, days, on |
| number | Huge number counting up | value, from, prefix, suffix, decimals, color, on, bars |
| words | One or two huge words | lines, color, on |
| chat | Phone with bubbles | messages [{me, text}], on |
| screen | Monitor with typed lines, up to 6 | title, lines, color, on |
| bars | True to scale bar chart, up to 4 | items [{label, value, show, color}], on |
| racks | Data center, one machine apart | focus, color, on |
| badge | Pass card into a reader | title, line, good, on |
| models | One or two glowing AI models | models [{name, color, kind}], copy, on |
| gate | Heavy doors | figure (thief, robot, none), open, tag, on |
| checklist | Up to 3 items ticked or crossed | items, marks, tint, on |
| questions | 1 to 3 question marks | count, color |
| globe | World with pins and routes | pins, color |
| figure | Hooded unknown person | mark, lights |
| chip | Chip on a board | name, color, count |
| network | Neural network | color, color2, on |
| coins | Coins piling up | stacks, label3d, on |
| balance | Tipping scales | left, right, heavy, on |

**Rules**
- 9 to 14 shots. No shot longer than about 5 seconds. Never the same scene twice in a row.
- `document` shows a real headline only, word for word, with the real outlet and date.
- `chat` and `screen` never show an invented quote as if it were real. Use real wording, or something clearly generic.
- Never use a company's logo or a real person's face.
- Each backup reel gets at least one new scene of its own in `stories/ID/custom.js`, so the page does not look like a template. Export `SHOTS = { name(g, o) { ...; return (t, l, k) => cam(v3(...), v3(...)); } }`, import helpers from `../../lib/kit.js` and `../../lib/shots.js`. Motion must depend only on `t`, `l` and `k`. If it turned out well, move it into `lib/shots.js` and add it to this table.
- A calendar, words, chat or bars shot may not start empty: its first `on` must come within 0.9 seconds. Use a number like `0.15`.
