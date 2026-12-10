import { Composition } from "remotion";
import { AnniversaryFilm } from "./Composition";
import { film } from "./film/timeline";

export const RemotionRoot = () => (
  <Composition
    id="AnniversaryFilm"
    component={AnniversaryFilm}
    defaultProps={{
      scoreFile: "audio/preview-score.m4a",
      scoreGain: 0.86,
      approvedCues: [],
      usePreviewAmbience: true,
    }}
    fps={film.fps}
    width={film.width}
    height={film.height}
    durationInFrames={film.duration_frames}
  />
);
