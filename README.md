# Discord screenshots to Google Sheet: setup

You need a GitHub account (free), a Claude API account with a little credit, and the Google Sheet you want filled.
Menu names may differ slightly from what is written here.

**Keep the bot token, API key and Google key private.** They go only into GitHub's secrets page (step 4), never into chat, Discord, the Sheet or the script.

## 1. Make the Discord bot
1. Go to https://discord.com/developers/applications and create a new application.
2. On the **Bot** page, turn on **Message Content Intent**. Without it, screenshots come back blank.
3. Reset and copy the bot token. Save it somewhere private.
4. Under **OAuth2**, use the URL generator: tick the **bot** scope, then **View Channels**, **Read Message History**, **Add Reactions** and **Send Messages**. Copy the link.
5. Send the server admin this message with the link:

> Hi! Could you add this bot to the server for me? It reads the trade screenshots in one channel and logs the items and prices in my spreadsheet. It only needs View Channel, Read Message History, Add Reactions and Send Messages, and only in that channel. It marks each screenshot with a reaction once it's logged, and replies only when a screenshot needs a second look. Here's the link: [paste link]

6. In Discord, turn on Developer Mode (Settings, Advanced). Right-click the channel and choose **Copy Channel ID**.

## 2. Get a Claude API key
Create one at https://platform.claude.com and add a small amount of credit. This is billed separately from a Claude subscription. Set a monthly spend limit while you are there.

## 3. Let the script into your Sheet
1. At https://console.cloud.google.com create a project, then enable the **Google Sheets API**.
2. Under **IAM & Admin, Service Accounts**, create a service account. It needs no roles.
3. Open it, go to **Keys**, and add a new JSON key. A file downloads.
4. Copy the service account's email address, and share your Google Sheet with it as **Editor**. It can open only what you share with it.
5. Copy the Sheet ID: the long code in the Sheet's address between `/d/` and `/edit`.

## 4. Put it on GitHub
1. Create a new **private** repository.
2. Upload `discord_to_sheet.py` to it.
3. Choose **Add file, Create new file**. Name it exactly `.github/workflows/hourly.yml` and paste in the contents of `hourly.yml`.
4. Under **Settings, Secrets and variables, Actions**, add five repository secrets:

| Secret name | What to paste |
|---|---|
| `DISCORD_BOT_TOKEN` | The bot token |
| `DISCORD_CHANNEL_ID` | The channel ID |
| `ANTHROPIC_API_KEY` | The Claude API key |
| `GOOGLE_SERVICE_ACCOUNT` | Everything inside the JSON key file |
| `GOOGLE_SHEET_ID` | The Sheet ID |

5. Open the **Actions** tab, pick **Discord to Sheet**, and press **Run workflow**. The first run reads the channel's last 50 messages. After that it is set to run every 10 minutes. GitHub skips or delays many of those, so expect gaps between runs. Press **Run workflow** any time you want one right away.

If a run fails, open it in the Actions tab. The last line says what went wrong. Nothing is skipped: the next run picks up where it stopped.

## Using the Sheet
The script adds seven tabs and leaves your other tabs alone.

| Tab | What it holds |
|---|---|
| Orders | One row per trade, with its total and status |
| Items | Every row from every screenshot |
| Inventory | On hand, latest and average price, total spent per item |
| Price Changes | Each time an item's price each changed, newest first |
| Summary | Total money spent, and how many orders need a check |
| State | The script's bookmark. Leave it alone |
| Reactions | Which reaction each Discord post shows. Leave it alone |

- **Status in Orders decides what counts.** Only `OK` is counted. To clear a `Check`, compare it with the Discord link, fix the numbers in Orders or Items, and change the status to `OK`. Use `Ignore` to leave it out.
- **Discord reactions show what happened to each post:** ✅ counted, ⚠️ needs a check (the bot also replies with the reason), 🔁 duplicate, ❌ ignored. When you change a Status in Orders, the reaction updates on the next run.
- **Inventory, Price Changes and Summary are rebuilt every run**, so don't type in them.
- **Starting stock, sales or items used:** add a row to Items with the Order ID and Line total blank. Use a negative quantity for items that left.
