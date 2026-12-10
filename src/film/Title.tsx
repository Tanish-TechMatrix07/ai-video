import {
  AbsoluteFill,
  Easing,
  Interactive,
  interpolate,
  useCurrentFrame,
} from "remotion";

const ivory = "#fff5e4";
const silver = "#d3dce1";
const serif = "'Baskerville Old Face', Georgia, serif";
const sans = "'Segoe UI', sans-serif";
const ease = {
  extrapolateLeft: "clamp",
  extrapolateRight: "clamp",
  easing: Easing.bezier(0.22, 0.69, 0.24, 1),
} as const;

export const SceneCaption = ({
  duration,
  title,
  leadIn,
  placement = "bottom-left",
}: {
  duration: number;
  title: string;
  leadIn?: string;
  placement?: "top-left" | "bottom-left";
}) => {
  const frame = useCurrentFrame();
  const atTop = placement === "top-left";
  const opacity = interpolate(
    frame,
    [duration * 0.08, duration * 0.28, duration * 0.76, duration * 0.97],
    [0, 1, 1, 0],
    ease,
  );
  const lift = interpolate(
    frame,
    [duration * 0.08, duration * 0.28],
    [13, 0],
    ease,
  );
  return (
    <AbsoluteFill style={{ opacity, pointerEvents: "none" }}>
      <AbsoluteFill
        style={{
          background: atTop
            ? "radial-gradient(ellipse at 10% 0%, #14191be6 0%, #14191b8a 19%, transparent 54%)"
            : "radial-gradient(ellipse at 10% 100%, #111618e8 0%, #11161885 24%, transparent 58%)",
        }}
      />
      <Interactive.Div
        name={title}
        style={{
          position: "absolute",
          left: 124,
          top: atTop ? 82 : undefined,
          bottom: atTop ? undefined : 100,
          color: ivory,
          translate: "0 " + lift + "px",
          textShadow: "0 2px 12px #101315",
          display: "flex",
          alignItems: "center",
          gap: 23,
        }}
      >
        <div
          style={{
            width: 2,
            height: leadIn ? 79 : 53,
            background: silver,
            opacity: 0.96,
          }}
        />
        <div style={{ lineHeight: 1.1 }}>
          {leadIn && (
            <div
              style={{
                fontFamily: sans,
                fontSize: 21,
                fontWeight: 600,
                color: silver,
                textTransform: "uppercase",
                letterSpacing: 3.6,
                marginBottom: 6,
              }}
            >
              {leadIn}
            </div>
          )}
          <div style={{ fontFamily: serif, fontSize: 64 }}>{title}</div>
        </div>
      </Interactive.Div>
    </AbsoluteFill>
  );
};

export const FilmTitle = ({ closing = false }: { closing?: boolean }) => {
  const f = useCurrentFrame();
  if (closing) {
    const reflection = interpolate(f, [13, 38, 73, 99], [0, 1, 1, 0], ease);
    const dedication = interpolate(f, [94, 119, 151, 169], [0, 1, 1, 0], ease);
    return (
      <AbsoluteFill style={{ color: ivory, textAlign: "center" }}>
        <AbsoluteFill
          style={{
            background:
              "linear-gradient(0deg,#101416ee,#1014167f 23%,transparent 46%)",
          }}
        />
        <Interactive.Div
          name="Closing reflection"
          style={{
            position: "absolute",
            bottom: 124,
            left: 180,
            right: 180,
            opacity: reflection,
            translate: "0 " + interpolate(f, [13, 38], [12, 0], ease) + "px",
            fontFamily: serif,
            fontSize: 69,
            lineHeight: 1.06,
            textShadow: "0 3px 18px #0d1113",
          }}
        >
          Some moments pass.
          <br />
          Some memories stay forever.
        </Interactive.Div>
        <Interactive.Div
          name="Silver jubilee dedication"
          style={{
            position: "absolute",
            bottom: 119,
            left: 140,
            right: 140,
            opacity: dedication,
            fontFamily: serif,
            fontSize: 68,
            lineHeight: 1.08,
            textShadow: "0 3px 18px #0d1113",
          }}
        >
          <div
            style={{
              width: 87,
              height: 2,
              margin: "0 auto 19px",
              background: silver,
            }}
          />
          25 Years of Love, Blessings &amp; Togetherness
        </Interactive.Div>
      </AbsoluteFill>
    );
  }

  const rise = interpolate(f, [8, 37], [66, 0], ease);
  const reveal = interpolate(f, [8, 37], [100, 0], ease);
  const opening = interpolate(f, [0, 14, 124, 143], [0, 1, 1, 0], ease);
  const details = interpolate(f, [27, 53, 124, 143], [0, 1, 1, 0], ease);
  const rule = interpolate(f, [16, 48], [0, 122], ease);
  return (
    <AbsoluteFill style={{ color: ivory, textAlign: "center" }}>
      <AbsoluteFill
        style={{
          background:
            "linear-gradient(180deg,#101619de 0%,#101619a2 23%,transparent 51%)",
        }}
      />
      <Interactive.Div
        name="25 Years Together"
        style={{
          position: "absolute",
          top: 97,
          left: 110,
          right: 110,
          opacity: opening,
          fontFamily: serif,
          fontSize: 140,
          lineHeight: 1.05,
          letterSpacing: 2.2,
          clipPath: "inset(0 0 " + reveal + "% 0)",
          textShadow: "0 5px 24px #101619",
        }}
      >
        <div style={{ translate: "0 " + rise + "px" }}>25 YEARS TOGETHER</div>
      </Interactive.Div>
      <Interactive.Div
        name="Silver jubilee and couple names"
        style={{
          position: "absolute",
          top: 255,
          left: 130,
          right: 130,
          opacity: details,
          textShadow: "0 3px 12px #101619",
        }}
      >
        <div
          style={{
            height: 2,
            width: rule,
            background: silver,
            margin: "0 auto 14px",
          }}
        />
        <div
          style={{
            fontFamily: sans,
            fontSize: 26,
            letterSpacing: 5,
            color: silver,
            fontWeight: 500,
            textTransform: "uppercase",
          }}
        >
          A Silver Jubilee Celebration
        </div>
        <div style={{ fontFamily: serif, fontSize: 55, marginTop: 8 }}>
          Nehal &amp; Vimal Kagathara
        </div>
      </Interactive.Div>
    </AbsoluteFill>
  );
};
