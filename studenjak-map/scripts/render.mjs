import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { bundle } from '@remotion/bundler';
import { renderMedia, renderStill, selectComposition } from '@remotion/renderer';
import { findBrowser } from './browser.mjs';

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const outDir = path.join(root, 'out');
fs.mkdirSync(outDir, { recursive: true });

const [mode = 'all', ...rest] = process.argv.slice(2);
const browserExecutable = findBrowser();
const concurrency = Number(process.env.CONCURRENCY) || Math.max(1, Math.min(os.cpus().length, 8));

// Compositions are authored at 3840x2160; scale 0.5 renders them as crisp 1080p.
const scale = Number(process.env.RESOLUTION || 1080) / 2160;

const VIDEO = {
  codec: 'h264',
  crf: Number(process.env.CRF) || 18,
  pixelFormat: 'yuv420p',
  colorSpace: 'bt709',
  x264Preset: process.env.X264_PRESET || 'medium',
  imageFormat: 'jpeg',
  jpegQuality: 95,
};

const t0 = Date.now();
const log = (msg) => console.log(`[${((Date.now() - t0) / 1000).toFixed(0)}s] ${msg}`);

log('Pakujem projekat (bundle)…');
const serveUrl = await bundle({ entryPoint: path.join(root, 'src', 'index.ts') });

const still = async (id, file, frame) => {
  const composition = await selectComposition({ serveUrl, id, browserExecutable });
  await renderStill({
    composition,
    serveUrl,
    output: path.resolve(outDir, file),
    frame: frame ?? composition.durationInFrames - 1,
    imageFormat: 'png',
    scale,
    browserExecutable,
  });
  log(`✔ ${path.relative(root, path.resolve(outDir, file))}`);
};

const video = async (id, file, extra = {}) => {
  const composition = await selectComposition({ serveUrl, id, browserExecutable });
  let last = -1;
  await renderMedia({
    composition,
    serveUrl,
    outputLocation: path.resolve(outDir, file),
    browserExecutable,
    concurrency,
    scale,
    ...VIDEO,
    ...extra,
    onProgress: ({ progress }) => {
      const pct = Math.floor(progress * 10) * 10;
      if (pct !== last) {
        last = pct;
        log(`  ${file}: ${pct}%`);
      }
    },
  });
  log(`✔ ${path.relative(root, path.resolve(outDir, file))}`);
};

const stationIds = async () => {
  const { getCompositions } = await import('@remotion/renderer');
  const comps = await getCompositions(serveUrl, { browserExecutable });
  return comps.filter((c) => c.id.startsWith('Station-')).map((c) => Number(c.id.split('-')[1]));
};

if (mode === 'preview') {
  await still('Intro', 'preview.png');
} else if (mode === 'still') {
  // node scripts/render.mjs still Intro:120:test.png Station-3:149:s3.png
  for (const spec of rest) {
    const [id, frame, file] = spec.split(':');
    await still(id, file || `${id}-${frame}.png`, Number(frame));
  }
} else if (mode === 'all') {
  const only = rest.length ? new Set(rest) : null;
  const want = (name) => !only || only.has(name);
  if (want('map')) await still('Map', 'map.png', 0);
  if (want('intro')) await video('Intro', 'intro.mp4');
  for (const n of await stationIds()) {
    if (want(`station_${n}`) || want('stations')) await video(`Station-${n}`, `station_${n}.mp4`);
  }
  const ids = new Set((await stationIds()).map((n) => `station_${n}.mp4`));
  for (const f of fs.readdirSync(outDir)) {
    if (/^station_\d+\.mp4$/.test(f) && !ids.has(f)) {
      fs.rmSync(path.join(outDir, f));
      log(`obrisan višak: out/${f}`);
    }
  }
} else {
  console.error(`Nepoznat mod: ${mode}`);
  process.exit(1);
}
log('Gotovo.');
