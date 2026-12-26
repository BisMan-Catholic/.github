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
| [`.github/workflows/app-build.yml`](.github/workflows/app-build.yml) | Reusable build: XcodeGen, then each scheme and its tests for its platform, Swift package tests on Linux and macOS, optional unit tests. No secrets. |
| [`.github/workflows/app-validate.yml`](.github/workflows/app-validate.yml) | Reusable validation: the standards check (`scripts/check_repo.py`), on Linux. |
| [`.github/workflows/app-draft-release.yml`](.github/workflows/app-draft-release.yml) | Reusable draft release: keeps a DRAFT release for `MARKETING_VERSION`. Never publishes, never tags. |
| [`.github/workflows/app-testflight.yml`](.github/workflows/app-testflight.yml) | Reusable TestFlight: release check on the tag, then archive and upload each scheme (iOS, Mac, tvOS, visionOS). |
| [`.github/workflows/app-screenshots.yml`](.github/workflows/app-screenshots.yml) | Reusable screenshots: UI-test screenshots on iPhone, iPad, Apple Watch and Mac, uploaded to App Store Connect when that version exists there and can still change (otherwise skipped with a warning). |
| [`.github/workflows/app-store-release.yml`](.github/workflows/app-store-release.yml) | Reusable App Store release: submits a TestFlight build for App Review on each platform. Only Donavan can start it, and it never releases automatically. |
| [`.github/workflows/changes.yml`](.github/workflows/changes.yml) | Reusable change check: which parts of the repository a push or pull request touched, so `build.yml` runs each platform's job only when needed. |
| [`.github/workflows/android-build.yml`](.github/workflows/android-build.yml) | Reusable Android build, a job in each Android app's `build.yml`: unit tests, Android lint, a debug APK and an unsigned release bundle. Optional `GRADLE_PROPERTIES` secret for settings an app compiles in. |
| [`.github/workflows/android-play.yml`](.github/workflows/android-play.yml) | Reusable Google Play upload: release check on the tag, then a release bundle signed with the upload key, uploaded to the internal testing track as a draft. Optional `GRADLE_PROPERTIES` secret for settings the release build compiles in. |
| [`.github/workflows/android-play-assets.yml`](.github/workflows/android-play-assets.yml) | Reusable Google Play listing assets: icon, feature graphic and emulator screenshots, attached to the run. Never uploads. |
| [`.github/actions/shared-files/`](.github/actions/shared-files/action.yml) | Copies this repository's scripts and templates into a shared workflow's job (as `.shared`). Works while this repository is private, with no token. |
| [`.github/workflows/app-codeql.yml`](.github/workflows/app-codeql.yml) | Reusable code scanning (CodeQL) for a repo with GitHub Code Security: each language on Linux (java-kotlin builds the Android app), and optionally the Swift after XcodeGen and a build on a Mac. No app calls it yet. |
| [`.github/workflows/self-check.yml`](.github/workflows/self-check.yml) | CI for this repository: actionlint, ruff, and the checker's tests. |
| [`.github/ISSUE_TEMPLATE/`](.github/ISSUE_TEMPLATE), [`.github/PULL_REQUEST_TEMPLATE.md`](.github/PULL_REQUEST_TEMPLATE.md) | Organization-wide issue forms and pull request template. GitHub uses them for every repository that has none of its own. |
| [`CONTRIBUTING.md`](CONTRIBUTING.md), [`SECURITY.md`](SECURITY.md), [`SUPPORT.md`](SUPPORT.md) | Organization-wide community health files, used the same way. |
| [`scripts/check_repo.py`](scripts/check_repo.py) | The standards checker (Python standard library only). |
| [`scripts/pick_simulator.py`](scripts/pick_simulator.py), [`scripts/collect_screenshots.py`](scripts/collect_screenshots.py), [`scripts/asc_version_state.py`](scripts/asc_version_state.py), [`scripts/upload_imessage_screenshots.py`](scripts/upload_imessage_screenshots.py) | Helpers the shared workflows copy in with `shared-files`: pick the newest simulator, turn UI test attachments into App Store screenshots, check that the App Store version can still take screenshots before uploading, and upload iMessage app screenshots. |
| [`templates/repo/`](templates/repo) | The files a new app repository starts from. |
| [`templates/CLAUDE.shared.md`](templates/CLAUDE.shared.md) | The shared rules block at the end of every repository's `CLAUDE.md`. |
| [`workflow-templates/`](workflow-templates) | The caller workflows as organization starter workflows (**Actions → New workflow**). |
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
    build.yml                calls app-build.yml@main (inputs vary per app), and for an
                             app with an Android app also android-build.yml@main, each
                             as its own job (see Build below)
    validate.yml             calls app-validate.yml@main
    draft-release.yml        calls app-draft-release.yml@main
    testflight.yml           calls app-testflight.yml@main, secrets: inherit or the
                             App Store Connect secrets and APPLE_TEAM_ID by name
                             (and screenshots.yml after it, if the app has one)
    app-store-release.yml    calls app-store-release.yml@main, secrets: inherit or the
                             App Store Connect secrets by name
    screenshots.yml          optional: calls app-screenshots.yml@main, secrets: inherit
                             or the App Store Connect secrets by name
    android-play.yml         Android apps on Google Play: calls android-play.yml@main,
                             secrets: inherit
    android-play-assets.yml  optional: calls android-play-assets.yml@main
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
workflow. Any other workflow file gets a warning unless its first lines say
`# Repo-specific: <why>` (a server deploy, a roster sync, custom product
pages), and a caller may call only shared workflows (and its own
`screenshots.yml`), with no steps of its own.
An app's own setup (identifiers, the CloudKit schema, review notes) can live
in `docs/RELEASING.md`; the shared steps are below.

