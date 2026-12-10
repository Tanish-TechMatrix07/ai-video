import {
  AbsoluteFill,
  Easing,
  Interactive,
  interpolate,
  useCurrentFrame,
} from "remotion";

const ivory = "#fff1dc";
const gold = "#e8c492";
const serif = "Georgia, 'Times New Roman', serif";
const smooth = {
  extrapolateLeft: "clamp",
  extrapolateRight: "clamp",
  easing: Easing.bezier(0.24, 0.1, 0.32, 1),
} as const;

export const SceneCaption = ({
  duration,
  title,
  leadIn,
}: {
  duration: number;
  title: string;
  leadIn?: string;
}) => {
  const frame = useCurrentFrame();
  const opacity = interpolate(
    frame,
    [12, 32, duration - 25, duration - 6],
    [0, 1, 1, 0],
    smooth,
  );

  return (
    <AbsoluteFill style={{ opacity, pointerEvents: "none" }}>
      <AbsoluteFill
        style={{
          background:
            "radial-gradient(ellipse at 15% 100%, #160f0bd9 0%, #160f0b83 25%, transparent 57%)",
        }}
      />
      <Interactive.Div
        name={title}
        style={{
          position: "absolute",
          left: 110,
          bottom: 106,
          translate: `0 ${interpolate(frame, [12, 32], [12, 0], smooth)}px`,
          color: ivory,
          textShadow: "0 3px 14px #160f0b",
          fontFamily: serif,
          fontSize: 60,
          lineHeight: 1.15,
        }}
      >
        <div
          style={{ width: 64, height: 2, background: gold, marginBottom: 15 }}
        />
        {leadIn ? (
          <div
            style={{
              color: gold,
              fontFamily: "'Segoe UI', sans-serif",
              fontSize: 23,
              fontWeight: 600,
              letterSpacing: 3,
              marginBottom: 7,
              textTransform: "uppercase",
            }}
          >
            {leadIn}
          </div>
        ) : null}
        {title}
      </Interactive.Div>
    </AbsoluteFill>
  );
};

export const FilmTitle = ({ closing = false }: { closing?: boolean }) => {
  const f = useCurrentFrame();
  if (closing) {
    const first = interpolate(f, [12, 40, 72, 96], [0, 1, 1, 0], smooth);
    const last = interpolate(f, [93, 119, 151, 169], [0, 1, 1, 0], smooth);
    return (
      <AbsoluteFill
        style={{
          justifyContent: "flex-end",
          alignItems: "center",
          paddingBottom: 119,
          color: ivory,
          textAlign: "center",
        }}
      >
        <AbsoluteFill
          style={{
            background:
              "linear-gradient(0deg, #130e0ce3, #1b130e58 27%, transparent 49%)",
          }}
        />
        <Interactive.Div
          name="Closing reflection"
          style={{
            position: "absolute",
            bottom: 124,
            opacity: first,
            fontFamily: serif,
            fontSize: 64,
            lineHeight: 1.13,
            textShadow: "0 4px 24px #000",
          }}
        >
          Some moments pass.
          <br />
          Some memories stay forever.
        </Interactive.Div>
        <Interactive.Div
          name="Closing dedication"
          style={{
            position: "absolute",
            bottom: 148,
            opacity: last,
            color: ivory,
            fontFamily: serif,
            fontSize: 59,
            textShadow: "0 4px 24px #000",
          }}
        >
          Celebrating Love, Family &amp; Togetherness
          <div
            style={{
              height: 2,
              width: 104,
              background: gold,
              margin: "22px auto 0",
              opacity: 0.85,
            }}
          />
        </Interactive.Div>
      </AbsoluteFill>
    );
  }
  return (
    <AbsoluteFill
      style={{ alignItems: "center", color: ivory, textAlign: "center" }}
    >
      <AbsoluteFill
        style={{
          background:
            "linear-gradient(180deg,#160f0bc5 0%,#160f0b7a 16%,transparent 47%)",
        }}
      />
      <Interactive.Div
        name="25-year anniversary milestone"
        style={{
          position: "absolute",
          top: 78,
          opacity: interpolate(f, [8, 36, 135, 157], [0, 1, 1, 0], smooth),
          color: gold,
          fontFamily: "'Segoe UI', sans-serif",
          fontSize: 29,
          fontWeight: 600,
          letterSpacing: 6,
          textTransform: "uppercase",
          textShadow: "0 3px 14px #170e0c",
        }}
      >
        Celebrating 25 Years of Marriage
      </Interactive.Div>
      <Interactive.Div
        name="Opening title"
        style={{
          position: "absolute",
          top: 132,
          width: 1680,
          opacity: interpolate(f, [12, 39, 135, 157], [0, 1, 1, 0], smooth),
          translate: `0 ${interpolate(f, [12, 39], [13, 0], smooth)}px`,
          fontFamily: serif,
          fontWeight: 400,
          fontSize: 96,
          lineHeight: 1.06,
          textShadow: "0 5px 28px #170e0c",
        }}
      >
        A Celebration of Togetherness
      </Interactive.Div>
      <Interactive.Div
        name="Opening subtitle"
        style={{
          position: "absolute",
          top: 264,
          width: 1500,
          opacity: interpolate(f, [30, 55, 134, 156], [0, 1, 1, 0], smooth),
          color: gold,
          fontFamily: serif,
          fontSize: 40,
          fontStyle: "italic",
          textShadow: "0 4px 12px #170e0c",
        }}
      >
        <div
          style={{
            height: 2,
            width: 120,
            background: gold,
            margin: "0 auto 19px",
          }}
        />
        A journey of love, blessings and beautiful memories.
      </Interactive.Div>
    </AbsoluteFill>
  );
};
