import { Easing, interpolate, random } from 'remotion';
import { H, MAP, W } from './layout';
import { SceneState, StationState } from './MapScene';
import { stationEllipse } from './ellipse';

const clamp = { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' } as const;
const titleLength = (t: string) => [...t].filter((c) => c !== ' ').length;

export const INTRO = {
  duration: 240,
  pathStart: 36,
  pathEnd: 204,
};
export const CHAPTER_DURATION = 150;
const CHAPTER_ZOOM = 1.9;
// How far past the map edge the camera may look; the paper is drawn larger
// than the frame, so this stays on paper.
const OVERSCAN = 90;

const jitterAt = (frame: number, zoom: number) => {
  const step = Math.floor(frame / 3);
  return {
    x: ((random(`jx${step}`) - 0.5) * 3.2) / zoom,
    y: ((random(`jy${step}`) - 0.5) * 3.2) / zoom,
    r: (random(`jr${step}`) - 0.5) * 0.05,
  };
};

const popScale = (f: number, start: number) => {
  if (f <= start) return 0;
  if (f <= start + 9) return interpolate(f, [start, start + 9], [0, 1.1], { ...clamp, easing: Easing.out(Easing.cubic) });
  return interpolate(f, [start + 9, start + 17], [1.1, 1], { ...clamp, easing: Easing.inOut(Easing.quad) });
};

const settledStation = (): StationState => ({
  scale: 1, labelOpacity: 1, labelDy: 0, opacity: 1, cross: 0, circle: 0, burst: 1,
});

export const introState = (frame: number, title: string): SceneState => {
  const { pathStart, pathEnd, duration } = INTRO;
  const span = pathEnd - pathStart;
  const stations = MAP.stations.map((s) => {
    const arrive = pathStart + (span * Math.max(0, s.pathLen - s.hole)) / MAP.total;
    const labelP = interpolate(frame, [arrive + 5, arrive + 17], [0, 1], { ...clamp, easing: Easing.out(Easing.cubic) });
    return {
      scale: popScale(frame, arrive),
      labelOpacity: labelP,
      labelDy: (1 - labelP) * 34,
      opacity: 1,
      cross: 0,
      circle: 0,
      burst: interpolate(frame, [arrive + 4, arrive + 14, arrive + 22], [0, 1.12, 1], clamp),
    };
  });
  const zoom = interpolate(frame, [0, duration - 1], [1, 1.05], { ...clamp, easing: Easing.bezier(0.33, 0, 0.67, 1) });
  return {
    camera: { cx: W / 2, cy: H / 2, zoom },
    jitter: jitterAt(frame, zoom),
    paperOpacity: interpolate(frame, [0, 18], [0, 1], { ...clamp, easing: Easing.out(Easing.quad) }),
    title: interpolate(frame, [6, 36], [0, titleLength(title) + 3], clamp),
    flourish: interpolate(frame, [26, 52], [0, 1], { ...clamp, easing: Easing.inOut(Easing.cubic) }),
    decor: interpolate(frame, [10, 40], [0, 1], clamp),
    path: interpolate(frame, [pathStart, pathEnd], [0, 1], clamp),
    pathSplit: 1,
    futureOpacity: 1,
    burstRotation: frame * 0.12,
    stations,
  };
};

export const stillState = (): SceneState => ({
  camera: { cx: W / 2, cy: H / 2, zoom: 1 },
  jitter: { x: 0, y: 0, r: 0 },
  paperOpacity: 1,
  title: 999,
  flourish: 1,
  decor: 1,
  path: 1,
  pathSplit: 1,
  futureOpacity: 1,
  burstRotation: 0,
  stations: MAP.stations.map(settledStation),
});

const chapterTarget = (n: number) => {
  const e = stationEllipse(n);
  const zoom = Math.min(CHAPTER_ZOOM, (W * 0.84) / (2 * e.rx), (H * 0.84) / (2 * e.ry));
  const hw = W / (2 * zoom);
  const hh = H / (2 * zoom);
  return {
    zoom,
    cx: Math.min(W + OVERSCAN - hw, Math.max(hw - OVERSCAN, e.cx)),
    cy: Math.min(H + OVERSCAN - hh, Math.max(hh - OVERSCAN, e.cy)),
  };
};

export const chapterState = (frame: number, n: number): SceneState => {
  const t = interpolate(frame, [16, 98], [0, 1], { ...clamp, easing: Easing.bezier(0.65, 0, 0.35, 1) });
  const target = chapterTarget(n);
  // Zoom in log space and move the centre in step with 1/zoom so the motion
  // reads as one continuous push towards the station instead of pan-then-zoom.
  const z = Math.exp(Math.log(target.zoom) * t);
  const k = target.zoom > 1 ? (1 - 1 / z) / (1 - 1 / target.zoom) : t;
  const drift = interpolate(frame, [98, CHAPTER_DURATION - 1], [1, 1.035], clamp);
  const zoom = z * drift;
  const dim = interpolate(frame, [8, 34], [1, 0.3], { ...clamp, easing: Easing.inOut(Easing.quad) });
  const stations = MAP.stations.map((_, i) => {
    const st = settledStation();
    if (i !== n) st.opacity = dim;
    if (i < n - 1) st.cross = 1;
    if (i === n - 1) st.cross = interpolate(frame, [12, 44], [0, 1], { ...clamp, easing: Easing.inOut(Easing.quad) });
    if (i === n) {
      st.circle = interpolate(frame, [80, 118], [0, 1], { ...clamp, easing: Easing.inOut(Easing.cubic) });
      st.scale = interpolate(frame, [112, 121, 134], [1, 1.08, 1], clamp);
    }
    return st;
  });
  return {
    camera: { cx: W / 2 + (target.cx - W / 2) * k, cy: H / 2 + (target.cy - H / 2) * k, zoom },
    jitter: jitterAt(frame, zoom),
    paperOpacity: 1,
    title: 999,
    flourish: 1,
    decor: 1,
    path: 1,
    pathSplit: MAP.stations[n].pathLen / MAP.total,
    futureOpacity: dim,
    burstRotation: frame * 0.12,
    stations,
  };
};
