# Summaries for Discord

Each one fits in a single Discord message (under 2,000 characters). Update them when features change.

## Executive summary

```
**📦 Buyback Tracker: Automatic Logging Is Live**

Trade screenshots posted in this channel are now logged in our Google Sheet automatically. No more typing in items and prices by hand.

**What it does**
• Every hour, a bot reads new screenshots posted here
• It records every item, quantity and price, plus the total
• The sheet keeps a running inventory, each item's latest and average price, price changes over time, and total money spent
• Every hour, the bot posts what the bazaar has in stock and its prices, and removes its older post

**How you'll know it's been handled**
The bot reacts to each screenshot:
✅ Logged and counted
⚠️ Needs a second look (the bot replies with the reason, such as numbers that don't add up)
🔁 Duplicate of a screenshot already logged
❌ Marked to ignore

Anything with ⚠️ is left out of the totals until someone checks it, so a bad read never quietly throws off our numbers.

**What you need to do**
Nothing new. Post screenshots like you already do, and look for the reaction within about an hour. Make sure the whole list and the "Total value" line are visible.
```

## Technical summary

````
**🔧 Buyback Tracker: Technical Overview** (v1.9.0)
Repo: https://github.com/no-legged-todd/torn-ocr-buyback

**Stack**
• Python 3.12 script, run on GitHub Actions. A Google Apps Script timer starts it every hour; GitHub's own schedule is the backup, and there's a manual Run button
• Discord REST API v10 with a bot token. No gateway connection; it reads channel history with an `after=` bookmark
• Claude API (vision) reads the screenshots. Output is forced to a JSON schema (structured outputs), so we always get `{orders:[{total, items:[{name, quantity, line_total}]}]}`
• Google Sheets through a service account (gspread)
• All secrets are in GitHub Actions secrets. None are in the code

**Flow**
1. Pull new messages since the last bookmark
2. Download image attachments and convert them to PNG with Pillow (shrinking oversized ones)
3. Claude extracts the rows, copying the numbers as shown with no math
4. Validate in code, then log to `Orders` and `Items`
5. Rebuild `Inventory`, `Price Changes` and `Summary` from the logs
6. Sync a Discord reaction to each order's status
7. Refresh the `Bazaar` tab from Torn's API and post the stock, replacing the last post once the new one is confirmed

**Safeguards**
• Rows must add up to the screenshot's total, and each row total must divide evenly by its quantity
• A price that moves more than 1.5x since the last buy gets flagged
• Duplicates are caught by a SHA-256 fingerprint of the image, and by identical contents within 24 hours
• Anything flagged is marked ⚠️ Check and isn't counted until a person sets it to OK in the sheet
• The logged rows and the bookmark are saved in one batch request, so a crash can't double-count
• Cell values are written as plain text, so nothing read from an image can run as a formula

**Bot permissions**
View Channel, Read Message History, Add Reactions and Send Messages, plus the Message Content intent.

Versioned with dated entries in `CHANGELOG.md`.
````
