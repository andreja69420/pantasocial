import stationsJson from '../stations.json';
import icons from './generated/icons.json';

export const W = 3840;
export const H = 2160;
export const FPS = 60;

export type StationCfg = { name: string; emoji: string; finale?: boolean; icon?: string };
export const config = stationsJson as { title: string; stations: StationCfg[] };

export type Pt = { x: number; y: number };
export type PlacedStation = {
  index: number;
  label: string;
  finale: boolean;
  x: number;
  y: number;
  size: number;
  hole: number;
  tilt: number;
  labelY: number;
  icon: { viewBox: string; inner: string };
  pathLen: number;
};

const ICON = 250;
const FINALE_ICON = 310;
const X_LEFT = 700;
const X_RIGHT = 3140;
const TURN_RIGHT = 3660;
const TURN_LEFT = 180;
const ROW_TOP = 705;
const ROW_BOTTOM = 1745;
const WOBBLE = 45;

const rowCounts = (n: number) => {
  const rows = n <= 4 ? 1 : n <= 6 ? 2 : 3;
  const base = Math.floor(n / rows);
  const extra = n % rows;
  return Array.from({ length: rows }, (_, r) => base + (r < extra ? 1 : 0));
};

const seeded = (i: number) => {
  const s = Math.sin(i * 127.1 + 311.7) * 43758.5453;
  return s - Math.floor(s);
};

type Waypoint = Pt & { station?: number };

const buildWaypoints = (n: number) => {
  const counts = rowCounts(n);
  const maxCols = Math.max(...counts);
  const spacing = maxCols > 1 ? (X_RIGHT - X_LEFT) / (maxCols - 1) : 0;
  const rowYs = counts.map((_, r) =>
    counts.length === 1 ? (ROW_TOP + ROW_BOTTOM) / 2 : ROW_TOP + ((ROW_BOTTOM - ROW_TOP) * r) / (counts.length - 1),
  );
  const pts: Waypoint[] = [];
  const stationPos: Pt[] = [];
  let idx = 0;
  let wob = 1;
  counts.forEach((k, r) => {
    const y = rowYs[r];
    const ltr = r % 2 === 0;
    const offset = ((maxCols - k) * spacing) / 2;
    const xs = Array.from({ length: k }, (_, c) => X_LEFT + offset + c * spacing);
    if (!ltr) xs.reverse();
    if (r === 0) pts.push({ x: 240, y: y + 10 }, { x: (240 + xs[0]) / 2, y: y + WOBBLE * 0.6 });
    xs.forEach((x, c) => {
      if (c > 0) {
        pts.push({ x: (xs[c - 1] + x) / 2, y: y + WOBBLE * wob });
        wob *= -1;
      }
      pts.push({ x, y, station: idx });
      stationPos[idx] = { x, y };
      idx++;
    });
    if (r < counts.length - 1) {
      const ny = rowYs[r + 1];
      const tx = ltr ? TURN_RIGHT : TURN_LEFT;
      const back = ltr ? -110 : 110;
      pts.push({ x: tx + back, y: y + 45 }, { x: tx, y: (y + ny) / 2 }, { x: tx + back, y: ny - 45 });
      const nk = counts[r + 1];
      const noff = ((maxCols - nk) * spacing) / 2;
      const firstNext = ltr ? X_RIGHT - noff : X_LEFT + noff;
      pts.push({ x: (tx + back + firstNext) / 2, y: ny + WOBBLE * 0.5 });
    }
  });
  return { pts, stationPos };
};

const catmullRom = (pts: Pt[]) => {
  const segs: [Pt, Pt, Pt, Pt][] = [];
  for (let i = 0; i < pts.length - 1; i++) {
    const p0 = pts[Math.max(0, i - 1)];
    const p1 = pts[i];
    const p2 = pts[i + 1];
    const p3 = pts[Math.min(pts.length - 1, i + 2)];
    segs.push([
      p1,
      { x: p1.x + (p2.x - p0.x) / 6, y: p1.y + (p2.y - p0.y) / 6 },
      { x: p2.x - (p3.x - p1.x) / 6, y: p2.y - (p3.y - p1.y) / 6 },
      p2,
    ]);
  }
  return segs;
};

const bez = (s: [Pt, Pt, Pt, Pt], t: number): Pt => {
  const u = 1 - t;
  const a = u * u * u, b = 3 * u * u * t, c = 3 * u * t * t, d = t * t * t;
  return { x: a * s[0].x + b * s[1].x + c * s[2].x + d * s[3].x, y: a * s[0].y + b * s[1].y + c * s[2].y + d * s[3].y };
};

const segLength = (s: [Pt, Pt, Pt, Pt]) => {
  let len = 0;
  let prev = s[0];
  for (let i = 1; i <= 80; i++) {
    const p = bez(s, i / 80);
    len += Math.hypot(p.x - prev.x, p.y - prev.y);
    prev = p;
  }
  return len;
};

const build = () => {
  const n = config.stations.length;
  const { pts, stationPos } = buildWaypoints(n);
  const segs = catmullRom(pts);
  const f = (v: number) => v.toFixed(1);
  const d =
    `M${f(segs[0][0].x)} ${f(segs[0][0].y)}` +
    segs.map((s) => ` C${f(s[1].x)} ${f(s[1].y)} ${f(s[2].x)} ${f(s[2].y)} ${f(s[3].x)} ${f(s[3].y)}`).join('');
  const cum: number[] = [0];
  segs.forEach((s, i) => cum.push(cum[i] + segLength(s)));
  const total = cum[cum.length - 1];
  const iconMap = icons as Record<string, { viewBox: string; inner: string }>;

  const stations: PlacedStation[] = config.stations.map((s, i) => {
    const finale = !!s.finale;
    const size = finale ? FINALE_ICON : ICON;
    const wpIndex = pts.findIndex((p) => p.station === i);
    return {
      index: i,
      label: `${i + 1}. ${s.name}`,
      finale,
      x: stationPos[i].x,
      y: stationPos[i].y,
      size,
      hole: size * 0.62,
      tilt: (seeded(i + 3) - 0.5) * 9,
      labelY: size / 2 + (finale ? 112 : 98),
      icon: iconMap[String(i)],
      pathLen: cum[wpIndex],
    };
  });
  return { d, total, start: pts[0], stations };
};

export const MAP = build();
