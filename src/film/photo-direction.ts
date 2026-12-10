type View = [scale: number, verticalFocus: number, horizontalDrift: number];

export type Framing = {
  from: View;
  to: View;
  mat?: boolean;
  collageWith?: string;
  brightness?: number;
  saturation?: number;
};

// Focus is measured top to bottom. Drift is in composition pixels.
export const photoDirection: Record<string, Framing> = {
  P068: { from: [1, 0.4, 0], to: [1.033, 0.47, 0], brightness: 1.015 },
  P035: {
    from: [1, 0.5, 0],
    to: [1.018, 0.53, -6],
    mat: true,
    brightness: 1.022,
    saturation: 0.96,
  },
  P048: {
    from: [1.014, 0.32, 0],
    to: [1, 0.32, 0],
    mat: true,
    brightness: 1.015,
  },
  P055: { from: [1, 0.26, 0], to: [1.02, 0.24, 0], mat: true },
  P064: { from: [1, 0.41, 0], to: [1.01, 0.38, 0], mat: true },
  P070: { from: [1.006, 0.25, 0], to: [1.034, 0.23, 3], brightness: 1.015 },
  P097: {
    from: [1, 0.33, 0],
    to: [1.035, 0.28, -12],
    brightness: 1.025,
    saturation: 0.96,
  },
  P101: { from: [1.03, 0.31, 9], to: [1.014, 0.32, -5], saturation: 0.96 },
  P114: { from: [1.012, 0.4, 0], to: [1.032, 0.37, 2], brightness: 1.022 },
  P117: { from: [1.047, 0.39, 21], to: [1.015, 0.33, -4], brightness: 1.015 },
  P120: {
    from: [1, 0.5, 0],
    to: [1.009, 0.53, 0],
    mat: true,
    brightness: 1.016,
  },
  P121: { from: [1.04, 0.54, -12], to: [1.014, 0.47, 2], brightness: 1.025 },
  P123: {
    from: [1.015, 0.39, -8],
    to: [1.035, 0.49, 10],
    brightness: 1.027,
    saturation: 0.95,
  },
  P125: {
    from: [1, 0.36, 0],
    to: [1.026, 0.39, 0],
    collageWith: "P123",
    brightness: 1.045,
  },
  P128: {
    from: [1, 0.52, 0],
    to: [1.028, 0.56, 0],
    mat: true,
    brightness: 1.019,
  },
  P129: {
    from: [1.034, 0.34, 16],
    to: [1.014, 0.39, 0],
    brightness: 1.026,
    saturation: 0.96,
  },
  P132: {
    from: [1, 0.33, 0],
    to: [1.03, 0.36, 0],
    collageWith: "P129",
    brightness: 1.028,
  },
  P133: {
    from: [1, 0.62, 0],
    to: [1.022, 0.69, 0],
    mat: true,
    brightness: 1.04,
  },
  P150: { from: [1.014, 0.51, -7], to: [1.031, 0.57, 8], brightness: 1.018 },
  P174: {
    from: [1.04, 0.49, 24],
    to: [1.022, 0.51, -8],
    brightness: 1.012,
    saturation: 0.94,
  },
  P176: {
    from: [1, 0.43, 0],
    to: [1.016, 0.46, 0],
    mat: true,
    brightness: 1.032,
  },
  P179: { from: [1.005, 0.29, 0], to: [1.025, 0.3, -5], brightness: 1.015 },
  P069: {
    from: [1, 0.25, 0],
    to: [1.032, 0.28, 0],
    brightness: 1.024,
    saturation: 0.98,
  },
};
