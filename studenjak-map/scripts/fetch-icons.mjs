// Downloads the Noto Emoji SVG for every station (cached in assets/noto/)
// and inlines them into src/generated/icons.json with ids prefixed, because
// all icons share one SVG document and Noto files reuse ids like SVGID_1_.
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const cfg = JSON.parse(fs.readFileSync(path.join(root, 'stations.json'), 'utf8'));
const cacheDir = path.join(root, 'assets', 'noto');
fs.mkdirSync(cacheDir, { recursive: true });

const SOURCES = [
  'https://raw.githubusercontent.com/googlefonts/noto-emoji/main/2D/svg/',
  'https://raw.githubusercontent.com/googlefonts/noto-emoji/main/svg/',
  'https://raw.githubusercontent.com/googlefonts/noto-emoji/v2.047/svg/',
];

const notoName = (emoji) =>
  'emoji_u' +
  [...emoji]
    .map((c) => c.codePointAt(0))
    .filter((cp) => cp !== 0xfe0f)
    .map((cp) => cp.toString(16))
    .join('_') +
  '.svg';

async function getSvg(station) {
  if (station.icon) {
    const p = path.resolve(root, station.icon);
    if (!fs.existsSync(p)) throw new Error(`Ne postoji fajl ikonice: ${station.icon}`);
    return fs.readFileSync(p, 'utf8');
  }
  const name = notoName(station.emoji);
  const cached = path.join(cacheDir, name);
  if (fs.existsSync(cached)) return fs.readFileSync(cached, 'utf8');
  for (const base of SOURCES) {
    const res = await fetch(base + name);
    if (res.ok) {
      const txt = await res.text();
      fs.writeFileSync(cached, txt);
      console.log(`  preuzeto ${name}`);
      return txt;
    }
  }
  throw new Error(`Noto emoji nije pronađen za "${station.emoji}" (${name}).`);
}

function inline(svg, prefix) {
  const viewBox = (svg.match(/viewBox="([^"]+)"/) || [])[1] || '0 0 128 128';
  let inner = svg
    .replace(/<\?xml[\s\S]*?\?>/g, '')
    .replace(/<!--[\s\S]*?-->/g, '')
    .replace(/<!DOCTYPE[\s\S]*?>/gi, '');
  inner = inner.slice(inner.indexOf('>', inner.indexOf('<svg')) + 1, inner.lastIndexOf('</svg>'));
  inner = inner
    .replace(/\sid="([^"]+)"/g, ` id="${prefix}$1"`)
    .replace(/url\(\s*#([^)\s]+)\s*\)/g, `url(#${prefix}$1)`)
    .replace(/href="#([^"]+)"/g, `href="#${prefix}$1"`)
    .replace(/\s+/g, ' ')
    .trim();
  return { viewBox, inner };
}

const icons = {};
for (const [i, s] of cfg.stations.entries()) {
  icons[i] = inline(await getSvg(s), `st${i}_`);
}
fs.mkdirSync(path.join(root, 'src', 'generated'), { recursive: true });
fs.writeFileSync(path.join(root, 'src', 'generated', 'icons.json'), JSON.stringify(icons));
console.log(`Ikonice spremne (${cfg.stations.length} stanica).`);
