import { useId, type ReactNode } from "react";
import { AbsoluteFill } from "remotion";
import samples from "../../analysis/silver-jubilee-color.json";

const grades: Record<string, (typeof samples)[keyof typeof samples]> = samples;
const stops = [0, 0.2, 0.4, 0.6, 0.8, 1];

export const ColorGrade = ({
  look,
  children,
}: {
  look: string;
  children: ReactNode;
}) => {
  const id = useId();
  const grade = grades[look];
  const curve = (gain: number) =>
    stops
      .map((x) => {
        const value = (x - 0.42) * grade.contrast + 0.42;
        const lift = (grade.exposure - 1) * (1 - (2 * x - 1) ** 2);
        const shoulder =
          grade.highlight_rolloff * (Math.max(0, x - 0.68) / 0.32) ** 2;
        return Math.min(1, Math.max(0, value * gain + lift - shoulder)).toFixed(
          4,
        );
      })
      .join(" ");
  return (
    <AbsoluteFill style={{ overflow: "hidden" }}>
      <svg width={0} height={0} style={{ position: "absolute" }} aria-hidden>
        <defs>
          <filter id={id} colorInterpolationFilters="sRGB">
            <feComponentTransfer>
              <feFuncR type="table" tableValues={curve(grade.rgb[0])} />
              <feFuncG type="table" tableValues={curve(grade.rgb[1])} />
              <feFuncB type="table" tableValues={curve(grade.rgb[2])} />
            </feComponentTransfer>
          </filter>
        </defs>
      </svg>
      <AbsoluteFill style={{ filter: 'url("#' + id + '")' }}>
        {children}
      </AbsoluteFill>
    </AbsoluteFill>
  );
};
