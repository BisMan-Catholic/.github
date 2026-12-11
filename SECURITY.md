# Security policy

This policy covers every BisMan-Catholic repository and app.

## Supported versions

Only the latest App Store or TestFlight release of each app gets fixes. Update
the app before reporting.

## Reporting a vulnerability

Please report security and privacy problems privately, not in a public issue:
open the affected repository's **Security** tab and choose **Report a
vulnerability**. Include what an attacker could do, how to reproduce it, the
app version (and build number, for TestFlight), and the device and OS version.
You'll get a reply within a week, and a fix is released as a patch version
with credit in the CHANGELOG if you'd like.

These apps hold some of the most private things a family has: health and
fertility records, budgets and spending, and who they share them with. Examples
of what counts:

- Data reaching anyone other than the people it was shared with through iCloud
  (another user, the developer, or a third party)
- A shared record (a budget, a cycle, a provider share) staying readable after
  sharing was stopped
- Health data written to or read from Apple Health without the permission the
  user granted, or on a device that shouldn't sync it
- Logs, crash reports, exported files or emails exposing more than the user chose
  to share
- Anything that lets a message, file, link or shared record run code or change
  data in the app

## Keeping your reports and issues safe

Never post your charts, cycle or health data, budgets or transactions, iCloud
or Apple Account details, email addresses, or invite links in an issue. Crop or
blur screenshots, and use made-up numbers to show a problem.
