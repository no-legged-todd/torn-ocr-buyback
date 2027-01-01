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
4. Under **Settings, Secrets and variables, Actions**, add these repository secrets. The first five are required:

| Secret name | What to paste |
|---|---|
| `DISCORD_BOT_TOKEN` | The bot token |
| `DISCORD_CHANNEL_ID` | The channel ID |
| `ANTHROPIC_API_KEY` | The Claude API key |
| `GOOGLE_SERVICE_ACCOUNT` | Everything inside the JSON key file |
| `GOOGLE_SHEET_ID` | The Sheet ID |
| `TORN_BAZAAR_KEY` | Optional. A Torn API key from the bazaar's owner, to fill the Bazaar tab and its Discord post |
| `DISCORD_BAZAAR_CHANNEL_ID` | Optional. The channel or forum for the Bazaar post. Without it, the post goes in the trade channel |

5. Open the **Actions** tab, pick **Discord to Sheet**, and press **Run workflow**. The first run reads the channel's last 50 messages. After that GitHub is set to run it every 10 minutes, but it skips most of those and can leave gaps of many hours. Step 5 fixes that. Press **Run workflow** any time you want a run right away.

If a run fails, open it in the Actions tab. The last line says what went wrong. Nothing is skipped: the next run picks up where it stopped.

## 5. Make it run every hour
A small Google script presses **Run workflow** for you once an hour. Google may start it a few minutes early or late.

**Make a GitHub token**
1. Open https://github.com/settings/personal-access-tokens/new.
2. Name it `Buyback timer` and choose an expiration date. Put that date in your calendar, because the timer stops working when the token expires.
3. Under **Repository access**, choose **Only select repositories** and pick this repository.
4. Under **Permissions**, add the repository permission **Actions** and set it to **Read and write**. Add nothing else (GitHub includes **Metadata** by itself).
5. Generate the token and copy it. GitHub shows it only once.

**Set up the timer**
1. Go to https://script.google.com and create a **New project**. Don't open it from inside your Sheet: people who can edit the Sheet could then see the token.
2. Delete what's in the editor, paste in everything from `hourly_timer.gs`, and save. If you made your own copy of this repository, change the name on the `REPO` line to yours.
3. Open **Project Settings** (the gear). Under **Script Properties**, add one called `GITHUB_TOKEN` and paste the token as its value. Don't put the token anywhere else.
4. Back in the editor, choose **setUp** in the menu next to **Run**, then press **Run**. Google asks for permission. It may warn that the app isn't verified: that's because you just wrote it yourself, so choose **Advanced** and continue.
5. The log should say `The hourly timer is on.` A new run should appear in GitHub's **Actions** tab within a minute or so.

If the timer fails later, Google emails you, and the message says what to fix. To stop the timer, run **turnOff** the same way. To replace an expired token, change the value of `GITHUB_TOKEN`.

## Using the Sheet
The script adds nine tabs and leaves your other tabs alone.

| Tab | What it holds |
|---|---|
| Orders | One row per trade, with its total and status |
| Items | Every row from every screenshot |
| Inventory | On hand, latest and average price, total spent per item |
| Price Changes | Each time an item's price each changed, newest first |
| Summary | Total money spent, and how many orders need a check |
| State | The script's bookmark. Leave it alone |
| Reactions | Which reaction each Discord post shows. Leave it alone |
| Bazaar | What the bazaar has in stock, its prices, and Torn's market price |
| Bazaar Post | Where the bot's Bazaar post is. Leave it alone |

- **Status in Orders decides what counts.** Only `OK` is counted. To clear a `Check`, compare it with the Discord link, fix the numbers in Orders or Items, and change the status to `OK`. Use `Ignore` to leave it out.
- **Discord reactions show what happened to each post:** ✅ counted, ⚠️ needs a check (the bot also replies with the reason), 🔁 duplicate, ❌ ignored. When you change a Status in Orders, the reaction updates on the next run.
- **Bazaar shows the stock at the last run.** It stays empty until you add `TORN_BAZAAR_KEY`. If Torn can't be reached, it keeps the last numbers, so check the Updated column.
- **The bot also posts the bazaar's stock in Discord** every run, without a notification. It checks that the new post is there, deletes its older post, and checks that it's gone. If the new post doesn't show up, the older one stays. To move it, set `DISCORD_BAZAAR_CHANNEL_ID`. In a forum, it edits one post instead, and also needs Send Messages in Threads.
- **Inventory, Price Changes, Summary and Bazaar are rebuilt every run**, so don't type in them.
- **Starting stock, sales or items used:** add a row to Items with the Order ID and Line total blank. Use a negative quantity for items that left.
