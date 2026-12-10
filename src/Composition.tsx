import { Video } from "@remotion/media";
import type { ComponentProps } from "react";
import { AbsoluteFill, interpolate, Sequence, useCurrentFrame } from "remotion";
import { ColorGrade } from "./film/ColorGrade";
import { Photograph } from "./film/Photograph";
import { FilmTitle, SceneCaption } from "./film/Title";
import {
  PictureFade,
  PreviousPhotograph,
  dissolveFrames,
} from "./film/Transitions";
import { Sound, SoundSettings } from "./film/Sound";
import { clipPath, film, filmAsset, type Shot } from "./film/timeline";

const sceneCaptions: Partial<
  Record<string, Omit<ComponentProps<typeof SceneCaption>, "duration">>
> = {
  V03: {
    leadIn: "A warm welcome to our guests from",
    title: "Sadbhavna Vrudhashram",
  },
  V04: { title: "Welcoming Guests with Tilak" },
  V21: { title: "Bhakti Songs at the Temple" },
  P120: { title: "Cake Cutting Ceremony" },
  P123: { title: "Ring Ceremony" },
  P150: { title: "Bhojan Samarambh" },
  V47: { title: "A Small Token of Thanks", placement: "top-left" },
};

const GradedVideo = ({ shot, frames }: { shot: Shot; frames: number }) => {
  const frame = useCurrentFrame();
  const scale = interpolate(
    frame,
    [0, frames - 1],
    shot.scene_number === 1
      ? [1.017, 1.052]
      : shot.scene_number === 3
        ? [1.034, 1.015]
        : [1, 1],
    {
      extrapolateLeft: "clamp",
      extrapolateRight: "clamp",
    },
  );
  return (
    <ColorGrade look={"S" + String(shot.scene_number).padStart(2, "0")}>
      <AbsoluteFill
        style={{
          scale,
          transformOrigin: shot.scene_number === 3 ? "44% 60%" : "50% 50%",
        }}
      >
        <Video
          src={filmAsset(clipPath(shot))}
          trimBefore={shot.picture_trim_before}
          durationInFrames={frames}
          muted
          objectFit="cover"
          style={{ width: "100%", height: "100%" }}
        />
      </AbsoluteFill>
    </ColorGrade>
  );
};

export const AnniversaryFilm = (sound: SoundSettings) => (
  <AbsoluteFill style={{ backgroundColor: "#000" }}>
    {film.scenes.map((shot, index) => {
      const next = film.scenes[index + 1];
      const previous = film.scenes[index - 1];
      const dissolve = dissolveFrames[shot.media_label];
      const photoTail = shot.picture_tail;
      const caption = sceneCaptions[shot.media_label];
      return (
        <Sequence
          key={shot.scene_number}
          from={shot.start_frame}
          durationInFrames={shot.duration_frames}
          name={`${String(shot.scene_number).padStart(2, "0")} · ${shot.title}`}
          premountFor={15}
        >
          {shot.media_type === "video" ? (
            <GradedVideo
              shot={shot}
              frames={photoTail?.from_frame ?? shot.duration_frames}
            />
          ) : (
            <Photograph
              label={shot.media_label}
              duration={shot.duration_frames}
            />
          )}
          {photoTail ? (
            <Sequence
              from={photoTail.from_frame}
              name="Temple dance photograph"
            >
              <Photograph
                label={photoTail.media_label}
                duration={shot.duration_frames - photoTail.from_frame}
              />
            </Sequence>
          ) : null}
          {dissolve && previous?.media_type === "photo" ? (
            <PreviousPhotograph shot={previous} frames={dissolve} />
          ) : null}
          {shot.media_label === "P068" ? <FilmTitle /> : null}
          {caption ? (
            <SceneCaption duration={shot.duration_frames} {...caption} />
          ) : null}
          {shot.media_label === "P069" ? <FilmTitle closing /> : null}
          <PictureFade shot={shot} next={next} />
        </Sequence>
      );
    })}
    <Sound {...sound} />
  </AbsoluteFill>
);
