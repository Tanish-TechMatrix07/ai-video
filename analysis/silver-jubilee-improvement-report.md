# 25 Years Together · Silver jubilee V2

[Preview MP4](../output/anniversary-preview-v2.mp4) · [Before and after](anniversary-preview-v2-comparison.jpg) · [Original contact sheet](anniversary-preview-original-contact-sheet.jpg) · [V2 contact sheet](anniversary-preview-v2-contact-sheet.jpg) · [Audio audition](audio-review.html)

The edit runs **4:17.16 at 25 fps**. It retains the 56-scene sequence, the selected originals and prepared source trims, and all five still anchors. The played sections of 14 shots are shorter. The 277-frame reduction brings the bus in at 9 seconds and removes hold time from approach shots, addresses, and repeated group coverage. The original banner in V31 verifies **Nehal & Vimal Kagathara**.

## Changes by timecode

Timecodes use HH:MM:SS:FF at 25 fps.

| Part of the film | Existing preview | Silver jubilee V2 | What changed |
| --- | --- | --- | --- |
| Dome and opening portrait | 00:00:00:00–00:00:10:10 | 00:00:00:00–00:00:09:01 | Shorter dome reveal and a measured push. Photo 068 opens into a masked **25 YEARS TOGETHER** title, a silver rule, the Silver Jubilee subtitle, and the names from the banner. |
| Bus and guest welcome | 00:00:10:10–00:00:24:20 | 00:00:09:01–00:00:22:16 | Brings the yellow bus forward with a straight cut, a small reframe, and a tighter approach. The Sadbhavna and tilak captions use the same ivory type, vertical silver rule, and short reveal. |
| Temple ceremony and devotion | 00:00:24:20–00:01:37:00 | 00:00:22:16–00:01:32:07 | Shortens transitional holds around the shrine and keeps time for the seated elder and the blessing still. The recorded temple singing and devotional instrumental carry through to the dance. |
| Family and venue | 00:01:37:00–00:02:07:00 | 00:01:32:07–00:01:59:05 | Cuts the held family video earlier, varies the group stills between ivory inset and full bleed, and trades the longer temple exterior for an earlier reveal of the original anniversary banner. |
| Wishes and reactions | 00:02:07:00–00:02:38:06 | 00:01:59:05–00:02:27:04 | Shortens the speaker and room-walk coverage, then gives the front-row smile and the child’s portrait space. The hall microphone scene retains its softer instrumental. Candidate speeches remain available in the audition gallery with their V2 source window. |
| Hall dancing | 00:02:38:06–00:03:09:01 | 00:02:27:04–00:02:57:24 | Keeps the percussion cue anchored to the same dance edits. Wide video alternates with brief stills of faces and joined hands, then cuts directly into the cake chapter. |
| Cake, rings, and congratulations | 00:03:09:01–00:03:41:06 | 00:02:57:24–00:03:30:04 | Uses full-bleed movement, ivory layouts, and clean two-image compositions. Selective dissolves connect applause, the ring exchange, garlands, and cake sharing. Both ceremony captions stay below faces and hands. |
| Bhojan Samarambh | 00:03:41:06–00:04:00:01 | 00:03:30:04–00:03:48:24 | The wide shot establishes the meal. The two serving shots and the gentle blessing retain their holds so the sequence centers on hospitality and care. |
| Bus farewell | 00:04:00:01–00:04:21:01 | 00:03:48:24–00:04:09:24 | The bus motif returns, followed by the guest thank-you caption, the blessing photograph and the waving passengers. The camera ambience continues briefly over the final bus photograph. |
| Closing portrait | 00:04:21:01–00:04:28:06 | 00:04:09:24–00:04:17:04 | A dissolve returns to photo 069. A two-part text reveal finishes with **25 Years of Love, Blessings & Togetherness** below the couple’s faces and settles into black. |

## Picture and sound

- Reviewed the 57 prepared picture assets individually. Three points in each used video window and a sample of each photograph informed modest exposure, contrast, white-balance and highlight corrections. The existing camera work and first-pass grades remain the basis of the image. Original highlight clipping limits what can be recovered.
- The new album layouts hold whole groups and gestures inside the frame. They use natural image proportions, ivory margins and a fine silver rule. The motion settings stay individual to each photograph.
- The scene music and ambience move with the edit. The comparison preview measured −23.1 LUFS and −7.6 dBTP. V2 uses two-pass loudness mastering with 48 kHz stereo AAC. Camera singing and ambience can be auditioned locally. Speech candidates were not validated by ear, so they remain muted by default.
- [Edited timing](silver-jubilee-timeline.json) records frame positions and the head trims used inside the approved clips. [Color measurements](silver-jubilee-color.json) records the measurements and per-asset corrections. [Export audit](silver-jubilee-audit.json) records measured duration, audio results, frame checks and source integrity.

The rendered V2 measured **−15.2 LUFS integrated** and **−1.5 dBTP**. The audit confirmed 6,429 picture frames, 48 kHz stereo audio, no unexpected black frames, and matching SHA-256 checksums for all 227 original media files. The comparison preview’s SHA-256 also matched across the export.

## Reproduce the preview

Run from the Remotion project folder. Use a fresh destination for a replacement export.

```powershell
python scripts/silver-edit.py
python scripts/silver-color.py
python scripts/preview-score.py --silver
python scripts/audio-review.py
npx.cmd remotion render AnniversaryFilm output/silver-jubilee-unmastered.mp4 --scale=0.5 --concurrency=3 --codec=h264 --audio-codec=aac --audio-bitrate=256k --crf=18
python scripts/master-preview-v2.py output/silver-jubilee-unmastered.mp4 output/anniversary-preview-v2-next.mp4
```
