---
name: film-studio-render
description: Preview, render and verify Film Studio or FlowcyCut projects with filmstudio-core. Use for complete sequence exports, standalone MotionSwift compositions, MP4 or MOV delivery, audio mixes, captions and versioned renders.
---

# Render a Film Studio project

## Check the cut

Set `film` to the absolute package path. Use `filmstudio-core footage list --film "$film"` to find the intended sequence's `id` as `seq`. A full film with voice, score or captions needs a **sequence** render. For a single trusted composition use `filmstudio-core remotion render --film "$film" --footage-id "$item"`. It can reuse a cached version. Add `--preserve-alpha true` for ProRes 4444 transparency.

```sh
set -eo pipefail
filmstudio-core sequence find-gaps --film "$film" --sequence-id "$seq"
preview=$(filmstudio-core sequence preview-snapshot --film "$film" --sequence-id "$seq")
printf '%s\n' "$preview" | jq '{sequenceRevision, timeline, failures:
  [.sources | to_entries[] | select(.value.failure != null) | {id:.key, error:.value.failure}]}'
```

Resolve missing media, unexpected black frames, muted tracks and outdated 3D renders before export. Check duration against the latest enabled clip end, including trailing audio. For localized delivery, pass the same `--language` to preview and render. Refresh the preview if the session or a source changes.

## Choose one destination

For a delivery file, use an external directory and capture the returned path. The default video export uses H.264, AAC and burned-in captions when present. This example uses `jq` and pins the reviewed sequence revision.

```sh
revision=$(printf '%s\n' "$preview" | jq -er .sequenceRevision)
result=$(filmstudio-core sequence render --film "$film" --sequence-id "$seq" \
  --expected-sequence-revision "$revision" --container mp4 --output-dir "$PWD/exports")
movie=$(printf '%s\n' "$result" | jq -er .path)
printf '%s\n' "$result" | jq '{path, captionFiles, sequenceRevision}'
```

For a version saved in the film, omit `--output-dir` and retain `renderID` and `version`. Use `--container mov` or `--preset hevc` when requested. With `--options`, specify each desired stream explicitly. Choose the appropriate replacement for `--container mp4`.

- `--options '{"audio":"aac"}'` for the audio mix as M4A.
- `--options '{"video":"h264","audio":"aac","captions":"sidecar"}' --captions '{"trackLanguages":[""],"sidecarFormat":"srt"}'` for a movie plus original-language SRT. Use the desired language codes for translations.
- `--options '{"video":"h264","audio":"aac","captions":"none"}'` for a clean picture.

Portable burn-in requires the FFmpeg `ass` filter and fonts for the caption language. If it fails with a missing filter, check `ffmpeg -filters` for the executable on PATH. Select a build with libass or use sidecars if the brief allows them.

## Verify the actual file

```sh
test -s "$movie"
ffprobe -v error -show_entries \
  format=duration,size:stream=codec_type,codec_name,width,height,r_frame_rate,avg_frame_rate,nb_frames,channels \
  -of json "$movie"
```

Compare time, dimensions, frame rate and streams with the request. Inspect decoded frames near the opening, transitions and end. Listen for speech intelligibility, sync, unintended silence and cut-off tails. Check caption timing and any requested sidecar files. If verification is limited, say which checks ran. Deliver the actual output paths and identify the source film and sequence. An external export may have a numbered filename.
