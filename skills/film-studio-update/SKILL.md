---
name: film-studio-update
description: Update an existing Film Studio or FlowcyCut project with filmstudio-core. Use for timeline edits, cuts, volume, replacing shots or takes, caption fixes, composition changes and requested CLI upgrades.
---

# Update a Film Studio project

## Locate the target

Use the existing package's absolute path as `film`. Inspect before editing. Use the writer through `filmstudio-core`, keep lock files intact, and preserve approved takes and unrelated edits. On exit 3, check the lock owner and use the active session or wait for it to close.

```sh
set -eo pipefail
filmstudio-core film info --film "$film"
filmstudio-core footage list --film "$film" | jq '.items[] | {kind, name, id, sourceID, takes}'
```

Choose `seq` from the matching `sequence` item's `id`. Inspect `filmstudio-core sequence get --film "$film" --sequence-id "$seq"` for the timeline, tracks and clip IDs. Use the smallest operation that expresses the request.

- **Gaps**. Run `sequence find-gaps`, then `sequence close-gap --track-id V1 --start 2` only for a confirmed gap at that time. Supply `--film "$film" --sequence-id "$seq"` on both. Check linked clips and audio sync after a ripple.
- **Takes**. Use `footage update --film "$film" --id "$item" --active-take-id "$take_id"` only for an intended library-wide choice. This can redirect references across sequences on Mac. Verify actual clip sources on both platforms. To change one occurrence, edit just that clip's source using the chosen take's `sourceID` and compatible source metadata. Check its available duration and handles.
- **Animation**. Use `film-studio-motion-video` to read, patch and preview the existing footage ID. Check all uses of a shared composition. If only one use should change, create a separate variant and replace that occurrence.
- **Captions**. Read `segments[].segmentID` from `caption list-segments --film "$film" --caption-id "$caption"`. Use it in `caption update-segment --film "$film" --caption-id "$caption" --segment-id "$segment" --text "$line"`. Pass the intended `--language` on both for a translation.

## Edit the timeline safely

Here `clip` is the music clip ID returned by `sequence add-clip` or found in `tracks[].clips[]`. The example changes only its linear volume. Adjust by ear. For a trim, change `start`, `inPoint` and `duration` in seconds as appropriate, checking playback rate, neighboring clips, links and transitions.

```sh
current=$(filmstudio-core sequence get --film "$film" --sequence-id "$seq")
revision=$(printf '%s\n' "$current" | jq -er .sequenceRevision)
timeline=$(printf '%s\n' "$current" | jq -ec --arg clip "$clip" '
  .timeline | select([.tracks[].clips[] | select(.id == $clip)] | length == 1) |
  (.tracks[].clips[] | select(.id == $clip) | .volume) = 0.18')
filmstudio-core sequence apply-edit --film "$film" --sequence-id "$seq" \
  --expected-sequence-revision "$revision" --mutation-id "$(uuidgen)" --timeline "$timeline"
filmstudio-core sequence get --film "$film" --sequence-id "$seq" |
  jq -e --arg clip "$clip" '.timeline.tracks[].clips[] | select(.id == $clip)'
```

Retain the complete `timeline` including its own `id`. Use `sequenceRevision` for this edit and a fresh mutation UUID per change. On concurrent work, keep read and write in the same persistent `serve --stdio --film` session or attach to the active editor. Mac revisions can reset between sessions. On conflict, session change or uncertain completion, re-read and reconcile before applying anything again. Review the changed interval and adjacent cuts, then use `film-studio-render` for a requested export.

## Update the CLI itself

Only for a requested software update, inspect `filmstudio-core --version`. The embedded helper updates with the Mac app. For standalone installations use `filmstudio-core update --check`, close persistent sessions, then run `filmstudio-core update` when installation is authorized. The Linux updater requires a user-owned launcher symlink and signed release. Preserve automatic update preferences. After installation verify the version, schema and saved film state before resuming.
