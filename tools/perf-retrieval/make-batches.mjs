#!/usr/bin/env node
// Split the triaged performance commits of one repo into batches for extraction.
//
//   node tools/perf-retrieval/make-batches.mjs <repo-name>
//
// Reads  .cache/work/<repo>/candidates.tsv and perf*.txt (hashes kept by triage)
// Writes .cache/work/<repo>/batches/batch-NN.tsv  (oldest first, same columns as candidates.tsv)

import { readFileSync, writeFileSync, readdirSync, mkdirSync, rmSync } from 'node:fs';
import { join, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';

const ROOT = join(dirname(fileURLToPath(import.meta.url)), '..', '..');
const repo = process.argv[2];
const dir = join(ROOT, '.cache', 'work', repo);
const MAX_COMMITS = 28, MAX_LINES = 5000;

const rows = new Map(readFileSync(join(dir, 'candidates.tsv'), 'utf8').trim().split('\n').map((l) => [l.split('\t')[0], l]));
const kept = new Set();
let unknown = 0;
for (const f of readdirSync(dir).filter((f) => /^perf.*\.txt$/.test(f))) {
  for (const h of readFileSync(join(dir, f), 'utf8').split(/\s+/).filter(Boolean)) rows.has(h) ? kept.add(h) : unknown++;
}
const list = [...kept].map((h) => rows.get(h)).sort((a, b) => a.split('\t')[1].localeCompare(b.split('\t')[1]));
const batches = [[]];
let lines = 0;
for (const row of list) {
  const [, , add, del] = row.split('\t');
  const size = Math.min(Number(add) + Number(del), 900); // very large commits are read selectively
  const cur = batches.at(-1);
  if (cur.length && (cur.length >= MAX_COMMITS || lines + size > MAX_LINES)) { batches.push([]); lines = 0; }
  batches.at(-1).push(row); lines += size;
}
rmSync(join(dir, 'batches'), { recursive: true, force: true });
mkdirSync(join(dir, 'batches'), { recursive: true });
batches.forEach((b, i) => writeFileSync(join(dir, 'batches', `batch-${String(i + 1).padStart(2, '0')}.tsv`), b.join('\n') + '\n'));
console.log(`${repo}: ${list.length} commits in ${batches.length} batches (${unknown} triage hashes not in the candidate list were ignored)`);
