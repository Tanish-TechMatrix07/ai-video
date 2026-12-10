import {
  AbsoluteFill,
  Img,
  Easing,
  interpolate,
  useCurrentFrame,
} from "remotion";
import { photoDirection } from "./photo-direction";
import { filmAsset, photoPath } from "./timeline";

const easing = Easing.bezier(0.25, 0.04, 0.38, 1);
const warmMat = "#17120f";

export const Photograph = ({
  label,
  duration,
}: {
  label: string;
  duration: number;
}) => {
  const frame = useCurrentFrame();
  const d = photoDirection[label];
  const p = interpolate(frame, [0, duration - 1], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
    easing,
  });
  const [scale, focus, drift] = d.from.map(
    (value, index) => value + (d.to[index] - value) * p,
  );
  const path = filmAsset(photoPath(label));
  const correction = `brightness(${d.brightness ?? 1}) saturate(${d.saturation ?? 1})`;
  if (d.collageWith) {
    return (
      <AbsoluteFill
        style={{
          background:
            "radial-gradient(ellipse at 64% 37%, #483329, #1b1512 76%)",
        }}
      >
        <div
          style={{
            position: "absolute",
            left: 122,
            top: 207,
            width: 630,
            height: 470,
            padding: 9,
            background: "#c6a781",
            boxShadow: "0 35px 65px #0a0608a0",
            translate: `${5 - 9 * p}px ${9 - 9 * p}px`,
            rotate: "-2.5deg",
          }}
        >
          <Img
            src={filmAsset(photoPath(d.collageWith))}
            style={{
              width: "100%",
              height: "100%",
              objectFit: "contain",
              background: "#181310",
              display: "block",
            }}
          />
        </div>
        <div
          style={{
            position: "absolute",
            left: 679,
            top: 155,
            width: 1122,
            height: 759,
            padding: 9,
            background: "#eee0cc",
            boxShadow: "0 40px 95px #0a0608aa",
            translate: `${8 - 8 * p}px ${12 - 12 * p}px`,
            rotate: "1.2deg",
          }}
        >
          <div
            style={{
              width: "100%",
              height: "100%",
              overflow: "hidden",
              background: warmMat,
            }}
          >
            <Img
              src={path}
              style={{
                width: "100%",
                height: "100%",
                display: "block",
                objectFit: "contain",
                scale,
                filter: correction,
              }}
            />
          </div>
        </div>
      </AbsoluteFill>
    );
  }
  const card = d.mat;
  return (
    <AbsoluteFill
      style={{
        overflow: "hidden",
        background: card
          ? "radial-gradient(ellipse at 50% 32%, #49372b, #201915 75%)"
          : warmMat,
        justifyContent: "center",
        alignItems: "center",
      }}
    >
      <div
        style={{
          position: "relative",
          width: card ? 1455 : 1920,
          height: card ? 972 : 1080,
          overflow: "hidden",
          background: card ? "#231b16" : warmMat,
          outline: card ? "1px solid #c9ad815f" : undefined,
          boxShadow: card ? "0 18px 66px #06040494" : undefined,
        }}
      >
        <Img
          src={path}
          style={{
            width: "100%",
            height: "100%",
            display: "block",
            objectFit: card ? "contain" : "cover",
            objectPosition: `50% ${focus * 100}%`,
            transformOrigin: `50% ${focus * 100}%`,
            translate: `${drift}px 0`,
            scale,
            filter: correction,
          }}
        />
      </div>
    </AbsoluteFill>
  );
};
