import React, { useMemo } from 'react';
import { AbsoluteFill } from 'remotion';
import { H, MAP, PlacedStation, W, config } from './layout';
import { Paper, PaperDefs } from './Paper';
import { LABEL_FONT, TITLE_FONT, labelSize, measureText } from './fonts';
import { stationEllipse } from './ellipse';

export const INK = '#1b140c';
export const RED_INK = '#b0231b';

export type StationState = {
  scale: number;
  labelOpacity: number;
  labelDy: number;
  opacity: number;
  cross: number;
  circle: number;
  burst: number;
};

export type SceneState = {
  camera: { cx: number; cy: number; zoom: number };
  jitter: { x: number; y: number; r: number };
  paperOpacity: number;
  title: number;
  flourish: number;
  decor: number;
  path: number;
  pathSplit: number;
  futureOpacity: number;
  burstRotation: number;
  stations: StationState[];
};

const TITLE_SIZE = 250;
const TITLE_BASELINE = 335;

const clamp01 = (v: number) => Math.max(0, Math.min(1, v));

const Defs: React.FC = () => (
  <defs>
    <PaperDefs />
    <filter id="ink" x="-5%" y="-15%" width="110%" height="130%" colorInterpolationFilters="sRGB">
      <feTurbulence type="fractalNoise" baseFrequency="0.045" numOctaves="2" seed="4" result="t" />
      <feDisplacementMap in="SourceGraphic" in2="t" scale="6" xChannelSelector="R" yChannelSelector="G" result="d" />
      <feTurbulence type="fractalNoise" baseFrequency="0.75" numOctaves="1" seed="9" result="n" />
      <feColorMatrix in="n" type="matrix" values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  -2.6 0 0 0 2.25" result="na" />
      <feComposite in="d" in2="na" operator="in" />
    </filter>
    <filter id="print" x="-20%" y="-20%" width="140%" height="140%" colorInterpolationFilters="sRGB">
      <feColorMatrix in="SourceGraphic" type="saturate" values="0" result="gray" />
      <feComponentTransfer in="gray" result="contrast">
        <feFuncR type="linear" slope="1.3" intercept="-0.06" />
        <feFuncG type="linear" slope="1.3" intercept="-0.06" />
        <feFuncB type="linear" slope="1.3" intercept="-0.06" />
      </feComponentTransfer>
      <feTurbulence type="fractalNoise" baseFrequency="0.6" numOctaves="2" seed="11" result="noise" />
      <feColorMatrix in="noise" type="matrix" values="0 0 0 0 1  0 0 0 0 1  0 0 0 0 1  3.4 0 0 0 -1.95" result="specks" />
      <feComposite in="specks" in2="contrast" operator="atop" result="speckled" />
      <feMorphology in="SourceAlpha" operator="dilate" radius="5" result="dil" />
      <feFlood floodColor={INK} result="inkFlood" />
      <feComposite in="inkFlood" in2="dil" operator="in" result="outline" />
      <feMerge result="merged">
        <feMergeNode in="outline" />
        <feMergeNode in="speckled" />
      </feMerge>
      <feTurbulence type="fractalNoise" baseFrequency="0.04" numOctaves="2" seed="17" result="t" />
      <feDisplacementMap in="merged" in2="t" scale="7" xChannelSelector="R" yChannelSelector="G" />
    </filter>
  </defs>
);

const dashRange = (from: number, to: number, total: number) =>
  `0 ${from.toFixed(2)} ${Math.max(0, to - from).toFixed(2)} ${(total * 3).toFixed(0)}`;

const PathMask: React.FC<{ id: string; from: number; to: number }> = ({ id, from, to }) => (
  <mask id={id} maskUnits="userSpaceOnUse" x={-300} y={-300} width={W + 600} height={H + 600}>
    <path
      d={MAP.d}
      fill="none"
      stroke="#fff"
      strokeWidth={110}
      pathLength={MAP.total}
      strokeDasharray={dashRange(from, to, MAP.total)}
    />
    {MAP.stations.map((s) => (
      <circle key={s.index} cx={s.x} cy={s.y} r={s.hole} fill="#000" />
    ))}
  </mask>
);

