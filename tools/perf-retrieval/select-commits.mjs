#!/usr/bin/env node
// List commits whose message suggests performance work, for triage.
//
//   node tools/perf-retrieval/select-commits.mjs <repo-name>
//
// Reads  .cache/repos/<repo-name>
// Writes .cache/work/<repo-name>/candidates.tsv   (hash, date, +lines, -lines, files, subject)
//
// The pattern is deliberately broad: a triage pass decides which of these are
// real performance changes, so a miss here is worse than a false hit.

import { execFileSync } from 'node:child_process';
import { mkdirSync, writeFileSync } from 'node:fs';
import { join, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';

const ROOT = join(dirname(fileURLToPath(import.meta.url)), '..', '..');
const repo = process.argv[2];
if (!repo) { console.error('usage: select-commits.mjs <repo-name>'); process.exit(2); }
const repoDir = join(ROOT, '.cache', 'repos', repo);
const outDir = join(ROOT, '.cache', 'work', repo);

const PATTERN = [
  'optimi[sz]', 'faster', 'speed', '\\bperf', '\\bfast', 'slow', 'quicker', 'cheaper', '\\befficien',
  'simd\\b', 'neon', 'sse[0-9]?\\b', 'avx', 'altivec', 'helium', '\\bmve\\b', '\\brvv\\b', 'intrinsic', 'vectori[sz]', '\\basm\\b', 'assembly',
  'inlin', 'unroll', 'hoist', 'precomput', 'lookup', '\\btables?\\b', 'branchless', 'mispredict',
  'cache', 'malloc', 'alloca', 'allocation', 'memcpy', 'memmove', 'memset', '\\bcop(y|ies|ying)\\b',
  'avoid', 'redundan', 'unnecessar', 'needless', 'overhead', 'complexity', 'cycles', '\\bmips\\b', 'latency', 'throughput',
  'lazy', 'lazily', 'reuse', 'recomput', 'denormal', 'alignment', 'aligned', 'prefetch', 'restrict', 'O\\(n',
].join('|');

const git = (...args) => execFileSync('git', ['-C', repoDir, ...args], { encoding: 'utf8', maxBuffer: 1 << 28 });

const SEP = '\x1e';
const log = git('log', '--no-merges', '-i', '-E', `--grep=${PATTERN}`, '--date=short', `--format=${SEP}%h\t%ad\t%s`, '--numstat');
const rows = [];
for (const chunk of log.split(SEP).slice(1)) {
  const [head, ...rest] = chunk.split('\n');
  const [hash, date, subject] = head.split('\t');
  let add = 0, del = 0; const files = [];
  for (const line of rest) {
    const m = /^(\d+|-)\t(\d+|-)\t(.+)$/.exec(line);
    if (!m) continue;
    add += Number(m[1]) || 0; del += Number(m[2]) || 0; files.push(m[3]);
  }
  // Source files only: a change that touches no code cannot yield a before/after.
  const code = files.filter((f) => /\.(c|h|cc|cpp|hpp|s|S|asm|py|orc|proto|in)$/.test(f) || /CMakeLists|configure|Makefile|makefile/.test(f));
  if (!code.length) continue;
  const shown = code.slice(0, 4).join(' ') + (code.length > 4 ? ` (+${code.length - 4})` : '');
  rows.push([hash, date, add, del, shown, subject.replace(/\t/g, ' ')].join('\t'));
}
mkdirSync(outDir, { recursive: true });
writeFileSync(join(outDir, 'candidates.tsv'), rows.join('\n') + '\n');
console.log(`${repo}: ${rows.length} candidate commits -> .cache/work/${repo}/candidates.tsv`);
