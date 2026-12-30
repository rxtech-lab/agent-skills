---
name: film-studio-create-video
description: Create a new editable Film Studio or FlowcyCut video in a .rxfilmstudio package with filmstudio-core. Use for assembling existing clips, stills or generated shots, including videos with motion graphics, music and a narrated story.
---

# Create a Film Studio video

Plan the opening, action and payoff around the requested duration, audience, aspect ratio and sound. For a narrated cut, time the spoken performance first. Map each beat to a visual source, start, in point, duration and sound cue. Honor review checkpoints before generating or publishing anything.

Use `filmstudio-core --version` and `filmstudio-core schema` to check the installed commands. Local work needs no account. These shell examples use `jq` and stop on failure. Keep the package and exports in a durable location. For an existing project, use `film-studio-update` and reuse its IDs.

## Create the package and sequence

Adapt the path, dimensions and integer frame rate to the brief. A film can hold multiple sequences. Keep the returned `sequenceID` distinct from `timeline.id`.

```sh
set -eo pipefail
film="$PWD/Harbor.rxfilmstudio"
filmstudio-core film create --film "$film"
seq=$(filmstudio-core sequence create --film "$film" --name "Harbor cut" \
  --width 1280 --height 720 --fps 24 | jq -er .sequenceID)
```

## Choose a source for each shot

- For local footage, import a copy. Inspect the input duration and streams first. Stills need an intentional hold duration.
- For editable animation, use `film-studio-motion-video` to author, preview and place a composition. Avoid adding it a second time here.
- For a new Flowcy shot, prepare the item below, then use `film-studio-auth` to estimate, obtain authorization and generate the take. Keep each alternative for review.

Local example with `input.mp4` in the working directory.

```sh
source_id=$(filmstudio-core footage import --film "$film" --path "$PWD/input.mp4" | jq -er .sourceID)
```

Alternative for a generated shot. Set `prompt` to the shot description. Creating the item only prepares the request.

```sh
kind=video
item=$(filmstudio-core footage create --film "$film" --kind "$kind" \
  --name "Harbor approach" --prompt "$prompt" | jq -er .id)
```

Once generated, use `source_id=$(printf '%s\n' "$take" | jq -er .sourceID)` from the generation result. To recover a chosen take, find its `sourceID` under `items[].takes[]` in `footage list --film "$film"`. A pending item's ID cannot play on the timeline.

## Assemble and deliver

This example places two seconds of the selected source at the beginning. Adjust for actual media length. Use seconds, keep each trim within the source, and align picture cuts to frames. Omit `--start` to append on that track. Use `--ripple true` only for an intentional insert that moves downstream clips.

```sh
filmstudio-core sequence add-clip --film "$film" --sequence-id "$seq" \
  --track-id V1 --source-id "$source_id" --start 0 --in-point 0 --duration 2
filmstudio-core sequence find-gaps --film "$film" --sequence-id "$seq" --track-id V1
```

Use `film-studio-music-narration` for separate voice, music and caption tracks. Account for sound already in imported video. Review gaps, timing and the final mix, then use `film-studio-render` for export and playback checks. Deliver the package path, sequence ID and requested movie. Copy the entire closed package when moving it. Native Mac films and Linux portable films use different formats. Follow the [sequence conversion instructions](https://github.com/rxtech-lab/film-workflow/blob/main/docs/filmstudio-core.md#work-with-an-existing-apple-project) when crossing platforms.