const DashedPath: React.FC<{ state: SceneState }> = ({ state }) => {
  const reveal = state.path * MAP.total;
  const split = Math.min(reveal, state.pathSplit * MAP.total);
  const dashed = (
    <path d={MAP.d} fill="none" stroke={INK} strokeWidth={22} strokeDasharray="40 54" strokeLinecap="round" />
  );
  const start = MAP.stations.length ? { x: 240, y: MAP.stations[0].y + 10 } : null;
  return (
    <g filter="url(#ink)">
      <defs>
        <PathMask id="pm-a" from={0} to={split} />
        <PathMask id="pm-b" from={split} to={reveal} />
      </defs>
      {split > 0 && <g mask="url(#pm-a)">{dashed}</g>}
      {reveal > split && (
        <g mask="url(#pm-b)" opacity={state.futureOpacity}>
          {dashed}
        </g>
      )}
      {start && state.path > 0 && <circle cx={start.x} cy={start.y} r={24} fill={INK} />}
    </g>
  );
};

const Title: React.FC<{ progress: number; flourish: number }> = ({ progress, flourish }) => {
  const font = `400 ${TITLE_SIZE}px "New Rocker"`;
  const text = config.title;
  const layout = useMemo(() => {
    const total = measureText(text, font);
    const x0 = W / 2 - total / 2;
    const chars = [...text];
    let prefix = '';
    const letters = chars.map((ch) => {
      const x = x0 + measureText(prefix, font);
      prefix += ch;
      const w = measureText(ch, font);
      return { ch, x, w };
    });
    return { total, x0, letters };
  }, [text, font]);

  const swash = useMemo(() => {
    const half = Math.min(layout.total * 0.46, 1500);
    const x1 = W / 2 - half;
    const x2 = W / 2 + half;
    const y = TITLE_BASELINE + 104;
    const n = 80;
    const top: string[] = [];
    const bottom: string[] = [];
    for (let i = 0; i <= n; i++) {
      const t = i / n;
      const x = x1 + (x2 - x1) * t;
      const cy = y + Math.sin(t * Math.PI * 2) * 7 - Math.sin(t * Math.PI) * 10;
      const w = 9.5 * Math.pow(Math.sin(t * Math.PI), 0.8) + 0.8;
      top.push(`${x.toFixed(1)} ${(cy - w).toFixed(1)}`);
      bottom.unshift(`${x.toFixed(1)} ${(cy + w).toFixed(1)}`);
    }
    return { d: `M${top.join(' L')} L${bottom.join(' L')} Z`, x1, x2, y };
  }, [layout.total]);

  let visibleIdx = 0;
  return (
    <g filter="url(#ink)">
      {layout.letters.map((l, i) => {
        if (l.ch === ' ') return null;
        const p = clamp01((progress - visibleIdx++) / 3);
        if (p <= 0) return null;
        const e = 1 - Math.pow(1 - p, 3);
        const s = 1.45 - 0.45 * e;
        const cx = l.x + l.w / 2;
        const cy = TITLE_BASELINE - TITLE_SIZE * 0.3;
        const rot = (1 - e) * (i % 2 ? -10 : 8);
        return (
          <text
            key={i}
            x={l.x}
            y={TITLE_BASELINE}
            fontFamily={TITLE_FONT}
            fontSize={TITLE_SIZE}
            fill={INK}
            opacity={Math.min(1, p * 2.2)}
            transform={`translate(${cx} ${cy}) rotate(${rot}) scale(${s}) translate(${-cx} ${-cy})`}
          >
            {l.ch}
          </text>
        );
      })}
      {flourish > 0 && (
        <g>
          <clipPath id="swashClip">
            <rect x={swash.x1 - 40} y={swash.y - 80} width={(swash.x2 - swash.x1 + 80) * flourish} height={160} />
          </clipPath>
          <g clipPath="url(#swashClip)">
            <path d={swash.d} fill={INK} />
            <circle cx={swash.x1 - 26} cy={swash.y + 2} r={10} fill={INK} />
            <circle cx={swash.x2 + 26} cy={swash.y - 2} r={10} fill={INK} />
          </g>
        </g>
      )}
    </g>
  );
};

