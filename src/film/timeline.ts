import { staticFile } from "remotion";
import data from "../../analysis/silver-jubilee-timeline.json";
import cues from "./audio-cues.json";

export type Shot = (typeof data.scenes)[number];
export const film = data;
export const soundCues = cues.map((cue) => {
  const shot = film.scenes[cue.scene - 1];
  const relativeStart = cue.timelineFrame - shot.reference_start_frame;
  const trimBefore = shot.picture_trim_before;
  const shorter = shot.duration_frames < shot.reference_duration_frames;
  return {
    ...cue,
    timelineFrame: shot.start_frame + relativeStart,
    trimBefore,
    frames: shorter
      ? Math.min(cue.frames - trimBefore, shot.duration_frames - relativeStart)
      : cue.frames,
  };
});

export const filmAsset = (path: string) => staticFile(`film-media/${path}`);

export const clipPath = (shot: Shot) =>
  `video/S${String(shot.scene_number).padStart(2, "0")}-${shot.media_label}.mp4`;

export const photoPath = (label: string) => `photo/${label}.jpg`;
