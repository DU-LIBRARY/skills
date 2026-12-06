#!/usr/bin/env node
// The league standings as an A4 PDF: league table, every score so far (with scorers and
// assists), the full top scorers list and the full top assists list.
//   node report.mjs [--week N] [--root league]
// Default: after the latest week. Output: <root>/weeks/week-NN/week-NN-standings.pdf
import path from 'node:path';
import fs from 'node:fs';
import { fileURLToPath, pathToFileURL } from 'node:url';
import { loadLeague, weeksOf, snapshot, weekDir, pad2, launchChromium, logoDataURL, weekFixtures } from './lib.mjs';

const here = path.dirname(fileURLToPath(import.meta.url));
const argv = process.argv.slice(2);
const opt = (n, d) => { const i = argv.indexOf(`--${n}`); return i >= 0 ? argv[i + 1] : d; };
const die = (m) => { console.error(`✗ ${m}`); process.exit(1); };

const root = path.resolve(opt('root', 'league'));
const L = loadLeague(root);
const weeks = weeksOf(L);
if (!weeks.length) die('no matches recorded yet — add a week first');
const week = Number(opt('week', weeks.at(-1)));
const snap = snapshot(L, week);

// season totals count every match so far; the scores pages show only this week's matches
const allMatches = L.matches.filter((m) => Number(m.week) <= week);
// in fixture order (round 1 pitch 1, round 1 pitch 2, round 2 …); a match not in the fixtures goes last.
// The week's saved fixture file wins (it holds the order the rounds were really played in), as in render.mjs.
const fxPath = path.join(root, 'fixtures', `week-${pad2(week)}.json`);
let rounds; try { rounds = fs.existsSync(fxPath) ? JSON.parse(fs.readFileSync(fxPath, 'utf8')).rounds : null; } catch { rounds = null; }
const slots = (rounds || weekFixtures(L, week)).flatMap((r) => r.games.map((g) => [...g.teams].sort().join('|')));
const slotOf = (m) => { const i = slots.indexOf([m.home, m.away].sort().join('|')); return i < 0 ? 99 : i; };
// missed penalties come from the fantasy match sheets (data/appearances.json, keyed w<week>-<SHORT>-<SHORT>)
const sheets = (() => { try { return JSON.parse(fs.readFileSync(path.join(root, 'data', 'appearances.json'), 'utf8')); } catch { return []; } })();
const shortOf = (t) => (L.config.teams.find((x) => x.name === t) || {}).short || t;
const teamOfPlayer = (n, m) => (L.squads.filter((r) => r.player === n && (r.from_week ?? 0) <= m.week)[0] || L.squads.find((r) => r.player === n) || {}).team;
const penMissed = (m) => {
  const key = `w${m.week}-${[shortOf(m.home), shortOf(m.away)].sort().join('-')}`;
  const sh = sheets.find((x) => x && x.key === key);
  return Object.entries(sh?.penMissed || {}).flatMap(([n, k]) => Array(Number(k) || 0).fill({ player: n, team: teamOfPlayer(n, m) }));
};
const matches = allMatches.filter((m) => Number(m.week) === week)
  .sort((a, b) => slotOf(a) - slotOf(b) || String(a.date).localeCompare(String(b.date)) || a.match - b.match)
  .map((m) => ({ ...m, goals: L.goals.filter((g) => g.match === m.match), pen_missed: penMissed(m) }));

const data = { league: L.config.name, title_lines: L.config.title_lines, teams: L.config.teams, brand: L.config.brand, logo: logoDataURL(L),
  week, first_week: snap.first_week, table: snap.table, scorers: snap.scorers, assists: snap.assists, assists_recorded: snap.stats.assists_recorded,
  squad: L.squads.map((r) => r.player), matches, totals: { matches: allMatches.length, goals: allMatches.reduce((n, m) => n + Number(m.home_goals) + Number(m.away_goals), 0) } };

const browser = await launchChromium();
try {
  // 1. photograph the background once, at print resolution, as a plain JPEG
  const shot = await browser.newPage({ viewport: { width: 794, height: 1123 }, deviceScaleFactor: 2 });
  await shot.goto(pathToFileURL(path.join(here, '..', 'templates', 'report.html')).href);
  await shot.evaluate(async (d) => { await document.fonts.ready; window.background(d); await window.assetsReady(); }, data);
  data.bg = `data:image/jpeg;base64,${(await shot.screenshot({ type: 'jpeg', quality: 80 })).toString('base64')}`;
  await shot.close();
  // 2. the PDF itself, over that picture
  const page = await browser.newPage({ viewport: { width: 794, height: 1123 } });
  page.on('pageerror', (e) => console.error('page error:', e.message));
  await page.goto(pathToFileURL(path.join(here, '..', 'templates', 'report.html')).href);
  await page.evaluate(async (d) => { await document.fonts.ready; window.init(d); await window.assetsReady(); }, data);
  const outDir = weekDir(root, week);
  fs.mkdirSync(outDir, { recursive: true });
  const out = path.join(outDir, `week-${pad2(week)}-standings.pdf`);
  await page.pdf({ path: out, format: 'A4', printBackground: true, margin: { top: 0, right: 0, bottom: 0, left: 0 } });
  await page.close();
  console.log(`✓ ${path.relative(process.cwd(), out)}`);
} finally { await browser.close(); }
