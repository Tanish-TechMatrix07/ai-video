# A Celebration of Togetherness

[Open the preview MP4](../output/anniversary-preview.mp4) · [Audition camera audio](audio-review.html) · [Quality audit](quality-audit.md)

The Remotion composition is `AnniversaryFilm`, 1920 × 1080 at 25 fps, with 6,706 frames. The review export uses 50% scale (960 × 540), H.264 video and AAC stereo. It follows the 56-scene timeline across 34 video trims and 22 stills. The cut keeps all five photo anchors. The yellow bus connects the arrival and farewell, and the temple portrait closes the film.

## Picture

- The 100 fps footage is sampled on the exact source grid at real time to keep gestures and original audio aligned. Each 25 fps trim uses its planned in and exclusive out. The only shot with applied stabilization is the short climb in V05, using a small global-motion search. It retains the planned frame count.
- Video grades use shot-specific contrast, saturation, midtone balance and color shifts. A few bright, window-lit angles use a gentle highlight shoulder where detail exists. Temple stone keeps its warm light and blue casts in the hall are reduced selectively.
- The 22 photographs have separate crop, scale, position and movement settings. Occasional matte layouts retain the group, ritual gesture or cake at the edge of the source frame. The two cake collages use adjacent real stills. The animation moves the whole photographic layer without distorting faces.
- The closing dissolve holds the preceding still over the start of photo 069. The opening title and two closing lines are frame-driven text. The dips, dissolves and final fade use the allocated picture frames and keep the timeline length fixed.

## Audio

The revised cut uses the event's camera audio during the temple bhakti singing, then an original devotional-style arrangement under the wider temple gathering and dance. The hall microphone scene has a separate felt-key and string cue, followed by an original percussion-led track across the hall dance sequence. Enable or disable these additions with the `useSceneMusic` composition prop. The rest of the film uses the existing instrumental bed and ambience settings.

No standalone project music was found. The preview uses a locally synthesized original cue with a gentle plucked motif, warm pads and a soft percussion lift. It accents the dance and cake edits directly. For the full mix, use an original or cleared instrumental with separate melody and percussion stems if available. Plan a sparse opening and temple bed, a celebratory pulse near 100 BPM for the hall dance, and a quieter reprise for the farewell and closing.

The numbered audition page links 31 excerpts and their original sources. It tracks approval or skip decisions and exports Remotion sound settings. All original audio candidates were measured locally and selected passages had local recognition probes. A listener still needs to confirm wording and intelligibility. The preview keeps all candidate dialogue muted and uses low provisional ambience under selected moments. The separate source-audio lane supports pre-laps, tails, per-clip fades and music ducking when verified dialogue is enabled.

## Editing the composition

- [Timeline](master-timeline.json) contains the scene boundaries and source trims. [Photo direction](../src/film/photo-direction.ts) contains the individual framing and movement settings. [Sound settings](../src/film/Sound.tsx) contain mix envelopes and ducking.
- Run `npm run dev` from the project to open Remotion Studio or `npm run preview` to refresh the 50% export. The composition uses local prepared assets in `public/film-media`. Place a replacement instrumental in its `audio` directory and select it through the `scoreFile` prop.
- For picture trim changes, update the selected-clip and master-timeline records together and regenerate the affected prepared assets with `python scripts/prepare-film.py --replace`. Use `python scripts/preview-score.py` to regenerate the timing bed after scene changes and `python scripts/audio-review.py` to rebuild the audition page.
- Review cue decisions before the full-resolution render. The exported sound settings can be passed to the Remotion CLI with `--props`.
