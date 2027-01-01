# Changelog

Times are US Eastern. The version running is shown at the top of each run's log in the Actions tab.

## v1.9.0 — 2027-01-01 17:21 EST
- Checks in Discord that the new Bazaar post is there before deleting the older one, and that the older one is gone. If the new post is missing it posts once more, and keeps the older post if that fails too.
- Also removes any stray Bazaar posts the bot left behind.

## v1.8.0 — 2027-01-01 17:19 EST
- Posts the bazaar's stock fresh on every run and deletes the older post, so it stays near the bottom of the channel. It's sent silently. In a forum, one post is edited instead.

## v1.7.1 — 2027-01-01 17:18 EST
- The Bazaar post shows only the bazaar's listed price. Market prices stay in the Sheet.

## v1.7.0 — 2027-01-01 17:18 EST
- Adds one Discord post showing the bazaar's stock and prices, edited on every run. It goes in the trade channel unless the optional `DISCORD_BAZAAR_CHANNEL_ID` secret names another channel or forum.

## v1.6.1 — 2026-12-31 11:41 EST
- Updates the Discord summaries: the sync now runs every hour, and the technical one covers the timer and the Bazaar tab.

## v1.6.0 — 2026-12-29 18:43 EST
- Adds a Bazaar tab with a bazaar's stock, its prices and Torn's market price, refreshed on every run. It needs the optional `TORN_BAZAAR_KEY` secret and stays empty without it.

## v1.5.0 — 2026-12-29 10:15 EST
- Adds `hourly_timer.gs`, a Google script that starts the sync every hour, with setup steps in the README. The 10-minute schedule from v1.4.3 gave only 2 runs in its first day, so it stays on as a backup.

## v1.4.3 — 2026-12-27 22:10 EST
- Schedules the sync every 10 minutes instead of hourly. GitHub was skipping most hourly runs, leaving gaps of 3 to 8 hours.
- Updates the setup guide, project notes and summaries to match.

## v1.4.2 — 2026-12-27 22:08 EST
- Adds `CLAUDE.md`, a copy of `docs/PROJECT_NOTES.md`, so Claude Code loads the project notes automatically.

## v1.4.1 — 2026-12-27 22:07 EST
- Removes a Python cache folder committed by mistake.
- Adds `.gitignore`, which also keeps a local `.env` file with keys out of the repo.

## v1.4.0 — 2026-12-27 22:07 EST
- Adds the offline tests (`test_sync.py`).
- Adds project notes for Claude Code (`docs/PROJECT_NOTES.md`) and the Discord summaries (`docs/summaries.md`).

## v1.3.1 — 2026-12-20 19:44 EST
- Corrects this changelog's notes on version tags.

## v1.3.0 — 2026-12-20 19:43 EST
- Shows the version number and run time in the run log.
- Adds this changelog.

## v1.2.0 — 2026-12-20 19:40 EST
- Reacts to each Discord post with its status: ✅ counted, ⚠️ needs a check, 🔁 duplicate, ❌ ignored.
- Replies to ⚠️ posts with the reason.

## v1.1.0 — 2026-12-20 19:36 EST
- Converts each image to PNG and shrinks very large ones before reading.
- Records Claude's error message when an image can't be read.

## v1.0.0 — 2026-12-20 18:05 EST
- First version: reads trade screenshots from one Discord channel every hour and logs orders, items, inventory, price changes and total spent in a Google Sheet.
