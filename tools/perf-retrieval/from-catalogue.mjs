#!/usr/bin/env node
// Turn a catalogue page (<Project>/index.html from the optimization-findings repo) into draft cards.
//
//   node tools/perf-retrieval/from-catalogue.mjs <path/to/index.html> <repo-name>
//
// Writes .cache/work/<repo>/cards.json in the shape prepare-dedupe.mjs expects. Each article's
// <pre class="before"> / <pre class="after"> pair becomes the card's generic example.

import { readFileSync, writeFileSync, mkdirSync } from 'node:fs';
import { join, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';
import { LENSES } from './library.mjs';

const ROOT = join(dirname(fileURLToPath(import.meta.url)), '..', '..');
const [file, repo] = process.argv.slice(2);
if (!file || !repo) { console.error('usage: from-catalogue.mjs <index.html> <repo-name>'); process.exit(2); }

// Catalogue section slug -> library lens.
const LENS = {
  algorithms: 'algorithms', algo: 'algorithms', laziness: 'laziness', lazy: 'laziness', amortization: 'amortization',
  caching: 'caching', cache: 'caching', lut: 'lookup-tables', branch: 'branching-fast-paths',
  cpu: 'cpu-microopt', arith: 'cpu-microopt', compiler: 'compiler-build', build: 'compiler-build', simd: 'simd',
  dsp: 'signal-processing', bitstream: 'compression', compression: 'compression',
  'memory-layout': 'memory-layout', mem: 'memory-layout', allocation: 'allocation', alloc: 'allocation',
  concurrency: 'concurrency', scheduling: 'scheduling', io: 'io', networking: 'networking',
  gpu: 'gpu-rendering', shader: 'gpu-rendering', jit: 'jit-interpreters', platform: 'platform', observability: 'observability', other: 'other',
};
const lenses = new Set(LENSES.map(([n]) => n));
const ENT = { amp: '&', lt: '<', gt: '>', quot: '"', apos: "'", nbsp: ' ', sup2: '²', sup3: '³', times: '×', mdash: '—', ndash: '–', hellip: '…', rarr: '→', larr: '←', le: '≤', ge: '≥', micro: 'µ', middot: '·', ldquo: '“', rdquo: '”', lsquo: '‘', rsquo: '’', asymp: '≈', minus: '−', deg: '°', frac12: '½', ne: '≠', pi: 'π', plusmn: '±' };
const ents = (s) => s
  .replace(/&#x([0-9a-f]+);/gi, (_, n) => String.fromCodePoint(parseInt(n, 16)))
  .replace(/&#(\d+);/g, (_, n) => String.fromCodePoint(+n))
  .replace(/&(\w+);/g, (m, n) => ENT[n] ?? m);
const text = (h) => ents((h || '')
  .replace(/<\/li>\s*<li[^>]*>/g, ' • ').replace(/<\/p>\s*<p[^>]*>/g, ' ')
  .replace(/<\/?code>/g, '`').replace(/<h4>[^<]*<\/h4>/g, '').replace(/<[^>]+>/g, '')).replace(/\s+/g, ' ').trim();
const code = (h) => ents((h || '').replace(/<[^>]+>/g, '')).replace(/\r/g, '').replace(/^\n+|\s+$/g, '');
const grab = (a, re) => { const m = a.match(re); return m ? m[1] : ''; };

const html = readFileSync(file, 'utf8');
const cards = []; const problems = [];
for (const a of html.match(/<article[\s\S]*?<\/article>/g) || []) {
  const cat = grab(a, /data-cat="([^"]*)"/);
  const lens = LENS[cat];
  const title = text(grab(a, /<h3[^>]*>([\s\S]*?)<\/h3>/));
  if (!lens || !lenses.has(lens)) { problems.push(`unmapped category "${cat}": ${title}`); continue; }
  const before = code(grab(a, /<pre class="before">([\s\S]*?)<\/pre>/));
  const after = code(grab(a, /<pre class="after">([\s\S]*?)<\/pre>/));
  const card = {
    title, lens,
    principle: text(grab(a, /<p class="principle">([\s\S]*?)<\/p>/)),
    why: text(grab(a, /<div class="why">([\s\S]*?)<\/div>/)),
    applies: text(grab(a, /<div class="apply">([\s\S]*?)<\/div>/)),
    pitfall: text(grab(a, /<p class="pitfall">([\s\S]*?)<\/p>/)).replace(/^Watch out:\s*/, ''),
    evidence: text(grab(a, /<div class="evidence">([\s\S]*?)<\/div>/)),
    examples: before && after ? [{ generic: true, before, after }] : [],
    catalogueId: grab(a, / id="([^"]*)"/),
  };
  for (const k of ['title', 'principle', 'why', 'applies', 'pitfall', 'evidence']) if (!card[k]) problems.push(`${card.catalogueId}: empty ${k}`);
  if (!card.examples.length) problems.push(`${card.catalogueId}: no before/after snippet`);
  cards.push(card);
}
const out = join(ROOT, '.cache', 'work', repo);
mkdirSync(out, { recursive: true });
writeFileSync(join(out, 'cards.json'), JSON.stringify(cards, null, 1));
for (const p of problems) console.log(p);
console.log(`${repo}: ${cards.length} cards, ${problems.length} problems`);
