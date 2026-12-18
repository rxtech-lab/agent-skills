# CI and new versions

## Choose one release owner

Inspect .release, .releaserc*, release.config.*, package scripts and existing tag consumers first. Preserve their format and location. Never source unknown config as shell. Both reference projects use scripts/ with workflow_dispatch. For a greenfield .release setup, use a tracked .release/ directory for **public code only**. Ignore local credentials, Keychains, profiles, dist and derived data separately.

For the dispatch pattern, copy [release.yml](../assets/release.yml) to .github/workflows/release.yml and [release-version.py](../scripts/release-version.py) and [verify-update.py](../scripts/verify-update.py) to .release/. Implement these dependencies before dispatching.

| Dependency | Contract |
| --- | --- |
| check.yml | Expose workflow_call, PR and default-branch checks. Run Apple builds, tests and relevant web checks. Require all applicable jobs in the aggregate check. |
| .release/release-mac.sh | Executable [project-specific signing hook](scripts.md) outputs dist/$DMG and cleans up signing state even on failure. |
| .release/appcast.sh | Executable [Sparkle hook](sparkle-integration.md) consumes dist/notes.md and final DMG. Produce and verify dist/appcast.xml. |
| updates.yml | Adapt [Pages workflow](../assets/updates.yml) and [distribution checks](distribution.md). |

Set the actual DMG name, branch, repo guard, environment, runner, toolchain, LFS and secret names. Use full history. Keep credentials scoped to trusted jobs and steps. Verify available runner labels before adopting a self-hosted Mac. Isolate fork and untrusted PRs from persistent signing machines. Apply environment protection to signing and publishing where appropriate. Run actionlint on the resulting workflows and check the executable bits.

## Version policy

The bundled helper supports a single stable product. Fetch tags and full history. Preview locally with `python3 .release/release-version.py`. It emits tag and previous_tag without mutating Git. The first release defaults to v1.0.0. From the highest stable numeric tag, breaking changes take major priority, feat minor, fix/perf/revert patch. Ignore prerelease tags. Stop for unrelated history, a shallow clone or no releasable changes. NEXT_VERSION accepts a strictly newer stable X.Y.Z with optional v. Adapt for product-prefixed tags or maintenance branches.

Stamp MARKETING_VERSION from the tag without v. Use GITHUB_RUN_NUMBER as CURRENT_PROJECT_VERSION only if greater than every shipped Sparkle build. Compare with the verified prior feed before signing. Preserve numbering across workflow renames, migrations and different release channels. Use an explicit monotonic offset or an existing build counter when necessary. Compare the archived app and feed.

If semantic-release owns versions, keep .releaserc and its installed plugins. A minimal example for an existing main-based semantic-release setup is

```json
{
  "branches": ["main"],
  "tagFormat": "v${version}",
  "plugins": ["@semantic-release/commit-analyzer", "@semantic-release/release-notes-generator", "@semantic-release/github"]
}
```

Use the project's pinned toolchain and preview with `semantic-release --dry-run` in an authorized environment. Preserve existing asset hooks and notes. In an existing release-event pipeline, consume the event tag, verify the checked-out SHA against that tag and attach the verified files to that release. Do not create a second release. Keep push-only builds unsigned where configured. For automatic stable pushes, enable publication only when requested and gate on trusted branch checks, serial execution and releasable changes.

## Dispatch and recover

For the template, once the workflow is on the default branch, select **one** command for the requested mode. Omit optional inputs to calculate version and notes.

```sh
# Verification includes real Apple submissions
gh workflow run release.yml -R "$OWNER_REPO" --ref main -f publish=false
# Publication is a separate run. Pin the reviewed version when appropriate.
gh workflow run release.yml -R "$OWNER_REPO" --ref main -f publish=true -f next_version="$VERSION"
```

Identify the new workflow_dispatch run by repo, workflow, ref, SHA and dispatch time. Watch its ID with `gh run watch "$RUN_ID" -R "$OWNER_REPO" --exit-status`. Verify version, inputs and actual step conclusions. When a workflow change fixes CI, dispatch the new SHA. A rerun uses the old revision. For transient failures or corrected credentials, retry that revision only if still appropriate.

Stage exactly one verified DMG in a clean output directory. Timestamped paths such as dist/*/Product.dmg can preserve a directory level on artifact download. Normalize before upload or require exactly one match after download. Verification must skip artifact uploads, tags, releases, Pages and production deploys. On publish, check the latest stable baseline again if any other writer exists. Verify the final tag resolves to the tested SHA. If publication partly succeeded, inspect tag, draft, assets and signatures before retry. Recover Pages from verified assets. Never silently overwrite a published version.

Use a reusable workflow or dependent job for downstream operations. [GitHub event behavior](https://docs.github.com/en/actions/how-tos/write-workflows/choose-when-workflows-run/trigger-a-workflow) means a release created with GITHUB_TOKEN generally won't start a separate release-event workflow. Use a scoped GitHub App or approved release token if required. Only include project-specific deploys when requested or already part of release. For FlowcyDraw-style deployments, verify image accessibility, exact tags, migrations, rollout and health independently.