const burstPath = (rOuter: number, rInner: number, points: number) => {
  const pts: string[] = [];
  for (let i = 0; i < points * 2; i++) {
    const r = i % 2 === 0 ? rOuter * (i % 4 === 0 ? 1 : 0.86) : rInner;
    const a = (Math.PI * i) / points - Math.PI / 2;
    pts.push(`${(Math.cos(a) * r).toFixed(1)} ${(Math.sin(a) * r).toFixed(1)}`);
  }
  return `M${pts.join(' L')} Z`;
};

const Compass: React.FC<{ x: number; y: number; r: number }> = ({ x, y, r }) => {
  const point = (angle: number, len: number, wid: number, k: number) => {
    const a = (angle * Math.PI) / 180;
    const tip = { x: Math.cos(a) * len, y: Math.sin(a) * len };
    const l = { x: Math.cos(a - Math.PI / 2) * wid, y: Math.sin(a - Math.PI / 2) * wid };
    const rr = { x: -l.x, y: -l.y };
    return (
      <g key={`${angle}-${k}`}>
        <path d={`M0 0 L${l.x} ${l.y} L${tip.x} ${tip.y} Z`} fill={INK} />
        <path d={`M0 0 L${rr.x} ${rr.y} L${tip.x} ${tip.y} Z`} fill="#f1e1bb" fillOpacity={0.6} stroke={INK} strokeWidth={4} />
      </g>
    );
  };
  return (
    <g transform={`translate(${x} ${y}) rotate(-8)`} filter="url(#ink)" opacity={0.85}>
      <circle r={r * 0.78} fill="none" stroke={INK} strokeWidth={5} />
      <circle r={r * 0.7} fill="none" stroke={INK} strokeWidth={2.5} strokeDasharray="6 10" />
      {[45, 135, 225, 315].map((a) => point(a, r * 0.62, r * 0.09, 1))}
      {[0, 90, 180, 270].map((a) => point(a, r, r * 0.13, 0))}
      <circle r={r * 0.06} fill="#f1e1bb" stroke={INK} strokeWidth={4} />
      <text y={-r - 18} textAnchor="middle" fontFamily={LABEL_FONT} fontSize={r * 0.52} fill={INK}>
        N
      </text>
    </g>
  );
};

const handCircle = (s: PlacedStation) => {
  const e = stationEllipse(s.index);
  const n = 140;
  const sweep = Math.PI * 2 * 1.1;
  const a0 = -Math.PI * 0.62;
  const pts: string[] = [];
  for (let i = 0; i <= n; i++) {
    const t = i / n;
    const a = a0 + sweep * t;
    const k = 1 + 0.03 * Math.sin(3 * a + s.index) + 0.018 * Math.sin(5 * a + 2 * s.index) + 0.06 * t;
    pts.push(`${(e.cx + Math.cos(a) * e.rx * k).toFixed(1)} ${(e.cy + Math.sin(a) * e.ry * k).toFixed(1)}`);
  }
  return `M${pts.join(' L')}`;
};

const crossStrokes = (s: PlacedStation) => {
  const r = s.size * 0.6;
  const { x, y } = s;
  return [
    `M${x - r} ${y - r * 0.9} Q${x - r * 0.05} ${y + r * 0.12} ${x + r * 0.95} ${y + r}`,
    `M${x + r * 0.92} ${y - r * 1.02} Q${x + r * 0.1} ${y + r * 0.02} ${x - r * 0.9} ${y + r * 0.95}`,
  ];
};

