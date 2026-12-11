# NAME: notes for Claude and other coding agents

SwiftUI app for Apple platforms (`SCHEME`), built with XcodeGen and shipped
through TestFlight and the App Store. One or two sentences on what it does.
Read this before changing anything.

## Layout

- `project.yml`: the XcodeGen spec (targets, settings, version). The
  `.xcodeproj` is generated and not committed.
- `App/`: the app.
- `Shared/`: code shared with extensions.
- `Resources/`: asset catalogs and `PrivacyInfo.xcprivacy`.
- `Tests/`: unit tests.
- `README.md` is user documentation; `CHANGELOG.md` is the release history;
  `PRIVACY.md` is the privacy policy linked from the App Store listing.

## Identifiers

Bundle ID `BUNDLEID`, App Group `group.BUNDLEID`, iCloud container
`iCloud.BUNDLEID`. These can never change after the first App Store release.

## Checks

The shared checks below, plus anything specific to this repo.

## Conventions

Repo-specific conventions: data model, CloudKit schema, naming, UI wording.

## Open decisions

- None.

SHARED_RULES
