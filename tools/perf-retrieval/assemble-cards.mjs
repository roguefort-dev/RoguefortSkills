#!/usr/bin/env node
// Check a synthesized cards draft against the findings and attach evidence.
//
//   node tools/perf-retrieval/assemble-cards.mjs <repo-name>
//
// Reads  .cache/work/<repo>/cards-draft.txt   (from the synthesis pass)
//        .cache/work/<repo>/findings-by-id.json
// Writes .cache/work/<repo>/cards.json        draft cards with evidence and example findings attached
//
// Fails if a finding is assigned to two cards, to none, or does not exist.

import { readFileSync, writeFileSync } from 'node:fs';
import { join, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';
import { LENSES } from './library.mjs';

const ROOT = join(dirname(fileURLToPath(import.meta.url)), '..', '..');
const repo = process.argv[2];
const dir = join(ROOT, '.cache', 'work', repo);
const lenses = new Set(LENSES.map(([n]) => n));
const findings = JSON.parse(readFileSync(join(dir, 'findings-by-id.json'), 'utf8'));
const FIELDS = ['title', 'lens', 'principle', 'why', 'applies', 'watchout', 'findings', 'examples'];

const oneLine = (s) => s.replace(/\s+/g, ' ').trim();
const ids = (s) => (s.match(/[0-9a-f]{6,12}#\d+/g) ?? []);

const problems = [];
const cards = [];
const assigned = new Map();
let dropped = [];

for (const chunk of readFileSync(join(dir, 'cards-draft.txt'), 'utf8').replace(/\r\n/g, '\n').split(/^=====\s*$/m)) {
  if (!chunk.trim()) continue;
  const rec = {};
  let key = null;
  for (const line of chunk.split('\n')) {
    const m = /^([a-z]+): ?(.*)$/.exec(line);
    if (m && (FIELDS.includes(m[1]) || m[1] === 'dropped')) { key = m[1]; rec[key] = m[2]; }
    else if (key && line.trim()) rec[key] += ' ' + line; // tolerate a wrapped field
  }
  if (rec.dropped !== undefined) { dropped = ids(rec.dropped); continue; }
  const missing = FIELDS.filter((f) => !rec[f]);
  if (missing.length) { problems.push(`card "${rec.title ?? '?'}" missing ${missing.join(', ')}`); continue; }
  if (!lenses.has(rec.lens.trim())) problems.push(`card "${rec.title}" has unknown lens "${rec.lens}"`);
  const fids = ids(rec.findings);
  const eids = ids(rec.examples).filter((e) => fids.includes(e));
  for (const f of fids) {
    if (!findings[f]) { problems.push(`card "${rec.title}" cites unknown finding ${f}`); continue; }
    if (assigned.has(f)) problems.push(`finding ${f} is on two cards: "${assigned.get(f)}" and "${rec.title}"`);
    assigned.set(f, rec.title);
  }
  const known = fids.filter((f) => findings[f]).sort((a, b) => findings[a].date.localeCompare(findings[b].date));
  if (!known.length) { problems.push(`card "${rec.title}" has no valid findings`); continue; }
  if (!eids.length) problems.push(`card "${rec.title}" has no valid example ids`);
  cards.push({
    title: oneLine(rec.title), lens: rec.lens.trim(),
    principle: oneLine(rec.principle), why: oneLine(rec.why), applies: oneLine(rec.applies), pitfall: oneLine(rec.watchout),
    findings: known,
    evidence: known.map((f) => `${findings[f].commit} ${findings[f].date} ${oneLine(findings[f].evidence)}`).join(' • '),
    examples: eids.map((f) => ({ id: f, ...pick(findings[f]) })),
  });
}

function pick(f) {
  return { commit: f.commit, date: f.date, signal: oneLine(f.signal), language: f.language, file: f.file, function: f.function, before: f.before, after: f.after };
}

for (const d of dropped) {
  if (!findings[d]) problems.push(`dropped list names unknown finding ${d}`);
  else if (assigned.has(d)) problems.push(`finding ${d} is both dropped and on card "${assigned.get(d)}"`);
}
const unassigned = Object.keys(findings).filter((f) => !assigned.has(f) && !dropped.includes(f));
for (const u of unassigned) problems.push(`finding ${u} is on no card and not dropped: ${findings[u].title}`);

writeFileSync(join(dir, 'cards.json'), JSON.stringify(cards, null, 1));
for (const p of problems) console.log(p);
const byLens = {};
for (const c of cards) byLens[c.lens] = (byLens[c.lens] ?? 0) + 1;
console.log(`${repo}: ${cards.length} cards from ${assigned.size} findings, ${dropped.length} dropped, ${problems.length} problems`);
console.log('  ' + Object.entries(byLens).sort((a, b) => b[1] - a[1]).map(([l, n]) => `${l} ${n}`).join(', '));
