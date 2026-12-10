import {
  AbsoluteFill,
  Img,
  Easing,
  interpolate,
  useCurrentFrame,
} from "remotion";
import { photoDirection } from "./photo-direction";
import { ColorGrade } from "./ColorGrade";
import { filmAsset, photoPath } from "./timeline";

const ease = Easing.bezier(0.25, 0.04, 0.38, 1);
const paper = "#f5f0e6";
const silver = "#b1b6b8";

const PhotoLayout = ({
  label,
  duration,
}: {
  label: string;
  duration: number;
}) => {
  const frame = useCurrentFrame();
  const d = photoDirection[label];
  const progress = interpolate(frame, [0, duration - 1], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
    easing: ease,
  });
  const [scale, focus, drift] = d.from.map(
    (v, i) => v + (d.to[i] - v) * progress,
  );
  const path = filmAsset(photoPath(label));
  const direction = d.brightness ?? 1;
  const correction =
    "brightness(" + direction + ") saturate(" + (d.saturation ?? 1) + ")";
  if (d.collageWith) {
    const leftLead = label === "P132";
    const slide = interpolate(frame, [0, 22], [25, 0], {
      extrapolateLeft: "clamp",
      extrapolateRight: "clamp",
      easing: ease,
    });
    const primary = {
      left: leftLead ? 100 : 756,
      top: leftLead ? 136 : 122,
      width: 1054,
      height: 703,
    };
    const secondary = {
      left: leftLead ? 1208 : 100,
      top: leftLead ? 410 : 352,
      width: 612,
      height: 408,
    };
    return (
      <AbsoluteFill style={{ background: paper, overflow: "hidden" }}>
        <div
          style={{
            position: "absolute",
            ...secondary,
            translate: -(slide * 0.58) + "px 0",
            overflow: "hidden",
          }}
        >
          <Img
            src={filmAsset(photoPath(d.collageWith))}
            style={{
              width: "100%",
              height: "100%",
              objectFit: "contain",
              display: "block",
            }}
          />
        </div>
        <div
          style={{
            position: "absolute",
            ...primary,
            translate: slide + "px 0",
            overflow: "hidden",
          }}
        >
          <Img
            src={path}
            style={{
              width: "100%",
              height: "100%",
              objectFit: "contain",
              display: "block",
              scale,
              transformOrigin: "50% " + focus * 100 + "%",
              filter: correction,
            }}
          />
        </div>
        <div
          style={{
            position: "absolute",
            left: leftLead ? 1168 : 733,
            top: 244,
            width: 1,
            height: 565,
            background: silver,
            opacity: 0.75,
          }}
        />
      </AbsoluteFill>
    );
  }
  const inset = d.mat;
  const wideInset = label === "P120" || label === "P128";
  return (
    <AbsoluteFill
      style={{
        background: inset ? paper : "#1c2022",
        overflow: "hidden",
        justifyContent: "center",
        alignItems: "center",
      }}
    >
      <div
        style={{
          position: "relative",
          width: inset ? (wideInset ? 1512 : 1560) : 1920,
          height: inset ? (wideInset ? 1008 : 1040) : 1080,
          overflow: "hidden",
        }}
      >
        <Img
          src={path}
          style={{
            width: "100%",
            height: "100%",
            display: "block",
            objectFit: inset ? "contain" : "cover",
            objectPosition: "50% " + focus * 100 + "%",
            transformOrigin: "50% " + focus * 100 + "%",
            translate: drift + "px 0",
            scale,
            filter: correction,
          }}
        />
      </div>
    </AbsoluteFill>
  );
};

export const Photograph = ({
  label,
  duration,
}: {
  label: string;
  duration: number;
}) => (
  <ColorGrade look={label}>
    <PhotoLayout label={label} duration={duration} />
  </ColorGrade>
);
