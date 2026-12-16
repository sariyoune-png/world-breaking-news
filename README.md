# World Breaking News

A daily English news show for learners (A2–B1), with an interactive app for each episode.

## Start with Claude Code
1. Unzip this folder.
2. Open a terminal in the folder and run the setup (only the first time):
   - Windows (PowerShell): `powershell -ExecutionPolicy Bypass -File .\setup.ps1`
   - Mac / Linux: `./setup.sh`
3. Run `claude` in the folder.
4. Ask: **"Make today's episode."** Claude reads `CLAUDE.md` and follows the workflow.

## Android app
`py tools/build_apk.py` makes `dist/WorldBreakingNews.apk` with all published episodes (needs Android Studio's SDK).
Keep `android/wbn.keystore` safe: the same key is needed for every update.

## Episodes
Ready-made apps are in `dist/` (open them in any browser, also offline):
- 30 November 2026: Spain election, OPEC+, Pakistan's first astronaut, Arsenal 2–2 Man City
- 5 December 2026: EU visas, OECD forecast, Maya tombs, beach soccer Senegal–Morocco
- 14 December 2026: G20 in Miami, Canada–India trade deal, Geminid meteor shower, Arsenal 4–1 Bournemouth

## The daily robot (no laptop needed)
Every morning, GitHub Actions (free) does everything by itself:
1. collects the news from free RSS feeds (BBC, The Guardian, Al Jazeera, NPR) – `tools/news.py`
2. asks the Claude API to choose 4 stories and write the A2–B1 episode – `tools/write_episode.py`
3. makes the voice – `tools/tts.py`
4. saves the audio as a GitHub release, builds the website and publishes it on GitHub Pages – `tools/site.py`
5. opens a GitHub issue (you get an email) with a link to check the new episode

By default a new episode is a **draft**. After your check, go to **Actions → Publish episode → Run workflow**.

### One-time setup
1. Create a **public** GitHub repository (for example `world-breaking-news`) and put these files in it.
2. Get a Claude API key in the Claude Console (platform.claude.com) and add a little credit.
3. In the repository: **Settings → Secrets and variables → Actions → New repository secret**
   - Name: `ANTHROPIC_API_KEY` – Value: your key. (It stays secret, even in a public repository.)
4. **Settings → Pages → Build and deployment → Source: GitHub Actions**
5. **Actions** tab → enable workflows → **Daily episode → Run workflow** (first test, about 20 minutes).

### Options (Settings → Secrets and variables → Actions → **Variables**)
- `WBN_MODEL` – default `claude-haiku-5-5` (cheapest). `claude-sonnet-5-5` writes better but costs more.
- `WBN_AUTO_PUBLISH` – `true` = publish without your check (not recommended).
- The time is in `.github/workflows/daily.yml` (`cron`, in UTC).
