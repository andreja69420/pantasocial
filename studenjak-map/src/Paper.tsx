import React from 'react';
import { random } from 'remotion';
import { H, W } from './layout';

const PAD = 160;

const wavyLine = (x1: number, y1: number, x2: number, y2: number, seed: string, amp: number) => {
  const steps = 24;
  const nx = -(y2 - y1);
  const ny = x2 - x1;
  const nl = Math.hypot(nx, ny);
  let d = '';
  for (let i = 0; i <= steps; i++) {
    const t = i / steps;
    const o = (random(`${seed}-${i}`) - 0.5) * amp;
    const x = x1 + (x2 - x1) * t + (nx / nl) * o;
    const y = y1 + (y2 - y1) * t + (ny / nl) * o;
    d += `${i === 0 ? 'M' : 'L'}${x.toFixed(1)} ${y.toFixed(1)} `;
  }
  return d;
};

const Crease: React.FC<{ x1: number; y1: number; x2: number; y2: number; seed: string; strength?: number }> = ({
  x1, y1, x2, y2, seed, strength = 1,
}) => {
  const d = wavyLine(x1, y1, x2, y2, seed, 10);
  const vertical = Math.abs(x2 - x1) < Math.abs(y2 - y1);
  const off = vertical ? 'translate(5 0)' : 'translate(0 5)';
  return (
    <g filter="url(#creaseRough)">
      <path d={d} stroke="#6b4a22" strokeOpacity={0.07 * strength} strokeWidth={70} fill="none" filter="url(#soft30)" />
      <path d={d} stroke="#5a3a18" strokeOpacity={0.22 * strength} strokeWidth={5} fill="none" transform={off} filter="url(#soft2)" />
      <path d={d} stroke="#fff8e2" strokeOpacity={0.5 * strength} strokeWidth={3} fill="none" />
    </g>
  );
};

const Stain: React.FC<{ x: number; y: number; r: number; o: number; ring?: boolean; seed: number }> = ({ x, y, r, o, ring, seed }) => (
  <g filter={`url(#stainShape${seed % 3})`}>
    {ring ? (
      <>
        <circle cx={x} cy={y} r={r} fill="#8a5a22" fillOpacity={o * 0.25} />
        <circle cx={x} cy={y} r={r} fill="none" stroke="#6e4216" strokeOpacity={o} strokeWidth={r * 0.06} filter="url(#soft4)" />
      </>
    ) : (
      <circle cx={x} cy={y} r={r} fill="url(#blotch)" opacity={o} />
    )}
  </g>
);