### Platforms and versions

- The apps target the newest major OS only: iOS, iPadOS, macOS, watchOS
  and visionOS **27**. An app for a wider audience (such as CathedralKnights,
  for every council member's phone) may support older versions; the checker
  warns, and the app's `CLAUDE.md` says why.
- When the app isn't at the top of its repository (CathedralKnights keeps it
  in `ios/`, next to its server), every shared workflow takes
  `working-directory: ios`; `fastlane/`, the docs and `.github/` stay at the
  top.
- Builds run on GitHub's runners unless a run picks the organization's own
  with the **Use the organization's own runners** checkbox (see Choosing
  runners).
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
| `targets` | `<repo> iOS` | One `Scheme Platform` line per scheme to build (`iOS`, `macOS`, `watchOS`, `tvOS`, `visionOS`), each in its own job. |
| `working-directory` | `.` | The folder with `project.yml`. |
| `project` | `<repo>.xcodeproj` | The generated project, in `working-directory`. |
| `build-settings` | | Extra build settings for every build and test, as on the command line, for example `SWIFT_ACTIVE_COMPILATION_CONDITIONS='$(inherited) FINANCEKIT'`. |
| `swift-packages` | | Swift package paths to `swift test`, on Linux (`swift-image`, default `swift:6.2`) and macOS. |
| `test` | `false` | Also run each iOS scheme's tests on the newest iPhone Pro simulator (with the newest crash report if they fail). |
| `test-only` | | Test targets or classes to run, for example `TwoCentsTests`; blank runs all of the scheme's tests. |
| `skip-testing` | | Test targets or classes left out, such as the screenshot UI tests. |
| `self-hosted` | `false` | Run on the organization's own Macs (`runner`) instead of GitHub's (`fallback-runner`). Callers pass the **Use the organization's own runners** checkbox; see Choosing runners. |
| `runner` | `["self-hosted", "macOS", "ARM64"]` | The organization's Macs, used when `self-hosted` is on: a label, or a JSON list of labels. |
| `fallback-runner` | `macos-26` | GitHub's Mac: used when `self-hosted` is off, and when it's on but none of the organization's Macs is online. |
| `use-fallback-runner` | `false` | Old name for running on `fallback-runner`; leaving `self-hosted` off does the same. Kept so older callers still work. |
| `fork-runner` | `macos-26` | The macOS runner for a pull request from a fork: one GitHub-hosted label, never the organization's Macs. It uses that Mac's newest Xcode 27 if it has one. |

