#!/usr/bin/env node
// Write a compact digest of one repo's findings for the card-synthesis pass:
// one block per finding, without the code examples.
//
//   node tools/perf-retrieval/digest-findings.mjs <repo-name>
//
// Reads  .cache/work/<repo>/findings.jsonl  (from parse-findings.mjs)
// Writes .cache/work/<repo>/digest.txt and findings-by-id.json
//
// Finding ids are "<commit>#<n>", n counting records of the same commit.

import { readFileSync, writeFileSync } from 'node:fs';
import { join, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';

const ROOT = join(dirname(fileURLToPath(import.meta.url)), '..', '..');
const repo = process.argv[2];
const dir = join(ROOT, '.cache', 'work', repo);
const recs = readFileSync(join(dir, 'findings.jsonl'), 'utf8').trim().split('\n').map((l) => JSON.parse(l));
recs.sort((a, b) => a.date.localeCompare(b.date));
const count = new Map();
const byId = {};
const blocks = [];
for (const r of recs) {
  const n = (count.get(r.commit) ?? 0) + 1;
  count.set(r.commit, n);
  const id = `${r.commit}#${n}`;
  byId[id] = r;
  blocks.push(`[${id}] ${r.date} · ${r.lens} · ${r.title}\n  principle: ${r.principle}\n  evidence: ${r.evidence}\n  signal: ${r.signal}`);
}
writeFileSync(join(dir, 'digest.txt'), blocks.join('\n\n') + '\n');
writeFileSync(join(dir, 'findings-by-id.json'), JSON.stringify(byId));
console.log(`${repo}: ${recs.length} findings -> digest.txt (${Math.round(blocks.join('\n\n').length / 1024)} KB)`);
