#!/usr/bin/env node
// Technique-library tool for skills/perf-opportunities/references.
//
// The card files (references/cards/<prefix>.md) are the source of truth.
// Everything else in references/ (index/<lens>.md, README.md, the header of
// each cards file) is derived from them by this tool.
//
//   node tools/perf-retrieval/library.mjs check     validate every card
//   node tools/perf-retrieval/library.mjs build     rewrite index/ and README.md
//   node tools/perf-retrieval/library.mjs build --dry   report what would change
//   node tools/perf-retrieval/library.mjs json      dump all cards as JSON (stdout)

import { readFileSync, writeFileSync, readdirSync, existsSync } from 'node:fs';
import { join, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';

const HERE = dirname(fileURLToPath(import.meta.url));
export const REFS = join(HERE, '..', '..', 'skills', 'perf-opportunities', 'references');

// Lens order and descriptions as they appear in references/README.md.
export const LENSES = [
  ['algorithms', 'Complexity fixes, container choice, hidden quadratics, indexing, hashing, search and sort.'],
  ['laziness', 'Not doing work: deferral, dirty flags, early exit, skip-when-unchanged, compute on demand.'],
  ['amortization', 'Batching, bulk operations, incremental work spread over time, growth policies.'],
  ['caching', 'Memoization, result and object caches, invalidation, eviction, cache keys.'],
  ['lookup-tables', 'Precomputed tables, decode tables, dispatch tables, table-driven logic.'],
  ['branching-fast-paths', 'Fast paths for the common case, branch removal, specialisation, predictable control flow.'],
  ['cpu-microopt', 'Instruction-level savings, inlining, code size, memory-level parallelism, prefetch, arithmetic tricks.'],
  ['compiler-build', 'Compiler flags, LTO/PGO, attributes, templates, constant folding, helping the optimiser.'],
  ['simd', 'Vectorisation, intrinsics, data-parallel kernels, runtime CPU dispatch.'],
  ['memory-layout', 'Struct packing, cache locality, hot/cold splitting, compact encodings, indirection removal.'],
  ['allocation', 'Avoiding heap traffic: pools, arenas, reuse, stack and inline storage, sizing.'],
  ['concurrency', 'Threads, locks, lock-free and per-thread structures, contention, false sharing, NUMA/topology.'],
  ['scheduling', 'Event scheduling, task queues, timers, pacing, latency and fairness.'],
  ['io', 'File and device I/O: syscalls, buffering, async and vectored I/O, mmap, read-ahead.'],
  ['networking', 'Sockets, protocol handling, connection reuse, buffering, TLS, kernel network features.'],
  ['storage-engine', 'Persistence, logs, compaction, LSM trees, on-disk formats, filters, replication and recovery.'],
  ['jit-interpreters', 'Interpreter dispatch, bytecode design, JIT/recompiler code generation, block caches.'],
  ['gpu-rendering', 'Draw-call and state batching, texture and shader caches, pipelines, presentation, UI redraw.'],
  ['query-planning', 'Cost-based choice of execution strategy, predicate handling, plan rewrites.'],
  ['compression', 'Lightweight encodings, per-block codec choice, operating on encoded data, bit readers and writers, entropy coding.'],
  ['signal-processing', 'Transforms, filters, resampling and other numeric kernels over samples and pixels.'],
  ['batch-processing', 'Vectorised execution: batch-at-a-time loops, per-batch checks, typed arrays over boxed values.'],
  ['platform', 'OS- and hardware-specific features, per-platform paths, power and mobile constraints.'],
  ['observability', 'Cheap instrumentation, counters, profiling hooks, benchmarks that guard performance.'],
  ['other', 'Techniques that fit no other lens.'],
];
const LENS_NAMES = new Set(LENSES.map(([n]) => n));

const FIELD_PREFIX = ['### ', 'Lens: ', 'Principle: ', 'Why it is faster: ', 'Applies elsewhere: ', 'Watch out: ', 'Seen in '];
// Optional eighth line. Entries are joined with ' • '; ids in backticks link to the technique that does better there.
export const LIMITS_PREFIX = "Where it doesn't help: ";
export const limitLinks = (s) => [...s.matchAll(/`([a-z0-9]+-\d{3,})`/g)].map((m) => m[1]);
const INDEX_PRINCIPLE_MAX = 210;
const INDEX_FIRST_SENTENCE_MIN = 40;

const read = (p) => readFileSync(p, 'utf8').replace(/\r\n/g, '\n');

/** Parse one cards file. Returns { prefix, project, cards, errors }. */
export function parseCardsFile(path, prefix) {
  const lines = read(path).split('\n');
  const errors = [];
  const cards = [];
  let i = 0;
  while (i < lines.length && !lines[i].startsWith('### ')) i++;
  while (i < lines.length) {
    if (lines[i] === '') { i++; continue; }
    const block = lines.slice(i, i + 7);
    const where = `${prefix}.md:${i + 1}`;
    const head = /^### ([a-z0-9]+)-(\d{3,}) — (.+)$/.exec(block[0] ?? '');
    if (!head) { errors.push(`${where}: expected a card heading, got: ${(block[0] ?? '').slice(0, 60)}`); i++; continue; }
    const id = `${head[1]}-${head[2]}`;
    if (head[1] !== prefix) errors.push(`${where}: id ${id} does not match file prefix ${prefix}`);
    for (let k = 1; k < 7; k++) {
      if (!(block[k] ?? '').startsWith(FIELD_PREFIX[k])) errors.push(`${where}: ${id} line ${k + 1} should start with "${FIELD_PREFIX[k]}"`);
    }
    const hasLimits = (lines[i + 7] ?? '').startsWith(LIMITS_PREFIX);
    const size = hasLimits ? 8 : 7;
    { const w = block.find((l) => l?.startsWith('Watch out: ')) ?? ''; for (let a = 0; a + 160 <= w.length; a += 40) if (w.indexOf(w.slice(a, a + 80), a + 80) > 0) { errors.push(`${where}: ${id} says the same passage twice in "Watch out"`); break; } }
    if (lines[i + size] !== undefined && lines[i + size] !== '') errors.push(`${where}: ${id} is not followed by a blank line (a card is 7 lines, or 8 with "${LIMITS_PREFIX.trim()}")`);
    const meta = (block[1] ?? '').slice('Lens: '.length).split(' · ');
    const lens = meta[0];
    const source = (meta.find((m) => m.startsWith('Source: ')) ?? '').slice('Source: '.length);
    const also = (meta.find((m) => m.startsWith('Also: ')) ?? '').slice('Also: '.length);
    if (!LENS_NAMES.has(lens)) errors.push(`${where}: ${id} has unknown lens "${lens}"`);
    if (!source) errors.push(`${where}: ${id} has no Source`);
    const seen = /^Seen in ([^:]+): (.*)$/.exec(block[6] ?? '');
    cards.push({
      id, prefix, num: Number(head[2]), title: head[3], lens, source,
      also: also ? also.split(', ') : [],
      principle: (block[2] ?? '').slice('Principle: '.length),
      why: (block[3] ?? '').slice('Why it is faster: '.length),
      applies: (block[4] ?? '').slice('Applies elsewhere: '.length),
      pitfall: (block[5] ?? '').slice('Watch out: '.length),
      evidence: seen ? seen[2] : '',
      limits: hasLimits ? lines[i + 7].slice(LIMITS_PREFIX.length) : '',
    });
    i += size;
  }
  const ids = new Set();
  for (const c of cards) { if (ids.has(c.id)) errors.push(`${prefix}.md: duplicate id ${c.id}`); ids.add(c.id); }
  return { prefix, project: cards[0]?.source ?? prefix, cards, errors };
}

export function loadLibrary() {
  const dir = join(REFS, 'cards');
  const files = readdirSync(dir).filter((f) => f.endsWith('.md')).sort();
  return files.map((f) => parseCardsFile(join(dir, f), f.slice(0, -3)));
}

/**
 * Principle text for the index line: the first sentence, or the whole
 * principle when the first sentence is too short to mean anything alone,
 * cut at a word boundary when long.
 */
function indexPrinciple(principle) {
  const m = /^(.*?[.!?])(?=\s|$)/.exec(principle);
  let s = m ? m[1] : principle;
  if (s.length < INDEX_FIRST_SENTENCE_MIN) s = principle;
  if (s.length > INDEX_PRINCIPLE_MAX) {
    s = s.slice(0, INDEX_PRINCIPLE_MAX - 1);
    s = s.slice(0, s.lastIndexOf(' ')) + '…';
  }
  return s;
}

/** Pages of references/paths/ for each card, written by paths.mjs build. */
const ON_PAGES = join(HERE, 'paths', 'on-pages.json');
function pageMark(id, on) {
  const p = on[id];
  return !p ? '' : p.length > 8 ? ` [on ${p.length} paths: search the id in ../paths/]` : ` [path: ${p.join(', ')}]`;
}

function render(projects) {
  const out = new Map();
  const on = existsSync(ON_PAGES) ? JSON.parse(read(ON_PAGES)) : {};
  const all = projects.flatMap((p) => p.cards);
  // One "Also seen in <Project> (<id>)" marker per card folded into another.
  const folded = all.reduce((n, c) => n + (c.evidence.match(/• Also seen in /g) ?? []).length, 0);

  for (const [lens, covers] of LENSES) {
    const cards = all.filter((c) => c.lens === lens);
    if (!cards.length) continue; // a lens with no cards yet gets no index file
    const lines = cards.map((c) => `- ${c.id} | ${c.title} | ${indexPrinciple(c.principle)}${c.also.length ? ` (also: ${c.also.join(', ')})` : ''}${pageMark(c.id, on)}`);
    out.set(join('index', `${lens}.md`),
      `# Lens: ${lens} (${cards.length} techniques)\n\n${covers}\n\nFormat: \`id | title | principle (first sentence)\`. \`[path: x]\` names the page of \`../paths/\` where the technique was measured against others for the same problem; a line without it was not compared. The id prefix names the cards file: \`../cards/<prefix>.md\`.\n\n${lines.join('\n')}\n`);
  }

  const byName = [...projects].sort((a, b) => a.project.toLowerCase().localeCompare(b.project.toLowerCase()));
  out.set('README.md', [
    '# Technique library', '',
    `${all.length} distinct optimization techniques mined from the commit histories of ${projects.length} performance-critical open-source projects. When several projects shipped the same technique, it has one card whose "Seen in" line credits every project (${folded} cross-project duplicates folded).`, '',
    '## Lenses (index/<lens>.md)', '',
    '| Lens | Techniques | Covers |', '|---|---|---|',
    ...LENSES.filter(([lens]) => all.some((c) => c.lens === lens)).map(([lens, covers]) => `| ${lens} | ${all.filter((c) => c.lens === lens).length} | ${covers} |`), '',
    '## Sources (cards/<prefix>.md)', '',
    '| Project | Id prefix | Techniques |', '|---|---|---|',
    ...byName.map((p) => `| ${p.project} | ${p.prefix} | ${p.cards.length} |`), '',
  ].join('\n'));
  return out;
}

function main() {
  const cmd = process.argv[2];
  const projects = loadLibrary();
  const errors = projects.flatMap((p) => p.errors);
  const known = new Set(projects.flatMap((p) => p.cards).map((c) => c.id));
  for (const c of projects.flatMap((p) => p.cards)) for (const to of limitLinks(c.limits)) {
    if (!known.has(to)) errors.push(`${c.id}: "${LIMITS_PREFIX.trim()}" links to ${to}, which has no card`);
    if (to === c.id) errors.push(`${c.id}: "${LIMITS_PREFIX.trim()}" links to itself`);
  }
  const total = projects.reduce((n, p) => n + p.cards.length, 0);

  if (cmd === 'json') {
    process.stdout.write(JSON.stringify(projects.flatMap((p) => p.cards)));
    return;
  }
  if (cmd === 'check' || cmd === 'build') {
    for (const e of errors) console.error(e);
    console.log(`${total} cards in ${projects.length} projects, ${errors.length} format errors`);
    if (errors.length) process.exit(1);
    if (cmd === 'check') return;
    const dry = process.argv.includes('--dry');
    let changed = 0;
    for (const [rel, text] of render(projects)) {
      const path = join(REFS, rel);
      const old = existsSync(path) ? read(path) : null;
      if (old === text) continue;
      changed++;
      if (dry) {
        const a = (old ?? '').split('\n'), b = text.split('\n');
        const at = a.findIndex((l, k) => l !== b[k]);
        console.log(`would change ${rel} (first difference at line ${at + 1})\n  old: ${(a[at] ?? '').slice(0, 300)}\n  new: ${(b[at] ?? '').slice(0, 300)}`);
      } else {
        writeFileSync(path, text);
        console.log(`wrote ${rel}`);
      }
    }
    console.log(changed ? `${changed} derived files ${dry ? 'differ' : 'rewritten'}` : 'derived files already up to date');
    return;
  }
  console.error('usage: library.mjs check | build [--dry] | json');
  process.exit(2);
}

if (process.argv[1] && fileURLToPath(import.meta.url) === process.argv[1]) main();
