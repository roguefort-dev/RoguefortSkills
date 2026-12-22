#!/usr/bin/env node
// Assign final ids to the new projects' draft cards and write the inputs for
// the duplicate-detection pass.
//
//   node tools/perf-retrieval/prepare-dedupe.mjs
//
// Reads  .cache/work/<repo>/cards.json for every project in NEW_PROJECTS
// Writes .cache/work/dedupe/new-cards.json          all new cards with their ids
//        .cache/work/dedupe/bucket-NN.txt           new cards plus the existing index lines to compare against
//
// A bucket holds one or more lenses. Duplicates are looked for within a lens:
// among the new cards themselves and against the existing library.

import { readFileSync, writeFileSync, mkdirSync, rmSync, existsSync } from 'node:fs';
import { join, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';
import { LENSES, REFS } from './library.mjs';

const ROOT = join(dirname(fileURLToPath(import.meta.url)), '..', '..');
// The projects being added in the current run; earlier ones are already in the library.
export const NEW_PROJECTS = [
  { repo: 'fidelityfx', prefix: 'ffx', name: 'FidelityFX', url: 'https://github.com/GPUOpen-Effects', license: 'MIT' },
  { repo: 'webglnoise', prefix: 'wgn', name: 'webgl-noise', url: 'https://github.com/ashima/webgl-noise', license: 'MIT' },
  { repo: 'fastnoiselite', prefix: 'fnl', name: 'FastNoiseLite', url: 'https://github.com/Auburn/FastNoiseLite', license: 'MIT' },
  { repo: 'filament', prefix: 'filament', name: 'Filament', url: 'https://github.com/google/filament', license: 'Apache-2.0' },
  { repo: 'xxhash', prefix: 'xxhash', name: 'xxHash', url: 'https://github.com/Cyan4973/xxHash', license: 'BSD-2-Clause' },
  { repo: 'mimalloc', prefix: 'mimalloc', name: 'mimalloc', url: 'https://github.com/microsoft/mimalloc', license: 'MIT' },
  { repo: 'lz4', prefix: 'lz4', name: 'LZ4', url: 'https://github.com/lz4/lz4', license: 'BSD-2-Clause (library), GPL-2.0-or-later (programs)' },
];
const BUCKET_MAX_BYTES = 170_000;

if (process.argv[1] && fileURLToPath(import.meta.url) === process.argv[1]) {
  const lensOrder = new Map(LENSES.map(([n], i) => [n, i]));
  const all = [];
  for (const p of NEW_PROJECTS) {
    const path = join(ROOT, '.cache', 'work', p.repo, 'cards.json');
    if (!existsSync(path)) { console.error(`missing ${path}`); process.exit(1); }
    const cards = JSON.parse(readFileSync(path, 'utf8'))
      .map((c, i) => ({ c, i }))
      .sort((a, b) => lensOrder.get(a.c.lens) - lensOrder.get(b.c.lens) || a.i - b.i)
      .map(({ c }, n) => ({ id: `${p.prefix}-${String(n + 1).padStart(3, '0')}`, prefix: p.prefix, source: p.name, ...c }));
    all.push(...cards);
    console.log(`${p.name}: ${cards.length} cards`);
  }
  const out = join(ROOT, '.cache', 'work', 'dedupe');
  rmSync(out, { recursive: true, force: true });
  mkdirSync(out, { recursive: true });
  writeFileSync(join(out, 'new-cards.json'), JSON.stringify(all, null, 1));

  // One section per lens that has new cards, then pack sections into buckets.
  const sections = [];
  for (const [lens] of LENSES) {
    const fresh = all.filter((c) => c.lens === lens);
    if (!fresh.length) continue;
    const indexPath = join(REFS, 'index', `${lens}.md`);
    const existing = (existsSync(indexPath) ? readFileSync(indexPath, 'utf8') : '').replace(/\r\n/g, '\n').split('\n').filter((l) => l.startsWith('- ')).map((l) => l.slice(2));
    const text = [
      `######## LENS: ${lens}`, '',
      `## NEW cards in this lens (${fresh.length})`, '',
      ...fresh.map((c) => `${c.id} | ${c.title} | ${c.principle}`), '',
      `## EXISTING library cards in this lens (${existing.length})`, '',
      ...existing, '',
    ].join('\n');
    sections.push({ lens, text, fresh: fresh.length });
  }
  const buckets = [[]];
  let size = 0;
  for (const s of sections) {
    if (buckets.at(-1).length && size + s.text.length > BUCKET_MAX_BYTES) { buckets.push([]); size = 0; }
    buckets.at(-1).push(s); size += s.text.length;
  }
  buckets.forEach((b, i) => {
    const name = `bucket-${String(i + 1).padStart(2, '0')}`;
    writeFileSync(join(out, `${name}.txt`), b.map((s) => s.text).join('\n'));
    console.log(`${name}: ${b.map((s) => `${s.lens} (${s.fresh} new)`).join(', ')} — ${Math.round(b.reduce((n, s) => n + s.text.length, 0) / 1024)} KB`);
  });
}
