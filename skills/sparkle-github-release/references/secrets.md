# Choose and validate credentials

## Inventory first

Use the authenticated GitHub CLI against the actual release repo. Use the signing job's environment only if it has one. Repeat for a different publishing environment when relevant.

```sh
gh auth status
gh repo view --json nameWithOwner,visibility,defaultBranchRef
python3 "$SKILL/scripts/secret_inventory.py" "$OWNER_REPO" --environment "$SIGNING_ENV"
gh variable list -R "$OWNER_REPO" --json name
```

Set SKILL to this skill's directory. Omit the environment flag for jobs without one. The helper uses the [Actions secrets API](https://docs.github.com/en/rest/actions/secrets) including the repo-specific organization-secrets endpoint. It prints names in [precedence order](https://docs.github.com/en/actions/reference/security/secrets). Environment overrides repository, which overrides organization. Check workflow mappings, reusable workflow forwarding, selected-repository grants and plan restrictions. An org-wide listing alone cannot establish access. A failed scope lookup means unknown. For a personal owner, skip org discovery. If gh is unavailable or access is incomplete, use equivalent metadata from GitHub settings or ask for the missing choice. Never assume the org has no secrets.

## Ask before using shared credentials

For setup or reconfiguration, show the destination, target team from Release settings, relevant names by scope, overrides and missing entries. When relevant org secrets exist, use the native question tool or chat to ask something like

> For OWNER/REPO targeting TEAM, should I reuse the available organization signing and notarization secrets after validating them, or create repository-specific secrets for this team? The existing repository override for NAME takes precedence. The app also needs MISSING.

Tailor the question to actual findings. Offer a mixed choice when appropriate. Confirm the intended team if ambiguous. Do not ask for secret values in chat. A choice to reuse does not authorize deleting overrides, changing org policy, exporting private keys or switching Apple teams. If an override blocks reuse, identify the exact collision and get a decision before replacing or removing it.

- **Reuse** the selected effective secrets only after a trusted preflight proves compatibility. If a shared set fails, stop signing, explain which check failed and ask whether to supply a matching repository set or correct the team selection. Keep the organization unchanged.
- **Create** only the needed repo-scoped secrets. Confirm the approved source, exact destination, names and any replacements before sensitive transfers. Use protected stdin to `gh secret set NAME --repo OWNER/REPO` from the approved source with tracing disabled. Never echo or log values, put them in command history, pasteboards or artifacts, or request broad Keychain exports. Keep paired values consistent. Recheck names, then run the preflight again.
- Preserve an existing explicit selection for repeat releases unless the team, key, effective scope or relevant configuration changed. Always validate before signing.

## Map names to the project

| Inputs | Check |
| --- | --- |
| APPLE_TEAM_ID, SIGNING_CERTIFICATE_NAME | Match an independently established Release team and exact Developer ID Application identity. |
| BUILD_CERTIFICATE_BASE64, P12_PASSWORD | One encrypted P12 with the intended certificate and private key. Update the pair together. |
| APPLE_ID, APPLE_ID_PWD | Apple account with access to that team and app-specific password. Preserve a working notary API-key setup where used. |
| MACOS_PROVISIONING_PROFILE_BASE64 or PROVISIONING_PROFILE_BASE64 | Only for targets needing restricted capabilities. Match Developer ID profile, bundle, team, expiry, certificate and requested entitlements. |
| SPARKLE_PRIVATE_KEY or existing SPARKLE_KEY | Independent Ed25519 identity. Verify signatures against the app's pinned public key even when the Apple team matches. |
| SPARKLE_PUBLIC_ED_KEY, SPARKLE_FEED_URL | Public variables or project constants. Compare with the archived plist and previous shipped app. |

Keep project-specific build inputs such as SECRETS_XCCONFIG_BASE64 or ADMIN_ENV_BASE64 only where consumed. Use narrowly scoped publication tokens only where needed. Keep secrets out of PRs and untrusted refs. A masked name or successful import proves neither identity nor access.

## Fail closed on team mismatch

In a trusted job compare APPLE_TEAM_ID with the intended team before passing build overrides. Import into a private temporary Keychain. Match the exact identity name including team, check the certificate subject OU, validity dates and private key, require one distinct valid fingerprint from `security find-identity -v -p codesigning "$keychain"`, and select it explicitly. Decode profiles with `security cms -D -i` into protected temporary storage. Validate notary credentials for that same team with `xcrun notarytool store-credentials` in the temporary Keychain. Report only which checks passed.

If import succeeds with no valid identity, check the selected full Xcode, certificate issuer and dates, search list, private key and trust chain. If missing, add only the matching Apple Developer ID intermediate (G2 or legacy) from Xcode or Apple's PKI to the temporary Keychain and retry once. Never bypass trust. Distinguish chain failure from wrong team or ambiguous identities before proposing new credentials. Confirm the final app's TeamIdentifier, authority and entitlements independently.