Build runs on every push to `main`, every pull request, and on Wednesdays.

An app with an Android app builds it in the same `build.yml`: one job calls
`app-build.yml` and another calls `android-build.yml`, so every platform shows
in one Build run. A `changes` job first calls `changes.yml`, which works out
from the push or pull request which part changed, and each job runs only when
its part did (a schedule or a run by hand builds everything):

```yaml
jobs:
  changes:
    uses: BisMan-Catholic/.github/.github/workflows/changes.yml@main
    with:
      areas: |
        apple: ** !android/**
        android: android/** .github/workflows/build.yml
  apple:
    name: Apple
    needs: changes
    if: fromJSON(needs.changes.outputs.areas).apple
    uses: BisMan-Catholic/.github/.github/workflows/app-build.yml@main
    with:
      targets: |
        SCHEME iOS
  android:
    name: Android
    needs: changes
    if: fromJSON(needs.changes.outputs.areas).android
    uses: BisMan-Catholic/.github/.github/workflows/android-build.yml@main
    with:
      working-directory: android
    # Lets the Android build check whether the organization's Linux machines are online.
    secrets: inherit
```

The Android build and the Google Play upload run on GitHub's Linux, or on the
organization's own Linux machines when a run ticks **Use the organization's
own runners** and one is online (see Choosing runners and Linux runners
below). Both take `self-hosted` (default `false`), `runner` (default
`["self-hosted", "Linux", "X64"]`) and `fallback-runner` (default
`ubuntu-latest`).

The standards check warns about an Android app that `build.yml` doesn't
build, and about a separate `android-build.yml`.

### Validation (`app-validate.yml`)

`scripts/check_repo.py` from this repository's `main` against the app:
required and retired files, the callers, `project.yml` (version, Team ID,
deployment targets, Appfile match), `CHANGELOG.md`, `README.md`,
`PRIVACY.md`, the privacy manifest and the shared `CLAUDE.md` block. Links
still pointing at `bisman-automations` (where Two Cents and Cana started) get
a warning.

### Code scanning (`app-codeql.yml`)

For a repo with GitHub Code Security. No app calls it yet: an app opts in with
its own `codeql.yml` (the example is at the top of `app-codeql.yml`), whose job
grants `actions: read` and `security-events: write` so the scans can upload
their results. GitHub's default setup can't scan the Apple apps, because their
Xcode project is made by XcodeGen and isn't in git, so an app that calls this
turns the default setup off (Settings → Code security → CodeQL analysis).

| Input | Default | Use |
| --- | --- | --- |
| `languages` | `actions` | CodeQL languages scanned on Linux, each in its own job. `java-kotlin` builds the Android app's debug APK, which CodeQL needs to see Kotlin. |
| `android-working-directory`, `android-module`, `java-version` | `.`, `app`, `21` | The Android app, for `java-kotlin`. |
| `swift` | `false` | Also scan the Swift on a Mac. Callers usually pass `${{ github.event_name != 'pull_request' }}`, so pull requests don't wait for a Mac. |
| `targets`, `working-directory`, `project`, `build-settings` | as in Build | The Apple schemes built for the Swift scan. |
| `self-hosted` | `false` | Scan Swift on the organization's own Macs (`runner`) and run the Linux jobs on its own Linux machines. |
| `runner` | `["self-hosted", "macOS", "ARM64"]` | The organization's Macs, used when `self-hosted` is on: a label, or a JSON list of labels. |
| `fallback-runner` | `macos-26` | GitHub's Mac for the Swift scan when `self-hosted` is off. |

