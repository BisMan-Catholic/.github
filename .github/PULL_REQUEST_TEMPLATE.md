<!-- Organization-wide default pull request template for BisMan-Catholic. -->

## What and why

<!-- What this changes for someone using the app, and why. Link an issue if
     there is one ("Fixes #123"). Screenshots help for UI changes; use
     made-up data. -->

## Checklist

- [ ] Every target builds for the simulator (`xcodebuild build-for-testing ... CODE_SIGNING_ALLOWED=NO`)
- [ ] Tests added or updated, where the app has them
- [ ] Changes are in `project.yml`, not a committed `.xcodeproj`, and `DEVELOPMENT_TEAM` is still `YOUR_TEAM_ID`
- [ ] Data model and CloudKit changes migrate existing data, and the production schema is noted if it needs deploying
- [ ] Release commit adds `## [x.y.z] - YYYY-MM-DD` in `CHANGELOG.md` (no `## [Unreleased]` section) and bumps `MARKETING_VERSION`
- [ ] `README.md` updated if features, setup or requirements changed
- [ ] `PRIVACY.md` and `PrivacyInfo.xcprivacy` updated if what the app accesses changed
- [ ] No personal details (names, emails, Team IDs, account identifiers, real health or financial data)
