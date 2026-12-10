import { Audio } from "@remotion/media";
import { interpolate, Sequence } from "remotion";
import { filmAsset, soundCues } from "./timeline";

export type SoundSettings = {
  scoreFile: string;
  scoreGain: number;
  approvedCues: number[];
  usePreviewAmbience: boolean;
};

const limits = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;

export const Sound = ({
  scoreFile,
  scoreGain,
  approvedCues,
  usePreviewAmbience,
}: SoundSettings) => {
  const active = soundCues.filter(
    (cue) =>
      approvedCues.includes(cue.number) ||
      (usePreviewAmbience && cue.previewGain > 0),
  );
  const speech = active.filter(
    (cue) => cue.kind === "source dialogue candidate",
  );
  return (
    <>
      {scoreFile && (
        <Audio
          src={filmAsset(scoreFile)}
          volume={(f) => {
            const section = interpolate(
              f,
              [
                0, 795, 1008, 1545, 1650, 3055, 3956, 4726, 5531, 6241, 6431,
                6580, 6705,
              ],
              [
                0.84, 0.82, 0.63, 0.68, 0.82, 0.84, 0.94, 0.89, 0.78, 0.62,
                0.73, 0.72, 0,
              ],
              limits,
            );
            const duck = speech.reduce(
              (current, cue) =>
                Math.min(
                  current,
                  interpolate(
                    f,
                    [
                      cue.timelineFrame - 8,
                      cue.timelineFrame,
                      cue.timelineFrame + cue.frames - 1,
                      cue.timelineFrame + cue.frames + 13,
                    ],
                    [1, 0.23, 0.23, 1],
                    limits,
                  ),
                ),
              1,
            );
            return Math.min(1, Math.max(0, scoreGain)) * section * duck;
          }}
        />
      )}
      {active.map((cue) => {
        const approved = approvedCues.includes(cue.number);
        const gain = approved
          ? cue.kind === "source dialogue candidate"
            ? 0.59
            : Math.max(0.29, cue.previewGain)
          : cue.previewGain;
        return (
          <Sequence
            key={cue.number}
            name={`Original sound · ${cue.title}`}
            layout="none"
            from={cue.timelineFrame}
            durationInFrames={cue.frames}
          >
            <Audio
              src={filmAsset(cue.path)}
              volume={(f) =>
                gain *
                interpolate(
                  f,
                  [0, 5, cue.frames - 12, cue.frames - 1],
                  [0, 1, 1, 0],
                  limits,
                )
              }
            />
          </Sequence>
        );
      })}
    </>
  );
};
