# Sparkle client and update production

## Ship the direct-download client

Add [Sparkle](https://github.com/sparkle-project/Sparkle) through the project's package manager. Pin a compatible version and use its matching CLI tools. Link and embed only for the direct macOS target. For a shared target use a distribution flag plus platform guards. Keep Debug, tests, iOS, extensions and Mac App Store builds free of active update checks. Check the archived store product for accidental Sparkle embedding.

- Set SUFeedURL to the final HTTPS appcast and SUPublicEDKey to the pinned 32-byte Ed25519 public key in base64. Set SUEnableAutomaticChecks according to the chosen launch policy. For signed feeds on supported Sparkle versions set both SURequireSignedFeed and SUVerifyUpdateBeforeExtraction. Check [Sparkle requirements](https://sparkle-project.org/documentation/) before enabling on existing clients. Check bundle identifier enforcement where supported. Follow [sandbox configuration](https://sparkle-project.org/documentation/sandboxing/) for installer launcher, downloader and entitlements.
- Retain one SPUStandardUpdaterController in the app lifecycle on the main actor. Start after validating the configuration. For an explicit launch check call updater.checkForUpdatesInBackground() once if automaticallyChecksForUpdates is enabled and the updater is available. Avoid duplicate checks from window creation. Respect opt-out on relaunch.
- In CommandGroup(after: .appInfo), wire **Check for Updates…** to controller.checkForUpdates(nil). Observe updater.canCheckForUpdates for availability. Bind **Automatically Check for Updates** to updater.automaticallyChecksForUpdates. Keep manual checks available when automatic checks are off.
- Verify against the installed Release build. Inspect the plist in the actual archive, the framework and nested signatures. Test manual checks, startup enabled and disabled, release notes, download, replacement and relaunch. An empty feed tests connectivity only.

## Pin the trust root

Check prior shipped keys before generating one. For a new app use `generate_keys --account "$BUNDLE_ID"` from the pinned Sparkle tools and read the public key with the same account and -p. Keep a secured backup. Never print the private key. Follow the [secret selection](secrets.md) step even when an org key is available. Verify the pinned public key independently from the candidate signing secret. Never change the shipped trust root to make CI pass. Use Sparkle's documented key rotation procedure for real migrations.

## Implement .release/appcast.sh

Use a fresh directory and only the final stapled DMG. Match the Markdown basename to the disk image. Use the identical notes file for GitHub and Sparkle. Keep the verified release tag in the enclosure URL. The website can use a moving latest link. For the single-item template, use a simple URL-safe filename, provision Python 3 with the cryptography package, and set bin to the pinned package's artifact tools. Adapt flags to that tool version.

```bash
set -euo pipefail
stage=$(mktemp -d "$RUNNER_TEMP/feed.XXXXXX")
prefix="https://github.com/$GITHUB_REPOSITORY/releases/download/$RELEASE_TAG/"
cp "dist/$DMG" "$stage/$DMG"
cp dist/notes.md "$stage/${DMG%.dmg}.md"
key=${SPARKLE_PRIVATE_KEY:?}
unset SPARKLE_PRIVATE_KEY
printf '%s\n' "$key" | "$bin/generate_appcast" --ed-key-file - \
  --download-url-prefix "$prefix" --embed-release-notes \
  --full-release-notes-url "https://github.com/$GITHUB_REPOSITORY/releases/tag/$RELEASE_TAG" "$stage"
unset key
python3 .release/verify-update.py "$stage/appcast.xml" --key "$SPARKLE_PUBLIC_ED_KEY" \
  --dmg "dist/$DMG" --url "$prefix$DMG" --version "${RELEASE_TAG#v}" \
  --build "$GITHUB_RUN_NUMBER" --notes dist/notes.md --minimum-os "$MIN_OS"
cp "$stage/appcast.xml" dist/appcast.xml
```

Add `--hardware arm64` for Apple silicon-only updates. Verify architecture restrictions against supported installed clients and the website. For older tools, HTML notes or multi-item feeds, preserve the compatible format and verify each relevant signature and notes link. Never edit signed XML after generation. If linked notes need signing, sign them before finalizing the feed. The [bundled verifier](../scripts/verify-update.py) implements Sparkle's Ed25519 signed XML trailer and embedded Markdown, not legacy unsigned RSS or delta archives.
