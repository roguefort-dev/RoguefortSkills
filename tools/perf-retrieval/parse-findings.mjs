#!/usr/bin/env node
// Parse and validate the findings written by the extraction pass.
//
//   node tools/perf-retrieval/parse-findings.mjs <repo-name>
//
// Reads  .cache/work/<repo>/findings/batch-NN.txt and batches/batch-NN.tsv
// Writes .cache/work/<repo>/findings.jsonl   (perf: yes records only)
// Reports commits that are missing from the findings or malformed.

import { readFileSync, writeFileSync, readdirSync, existsSync } from 'node:fs';
import { join, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';
import { LENSES } from './library.mjs';

const ROOT = join(dirname(fileURLToPath(import.meta.url)), '..', '..');
const repo = process.argv[2];
const dir = join(ROOT, '.cache', 'work', repo);
const lenses = new Set(LENSES.map(([n]) => n));
const FIELDS = ['commit', 'date', 'perf', 'title', 'lens', 'principle', 'why', 'evidence', 'signal', 'language', 'file', 'function'];

export function parseFindings(text) {
  const records = [];
  for (const chunk of text.replace(/\r\n/g, '\n').split(/^=====\s*$/m)) {
    if (!chunk.trim()) continue;
    const [head, rest = ''] = chunk.split(/^--- before\s*$/m);
    const [before = '', after = ''] = rest.split(/^--- after\s*$/m);
    const rec = {};
    for (const line of head.split('\n')) {
      const m = /^([a-z]+): ?(.*)$/.exec(line);
      if (m) rec[m[1]] = m[2].trim();
    }
    rec.before = before.replace(/^\n+|\s+$/g, '');
    rec.after = after.replace(/^\n+|\s+$/g, '');
    records.push(rec);
  }
  return records;
}

if (process.argv[1] && fileURLToPath(import.meta.url) === process.argv[1]) {
  const out = [];
  const problems = [];
  let no = 0, batchesDone = 0;
  const batchFiles = readdirSync(join(dir, 'batches')).sort();
  for (const b of batchFiles) {
    const name = b.replace('.tsv', '');
    const want = readFileSync(join(dir, 'batches', b), 'utf8').trim().split('\n').map((l) => l.split('\t')[0]);
    const path = join(dir, 'findings', `${name}.txt`);
    if (!existsSync(path)) { problems.push(`${name}: no findings file yet`); continue; }
    batchesDone++;
    const recs = parseFindings(readFileSync(path, 'utf8'));
    const seen = new Set(recs.map((r) => r.commit));
    for (const h of want) if (!seen.has(h)) problems.push(`${name}: commit ${h} has no record`);
    for (const r of recs) {
      if (!want.includes(r.commit)) { problems.push(`${name}: record for ${r.commit} is not in the batch`); continue; }
      if (r.perf === 'no') { no++; continue; }
      const missing = FIELDS.filter((f) => !r[f]);
      if (missing.length) problems.push(`${name}: ${r.commit} missing ${missing.join(', ')}`);
      if (r.lens && !lenses.has(r.lens)) problems.push(`${name}: ${r.commit} unknown lens "${r.lens}"`);
      if (!r.before || !r.after) problems.push(`${name}: ${r.commit} has an empty before or after`);
      out.push({ repo, batch: name, ...r });
    }
  }
  writeFileSync(join(dir, 'findings.jsonl'), out.map((r) => JSON.stringify(r)).join('\n') + '\n');
  for (const p of problems) console.log(p);
  console.log(`${repo}: ${batchesDone}/${batchFiles.length} batches, ${out.length} performance findings, ${no} rejected as not performance, ${problems.length} problems`);
}
