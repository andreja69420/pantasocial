import { LABEL_FONT_CSS, measureText } from './fonts';
import { MAP } from './layout';

export type Ellipse = { cx: number; cy: number; rx: number; ry: number };

const cache = new Map<number, Ellipse>();

// Tightest ellipse around the icon box and the (usually much wider) label box,
// so the hand-drawn circle never cuts through the text.
export const stationEllipse = (i: number): Ellipse => {
  const hit = cache.get(i);
  if (hit) return hit;
  const s = MAP.stations[i];
  const m = 34;
  const iconHalf = s.finale ? s.size * 0.62 : s.size / 2;
  const labelHalf = measureText(s.label, LABEL_FONT_CSS(s.finale)) / 2 + 8;
  const pts: [number, number][] = [
    [iconHalf + m, s.y - iconHalf - m],
    [iconHalf + m, s.y + s.size / 2],
    [labelHalf + m, s.y + s.labelY - 74 - m * 0.5],
    [labelHalf + m, s.y + s.labelY + 24 + m],
  ];
  const maxPx = Math.max(...pts.map((p) => p[0]));
  const top = pts[0][1];
  const bottom = pts[3][1];
  let best: Ellipse = { cx: s.x, cy: (top + bottom) / 2, rx: maxPx * 1.5, ry: (bottom - top) };
  let bestArea = Infinity;
  for (let cy = top; cy <= bottom; cy += 4) {
    for (let rx = maxPx * 1.02; rx <= maxPx * 2.2; rx += 4) {
      let ry = 0;
      for (const [px, py] of pts) ry = Math.max(ry, Math.abs(py - cy) / Math.sqrt(1 - (px / rx) ** 2));
      const area = rx * ry;
      if (area < bestArea) {
        bestArea = area;
        best = { cx: s.x, cy, rx, ry };
      }
    }
  }
  cache.set(i, best);
  return best;
};
