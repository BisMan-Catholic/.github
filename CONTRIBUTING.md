# Contributing to BisMan-Catholic

Thanks for helping. Every repository in this organization is a native app for
Apple platforms, and they all work the same way. This guide applies to every
repo that doesn't have its own CONTRIBUTING.md (none do).

## Reporting problems and ideas

Open an issue in the app's repository with the bug report or feature request
form. For bugs, include the app version, the device and the OS version.
Never attach real charts, health data, budgets or transactions: use made-up
numbers. Security and privacy problems go through [SECURITY.md](SECURITY.md)
instead.

## Making a change

1. Fork the repository and create a branch.
2. Install Xcode 27 and [XcodeGen](https://github.com/yonaskolb/XcodeGen), then
   generate the project:

   ```
   brew install xcodegen
   xcodegen
   open <App>.xcodeproj
   ```

   The `.xcodeproj` is generated from `project.yml` and isn't committed. Change
   `project.yml`, not the project.
3. Set your own Team ID under **Signing & Capabilities** (or `DEVELOPMENT_TEAM`
   in `project.yml`) to run on a device, and keep it out of commits:
   `project.yml` always says `YOUR_TEAM_ID`.
4. Make the change, with tests where the app has them. Keep data model changes
   migratable, and keep CloudKit record types and fields stable: renaming or
   removing one breaks sync for people on the previous version.
5. Build every target the way CI does:

   ```
   xcodebuild build-for-testing -project <App>.xcodeproj -scheme <App> \
     -destination 'generic/platform=iOS Simulator' CODE_SIGNING_ALLOWED=NO
   ```

6. In the release commit, write the notes under a new
   `## [X.Y.Z] - YYYY-MM-DD` heading in `CHANGELOG.md` and bump
   `MARKETING_VERSION` in `project.yml` in that same commit. There is no
   `## [Unreleased]` section ([Keep a Changelog](https://keepachangelog.com/en/1.1.0/)).
   Update the README if users will notice the change, and `PRIVACY.md` and
   `PrivacyInfo.xcprivacy` if what the app accesses changes.
7. Open a pull request and fill in the checklist.

## How releases work

The release commit bumps `MARKETING_VERSION` in `project.yml` and adds a dated
`## [X.Y.Z] - YYYY-MM-DD` section to `CHANGELOG.md`. Every push to `main`
refreshes a draft GitHub release from that section; the maintainer reviews and
publishes it, which creates the tag. The tag builds a signed copy and uploads
it to TestFlight, and after testing, the maintainer submits that build for App
Review. Versions follow [Semantic Versioning](https://semver.org).

## Shared tooling

The CI workflows, issue and pull request templates, and the standards every
repo follows live in [BisMan-Catholic/.github](https://github.com/BisMan-Catholic/.github).
Improvements to CI belong there, so every app gets them.
