#!/usr/bin/env node
// Build the labelled retrieval test set for one source project.
//
//   node tools/perf-retrieval/build-testset.mjs <project-name> <repo-dir-name>
//   e.g. build-testset.mjs curl curl
//        build-testset.mjs liquid-dsp liquid-dsp
//
// Every card cites the commits where its technique was applied. The code as it
// stood just BEFORE such a commit is a known true positive for that card: a
// reviewer looking at it should have proposed the technique. For each cited
// commit this script finds the functions the commit changed and records their
// text before and after.
//
// Reads   skills/perf-opportunities/references/cards/*.md, .cache/repos/<repo>
// Writes  .cache/work/testset/<project>.jsonl      one record per (card, commit, function), with code
//         tools/perf-retrieval/testset/<project>.manifest.tsv   the same without code (committed)

import { execFileSync } from 'node:child_process';
import { mkdirSync, writeFileSync } from 'node:fs';
import { join, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';
import { loadLibrary } from './library.mjs';

const HERE = dirname(fileURLToPath(import.meta.url));
const ROOT = join(HERE, '..', '..');
const [project, repoName] = process.argv.slice(2);
if (!project || !repoName) { console.error('usage: build-testset.mjs <project-name> <repo-dir-name>'); process.exit(2); }
const repoDir = join(ROOT, '.cache', 'repos', repoName);

const MAX_FUNCS_PER_COMMIT = 12;   // broader commits are refactors or sweeps: too noisy to label
const MAX_FUNC_LINES = 400;
const SOURCE = /\.(c|h|cc|cpp|hpp)$/;

function git(args, opts = {}) {
  try {
    return execFileSync('git', ['-C', repoDir, ...args], { encoding: 'utf8', maxBuffer: 1 << 28, stdio: ['ignore', 'pipe', 'ignore'], ...opts });
  } catch { return null; }
}

/** Evidence text that belongs to `project`, per card: its own cards plus cards it was folded into. */
function evidenceFor(project) {
  const out = [];
  for (const p of loadLibrary()) {
    for (const c of p.cards) {
      const parts = c.evidence.split(/ • (?=Also seen in )/);
      if (c.source.toLowerCase() === project.toLowerCase()) out.push({ card: c.id, folded: null, text: parts[0] });
      for (const part of parts.slice(1)) {
        const m = /^Also seen in ([^(:]+?) \(([a-z0-9]+-\d+)\): (.*)$/s.exec(part);
        if (m && m[1].toLowerCase() === project.toLowerCase()) out.push({ card: c.id, folded: m[2], text: m[3] });
      }
    }
  }
  return out;
}

const resolved = new Map();
function resolve(hash) {
  if (!resolved.has(hash)) {
    const full = git(['rev-parse', '--verify', '--quiet', `${hash}^{commit}`]);
    resolved.set(hash, full ? full.trim() : null);
  }
  return resolved.get(hash);
}

/**
 * Top-level function bodies in C-family source, found by the convention the
 * target repos follow: the opening and closing braces of a function sit in
 * column 0. Returns [{ name, start, end }] with 1-based inclusive lines.
 */
function functions(text) {
  const lines = text.split('\n');
  const out = [];
  for (let i = 0; i < lines.length; i++) {
    if (!/^\{\s*$/.test(lines[i])) continue;
    let end = -1;
    for (let j = i + 1; j < lines.length; j++) {
      if (/^\}/.test(lines[j])) { end = j; break; }
      if (/^\{\s*$/.test(lines[j])) break;
    }
    if (end < 0) continue;
    // Walk back over the signature: stop at a blank line, a preprocessor line,
    // or the end of a previous declaration or block.
    let start = i;
    while (start > 0) {
      const prev = lines[start - 1];
      if (/^\s*$/.test(prev) || /^#/.test(prev) || /[;}]\s*$/.test(prev) || /\*\/\s*$/.test(prev)) break;
      start--;
    }
    const sig = lines.slice(start, i).join(' ');
    const m = /([A-Za-z_][A-Za-z0-9_]*)\s*\([^()]*(?:\([^()]*\)[^()]*)*\)\s*$/.exec(sig.replace(/\s+/g, ' ').trim());
    if (!m || /^(if|for|while|switch|struct|union|enum)$/.test(m[1])) { i = end; continue; }
    out.push({ name: m[1], start: start + 1, end: end + 1 });
    i = end;
  }
  return out;
}

/** Changed line ranges on the old side of a commit, per file. */
function oldSideHunks(full) {
  const diff = git(['show', '--format=', '--unified=0', '--no-renames', full]);
  const files = new Map();
  if (!diff) return files;
  let path = null;
  for (const line of diff.split('\n')) {
    let m;
    if ((m = /^--- a\/(.+)$/.exec(line))) { path = m[1]; continue; }
    if (/^--- \/dev\/null/.test(line)) { path = null; continue; }
    if ((m = /^@@ -(\d+)(?:,(\d+))? \+/.exec(line)) && path) {
      const start = Number(m[1]);
      const len = m[2] === undefined ? 1 : Number(m[2]);
      // A pure insertion (len 0) sits after line `start`; treat it as touching that line.
      const range = len === 0 ? [start, start + 1] : [start, start + len - 1];
      if (!files.has(path)) files.set(path, []);
      files.get(path).push(range);
    }
  }
  return files;
}

const records = [];
const stats = { cards: 0, hashes: 0, resolved: 0, usable: 0, broad: 0, noFunction: 0 };
const cardsWithRecords = new Set();

for (const ev of evidenceFor(project)) {
  stats.cards++;
  const hashes = [...new Set(ev.text.match(/\b[0-9a-f]{7,12}\b/g) ?? [])].filter((h) => /[a-f]/.test(h) && /\d/.test(h));
  for (const h of hashes) {
    stats.hashes++;
    const full = resolve(h);
    if (!full) continue;
    stats.resolved++;
    const date = (git(['show', '-s', '--format=%ad', '--date=short', full]) ?? '').trim();
    const found = [];
    for (const [path, ranges] of oldSideHunks(full)) {
      if (!SOURCE.test(path)) continue;
      const before = git(['show', `${full}^:${path}`]);
      if (before === null) continue;
      const after = git(['show', `${full}:${path}`]);
      const afterFns = after ? functions(after) : [];
      const afterLines = after ? after.split('\n') : [];
      const beforeLines = before.split('\n');
      for (const fn of functions(before)) {
        if (!ranges.some(([a, b]) => a <= fn.end && b >= fn.start)) continue;
        if (fn.end - fn.start + 1 > MAX_FUNC_LINES) continue;
        const same = afterFns.find((f) => f.name === fn.name);
        found.push({
          card: ev.card, folded: ev.folded, project, commit: full.slice(0, 10), date, path,
          function: fn.name, start: fn.start, end: fn.end,
          before: beforeLines.slice(fn.start - 1, fn.end).join('\n'),
          after: same ? afterLines.slice(same.start - 1, same.end).join('\n') : null,
        });
      }
    }
    if (!found.length) { stats.noFunction++; continue; }
    if (found.length > MAX_FUNCS_PER_COMMIT) { stats.broad++; continue; }
    stats.usable++;
    cardsWithRecords.add(ev.card);
    records.push(...found.filter((r) => r.after !== r.before));
  }
}

mkdirSync(join(ROOT, '.cache', 'work', 'testset'), { recursive: true });
mkdirSync(join(HERE, 'testset'), { recursive: true });
writeFileSync(join(ROOT, '.cache', 'work', 'testset', `${project}.jsonl`), records.map((r) => JSON.stringify(r)).join('\n') + '\n');
writeFileSync(join(HERE, 'testset', `${project}.manifest.tsv`),
  'card\tfolded_from\tcommit\tdate\tpath\tfunction\tstart\tend\n' +
  records.map((r) => [r.card, r.folded ?? '', r.commit, r.date, r.path, r.function, r.start, r.end].join('\t')).join('\n') + '\n');

console.log(`${project}: ${records.length} labelled functions from ${stats.usable} commits, covering ${cardsWithRecords.size} of ${stats.cards} cards`);
console.log(`  cited hashes ${stats.hashes}, resolved ${stats.resolved}, skipped as too broad ${stats.broad}, no changed function found ${stats.noFunction}`);
