import {
  AbsoluteFill,
  Freeze,
  Easing,
  interpolate,
  useCurrentFrame,
} from "remotion";
import { Photograph } from "./Photograph";
import { Shot } from "./timeline";

const ease = {
  extrapolateLeft: "clamp",
  extrapolateRight: "clamp",
  easing: Easing.inOut(Easing.cubic),
} as const;
export const dissolveFrames: Partial<Record<string, number>> = {
  P121: 9,
  P123: 12,
  P128: 12,
  P133: 11,
  P069: 17,
};
const chapterDips = new Set([26]);

export const PreviousPhotograph = ({
  shot,
  frames,
}: {
  shot: Shot;
  frames: number;
}) => {
  const f = useCurrentFrame();
  if (f >= frames) return null;
  return (
    <AbsoluteFill
      style={{ opacity: interpolate(f, [0, frames], [1, 0], ease) }}
    >
      <Freeze frame={shot.duration_frames - 1}>
        <Photograph label={shot.media_label} duration={shot.duration_frames} />
      </Freeze>
    </AbsoluteFill>
  );
};

export const PictureFade = ({ shot, next }: { shot: Shot; next?: Shot }) => {
  const f = useCurrentFrame();
  const last = shot.duration_frames - 1;
  const inFrames =
    shot.scene_number === 1 ? 16 : chapterDips.has(shot.scene_number) ? 5 : 0;
  const outFrames = !next ? 28 : chapterDips.has(next.scene_number) ? 5 : 0;
  const inShade = inFrames
    ? interpolate(
        f,
        [0, inFrames - 1],
        [shot.scene_number === 1 ? 1 : 0.68, 0],
        ease,
      )
    : 0;
  const outShade = outFrames
    ? interpolate(f, [last - outFrames + 1, last], [0, !next ? 1 : 0.68], ease)
    : 0;
  const opacity = Math.max(inShade, outShade);
  return opacity ? (
    <AbsoluteFill
      style={{
        background: shot.scene_number === 1 || !next ? "#000" : "#151e22",
        opacity,
      }}
    />
  ) : null;
};
