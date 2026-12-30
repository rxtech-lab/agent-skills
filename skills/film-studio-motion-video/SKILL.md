---
name: film-studio-motion-video
description: Create or revise editable motion graphics, animated explainers, titles and narrative motion videos in Film Studio (FlowcyCut). Use filmstudio-core Remotion footage and MotionSwift to preview animation and place it in a sequence.
---

# Animate a Film Studio scene

Start with the narrative and soundtrack. Mark the frames where a spoken idea lands, an object changes or a musical accent hits. Give each scene a distinct action. Let an outgoing object, camera move or change in scale motivate the next scene. Keep type readable while the scene moves. For example, follow a signal as it travels along a route, then pull back to reveal the network it activated.

## Author an editable source

Set `film` and `seq` to the package path and sequence ID from `film-studio-create-video` or `sequence get`. Use a trusted TSX source. [assets/Composition.tsx](assets/Composition.tsx) is a working three-second signal animation. Adapt a copy in the working directory to the brief.

- Export `MyComposition` and numeric literals for `COMPOSITION_FPS`, `COMPOSITION_DURATION_IN_FRAMES`, `COMPOSITION_WIDTH` and `COMPOSITION_HEIGHT`. Match the cut. Compute frames from the intended seconds and fps before writing the literals.
- Drive animation from `useCurrentFrame()`. Frame 0 is the first frame. Avoid wall-clock timers, browser APIs and unseeded randomness. Use the supported MotionSwift subset and test with the installed renderer.
- The CLI supplies the root and entry point. Use sibling imports under `src/` for larger scenes. Keep voice and music on sequence tracks for independent editing.

```sh
set -eo pipefail
test -s Composition.tsx
motion=$(filmstudio-core footage create --film "$film" --kind remotion \
  --name "Signal" --source "$(cat Composition.tsx)")
item=$(printf '%s\n' "$motion" | jq -er .id)
source_id=$(printf '%s\n' "$motion" | jq -er .sourceID)
```

On native Mac films, the footage record can retain default dimensions, fps and duration even after a source change. Match those four fields to the TSX before previewing. This example uses the sample's settings and preserves the rest of the current record. Use a fresh snapshot after a conflict. Skip this step for portable films, which read the numeric constants.

```sh
row=$(filmstudio-core document snapshot --film "$film" --entity-ids "$(jq -cn --arg id "$item" '[$id]')")
changes=$(printf '%s\n' "$row" | jq -ec --arg id "$item" '
  .records[$id] | select(.kind == "remotion" and (.fields | has("compositionFps"))) |
  .fields += {compositionWidth:1280, compositionHeight:720, compositionFps:24, durationSeconds:3} |
  {updated:{($id):.}, deleted:[]}')
filmstudio-core document apply-changes --film "$film" --mutation-id "$(uuidgen)" \
  --expected-revision "$(printf '%s\n' "$row" | jq -er .revision)" --changes "$changes"
```

## Compile, inspect and place

Check the first frame, action, handoffs and final frame. The sample spans frames 0–71. Inspect the actual images at the returned paths. Check framing, contrast, clipping and whether motion reads between poses.

```sh
for frame in 0 28 48 71
do
  filmstudio-core remotion screenshot --film "$film" --footage-id "$item" \
    --frame "$frame" --output-dir "$PWD/previews" | jq -er .path
done
```

Append the live composition once. Use the composition's actual duration in seconds. If the source length changes later, check every existing trim.

```sh
filmstudio-core sequence add-clip --film "$film" --sequence-id "$seq" \
  --track-id V1 --source-id "$source_id" --duration 3
```

Use `film-studio-render` to render the sequence with other shots and the mix. For the composition alone, `filmstudio-core remotion render --film "$film" --footage-id "$item"` saves a standalone version. Linux MotionSwift rendering requires the complete amd64 or arm64 distribution.

## Refine the existing item

Check `filmstudio-core schema` for the multi-file commands (core 1.16.0 or later on Mac). Read current sources first. This example changes one color in the sample.

```sh
filmstudio-core remotion read-files --film "$film" --footage-id "$item"
filmstudio-core remotion edit-files --film "$film" --footage-id "$item" \
  --edits '[{"path":"src/Composition.tsx","oldString":"#FFB454","newString":"#FF826E"}]'
```

Each `oldString` must match exactly once. For a new file, pass `--files "$(jq -n --rawfile src Scene.tsx '[{path:"src/Scene.tsx", source:$src}]')"` to `remotion write-files` with the same film and footage ID. Use `--language` consistently for localized edits, previews and renders. Writes save before compiling. Repeat the screenshot check and repair errors on the same item.
