# World Breaking News – project guide for Claude

## What this project is
"World Breaking News" is a daily news show in English for learners (CEFR level A2–B1).
The owner presents the show. Each episode has:
- 4 world news stories from the last 24–48 hours, one per category:
  1. politics / diplomacy, 2. economy / society, 3. science / technology / environment, 4. culture / sport
- a script read by a natural male voice (about 12–15 minutes)
- an interactive learning app: ONE self-contained HTML file with the audio inside

The original brief (in French) is in `prompts/original_episode_prompt_fr.md`. It also asks for a video
editing script (Version A), a teleprompter text (Version B) and a PDF worksheet. Make those only when the owner asks.
Example: `episodes/2026-11-30/` has a Version A script and a PDF worksheet.

## How to talk to the owner
- He lives in Morocco and speaks French. He wants you to answer **in English at A2–B1 level**
  (short sentences, simple words) so he can practise.
- He wants you to **correct his English** when he writes: show his phrase, then the better version, briefly.
- Explain technical things simply. He is not a developer.

## Folder structure
The only project folder is Downloads\WorldBreakingNews_project\wbn-project. Always work here. Do not create another copy.

```
app/template.html          the app (player, text that follows the voice, headlines, vocabulary, quiz, gap fill, expression). Placeholders {{...}}
episodes/YYYY-MM-DD/       one folder per episode
  script.txt               the spoken text. Each section starts with a line "@id" (ids must match episode.json "sections")
  episode.json             all app data (see below)
  expression.html          the "Expression of the day" view (<section id="v-expression">…</section>)
  check.js                 the checker for the learner's own sentence (button #trybtn)
  pronunciation.json       optional: extra spoken spellings for names in this episode
  narration.mp3, segments.json   made by tools/tts.py – do not edit by hand
tools/tts.py               makes narration.mp3 + segments.json (Kokoro, voice am_michael, speed 0.85, offline)
tools/build.py             builds dist/World_Breaking_News_YYYY-MM-DD.html (audio embedded as base64)
tools/test_app.py          headless browser check of a built file
tools/build_apk.py         builds the Android app (dist/WorldBreakingNews.apk) from all published episodes
android/                   Android app source (WebView, icon, wbn.keystore – keep it secret and safe)
android/keystore.properties  the keystore password (password=...). Local only: never commit it or wbn.keystore (public repo)
tools/pronunciation.json   global spoken spellings (names, acronyms)
```

## Make a new episode (daily workflow)
1. **Research.** Search the web for the 4 most important international stories of the last 24 hours (one per category).
   - Real international interest, serious sources, verifiable facts. Check every number and name in 2+ sources.
   - Avoid violent, frightening or sensational stories. Stay neutral on politics (no opinions).
   - If sources disagree on a detail (a scorer, a number), leave the detail out.
   - Stories about Africa or Morocco are welcome when they are really in the news (the audience is partly Moroccan).
2. **Write `script.txt`** (copy the structure of `episodes/2026-12-14/script.txt`):
   - sections: `@intro` (~170 words), 4 stories (~250–300 words each), `@word` (~130), `@outro` (~150). Total 1,550–1,750 words.
   - Story section ids are free (e.g. `g20`, `trade`, `sky`, `sport`) but must match `episode.json`.
   - A2–B1 rules: sentences of 10–18 words; tenses: present simple/continuous, past simple, will, going to
     (avoid present perfect and passive when possible); many connectors (However, As a result, Meanwhile,
     In addition, For example, According to…); explain every difficult word in the text; repeat key words.
   - End each story with "The key words of this story are: …".
   - Expression of the day: a word or phrasal verb that really appears in a story, simple meaning, origin if fun,
     2 examples, one grammar tip. Use it again in the outro.
   - Outro: quick review + one open question for the comments.
   - Write numbers as words when the voice could misread them ("three point two percent").
