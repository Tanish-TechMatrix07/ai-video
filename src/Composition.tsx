import { Video } from "@remotion/media";
import { AbsoluteFill, Sequence } from "remotion";
import { Photograph } from "./film/Photograph";
import { FilmTitle, SceneCaption } from "./film/Title";
import {
  PictureFade,
  PreviousPhotograph,
  dissolveFrames,
} from "./film/Transitions";
import { Sound, SoundSettings } from "./film/Sound";
import { clipPath, film, filmAsset } from "./film/timeline";

export const AnniversaryFilm = (sound: SoundSettings) => (
  <AbsoluteFill style={{ backgroundColor: "#000" }}>
    {film.scenes.map((shot, index) => {
      const next = film.scenes[index + 1];
      const previous = film.scenes[index - 1];
      const dissolve = dissolveFrames[shot.media_label];
      const photoTail = shot.picture_tail;
      return (
        <Sequence
          key={shot.scene_number}
          from={shot.start_frame}
          durationInFrames={shot.duration_frames}
          name={`${String(shot.scene_number).padStart(2, "0")} · ${shot.title}`}
          premountFor={15}
        >
          {shot.media_type === "video" ? (
            <Video
              src={filmAsset(clipPath(shot))}
              durationInFrames={photoTail?.from_frame ?? shot.duration_frames}
              muted
              objectFit="cover"
              style={{ width: "100%", height: "100%" }}
            />
          ) : (
            <Photograph
              label={shot.media_label}
              duration={shot.duration_frames}
            />
          )}
          {photoTail ? (
            <Sequence from={photoTail.from_frame} name="Temple dance photograph">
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
          {shot.media_label === "V03" ? (
            <SceneCaption
              duration={shot.duration_frames}
              leadIn="A warm welcome to our guests from"
              title="Sadbhavna Vrudhashram"
            />
          ) : null}
          {shot.media_label === "V04" ? (
            <SceneCaption
              duration={shot.duration_frames}
              title="Welcoming Guests with Tilak"
            />
          ) : null}
          {shot.media_label === "V21" ? (
            <SceneCaption
              duration={shot.duration_frames}
              title="Bhakti Songs at the Temple"
            />
          ) : null}
          {shot.media_label === "P069" ? <FilmTitle closing /> : null}
          <PictureFade shot={shot} next={next} />
        </Sequence>
      );
    })}
    <Sound {...sound} />
  </AbsoluteFill>
);