const Station: React.FC<{ s: PlacedStation; st: StationState; burstRotation: number }> = ({ s, st, burstRotation }) => {
  const showIcon = st.scale > 0.001;
  return (
    <g transform={`translate(${s.x} ${s.y})`}>
      {s.finale && st.burst > 0.001 && (
        <g
          transform={`rotate(${burstRotation}) scale(${st.burst})`}
          opacity={st.opacity}
          style={{ mixBlendMode: 'multiply' }}
          filter="url(#ink)"
        >
          <path d={burstPath(s.size * 0.64, s.size * 0.5, 14)} fill="#d4a94f" fillOpacity={0.55} stroke={INK} strokeWidth={7} strokeLinejoin="round" />
        </g>
      )}
      {showIcon && (
        <g
          transform={`rotate(${s.tilt}) scale(${st.scale})`}
          opacity={st.opacity}
          style={{ mixBlendMode: 'multiply' }}
          filter="url(#print)"
        >
          <svg
            x={-s.size / 2}
            y={-s.size / 2}
            width={s.size}
            height={s.size}
            viewBox={s.icon.viewBox}
            overflow="visible"
            dangerouslySetInnerHTML={{ __html: s.icon.inner }}
          />
        </g>
      )}
      {st.labelOpacity > 0.001 && (
        <text
          y={s.labelY + st.labelDy}
          textAnchor="middle"
          fontFamily={LABEL_FONT}
          fontSize={labelSize(s.finale)}
          fill={INK}
          opacity={st.labelOpacity * st.opacity}
          filter="url(#ink)"
        >
          {s.label}
        </text>
      )}
    </g>
  );
};

const Annotations: React.FC<{ state: SceneState }> = ({ state }) => {
  return (
    <g style={{ mixBlendMode: 'multiply' }} filter="url(#ink)">
      {MAP.stations.map((s, i) => {
        const st = state.stations[i];
        const parts: React.ReactNode[] = [];
        if (st.cross > 0) {
          const [a, b] = crossStrokes(s);
          const p1 = clamp01(st.cross * 2);
          const p2 = clamp01(st.cross * 2 - 1);
          parts.push(
            <path key="x1" d={a} fill="none" stroke={RED_INK} strokeWidth={24} strokeLinecap="round" pathLength={1} strokeDasharray={`${p1} 2`} />,
          );
          if (p2 > 0)
            parts.push(
              <path key="x2" d={b} fill="none" stroke={RED_INK} strokeWidth={24} strokeLinecap="round" pathLength={1} strokeDasharray={`${p2} 2`} />,
            );
        }
        if (st.circle > 0) {
          parts.push(
            <path key="c" d={handCircle(s)} fill="none" stroke={RED_INK} strokeWidth={17} strokeLinecap="round" strokeLinejoin="round" pathLength={1} strokeDasharray={`${st.circle} 2`} />,
          );
        }
        return parts.length ? <g key={i}>{parts}</g> : null;
      })}
    </g>
  );
};

export const MapScene: React.FC<{ state: SceneState }> = ({ state }) => {
  const { camera, jitter } = state;
  const vw = W / camera.zoom;
  const vh = H / camera.zoom;
  const viewBox = `${camera.cx - vw / 2} ${camera.cy - vh / 2} ${vw} ${vh}`;
  const content = (
    <g transform={`translate(${jitter.x} ${jitter.y}) rotate(${jitter.r} ${camera.cx} ${camera.cy})`}>
      <Paper />
      {state.decor > 0 && (
        <g opacity={state.decor < 1 ? state.decor : undefined}>
          <Compass x={3420} y={1810} r={165} />
        </g>
      )}
      <Title progress={state.title} flourish={state.flourish} />
      <DashedPath state={state} />
      {MAP.stations.map((s, i) => (
        <Station key={i} s={s} st={state.stations[i]} burstRotation={state.burstRotation} />
      ))}
      <Annotations state={state} />
    </g>
  );
  return (
    <AbsoluteFill style={{ backgroundColor: '#0b0703' }}>
      <svg width={W} height={H} viewBox={viewBox} style={{ position: 'absolute', inset: 0 }}>
        <Defs />
        {state.paperOpacity < 1 ? <g opacity={state.paperOpacity}>{content}</g> : content}
      </svg>
      <AbsoluteFill
        style={{
          background: 'radial-gradient(ellipse at 50% 48%, rgba(0,0,0,0) 58%, rgba(40,20,5,0.28) 85%, rgba(25,12,2,0.5) 100%)',
          opacity: state.paperOpacity,
        }}
      />
    </AbsoluteFill>
  );
};
