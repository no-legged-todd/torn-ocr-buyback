# Torn buyback tracker: project notes

> These are the notes for Claude Code. In Claude Code, rename or copy this file to `CLAUDE.md` at the repo root so it loads automatically.

Reads trade screenshots posted in one Discord channel, uses Claude (vision) to pull out each item, quantity and row total, and logs them in a Google Sheet. It runs on a GitHub Actions schedule and marks each Discord post with a reaction showing what happened to it.

Owner: Todd (GitHub `no-legged-todd`). The screenshots come from Torn (torn.com). Prices are in Torn dollars.

## Files
- `discord_to_sheet.py`: the whole program. It runs once and exits.
- `.github/workflows/hourly.yml`: tries to run it every 10 minutes (GitHub skips many scheduled runs; 10-minute slots gave only 2 runs in a day, so this is a backup for `hourly_timer.gs`), and from the Actions tab's Run workflow button.
- `hourly_timer.gs`: a Google Apps Script that starts the workflow every hour through GitHub's API. Todd pastes it into script.google.com, so a push doesn't update the running copy. Its token is in that project's Script Properties, never in the repo.
- `test_sync.py`: offline tests with no network and no keys. Run them with `python test_sync.py`; it must print `ALL PASS`.
- `README.md`: setup guide for a non-technical reader. Keep it in plain language.
- `CHANGELOG.md`: one dated entry per version, newest first.
- `docs/summaries.md`: the executive and technical summaries posted in Discord.

## Rules
1. **Version every push.** Todd wants a version number and a date-time stamp on every code push:
   - Bump `VERSION` and set `RELEASED` (US Eastern, `YYYY-MM-DD HH:MM EST`) near the top of `discord_to_sheet.py`.
   - Add a `CHANGELOG.md` entry headed `## vX.Y.Z — YYYY-MM-DD HH:MM EST`.
   - Start the commit message with `vX.Y.Z — YYYY-MM-DD HH:MM EST: `.
   - Use semantic versioning: patch for fixes, minor for features, major for anything that breaks the existing sheet.
2. **Run `python test_sync.py` before every push**, and add a test for each new behaviour.
3. **Never change the existing tabs' column headings or their order.** The live sheet already uses them, and the script stops with an error if they don't match. To store something new, add a new tab to `TABS`; missing tabs are created automatically.
4. **Never put secrets in the repo.** They all come from GitHub Actions secrets as environment variables: `DISCORD_BOT_TOKEN`, `DISCORD_CHANNEL_ID`, `ANTHROPIC_API_KEY`, `GOOGLE_SERVICE_ACCOUNT` (the whole JSON key) and `GOOGLE_SHEET_ID`, plus the optional `TORN_BAZAAR_KEY` and `DISCORD_BAZAAR_CHANNEL_ID`. For local runs, use a `.env` file and keep it out of Git.
5. **The repo is public, and so are its run logs.** Don't print bazaar stock or keys. Don't commit screenshots, sheet data, Discord IDs or member names.

## How a run works
1. Read the bookmark (State!A2, stored as `id <message id>`). With no bookmark, read the channel's last 50 messages; otherwise page through everything after it with `after=`.
2. For each message with image attachments (forwarded posts included), download the images and convert them to PNG with Pillow. Images longer than 7,900 px on a side or over 3.5 MB are shrunk first.
3. Send them to Claude with a strict JSON schema (`output_config.format`). The prompt says to copy the numbers exactly and do no math. One message can hold several orders.
4. Check each order in code (`check_order`), then build rows (`build_rows`) for Orders and Items.
5. Save those rows and the new bookmark in **one** `batch_update` request, so a crash can't count a post twice. A message whose Order IDs (`<message id>-<n>`) are already in Orders is skipped.
6. Rebuild Inventory, Price Changes and Summary from Orders and Items (`calculate`).
7. Sync reactions (`mark_posts`).
8. If `TORN_BAZAAR_KEY` is set, rebuild the Bazaar tab from Torn's API (`update_bazaar`). A failure prints a warning and never fails the run. A key only ever shows its own owner's bazaar. Then post it silently in Discord, check it's there, delete older posts and check they're gone (`post_bazaar`; never delete before the new post is confirmed; a forum post is edited instead, as deleting one needs Manage Threads), in `DISCORD_BAZAAR_CHANNEL_ID` (text channel or forum) or else the trade channel. The post shows only the listed price, never the market price.

## Sheet tabs
| Tab | Written by | Notes |
|---|---|---|
| Orders | appended | One row per order. **Status** decides what counts: `OK` counts; `Check`, `Duplicate` and `Ignore` don't. Todd edits Status by hand. |
| Items | appended | One row per screenshot row. A row with a blank Order ID was typed in by hand (starting stock, sales, use) and always counts; negative quantities remove stock. Price each is a sheet formula. |
| Inventory, Price Changes, Summary | rebuilt each run | Never hand-edited. |
| State | script | The bookmark in A2. |
| Reactions | script | Which reaction each post shows, so only changed posts are touched. `post deleted` means stop trying. |
| Bazaar | rebuilt each run | The key owner's bazaar stock. Not part of Inventory or any total. |
| Bazaar Post | script | IDs of the Discord post that shows the bazaar, then any older ones still to delete. |

All values are written as plain strings or numbers (`stringValue` and `numberValue`, or `raw=True`), so text read from an image can never run as a formula.

## Checks that make an order Check instead of OK
- No rows found, a number unreadable, or no total visible
- Rows don't add up to the total
- A row total isn't divisible by its quantity (Torn prices are whole dollars each)
- Price each moved more than `PRICE_JUMP` (1.5×) either way since the item's last counted price
- Same contents as another order within 24 hours
- The image couldn't be opened or read (Claude's error is kept in Why)

Same image fingerprint (SHA-256 of the image bytes) as an earlier order → `Duplicate`.

## Discord
- REST API v10 only, with no gateway connection. Calls carry a `DiscordBot (...)` User-Agent and retry on 429 using `retry_after`.
- The bot needs the **Message Content** intent; without it, attachments come back empty and the script stops with a clear error. It also needs View Channel, Read Message History, Add Reactions and Send Messages.
- Reactions (`MARKS`): ✅ OK, ⚠️ Check, 🔁 Duplicate, ❌ Ignore. A post with several orders shows the first that applies in that order. A ⚠️ also gets one reply giving the reason, with mentions turned off.
- If reactions fail for lack of permission, the run prints a warning and still succeeds.

## Settings at the top of the script
`MODEL` (env `CLAUDE_MODEL`, default `claude-sonnet-5-5`), `FIRST_RUN_MESSAGES` (50), `PRICE_JUMP` (1.5), `MAX_IMAGE_BYTES` (3.5 MB).

## Libraries
Python 3.12 with `requests`, `pillow`, `anthropic>=2.22,<3` (it uses `httpx2`, not `httpx`) and `gspread>=6,<7`. The versions are pinned in the workflow.

## Known limits
- GitHub skips most scheduled runs, and turns them off after 60 days without a commit on a public repo.
- The session that built this couldn't create Git tags or GitHub releases. Versions are recorded in commits, `VERSION` and `CHANGELOG.md`.
- The test sheet is "Torn Buyback OCR playground". Clear its data rows (not the headings) before going live.
