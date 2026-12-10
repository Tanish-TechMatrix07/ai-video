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

export const dissolveFrames: Record<string, number> = { P123: 10, P069: 17 };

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
    shot.scene_number === 1
      ? 20
      : shot.transition_in.type === "dip_through_black" &&
          !dissolveFrames[shot.media_label]
        ? 6
        : 0;
  const outFrames = !next
    ? 25
    : next.transition_in.type === "dip_through_black" &&
        !dissolveFrames[next.media_label]
      ? 6
      : 0;
  const inShade = inFrames
    ? interpolate(
        f,
        [0, inFrames - 1],
        [shot.scene_number === 1 ? 1 : 0.94, 0],
        ease,
      )
    : 0;
  const outShade = outFrames
    ? interpolate(f, [last - outFrames + 1, last], [0, !next ? 1 : 0.94], ease)
    : 0;
  const opacity = Math.max(inShade, outShade);
  return opacity ? (
    <AbsoluteFill
      style={{
        background: shot.scene_number === 1 || !next ? "#000" : "#100b08",
        opacity,
      }}
    />
  ) : null;
};
