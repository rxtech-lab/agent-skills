# Connect Xcode Cloud

Use Xcode Cloud for the requested Apple build, tests and optional TestFlight/App Store channel. Keep GitHub as the direct Mac release owner. A Mac-only app can run Mac tests in Cloud without adding iOS or TestFlight.

1. Inspect shared schemes, project/workspace paths, generator, resolved dependencies, ci_scripts, existing Xcode Cloud workflows and App Store Connect product. Confirm product bundle ID, Apple team and signing capabilities match. A local xcshareddata/xcodecloud/manifest.json alone is not proof of an active workflow. Preserve existing product identifiers. Do not invent or copy another project's manifest.
2. Use an authorized integration or Xcode's **Product → Xcode Cloud → Create Workflow** and App Store Connect to connect the correct source repository, grant scoped access to private dependencies, and select the product and shared scheme. Use [Apple's setup guide](https://developer.apple.com/documentation/Xcode/Configuring-Your-First-Xcode-Cloud-Workflow). Distinguish a required account-owner connection from code changes.
3. Choose a supported macOS and Xcode image. Use branch or PR conditions for checks and a tag start condition matching v* for stable release builds if requested. Validate the full version in the script because the pattern also matches prereleases. Avoid duplicate starts from both branch and tag changes. Configure test actions on appropriate devices and an Archive action only for requested distribution. Add TestFlight post-actions only for the intended product and groups. Keep store signing automatic with its own entitlements and exclude the direct updater.
4. Place executable ci_scripts/ci_post_clone.sh beside the selected project or workspace. Use CI_PRIMARY_REPOSITORY_PATH to locate the repo. Install pinned prerequisites, resolve private packages and fetch essential LFS content. Use secure Xcode Cloud variables for required build inputs. GitHub secrets are independent. Keep Developer ID P12 and Sparkle private keys out of this workflow.
5. On a release tag stamp the marketing version from CI_TAG and let Cloud manage its own increasing build number. For example, when the relevant targets include a generated xcconfig

```bash
#!/bin/bash
set -euo pipefail
cd "$CI_PRIMARY_REPOSITORY_PATH"
if [[ -n "${CI_TAG:-}" ]]; then
  [[ "$CI_TAG" =~ ^v(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)$ ]] || exit 1
  printf 'MARKETING_VERSION = %s\n' "${CI_TAG#v}" > CloudVersion.xcconfig
fi
```

Wire the file through an optional include in the correct base config and remove higher-priority conflicting overrides, or stamp the existing generator input before regeneration. Ensure CFBundleShortVersionString resolves to MARKETING_VERSION on app and embedded targets. Verify the resolved value. Keep branch builds working with CI_TAG unset.

6. In ci_post_xcodebuild.sh, when CI_ARCHIVE_PATH exists, check the expected application, extensions, resources, version and build. Fail if required payloads are absent. Skip archive checks on test-only actions. Preserve project-specific validations such as App Clip size and Quick Look inclusion.
7. Check executable bits, shell syntax, no-tag, stable-tag and invalid-tag fixtures. Inspect the actual Cloud run by product, commit, tag, scheme and action outcome. For store delivery verify the processed build and TestFlight state separately. A GitHub release is insufficient evidence of a Cloud build. Do not push a production tag just to test setup.

See Apple's [workflow reference](https://developer.apple.com/documentation/Xcode/Xcode-Cloud-Workflow-Reference), [environment variables](https://developer.apple.com/documentation/xcode/environment-variable-reference) and [custom scripts](https://developer.apple.com/documentation/xcode/writing-custom-build-scripts).
