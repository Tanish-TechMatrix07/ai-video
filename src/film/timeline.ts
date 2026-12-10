import { staticFile } from "remotion";
import data from "../../analysis/master-timeline.json";
import cues from "./audio-cues.json";

export type Shot = (typeof data.scenes)[number];
export const film = data;
export const soundCues = cues;

export const filmAsset = (path: string) => staticFile(`film-media/${path}`);

export const clipPath = (shot: Shot) =>
  `video/S${String(shot.scene_number).padStart(2, "0")}-${shot.media_label}.mp4`;

export const photoPath = (label: string) => `photo/${label}.jpg`;
