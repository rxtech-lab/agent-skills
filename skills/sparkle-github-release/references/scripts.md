# Implement the Mac release hook

Adapt existing scripts in place. The [dispatch template](../assets/release.yml) invokes one executable .release/release-mac.sh. Use strict shell error handling, umask 077 and a private per-run working directory. Do not commit build products.

1. Run the [identity and profile preflight](secrets.md). Register cleanup before import. Restrict Keychain access to required tools and set the codesign partition list. Keep existing search entries. Serialize shared Mac mutations or isolate workers. Remove only profiles installed by this job, delete the temporary Keychain and restore runner state on failure too. Avoid passing unrelated credentials into build scripts.
2. Generate the project from its source if needed. Resolve pinned packages. Fetch needed LFS resources explicitly when skip-smudge is enabled. Check the app's expected team against independent project settings. Configure profiles per target. A main app iCloud profile rarely belongs on Quick Look, an App Clip or a helper.
3. Archive with the actual container, shared scheme and Release settings. Use a target-specific xcconfig or generator where global flags would affect unrelated targets. Example for a single identity

```bash
xcodebuild archive -project "$PROJECT" -scheme "$SCHEME" -configuration Release \
  -destination 'generic/platform=macOS' -archivePath "$work/Mac.xcarchive" \
  -derivedDataPath "$work/DerivedData" CODE_SIGN_STYLE=Manual \
  DEVELOPMENT_TEAM="$APPLE_TEAM_ID" CODE_SIGN_IDENTITY="$fingerprint" \
  MARKETING_VERSION="${RELEASE_TAG#v}" CURRENT_PROJECT_VERSION="$GITHUB_RUN_NUMBER" \
  ENABLE_HARDENED_RUNTIME=YES
```

4. Stage the archived .app with ditto. Verify its plist, resources, executable slices, embedded profile and signed entitlements. Check production endpoints and Sparkle settings. Preserve Release entitlements when resealing. Allow a reduced-capability build only for an explicitly scoped diagnostic. Never publish that build.
5. Inspect embedded code including frameworks, XPC services, helpers and any Mach-O tools inside bundled archives. Sign as needed from the inside out using Developer ID, runtime and secure timestamps. For Sparkle inspect Downloader/Installer XPC, Updater.app and Autoupdate before the framework and main app. Preserve each target's own entitlements. Use `codesign --verify --deep --strict` for verification. Compare entitlements, team, authority and nested signatures after signing.
6. Submit the app as a ZIP, staple the app, then build a signed DMG containing that exact app and an Applications symlink. Submit and staple the DMG separately. For example, after creating the temporary Keychain profile

```bash
notarize() {
  local upload=$1 target=$2 result="$work/submission.json"
  local auth=(--keychain-profile "$NOTARY_PROFILE" --keychain "$keychain")
  if ! xcrun notarytool submit "$upload" "${auth[@]}" --wait --output-format json > "$result" ||
     [[ $(plutil -extract status raw "$result") != Accepted ]]; then
    local id
    if id=$(plutil -extract id raw "$result"); then
      xcrun notarytool log "$id" "${auth[@]}"
    fi
    return 1
  fi
  xcrun stapler staple "$target"
  xcrun stapler validate "$target"
}
# stage contains just the signed app at this point
ditto -c -k --keepParent "$app" "$work/app.zip"
notarize "$work/app.zip" "$app"
spctl -a -t execute -vv "$app"
ln -s /Applications "$stage/Applications"
hdiutil create -srcfolder "$stage" -format UDZO -volname "$PRODUCT" "$work/$DMG"
codesign --timestamp --sign "$fingerprint" "$work/$DMG"
notarize "$work/$DMG" "$work/$DMG"
spctl -a -t open --context context:primary-signature -vv "$work/$DMG"
cp "$work/$DMG" "dist/$DMG"
```

Use a fresh dist directory. Retain submission IDs for diagnostics. On a timeout query the existing submission before resubmitting. Mount the final image read-only and check the app inside. Detach after checking. Do not modify either payload after Sparkle signing. See [Apple's notarization workflow](https://developer.apple.com/documentation/security/customizing-the-notarization-workflow/).
