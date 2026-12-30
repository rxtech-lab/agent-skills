---
name: film-studio-music-narration
description: Plan the narrative and sound of a Film Studio video, create Flowcy music or narration takes, or sync an existing voiceover, score and captions to a filmstudio-core timeline. Use for narrated motion videos and soundtrack changes.
---

# Score and narrate a film

## Time the story

Pick one idea. Open with a specific question or action, show what changes, then land the answer. For each beat, note the time range, spoken line, visual action, music cue and any deliberate silence. Keep direction and shot labels out of the spoken text. Respect the requested language, pronunciation and script limits.

Time a read, then measure the actual take before locking picture. Leave space for breaths and the last word. If speech runs long, tighten the script or adjust the cut with the user's constraints in mind. Map accents to moments like a reveal or a change of pace. Leave space in the arrangement for the voice.

## Choose the sources

Use `film` for the package path and `seq` for the sequence ID. Use the user's recordings and authorized music when supplied. For local media, measure duration with `ffprobe -v error -show_entries format=duration -of default=nw=1:nk=1 voice.wav` and repeat for the score. Import each source once.

```sh
set -eo pipefail
voice=$(filmstudio-core footage import --film "$film" --path "$PWD/voice.wav" | jq -er .sourceID)
bed=$(filmstudio-core footage import --film "$film" --path "$PWD/score.wav" | jq -er .sourceID)
```

For requested Flowcy generation, prepare only the needed items. Provide the exact spoken words in `script`. For original music, describe instrumentation, mood, pacing, desired length, accents and ending in `music_prompt`. Request an instrumental bed when lyrics would compete with speech.

```sh
voice_item=$(filmstudio-core footage create --film "$film" --kind narration \
  --name "Voiceover" --prompt "$script" | jq -er .id)
music_item=$(filmstudio-core footage create --film "$film" --kind music \
  --name "Score" --prompt "$music_prompt" | jq -er .id)
```

Use `film-studio-auth` to estimate and submit each authorized take separately. Pair `kind=narration` with `item="$voice_item"` and the `speech` catalog, or `kind=music` with `item="$music_item"` and the `music` catalog. Linux supports Gemini narration. Save each generation result's `sourceID` as `voice` or `bed`. Check actual duration and content before placing it. The requested duration in a prompt is only a target.

## Keep the mix editable

Inspect `sequence get` for existing tracks, clips and mute states. Use separate audio tracks for overlapping sources. This example assumes a fresh cut with an empty A1. A new portable timeline may lack A2. Add it only if absent, preserving all existing IDs and clips.

```sh
current=$(filmstudio-core sequence get --film "$film" --sequence-id "$seq")
if printf '%s\n' "$current" | jq -e 'all(.timeline.tracks[]; .name != "A2")' >/dev/null
then
  timeline=$(printf '%s\n' "$current" | jq -ec --arg id "$(uuidgen)" '
    .timeline | .tracks += [{id:$id, name:"A2", kind:"audio", clips:[],
      isEnabled:true, isMuted:false, isPinned:false}]')
  filmstudio-core sequence apply-edit --film "$film" --sequence-id "$seq" \
    --expected-sequence-revision "$(printf '%s\n' "$current" | jq -er .sequenceRevision)" \
    --mutation-id "$(uuidgen)" --timeline "$timeline"
fi
```

For an empty A1 and A2, place the voice and score at their planned offsets. Set `seconds` to the desired bed length within the available music and picture duration. Omit unused parts for a voice-only or music-only brief.

```sh
filmstudio-core sequence add-clip --film "$film" --sequence-id "$seq" \
  --track-id A1 --source-id "$voice" --start 0
clip=$(filmstudio-core sequence add-clip --film "$film" --sequence-id "$seq" \
  --track-id A2 --source-id "$bed" --start 0 --duration "$seconds" | jq -er .clipID)
```

Use the `film-studio-update` volume example with `clip` to lower this bed. Listen to speech against music and any camera sound. For ducking, split the bed at speech boundaries and lower only the overlapping sections, or import a prepared mix with smooth fades. Avoid doubling audio inside both the composition and the timeline.

For supplied timed text, use `footage create --kind caption --name "Captions" --segments '[{"startMs":0,"endMs":1200,"text":"The harbor wakes."}]'` with `--film "$film"`. Place its `sourceID` on C1 with `sequence add-clip`. Cues use milliseconds relative to their source, while clip positions use seconds. Check the exported film for legibility, sync, clipping and stray audio after picture ends.