export const PaperDefs: React.FC = () => (
  <>
    <radialGradient id="paperBase" cx={W / 2} cy={H * 0.46} r={W * 0.62} gradientUnits="userSpaceOnUse">
      <stop offset="0" stopColor="#f6ebcf" />
      <stop offset="0.45" stopColor="#efdcb2" />
      <stop offset="0.8" stopColor="#dfc08a" />
      <stop offset="1" stopColor="#cda66a" />
    </radialGradient>
    <radialGradient id="blotch">
      <stop offset="0" stopColor="#8b5b25" stopOpacity="0.55" />
      <stop offset="0.6" stopColor="#8b5b25" stopOpacity="0.3" />
      <stop offset="0.9" stopColor="#7a4a18" stopOpacity="0.45" />
      <stop offset="1" stopColor="#7a4a18" stopOpacity="0" />
    </radialGradient>
    <radialGradient id="edgeBurn" cx="0.5" cy="0.5" r="0.72">
      <stop offset="0.62" stopColor="#4a2a0c" stopOpacity="0" />
      <stop offset="0.86" stopColor="#4a2a0c" stopOpacity="0.28" />
      <stop offset="1" stopColor="#3a1f08" stopOpacity="0.62" />
    </radialGradient>
    <filter id="soft2"><feGaussianBlur stdDeviation="2" /></filter>
    <filter id="soft4"><feGaussianBlur stdDeviation="4" /></filter>
    <filter id="soft30" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="22" /></filter>
    <filter id="creaseRough" x="-5%" y="-5%" width="110%" height="110%">
      <feTurbulence type="fractalNoise" baseFrequency="0.006" numOctaves="2" seed="21" result="t" />
      <feDisplacementMap in="SourceGraphic" in2="t" scale="26" xChannelSelector="R" yChannelSelector="G" />
    </filter>
    {[0, 1, 2].map((i) => (
      <filter key={i} id={`stainShape${i}`} x="-30%" y="-30%" width="160%" height="160%">
        <feTurbulence type="fractalNoise" baseFrequency="0.012" numOctaves="3" seed={40 + i} result="t" />
        <feDisplacementMap in="SourceGraphic" in2="t" scale="90" xChannelSelector="R" yChannelSelector="G" />
      </filter>
    ))}
    <filter id="mottle" x="0" y="0" width="100%" height="100%" colorInterpolationFilters="sRGB">
      <feTurbulence type="fractalNoise" baseFrequency="0.0011 0.0016" numOctaves="4" seed="7" />
      <feColorMatrix type="matrix" values="0 0 0 0 0.47  0 0 0 0 0.3  0 0 0 0 0.12  2.4 0 0 0 -1.0" />
    </filter>
    <filter id="fibers" x="0" y="0" width="100%" height="100%" colorInterpolationFilters="sRGB">
      <feTurbulence type="fractalNoise" baseFrequency="0.004 0.05" numOctaves="2" seed="13" />
      <feColorMatrix type="matrix" values="0 0 0 0 0.36  0 0 0 0 0.24  0 0 0 0 0.1  2.6 0 0 0 -1.3" />
    </filter>
    <filter id="grain" x="0" y="0" width="100%" height="100%" colorInterpolationFilters="sRGB">
      <feTurbulence type="fractalNoise" baseFrequency="0.7" numOctaves="2" seed="5" />
      <feColorMatrix type="matrix" values="0 0 0 0 0.3  0 0 0 0 0.2  0 0 0 0 0.08  3.2 0 0 0 -1.55" />
    </filter>
    <filter id="edgeRough" x="-5%" y="-5%" width="110%" height="110%">
      <feTurbulence type="fractalNoise" baseFrequency="0.004" numOctaves="3" seed="31" result="t" />
      <feDisplacementMap in="SourceGraphic" in2="t" scale="220" xChannelSelector="R" yChannelSelector="G" result="d" />
      <feGaussianBlur in="d" stdDeviation="18" />
    </filter>
  </>
);

export const Paper: React.FC = () => {
  const x = -PAD, y = -PAD, w = W + PAD * 2, h = H + PAD * 2;
  return (
    <g>
      <rect x={x} y={y} width={w} height={h} fill="url(#paperBase)" />
      <rect x={x} y={y} width={w} height={h} filter="url(#mottle)" opacity={0.6} />
      <rect x={x} y={y} width={w} height={h} filter="url(#fibers)" opacity={0.06} />
      <Stain x={3560} y={300} r={175} o={0.4} ring seed={1} />
      <Stain x={360} y={1960} r={270} o={0.3} seed={2} />
      <Stain x={2330} y={160} r={110} o={0.26} seed={3} />
      <Stain x={1600} y={1120} r={420} o={0.1} seed={4} />
      <Stain x={2980} y={2050} r={120} o={0.32} ring seed={5} />
      <Stain x={130} y={260} r={200} o={0.24} seed={6} />
      <Stain x={2700} y={1330} r={240} o={0.09} seed={7} />
      <Stain x={980} y={1520} r={90} o={0.16} ring seed={8} />
      <Crease x1={1290} y1={-PAD} x2={1270} y2={H + PAD} seed="c1" />
      <Crease x1={2560} y1={-PAD} x2={2585} y2={H + PAD} seed="c2" />
      <Crease x1={-PAD} y1={1085} x2={W + PAD} y2={1070} seed="c3" strength={0.85} />
      <Crease x1={3380} y1={-PAD} x2={3840 + PAD} y2={420} seed="c4" strength={0.5} />
      <Crease x1={-PAD} y1={1780} x2={520} y2={H + PAD} seed="c5" strength={0.5} />
      <rect x={x} y={y} width={w} height={h} filter="url(#grain)" opacity={0.5} />
      <rect x={x} y={y} width={w} height={h} fill="url(#edgeBurn)" />
      <rect
        x={-40} y={-40} width={W + 80} height={H + 80}
        fill="none" stroke="#3d2109" strokeOpacity={0.38} strokeWidth={140}
        filter="url(#edgeRough)"
      />
    </g>
  );
};
