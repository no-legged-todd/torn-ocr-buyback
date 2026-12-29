/**
 * Starts the Discord to Sheet sync on GitHub once an hour.
 *
 * GitHub skips most of its own scheduled runs, so this presses "Run workflow" from Google instead.
 * It belongs in its own project at https://script.google.com, not inside the Google Sheet:
 * anyone who can edit the Sheet could read a token kept there. Setup steps are in README.md, step 5.
 *
 * Never paste the GitHub token into this file. It goes in Project Settings, Script Properties,
 * under the name GITHUB_TOKEN.
 */
const REPO = "no-legged-todd/torn-ocr-buyback";
const WORKFLOW = "hourly.yml";
const BRANCH = "main";

/** Run this once by hand. It starts one sync as a test, then turns on the hourly timer. */
function setUp() {
  startSync();
  turnOff();     // so running setUp twice can't leave two timers
  ScriptApp.newTrigger("startSync").timeBased().everyHours(1).create();
  console.log("The hourly timer is on.");
}

/** Starts one sync. The timer calls this every hour. */
function startSync() {
  const token = (PropertiesService.getScriptProperties().getProperty("GITHUB_TOKEN") || "").trim();
  if (!token) {
    throw new Error("No token found. Add GITHUB_TOKEN under Project Settings, Script Properties.");
  }
  const reply = UrlFetchApp.fetch(
    "https://api.github.com/repos/" + REPO + "/actions/workflows/" + WORKFLOW + "/dispatches", {
      method: "post",
      contentType: "application/json",
      headers: { Authorization: "Bearer " + token, Accept: "application/vnd.github+json" },
      payload: JSON.stringify({ ref: BRANCH }),
      muteHttpExceptions: true,
    });
  const code = reply.getResponseCode();
  if (code < 200 || code > 299) {
    const hints = {
      401: "The token is wrong or has expired. Make a new one and replace GITHUB_TOKEN.",
      403: "The token needs the Actions permission set to Read and write.",
      404: "The token can't see the repository. Check that it was given access to " + REPO + ".",
      422: "The workflow may be turned off. Open the Actions tab on GitHub and turn it back on.",
    };
    throw new Error("GitHub error " + code + ". " + (hints[code] || "It will try again next hour."));
  }
  console.log("Sync started.");
}

/** Turns the hourly timer off. Run setUp to turn it back on. */
function turnOff() {
  ScriptApp.getProjectTriggers()
    .filter((t) => t.getHandlerFunction() === "startSync")
    .forEach((t) => ScriptApp.deleteTrigger(t));
}
