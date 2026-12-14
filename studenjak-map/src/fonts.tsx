import '@fontsource/new-rocker';
import '@fontsource/caveat-brush';
import React, { useEffect, useState } from 'react';
import { continueRender, delayRender } from 'remotion';
import { config } from './layout';

export const TITLE_FONT = '"New Rocker", serif';
export const LABEL_FONT = '"Caveat Brush", cursive';
export const LABEL_SIZE = 94;
export const labelSize = (finale: boolean) => (finale ? LABEL_SIZE * 1.08 : LABEL_SIZE);
export const LABEL_FONT_CSS = (finale: boolean) => `400 ${labelSize(finale)}px "Caveat Brush"`;

let canvas: HTMLCanvasElement | null = null;
export const measureText = (text: string, font: string) => {
  canvas = canvas || document.createElement('canvas');
  const ctx = canvas.getContext('2d')!;
  ctx.font = font;
  return ctx.measureText(text).width;
};

export const FontGate: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const [handle] = useState(() => delayRender('fonts'));
  const [ready, setReady] = useState(false);
  useEffect(() => {
    const labels = config.stations.map((s, i) => `${i + 1}. ${s.name}`).join(' ');
    Promise.all([
      document.fonts.load(`400 100px "New Rocker"`, config.title + 'čćšžđČĆŠŽĐ'),
      document.fonts.load(`400 100px "Caveat Brush"`, labels + 'čćšžđČĆŠŽĐ'),
    ])
      .then(() => document.fonts.ready)
      .then(() => {
        setReady(true);
        continueRender(handle);
      });
  }, [handle]);
  return ready ? <>{children}</> : null;
};
