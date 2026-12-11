<p align="center">
  <img src="assets/logo.png" width="96" alt="BisMan Catholic logo">
</p>

# BisMan-Catholic/.github

Shared workflows, templates and standards for every
[BisMan-Catholic](https://github.com/BisMan-Catholic) app. The organization
profile shown on GitHub is [`profile/README.md`](profile/README.md), and the
logo is in [`assets/`](assets).

Everything here exists so every app is built, validated, documented and
released to TestFlight and the App Store the same way. A fix made here reaches
every repository: they all call these workflows at `@main`.

## Contents

| Path | What it is |
| --- | --- |
| [`.github/workflows/app-build.yml`](.github/workflows/app-build.yml) | Reusable build: XcodeGen, then every target and its tests for each platform's simulator. Optional unit tests. No secrets. |
| [`.github/workflows/app-validate.yml`](.github/workflows/app-validate.yml) | Reusable validation: the standards check (`scripts/check_repo.py`), on Linux. |
| [`.github/workflows/app-draft-release.yml`](.github/workflows/app-draft-release.yml) | Reusable draft release: keeps a DRAFT release for `MARKETING_VERSION`. Never publishes, never tags. |
| [`.github/workflows/app-testflight.yml`](.github/workflows/app-testflight.yml) | Reusable TestFlight: release check on the tag, then archive and upload per platform, and optional App Store screenshots. |
| [`.github/workflows/app-store-release.yml`](.github/workflows/app-store-release.yml) | Reusable App Store release: submits a TestFlight build for App Review, behind the `app-store` environment. |
| [`.github/workflows/self-check.yml`](.github/workflows/self-check.yml) | CI for this repository: actionlint, ruff, and the checker's tests. |
| [`.github/ISSUE_TEMPLATE/`](.github/ISSUE_TEMPLATE), [`.github/PULL_REQUEST_TEMPLATE.md`](.github/PULL_REQUEST_TEMPLATE.md) | Organization-wide issue forms and pull request template. GitHub uses them for every repository that has none of its own. |
| [`CONTRIBUTING.md`](CONTRIBUTING.md), [`SECURITY.md`](SECURITY.md), [`SUPPORT.md`](SUPPORT.md) | Organization-wide community health files, used the same way. |
| [`scripts/check_repo.py`](scripts/check_repo.py) | The standards checker (Python standard library only). |
| [`scripts/pick_simulator.py`](scripts/pick_simulator.py), [`scripts/collect_screenshots.py`](scripts/collect_screenshots.py) | Helpers the shared workflows check out: pick the newest simulator, and turn UI test attachments into App Store screenshots. |
| [`templates/repo/`](templates/repo) | The files a new app repository starts from. |
| [`templates/CLAUDE.shared.md`](templates/CLAUDE.shared.md) | The shared rules block at the end of every repository's `CLAUDE.md`. |
| [`workflow-templates/`](workflow-templates) | The five caller workflows as organization starter workflows (**Actions → New workflow**). |
| [`assets/`](assets) | The organization logo: `avatar.png` (square, for the GitHub avatar), `logo.svg`/`.png` (rounded) and `logo-transparent.svg`/`.png`. |

## Standards

What every app repository has. `scripts/check_repo.py` checks all of it in
each repository's Validate run: errors fail the run, warnings don't.

### Layout

```
.github/
  CODEOWNERS                 * @donavanbecker
  dependabot.yml             templates/repo/.github/dependabot.yml, unchanged
  workflows/
    build.yml                calls app-build.yml@main (inputs vary per app)
    validate.yml             calls app-validate.yml@main
    draft-release.yml        calls app-draft-release.yml@main
    testflight.yml           calls app-testflight.yml@main, secrets: inherit
    app-store-release.yml    calls app-store-release.yml@main, secrets: inherit
fastlane/
  Appfile                    app_identifier = APP_BUNDLE_ID from project.yml
  Fastfile                   templates/repo/fastlane/Fastfile, unchanged
Resources/PrivacyInfo.xcprivacy   (anywhere in the repo)
AGENTS.md                    points to CLAUDE.md
CHANGELOG.md                 Keep a Changelog 1.1.0, no [Unreleased] section
CLAUDE.md                    repo notes + the shared rules block
Gemfile                      fastlane
PRIVACY.md                   the privacy policy the App Store listing links to
README.md                    icon, badges, standard sections
project.yml                  the XcodeGen spec; MARKETING_VERSION is the version
```

Never committed, and reported as errors: a generated `.xcodeproj`, an
App Store Connect `.p8` key, and a real Team ID in `project.yml`
(`DEVELOPMENT_TEAM` stays `YOUR_TEAM_ID`; CI passes the real one).

Retired and reported as errors: per-repository issue and PR templates,
`.github/release.yml`, per-repository `CONTRIBUTING.md`, `SECURITY.md` and
`SUPPORT.md` (the organization defaults here apply), and the old `ci.yml`
workflow. `docs/RELEASING.md` gets a warning: the steps are below, and only
app-specific setup (such as deploying a CloudKit schema) stays in the app's
docs. Any other workflow file gets a warning.

### Platforms and versions

- Every app targets the newest major OS only: iOS, iPadOS, macOS, watchOS
  and visionOS **27**. A deployment target below 27 is an error.
- Builds run on the `xcode-27` macOS runner (the `runner` input changes it).
- Swift and SwiftUI; data in Core Data or SwiftData with CloudKit. Core Data
  where the app shares a store with another iCloud user, since SwiftData's
  CloudKit sync can't.
- The Xcode project is generated with [XcodeGen](https://github.com/yonaskolb/XcodeGen)
  from `project.yml`. `Info.plist` and entitlements files it generates aren't
  committed either.

### Build (`app-build.yml`)

The caller passes only what differs from the defaults:

| Input | Default | Use |
| --- | --- | --- |
| `scheme` | the repository name | Xcode scheme. |
| `project` | `<scheme>.xcodeproj` | The generated project. |
| `platforms` | `iOS` | Space-separated: `iOS macOS watchOS visionOS`. A watchOS app embedded in the iOS app builds with iOS. |
| `test` | `false` | Also run the unit tests on the newest iPhone Pro simulator. |
| `skip-testing` | | Test targets or classes left out, such as the screenshot UI tests. |
| `runner` | `xcode-27` | The macOS runner. |

Build runs on every push to `main`, every pull request, and on Wednesdays.

### Validation (`app-validate.yml`)

`scripts/check_repo.py` from this repository's `main` against the app:
required and retired files, the callers, `project.yml` (version, Team ID,
deployment targets, Appfile match), `CHANGELOG.md`, `README.md`,
`PRIVACY.md`, the privacy manifest and the shared `CLAUDE.md` block. Links
still pointing at `bisman-automations` (where Two Cents and Cana started) get
a warning.

### Releases

The same process in every repository. Nothing in CI publishes a release or
pushes a tag.

1. In one commit, `Release X.Y.Z`: bump `MARKETING_VERSION` in `project.yml`
   and write the notes directly under a new `## [X.Y.Z] - YYYY-MM-DD`
   heading in `CHANGELOG.md`, with that version's link at the bottom. There
   is no `## [Unreleased]` section.
2. Push to `main`.
3. **Draft release** creates or refreshes the DRAFT release `vX.Y.Z`: just
   that version's CHANGELOG section and a **Full Changelog** compare link (no
   commit list, nothing hidden).
4. Donavan reviews the draft on GitHub and publishes it. Publishing creates
   the tag.
5. **TestFlight** runs on the tag. Its release check confirms the tag matches
   `project.yml`, has a dated CHANGELOG section and is on `main`; then it
   archives a signed build for each platform and uploads it. The build number
   is the run number. With `screenshots: true` it also replaces the App Store
   screenshots.
6. Test the build in TestFlight, including sharing between two Apple Accounts
   where the app shares data.
7. **Actions → App Store Release → Run workflow** with the version (and the
   build number, if not the latest). It waits for approval on the `app-store`
   environment, then submits for App Review. Tick **auto_release** to go live
   as soon as Apple approves it.

**Tags are never moved, deleted or re-created**, and history on `main` is
never rewritten. A failed release check is fixed with a new patch release.

Versions follow [Semantic Versioning](https://semver.org/): a fix or a
documentation, CI or tooling change is a patch; a new feature is a minor; a
change that drops data, a platform or an OS release people use is called out
under `Changed`.

### TestFlight inputs (`app-testflight.yml`)

| Input | Default | Use |
| --- | --- | --- |
| `version` | `MARKETING_VERSION` | Pass `${{ inputs.version }}` for manual runs; ignored for tags. |
| `scheme`, `project`, `runner` | as for Build | |
| `platforms` | `iOS` | Platforms to archive and upload, each in its own job: `iOS macOS visionOS`. watchOS ships inside the iOS app. |
| `screenshots` | `false` | Capture and upload App Store screenshots (never fails the run). |
| `screenshot-tests` | | The UI test class, for example `TwoCentsUITests/ScreenshotTests`. Name each attachment like `01-Budget`; one containing `iMessage` goes in the iMessage set. |
| `after-screenshots` | | Extra shell after the upload, for example uploading iMessage screenshots. |

### Documentation

- **README.md**: the icon, name and one-line promise; Build, Validate, OS,
  Free and Data Not Collected badges; and at least `Features`, `Privacy`
  (linking `PRIVACY.md`), `Requirements`, `Support`, `Development` and
  `License`. Start from `templates/repo/README.md`.
- **CHANGELOG.md**: [Keep a Changelog 1.1.0](https://keepachangelog.com/en/1.1.0/),
  with no `## [Unreleased]` section, only the standard `###` types, a link
  for each version at the bottom, and a section for `MARKETING_VERSION`.
- **PRIVACY.md**: what the app accesses and where data lives, with a
  `Last updated` date. Change it, and `PrivacyInfo.xcprivacy`, in the same
  commit as anything that changes what the app accesses.
- **CLAUDE.md**: notes for Claude and other coding agents (layout,
  identifiers, conventions, checks), ending with the shared rules block
  copied from `templates/CLAUDE.shared.md`. **AGENTS.md** points to it.

## One-time setup

### Organization secrets

One App Store Connect API key serves every app on the team. Under
**Organization settings → Secrets and variables → Actions**, add these as
organization secrets available to all repositories:

| Secret | Value |
| --- | --- |
| `ASC_KEY_ID` | The key's Key ID |
| `ASC_ISSUER_ID` | The Issuer ID |
| `ASC_KEY_P8` | The full contents of the `.p8` file, including the `BEGIN` and `END` lines |
| `APPLE_TEAM_ID` | The 10-character Team ID (Apple Developer → Membership details) |

Create the key in App Store Connect under **Users and Access → Integrations →
App Store Connect API → Team Keys** with the **Admin** role (Xcode uses it to
create certificates and profiles in the cloud). Apple lets you download the
`.p8` once.

### Each app repository

- **Settings → Environments → New environment** named `app-store`, with
  Donavan as a required reviewer.
- **Settings → Code security → Private vulnerability reporting**: on, so
  `SECURITY.md`'s reporting path works.
- In App Store Connect, the app record with the bundle ID from `project.yml`,
  the store listing, and the privacy URL pointing at `PRIVACY.md`.
- For CloudKit apps, deploy the Development schema to Production before
  testing the first TestFlight build, and again whenever the model changes.

### Organization profile

The avatar is [`assets/avatar.png`](assets/avatar.png): upload it under
**Organization settings → Profile → Profile picture**.

## Changing a standard

1. Change the template under `templates/`, `scripts/check_repo.py`, this
   README, and `scripts/test_check_repo.py` together.
2. Run the checks below and push to `main`.
3. Bring every app repository along (their Validate runs report what's out of
   step), then release each one as usual.

Changes to the reusable workflows reach every repository at once, so keep
inputs backwards compatible: add an input with a default rather than changing
what an existing one means.

## Checks

```bash
# The checker's tests, and the checker against an app checkout
python -m unittest discover -s scripts -p "test_*.py" -v
python scripts/check_repo.py ../TwoCents

# Lint, as Self check runs it
ruff check scripts && ruff format --check scripts
actionlint .github/workflows/*.yml workflow-templates/*.yml templates/repo/.github/workflows/*.yml
```

## Starting a new app

1. Copy `templates/repo/` (including its hidden `.github/` and `.gitignore`)
   and replace `REPO`, `NAME`, `SCHEME`, `BUNDLEID`, `YYYY` and `YYYY-MM-DD`.
   Replace `SHARED_RULES` in `CLAUDE.md` with `templates/CLAUDE.shared.md`.
2. Add the app's sources, `Resources/Assets.xcassets` with the app icon, and
   the targets it needs in `project.yml`.
3. Run `python scripts/check_repo.py ../<repo>` until it reports no errors.
