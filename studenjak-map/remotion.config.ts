import fs from 'node:fs';
import { Config } from '@remotion/cli/config';
import { findBrowser } from './scripts/browser.mjs';

const browser = findBrowser();
if (browser && fs.existsSync(browser)) Config.setBrowserExecutable(browser);
Config.setVideoImageFormat('jpeg');
Config.setJpegQuality(95);