3. **Write `episode.json`** (copy `episodes/2026-12-14/episode.json`):
   - `date`, `dateLabel` ("Monday 14 December 2026"), `title`, `storeKey` ("wbnMMDD")
   - `sections`: 7 items `{id, n, t}` in script order (n = short label, t = title)
   - `vocabulary`: 12–15 words from the script `{word, type, definition, french, example, match}`.
     `match` is a JavaScript regex (as a string) that finds the word in the script, e.g. `\\btariffs?\\b`
   - `headlines`: 4 items `{section, category, headline, figure, figureLabel, summary, sources?}`
     (`sources` optional: list of `{name, url}`)
   - `quiz`: 5 items `{question, options, answer (index), explanation}`; mix multiple choice and True/False
   - `gapFill`: 8 items `{before, answer, after}`; `wordBank` = exactly the 8 answers, in a mixed order
4. **Write `expression.html` and `check.js`** (copy and adapt the 2026-12-14 files). Add the question of the day there.
5. **Voice:** `python3 tools/tts.py episodes/YYYY-MM-DD` (about 12 minutes of work for 12 minutes of audio).
   Listen to names. If one is wrong, add it to the episode's `pronunciation.json` and run again.
6. **Build:** `python3 tools/build.py episodes/YYYY-MM-DD`
7. **Test:** `python3 tools/test_app.py dist/World_Breaking_News_YYYY-MM-DD.html` must print OK. Look at the screenshot.
8. **Android app:** `py tools/build_apk.py` (Windows) → `dist/WorldBreakingNews.apk` with all published episodes
   (works offline). It uses the Android SDK from Android Studio. It is signed with `android/wbn.keystore`:
   never delete or change this key, or the phone refuses the update. versionCode grows by itself.
   Tell the owner to copy the APK to his phone and install it over the old one (progress is kept).
   Since 17 Dec 2026 the app is **online first**: it opens the website (SITE in MainActivity.java), so new
   published episodes appear on the phone without a new APK. Without internet it opens the episodes inside the APK.
   A new APK is only needed when the app itself changes (or to refresh the offline episodes).
9. **Deliver:** give the owner the HTML file from `dist/`. Tell him the 4 stories in short simple English, with sources.

## The daily robot (GitHub Actions)
- `.github/workflows/daily.yml` runs every morning: news.py → write_episode.py (Claude API, model in `WBN_MODEL`,
  default claude-haiku-5-5) → tts.py → audio uploaded as release `ep-YYYY-MM-DD` → commit → site.py → GitHub Pages.
- New episodes are drafts (`"status": "draft"` in episode.json, page in `/drafts/`). An issue tells the owner.
  `.github/workflows/publish.yml` (manual button, or any push that changes episodes/app) publishes and rebuilds the site.
- narration.mp3 of new episodes is NOT committed (too big); it lives in the GitHub release of that day.
- write_episode.py validates the answer (ids, word count, vocabulary regexes, quiz indexes, 8 different gap answers,
  expression present, sources) and asks the model to fix problems (2 retries). Keep this validation when you change it.
- Test without the API: `WBN_DATE=2026-12-20 python3 tools/write_episode.py --mock answer.json`.

## Decisions already made (keep them)
- Voice: Kokoro `am_michael` (American male), speed 0.85. Not gTTS / espeak (they sound robotic).
- The MP3 is embedded inside the HTML (base64 → Blob URL). One file, works offline, no server.
- Audio: mono, 64 kbps, so the HTML stays under ~9 MB.
- Design: broadcast red (#c8102e), Archivo + Inter fonts, light and dark mode, works on a 360 px phone.
- Pauses: 0.55 s between sentences, 0.6 s between paragraphs, 1.2 s between sections.
- The old Grok-made Android app is not part of this project.

## Setup on a new computer
- Windows (the owner uses Windows + PowerShell): `powershell -ExecutionPolicy Bypass -File .\setup.ps1`
- Mac / Linux: `./setup.sh`
It installs the Python packages, the 340 MB voice model into `models/`, ffmpeg and the test browser.
On Windows, use `python` instead of `python3` in the commands above.
