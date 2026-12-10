import { Audio } from "@remotion/media";
import { interpolate, Sequence } from "remotion";
import music from "./scene-music.json";
import { film, filmAsset, soundCues } from "./timeline";

export type SoundSettings = {
  scoreFile: string;
  scoreGain: number;
  approvedCues: number[];
  usePreviewAmbience: boolean;
  useSceneMusic: boolean;
};

const limits = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
const templeSingingScene = 16;
const singing = film.scenes[templeSingingScene - 1];
const scoreFrames = [
  0, 795, 1008, 1545, 1650, 3055, 3956, 4726, 5531, 6241, 6431, 6580, 6705,
].map((frame) => {
  const shot = film.scenes.find(
    (s) =>
      frame >= s.reference_start_frame &&
      frame < s.reference_start_frame + s.reference_duration_frames,
  );
  if (!shot) throw new Error("Score frame has no scene: " + frame);
  return (
    shot.start_frame +
    Math.max(
      0,
      Math.min(
        shot.duration_frames - 1,
        frame - shot.reference_start_frame - shot.picture_trim_before,
      ),
    )
  );
});
const musicCues = music.map((cue) => {
  const from = film.scenes[cue.firstScene - 1].start_frame;
  const end = film.scenes[cue.lastScene - 1].end_frame_exclusive;
  return { ...cue, from, duration: end - from };
});

const musicEnvelope = (frame: number, duration: number) =>
  interpolate(
    frame,
    [0, 14, duration - 19, duration - 1],
    [0, 1, 1, 0],
    limits,
  );

export const Sound = ({
  scoreFile,
  scoreGain,
  approvedCues,
  usePreviewAmbience,
  useSceneMusic = true,
}: SoundSettings) => {
  const active = soundCues.filter(
    (cue) =>
      approvedCues.includes(cue.number) ||
      (useSceneMusic && cue.scene === templeSingingScene) ||
      (usePreviewAmbience && cue.previewGain > 0),
  );
  const speech = active.filter(
    (cue) => cue.kind === "source dialogue candidate",
  );
  const duckForSpeech = (frame: number) =>
    speech.reduce(
      (current, cue) =>
        Math.min(
          current,
          interpolate(
            frame,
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
  const musicGain = Math.min(1, Math.max(0, scoreGain));
  return (
    <>
      {scoreFile && (
        <Audio
          src={filmAsset(scoreFile)}
          volume={(f) => {
            const section = interpolate(
              f,
              scoreFrames,
              [
                0.84, 0.82, 0.63, 0.68, 0.82, 0.84, 0.94, 0.89, 0.78, 0.62,
                0.73, 0.72, 0,
              ],
              limits,
            );
            const replacement = useSceneMusic
              ? Math.max(
                  musicEnvelope(
                    f - singing.start_frame,
                    singing.duration_frames,
                  ),
                  ...musicCues.map((cue) =>
                    musicEnvelope(f - cue.from, cue.duration),
                  ),
                )
              : 0;
            return (
              musicGain * section * (1 - 0.96 * replacement) * duckForSpeech(f)
            );
          }}
        />
      )}
      {useSceneMusic &&
        musicCues.map((cue) => (
          <Sequence
            key={cue.path}
            name={cue.name}
            layout="none"
            from={cue.from}
            durationInFrames={cue.duration}
          >
            <Audio
              src={filmAsset(cue.path)}
              volume={(f) =>
                cue.gain *
                musicGain *
                musicEnvelope(f, cue.duration) *
                duckForSpeech(cue.from + f)
              }
            />
          </Sequence>
        ))}
      {active.map((cue) => {
        const approved = approvedCues.includes(cue.number);
        const gain =
          useSceneMusic && cue.scene === templeSingingScene
            ? 0.52
            : approved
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
              trimBefore={cue.trimBefore}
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
