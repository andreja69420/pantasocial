import fs from 'node:fs';
import path from 'node:path';

// Remotion normally downloads its own headless Chrome; in sandboxes where that
// download is blocked we fall back to a preinstalled one.
export function findBrowser() {
  if (process.env.REMOTION_BROWSER) return process.env.REMOTION_BROWSER;
  const pw = '/opt/pw-browsers';
  if (fs.existsSync(pw)) {
    for (const dir of fs.readdirSync(pw).sort().reverse()) {
      const cand = path.join(pw, dir, 'chrome-headless-shell-linux64', 'chrome-headless-shell');
      if (dir.startsWith('chromium_headless_shell') && fs.existsSync(cand)) return cand;
    }
  }
  return null;
}
