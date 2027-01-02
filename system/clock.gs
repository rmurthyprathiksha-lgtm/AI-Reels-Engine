/* The alarm clock. It lives in Google Apps Script (script.google.com) and only tells GitHub to start the daily run.
   Set up: 1. Project Settings, Script Properties: GITHUB_KEY = a fine-grained GitHub key for this one repo, permission "Actions: read and write".
           2. Triggers: function "clock", time-driven, hour timer, every hour.
   Nothing is posted while LIVE in .github/workflows/reel.yml is "no". A second start on a day that is done stops at once. */
var REPO = 'OWNER/REPO'; // the real name is filled in where the script runs
var HOURS = [6, 9, 13]; // Paris time. The later ones only matter when an earlier one did not finish.

function clock() {
  var hour = Number(Utilities.formatDate(new Date(), 'Europe/Paris', 'H'));
  if (HOURS.indexOf(hour) >= 0) start();
}

function start() {
  var key = PropertiesService.getScriptProperties().getProperty('GITHUB_KEY');
  if (!key) throw new Error('GITHUB_KEY is missing in Project Settings, Script Properties');
  var answer = UrlFetchApp.fetch('https://api.github.com/repos/' + REPO + '/actions/workflows/reel.yml/dispatches', {
    method: 'post', contentType: 'application/json', muteHttpExceptions: true,
    headers: { Authorization: 'Bearer ' + key.trim(), Accept: 'application/vnd.github+json', 'X-GitHub-Api-Version': '2022-11-28' },
    payload: JSON.stringify({ ref: 'main', inputs: { trial: 'false', clock: 'true' } })
  });
  var code = answer.getResponseCode();
  if (code < 200 || code > 299) throw new Error('GitHub did not start the run, answer ' + code); // Google then mails the owner
  console.log('GitHub has started the daily run');
}
