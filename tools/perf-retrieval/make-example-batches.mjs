#!/usr/bin/env node
// Pick the commits to distil before/after examples from, for a project whose
// cards already exist, and write them as batches for prompts/example.md.
//
//   node tools/perf-retrieval/make-example-batches.mjs <project-name> <repo-folder> [per-card=2] [batch=24]
//
// Reads  the project's cards (own evidence only, not "Also seen in" segments)
//        .cache/work/exp/funcs.jsonl   (optional) to know which commits are in the test set and their fold
// Writes .cache/work/<repo>-examples/batch-NN.tsv   card id, commit, date, title, principle, what the commit did
//        .cache/work/<repo>-examples/chosen.tsv     card id, commit, fold  (commits to keep out of test queries)
//
// Commits in the "index" fold of the test set are preferred, so that the
// "query" fold stays free for evaluation. A card with no index-fold commit
// gives up one query-fold commit; commits without a labelled function are a
// last resort.

import { readFileSync, writeFileSync, mkdirSync, existsSync, rmSync } from 'node:fs';
import { createHash } from 'node:crypto';
import { join, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';
import { loadLibrary } from './library.mjs';

const ROOT = join(dirname(fileURLToPath(import.meta.url)), '..', '..');
const [project, repo, perCardArg, batchArg] = process.argv.slice(2);
const PER_CARD = Number(perCardArg ?? 2), BATCH = Number(batchArg ?? 24);
const proj = loadLibrary().find((p) => p.project === project);
if (!proj) { console.error(`no project named ${project}`); process.exit(1); }

const inTestset = new Set();
const funcsPath = join(ROOT, '.cache', 'work', 'exp', 'funcs.jsonl');
if (existsSync(funcsPath)) {
  for (const l of readFileSync(funcsPath, 'utf8').split('\n')) if (l) { const f = JSON.parse(l); if (f.project === project) inTestset.add(f.commit); }
}
const fold = (h) => (parseInt(createHash('sha1').update(h).digest('hex').at(-1), 16) % 2 === 0 ? 'index' : 'query');

const rows = [];
for (const c of proj.cards) {
  const own = c.evidence.split(' • Also seen in ')[0];
  const segs = own.split(' • ').map((s) => /^([0-9a-f]{7,12}) (\d{4}-\d{2}-\d{2}) (.*)$/s.exec(s.trim())).filter(Boolean)
    .map(([, hash, date, text]) => ({ hash, date, text }));
  const rank = (s) => (inTestset.has(s.hash) ? (fold(s.hash) === 'index' ? 0 : 1) : 2);
  const sorted = segs.map((s, i) => ({ s, i })).sort((a, b) => rank(a.s) - rank(b.s) || a.i - b.i).map((x) => x.s);
  const picked = [];
  for (const s of sorted) {
    if (picked.length >= PER_CARD) break;
    const r = rank(s);
    if (r === 0) picked.push(s);
    else if (!picked.length) picked.push(s); // nothing from the index fold: give up exactly one other commit
  }
  for (const s of picked) rows.push({ card: c.id, title: c.title, principle: c.principle, ...s, fold: inTestset.has(s.hash) ? fold(s.hash) : '-' });
}

const out = join(ROOT, '.cache', 'work', `${repo}-examples`);
rmSync(out, { recursive: true, force: true });
mkdirSync(out, { recursive: true });
const clean = (s) => s.replace(/[\t\n]+/g, ' ');
writeFileSync(join(out, 'chosen.tsv'), rows.map((r) => [r.card, r.hash, r.fold].join('\t')).join('\n') + '\n');
let n = 0;
for (let i = 0; i < rows.length; i += BATCH) {
  n++;
  writeFileSync(join(out, `batch-${String(n).padStart(2, '0')}.tsv`),
    rows.slice(i, i + BATCH).map((r) => [r.card, r.hash, r.date, clean(r.title), clean(r.principle), clean(r.text)].join('\t')).join('\n') + '\n');
}
const cards = new Set(rows.map((r) => r.card));
console.log(`${project}: ${rows.length} commits for ${cards.size} of ${proj.cards.length} cards in ${n} batches`);
console.log(`  from index fold ${rows.filter((r) => r.fold === 'index').length}, query fold ${rows.filter((r) => r.fold === 'query').length}, not in test set ${rows.filter((r) => r.fold === '-').length}`);
