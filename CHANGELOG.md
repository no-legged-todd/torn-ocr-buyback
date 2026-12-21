# Changelog

Times are US Eastern. Each version is also a Git tag (for example `v1.3.0`) on GitHub.

## v1.3.0 — 2026-12-20 19:43 EST
- Shows the version number and run time in the run log.
- Adds this changelog and version tags.

## v1.2.0 — 2026-12-20 19:40 EST
- Reacts to each Discord post with its status: ✅ counted, ⚠️ needs a check, 🔁 duplicate, ❌ ignored.
- Replies to ⚠️ posts with the reason.

## v1.1.0 — 2026-12-20 19:36 EST
- Converts each image to PNG and shrinks very large ones before reading.
- Records Claude's error message when an image can't be read.

## v1.0.0 — 2026-12-20 18:05 EST
- First version: reads trade screenshots from one Discord channel every hour and logs orders, items, inventory, price changes and total spent in a Google Sheet.
