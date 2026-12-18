---
name: sparkle-github-release
description: Set up, run or repair macOS direct distribution through GitHub Releases. Use for .release or .releaserc setup, automatic CI version bumps, Developer ID signing and notarization, GitHub organization versus repository secrets, Sparkle updates and release notes, GitHub Pages feeds, download websites, and companion Xcode Cloud workflows. For App Store-only distribution use the store pipeline.
---

# Ship a macOS app through GitHub

Work in the target repository. Resolve bundled paths relative to this skill. Implement missing pieces and exercise them within the user's scope. Keep existing release triggers and public URLs compatible.

## Establish the release path

1. Read local instructions, Git status, origin, visibility, default branch, latest stable release and tags, workflows and their downstream effects. Identify the shared Mac scheme, project generator, Release bundle ID, expected signing team, minimum OS, architectures, entitlements, previous build number, pinned Sparkle key, feed and download site. Check built settings, since project defaults may differ by target.
2. Distinguish setup, verification, publication and repair. A verification run can still use private keys and submit binaries to Apple. For setup, run safe local checks and any authorized remote setup or verification. For a requested release, follow through to publication and live checks. A successful verification run creates no tag or release. Check whether publishing also triggers TestFlight, images or production deployment before dispatch.
3. **Before choosing credentials**, run [secret inventory](references/secrets.md) with gh. When relevant organization secrets are found, ask the user whether to reuse them or create repository-specific secrets for the intended team. List shadowing overrides, missing names and any known mismatches. Wait for the choice before using those credentials, writing secrets or dispatching a credentialed job. Honor an explicit choice already made for this repo and team. Continue independent work while waiting. Check the actual team and Sparkle key separately.
4. Resolve public access before promising anonymous downloads. If source is private, use an authorized public distribution repo or asset host for public releases. Keep the source private. A public feed pointing to a private DMG fails for customers.

## Build or repair the pipeline

- [GitHub Actions and versioning](references/github-actions.md) covers the .release layout, semantic-release compatibility, CI, verification, publishing and retries. Start from [the workflow template](assets/release.yml) for a new dispatch workflow. Adapt its project hooks before enabling it.
- [Signing and packaging](references/scripts.md) covers the Mac hooks, entitlements, nested binaries, two notarizations, and artifact checks.
- [Sparkle integration](references/sparkle-integration.md) covers the app menu, startup behavior, signed notes, feed generation and cryptographic verification.
- [Xcode Cloud](references/xcode-cloud.md) covers product connection, shared schemes, tag builds, version stamping and validation. Keep the Developer ID release independent of optional store builds.
- [Pages and the website](references/distribution.md) covers the update domain, feed recovery, and the latest GitHub version and download on the product site.

## Verify the result

Run project tests, check the generated project and archived metadata, lint workflows, and test version, signature and failure paths. Verify the actual workflow SHA and job outcomes, including skipped jobs. For publication check the remote tag commit, stable release, anonymous asset download, live feed, update menu, website and requested downstream runs. Test an upgrade from an earlier signed build when available.

Report tag, build, SHA, run and public links. Distinguish local checks, Apple acceptance, GitHub publication, Pages, website, Xcode Cloud and installed upgrade evidence. Name any skipped checks or blockers. Leave the target repo with exact verification, publication and recovery commands and secret **names** only.