CathedralKnights has its own `codeql.yml`, which this shared workflow follows;
it can move to it later.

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
   archives a signed build for each scheme in `targets` and uploads it. The
   build number is the run number. An app with `screenshots.yml` then
   captures and uploads fresh App Store screenshots of that version.
6. Test the build in TestFlight, including sharing between two Apple Accounts
   where the app shares data.
7. **Actions → App Store Release → Run workflow** with the version (and the
   build number, if not the latest, and the platform for a multi-platform
   app). Only Donavan's account can start it. It submits each platform for App
   Review, and once Apple approves it, release it by hand in App Store Connect.

**Tags are never moved, deleted or re-created**, and history on `main` is
never rewritten. A failed release check is fixed with a new patch release.

Versions follow [Semantic Versioning](https://semver.org/): a fix or a
documentation, CI or tooling change is a patch; a new feature is a minor; a
change that drops data, a platform or an OS release people use is called out
under `Changed`.

### TestFlight inputs (`app-testflight.yml`)

| Input | Default | Use |
| --- | --- | --- |
| `version` | `MARKETING_VERSION` | Pass `${{ inputs.version }}` for manual runs; ignored for tags. The release check stops the run before archiving unless the version is one to three numbers separated by periods (`1.2.3`), and warns when a manual version differs from `project.yml`. |
| `targets` | `<repo> iOS` | One `Scheme Platform` line per app to upload (`iOS`, `macOS`, `tvOS`, `visionOS`). watchOS ships inside the iOS app. Add `optional` to let that upload fail without failing the run, and `ad-hoc` to archive that app ad hoc whatever `archive-signing` says (for an app with no entitlements that need a profile, such as a tvOS app when no Apple TV is registered). |
| `only` | | One platform, for a manual run's choice; blank or `all` uploads every target. |
| `one-runner` | `false` | Archive and upload every target in turn in one job, so a run needs one free macOS runner instead of one per target. See below. |
| `embedded-watch-app` | `false` | Fail the iOS upload if the archive has no Apple Watch app inside. |
| `archive-signing` | | `ad-hoc` or `automatic`; blank picks `automatic` on a self-hosted Mac (which needs the saved certificate secrets) and `ad-hoc` on GitHub's. See Signing below. |
| `working-directory`, `project`, `runner` | as for Build | |

`one-runner: true` helps an app on several platforms when GitHub is short of
macOS runners: it cancels a job that has waited about 15 minutes for one. The
run takes longer, and a target that fails doesn't stop the others. If only one
platform failed, start a new run for it with `only` rather than re-running the
job, which would upload the same build number again for the ones that worked.

#### Signing

By default the archive is signed ad hoc, with its entitlements, and needs no
certificate; the upload step signs it with Apple's cloud-managed
distribution certificate and the profiles it fetches with the API key. This
is how Two Cents has always shipped. No Apple Development certificate is
made, so the iOS and Mac jobs can't race for one ("You already have a current
Development certificate or a pending certificate request"), the team never
runs out of certificates, and Apple sends no certificate emails.

`archive-signing: automatic` lets Xcode sign the archive instead. Each fresh
runner then makes an Apple Development certificate, unless the repository's
optional `SIGNING_CERTIFICATES_P12` and `SIGNING_CERTIFICATES_PASSWORD`
secrets hold a saved one, and the job revokes what it made when it's done.

On a self-hosted Mac the archive is signed automatically by default, because
Xcode 27.3 refuses an ad hoc archive of a target with entitlements that need
a provisioning profile (push, App Groups, associated domains, iCloud), though
Xcode 27.1 allowed it. The runner can't save a private key that Xcode makes
there ("User interaction is not allowed"), so it signs with a saved Apple
Development certificate, which the job imports into a keychain of its own and
removes when it's done. Set it up once:

1. In Xcode on any Mac, **Settings → Accounts → Manage Certificates → + →
   Apple Development**, then in Keychain Access export that certificate with
   its private key as a `.p12`, with a password.
2. Add two **organization** secrets: `SIGNING_CERTIFICATES_P12`, the output of
   `base64 -i Certificates.p12`, and `SIGNING_CERTIFICATES_PASSWORD`.
3. Revoke any Apple Development certificate named after the self-hosted Mac
   that has no private key anywhere (developer.apple.com → Certificates).

Without the secrets, TestFlight on a self-hosted Mac stops with an error
before it archives.

Its `version` output is the version uploaded, for the screenshots job.

### Screenshots (`app-screenshots.yml`)

Optional. The app's `screenshots.yml` holds its settings, runs by hand from
**Actions → Screenshots**, runs when committed screenshots change on `main`,
and is called by `testflight.yml` after an upload.

| Input | Default | Use |
| --- | --- | --- |
| `mode` | `capture` | `capture` runs the screenshot UI tests; `committed` uploads `fastlane/screenshots` and `fastlane/screenshots-mac` as committed (after editing by hand). |
| `upload` | `true` | Untick to only capture; the images are always attached to the run. |
| `only` | | `iOS` (iPhone, iPad, Watch) or `macOS`; blank does both. |
| `scheme`, `ios-tests` | `<repo>`, `<scheme>UITests` | The iOS app and its screenshot tests. |
| `devices` | `medium large` | iOS simulators: `medium` (iPhone Pro), `large` (iPhone Pro Max), `ipad` (13-inch iPad Pro), `duo` (iPhone Duo, saved to `fastlane/screenshots-duo`). Blank skips iOS. |
| `device-minutes` | `25` | The longest each iOS simulator may take. One that runs out is stopped and the next one starts, and that run doesn't upload iPhone and iPad screenshots. |
| `watch-scheme` | | The Watch scheme whose UI tests take Watch screenshots. |
| `mac-scheme`, `mac-build-settings` | | The Mac scheme whose UI tests take Mac screenshots, and extra build settings for them. |
| `mac-background` | `#2A4BA8 #0E1F55` | Gradient behind each Mac window on the 2880x1800 canvas. |
| `imessage-screenshots` | `false` | Also upload the iMessage app screenshots after the iOS upload, with `scripts/upload_imessage_screenshots.py` (deliver doesn't know their sizes). For apps with an iMessage app. |
| `after-upload` | | Extra shell after the iOS upload. |

The UI tests name each screenshot with an `XCTAttachment` (`01-Today`); a name
containing `iMessage` goes in the iMessage set, and one starting `cpp-` is a
custom product page shot, saved to `fastlane/custom-product-pages` and
attached to the run (Two Cents' repo-specific Custom Product Pages workflow
uploads them). Screenshot mode should use
demo data with no iCloud or Health. An empty folder is never uploaded (it
would delete the set in App Store Connect), and a screenshot problem never
fails the caller. The Watch and Mac screenshots still run when the iPhone and
iPad step fails, and each platform is uploaded only when all its screenshots
finished.

### App Store Release inputs (`app-store-release.yml`)

| Input | Default | Use |
| --- | --- | --- |
| `version`, `build` | | From the run form. |
| `auto_release` | | Ignored. Kept so callers that still pass it can start. |
| `platforms` | `iOS` | The App Store Connect platforms the app has: `iOS macOS visionOS`. |
| `only` | | One platform, for a run form's choice; blank or `all` submits each. |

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

### This repository

This repository is private. So that every app repository can still call its
workflows and the `shared-files` action, set **Settings → Actions → General →
Access** to **Accessible from repositories in the 'BisMan-Catholic'
organization**. Without it, every caller fails before its first job starts.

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

### Google Play secrets (Android apps)

Android apps upload to Google Play with `android-play.yml`. Add these as
organization secrets too:

| Secret | Value |
| --- | --- |
| `PLAY_UPLOAD_KEYSTORE` | The upload keystore (`.jks`), base64-encoded (`base64 -i upload.jks`) |
| `PLAY_UPLOAD_KEYSTORE_PASSWORD` | The keystore's password |
| `PLAY_UPLOAD_KEY_ALIAS` | The upload key's alias |
| `PLAY_UPLOAD_KEY_PASSWORD` | The upload key's password |
| `PLAY_SERVICE_ACCOUNT_JSON` | The JSON key of a Google Cloud service account invited in Play Console (**Users and permissions**) with release access to the app |
| `GOOGLE_SERVICES_JSON` | Optional, a secret in the app's own repo: the app's Firebase `google-services.json`, for apps that receive push notifications. Written into the app module before the build. |

Make the upload key once with `keytool -genkeypair -v -keystore upload.jks
-alias upload -keyalg RSA -keysize 2048 -validity 10000`, and turn on Play App
Signing when you create the app, so Google keeps the app signing key and a lost
upload key can be replaced. Keep the keystore out of every repository. Google
Play needs the first bundle uploaded by hand in Play Console; the workflow
uploads every one after it.

A release build that compiles in settings of its own, such as an API token,
gets them in the optional `GRADLE_PROPERTIES` secret, one `NAME=value` per
line, as the Android build does. A caller can't combine `secrets: inherit`
with a secret of its own, so it names the five Play secrets too (see the top
of `android-play.yml`). Only the secrets named reach the workflow, never all
of the repo's. The run's log warns about any that are empty.

For an Android app that lives in a subfolder of a repo it shares with other
platforms, pass `working-directory` (the folder with `settings.gradle.kts`) and
a `tag-prefix` such as `android-v`, so a release tag like `android-v1.2.0`
uploads to Play without also starting an iOS release. The Play version code is
the workflow's run number; when the workflow moves to a new repository, whose
run numbers start again at 1, set `version-code-offset` higher than the last
code uploaded so codes keep going up.

### macOS runner

When a run ticks **Use the organization's own runners** (see Choosing
runners below), the Apple jobs run on self-hosted Macs registered to the
BisMan-Catholic organization. Self-hosted jobs don't use GitHub's paid macOS minutes; the
small Linux jobs around them still run on GitHub's own runners. Each Mac runs
one job at a time, and the others wait in line.

Xcode 27 installs and runs only on Apple silicon, so every job asks for
`["self-hosted", "macOS", "ARM64"]`, labels GitHub gives each runner by
itself. A runner without them never gets an Apple job.

To set up a Mac, or a replacement:

1. **Organization settings → Actions → Runners → New runner → New
   self-hosted runner**, macOS, ARM64. Run the commands it shows on the Mac.
   No extra labels are needed.
2. `./svc.sh install` and `./svc.sh start`, so the runner starts after a
   restart. It runs as the signed-in user, so turn on automatic login, and
   in **System Settings → Energy** turn on **Prevent automatic sleeping** and
   **Start up automatically after a power failure**.
3. Install Xcode 27 (it needs macOS Tahoe 26.6 or later),
   then `sudo xcode-select -s /Applications/Xcode.app`,
   `sudo xcodebuild -license accept`, `xcodebuild -runFirstLaunch`, and the
   simulators: `xcodebuild -downloadPlatform iOS`, `watchOS` and `tvOS`.
   For Mac screenshots, run `sudo automationmodetool
   enable-automationmode-without-authentication` once.
4. Install [Homebrew](https://brew.sh), then `brew install xcodegen
   xcbeautify ruby` (the jobs install XcodeGen and xcbeautify if they're
   missing, but not Ruby, which screenshot uploads and App Store Release need).
5. In the **Default** runner group, turn on **Allow public repositories**, so
   the public app repositories can use the Macs. A pull request from a fork
   still never runs on them: Build sends it to GitHub's Mac (`fork-runner`),
   and the other Apple workflows don't run for pull requests. In
   **Organization settings → Actions → General**, set fork pull request
   workflows to **Require approval for all external contributors**.

#### Choosing runners

Every workflow you can start from **Actions → Run workflow** has a **Use the
organization's own runners** checkbox, unchecked by default:

- **Unchecked**, and for every run that starts by itself (a push, a pull
  request, a schedule, a tag or a published release), the jobs run on GitHub's
  runners: `fallback-runner` for the Apple jobs (default `macos-26`, free for
  public repositories) and `ubuntu-latest` for the Linux jobs. If GitHub's Mac
  has no Xcode 27 yet, the Apple jobs use its default Xcode and say so.
- **Checked**, the Apple jobs run on the organization's Macs and the Android
  build and Google Play upload on its Linux machines. Before they start, a
  short Linux job asks GitHub whether any of those machines with the `runner`
  labels is online. If none is, the jobs run on GitHub's runners instead, and
  the run shows a warning saying so. A machine that's online but busy still
  gets the job, which waits for it. Without the `RUNNER_STATUS_TOKEN` secret,
  or if GitHub can't be asked, the Apple jobs wait for the organization's
  Macs. The short jobs (Validate, Draft release, Changes) go straight to the
  organization's Linux machines and wait for one, since moving a job that
  short to GitHub's would itself take a job on GitHub's.

A pull request from a fork never runs on the organization's machines. The Play
listing assets always run on GitHub's Linux, since the Android emulator needs
KVM, so that workflow has no checkbox. A job that fails on a Mac is never run
again on GitHub's, since TestFlight would upload the same build number twice.
TestFlight signs with the saved certificate on either Mac, so the builds
match. To use the GitHub-hosted larger runner with Xcode 27, pass
`fallback-runner: xcode-27`; it's paid by the minute, even in public
repositories.

Each caller declares the checkbox and passes it on as `self-hosted`:

```yaml
on:
  workflow_dispatch:
    inputs:
      self-hosted:
        description: Use the organization's own runners (unchecked uses GitHub's)
        type: boolean
        default: false
jobs:
  build:
    uses: BisMan-Catholic/.github/.github/workflows/app-build.yml@main
    with:
      self-hosted: ${{ inputs.self-hosted == true }}
```

A workflow with its own jobs instead of a shared one picks the runner the same
way: `runs-on: ${{ inputs.self-hosted && fromJSON('["self-hosted", "Linux",
"X64"]') || 'ubuntu-latest' }}`. Re-running a run uses the same choice it was
started with, so start a new run to switch.

Reading the organization's runners takes a token, set up once:

1. **GitHub → Settings → Developer settings → Fine-grained tokens → Generate
   new token**, resource owner BisMan-Catholic, with the organization
   permission **Self-hosted runners: Read-only** and nothing else.
2. Save it as the organization secret `RUNNER_STATUS_TOKEN`, available to the
   app repositories.
3. Build gets secrets only from callers that pass them, so each app's
   `build.yml` passes `secrets: inherit` to `app-build.yml` (the templates do).
   TestFlight, Screenshots and App Store Release callers already do.

Without the token, a run with the checkbox ticked waits for the organization's Macs.

The `runner` input still takes any other label, such as a GitHub-hosted
larger runner, if the Macs are ever away.

### Linux runners

The organization's own Linux runners are isolated x86_64 Ubuntu machines,
each with a GitHub Actions runner in it. The long Linux jobs run there: the Android build (`android-build.yml`) and the
Google Play upload (`android-play.yml`). Each asks for `["self-hosted",
"Linux", "X64"]`, labels GitHub gives these runners by itself, so no Mac ever
matches them.

They're used only when a run ticks **Use the organization's own runners**
(see Choosing runners). Before those jobs start, a short job on GitHub's
Linux asks GitHub whether any of them is online, as for the Macs. If none is, if the caller passes
no `RUNNER_STATUS_TOKEN` (so `build.yml`'s Android job passes `secrets:
inherit`), or for a pull request from a fork, the job runs on
`fallback-runner`, GitHub's `ubuntu-latest`. A machine that's online but busy
still gets the job, which waits for it. The jobs that pick a runner (Plan,
the release checks) always stay on GitHub's Linux. With the checkbox ticked,
Changes, Validate and Draft release go straight to these machines and wait
for one. The Play listing assets also stay there, since the Android emulator
needs KVM, which these runners don't offer.

To set up a Linux runner, or a replacement:

1. Make an x86_64 Ubuntu 24.04 machine, a virtual machine if it shares a
   computer, kept apart from that computer's files so jobs can't see them.
   24.04 matches the images `ruby/setup-ruby` builds Ruby for, and the jobs
   ask for `X64`. Have it start again by itself after a restart or a power
   failure, and keep it from sleeping.
2. Open a root shell in it and run:

   ```sh
   apt-get update
   apt-get install -y curl git jq unzip zip build-essential libyaml-0-2 libgmp10 openjdk-21-jdk-headless
   useradd -m -s /bin/bash runner
   mkdir -p /opt/hostedtoolcache /opt/android-sdk/cmdline-tools
   chown -R runner:runner /opt/hostedtoolcache /opt/android-sdk
   ```

   The jobs run as `runner`, which has no `sudo`. `ruby/setup-ruby` needs
   that user name, `/home/runner` and a writable `/opt/hostedtoolcache`.
3. Install the Android SDK as `runner` (`su - runner`). Copy the link for
   **Command line tools only**, Linux, from
   [developer.android.com/studio](https://developer.android.com/studio#command-tools), then:

   ```sh
   curl -fLo /tmp/cmdline-tools.zip 'PASTE-THE-LINK'
   unzip -q /tmp/cmdline-tools.zip -d /opt/android-sdk/cmdline-tools
   mv /opt/android-sdk/cmdline-tools/cmdline-tools /opt/android-sdk/cmdline-tools/latest
   yes | /opt/android-sdk/cmdline-tools/latest/bin/sdkmanager --licenses
   /opt/android-sdk/cmdline-tools/latest/bin/sdkmanager platform-tools
   ```

   Gradle downloads the platforms and build tools each app needs.
4. Still as `runner`, in `~/actions-runner`: **Organization settings → Actions
   → Runners → New runner → New self-hosted runner**, Linux, x64. Run its
   Download and Configure commands. Name each machine so you can tell them
   apart (for example `linux-1`); no extra labels are needed.
5. Tell the jobs where the SDK and the tool cache are:

   ```sh
   printf '%s\n' ANDROID_HOME=/opt/android-sdk RUNNER_TOOL_CACHE=/opt/hostedtoolcache \
     AGENT_TOOLSDIRECTORY=/opt/hostedtoolcache >> ~/actions-runner/.env
   ```
6. Back as root, start the runner as a service that comes back after a
   restart: `cd /home/runner/actions-runner && ./svc.sh install runner &&
   ./svc.sh start`.
7. Restart the machine and check that the runner shows **Idle** under
   **Organization settings → Actions → Runners**.

The runners are in the **Default** group, whose **Allow public repositories**
is already on for the macOS runners. A pull request from a fork never runs on them.

Gradle's caches stay in `/home/runner/.gradle` between jobs, which makes later
builds faster; if the machine's disk fills, delete `~/.gradle/caches`.

### Each app repository

- **Settings → Environments → New environment** named `app-store`. In a public
  repository, also make Donavan a required reviewer. The Team plan doesn't
  support that in private ones, so the workflow itself checks who started it.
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
