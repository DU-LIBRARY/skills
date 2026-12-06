#!/usr/bin/env node
// The four squads as a one-page A4 PDF (the "team sheets"), in the house style.
//   node teamsheets.mjs [--root league]
// Output: <root>/graphics/team-sheets.pdf. Players are listed in data/squads.json order.
import path from 'node:path';
import fs from 'node:fs';
import { fileURLToPath, pathToFileURL } from 'node:url';
import { loadLeague, weeksOf, launchChromium, logoDataURL } from './lib.mjs';

const here = path.dirname(fileURLToPath(import.meta.url));
const argv = process.argv.slice(2);
const opt = (n, d) => { const i = argv.indexOf(`--${n}`); return i >= 0 ? argv[i + 1] : d; };

const root = path.resolve(opt('root', 'league'));
const L = loadLeague(root);
const week = weeksOf(L).at(-1) ?? null;
const teams = L.config.teams.map((t) => ({ ...t, players: L.squads.filter((r) => r.team === t.name).map((r) => ({ player: r.player })) }));
const data = { league: L.config.name, title_lines: L.config.title_lines, season: L.config.season, brand: L.config.brand, logo: logoDataURL(L), week, teams };

const tpl = pathToFileURL(path.join(here, '..', 'templates', 'teamsheets.html')).href;
const browser = await launchChromium();
try {
  // the background as one flat picture, as in report.mjs (phone PDF viewers choke on the tiled logo field)
  const shot = await browser.newPage({ viewport: { width: 794, height: 1123 }, deviceScaleFactor: 2 });
  await shot.goto(tpl);
  await shot.evaluate(async (d) => { await document.fonts.ready; window.background(d); await window.assetsReady(); }, data);
  data.bg = `data:image/jpeg;base64,${(await shot.screenshot({ type: 'jpeg', quality: 80 })).toString('base64')}`;
  await shot.close();
  const page = await browser.newPage({ viewport: { width: 794, height: 1123 } });
  page.on('pageerror', (e) => console.error('page error:', e.message));
  await page.goto(tpl);
  await page.evaluate(async (d) => { await document.fonts.ready; window.init(d); await window.assetsReady(); }, data);
  const outDir = path.join(root, 'graphics');
  fs.mkdirSync(outDir, { recursive: true });
  const out = path.join(outDir, 'team-sheets.pdf');
  await page.pdf({ path: out, format: 'A4', printBackground: true, margin: { top: 0, right: 0, bottom: 0, left: 0 } });
  await page.close();
  console.log(`✓ ${path.relative(process.cwd(), out)}`);
} finally { await browser.close(); }
