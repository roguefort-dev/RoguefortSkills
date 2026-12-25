#!/usr/bin/env node
// Apply benchmark verdicts, folds and generic snippets to the library.
//
//   node tools/perf-retrieval/prune.mjs [--dry]
//
// Reads  tools/perf-retrieval/verdicts/prune/*.json     [{ drop, winner, start, result }]
//            a head-to-head benchmark on a shared starting point; the loser's card is removed
//        tools/perf-retrieval/verdicts/fold/*.json      [{ dup, canonical, why }]
//            the same technique on two cards; the duplicate is folded into the canonical card
//        tools/perf-retrieval/verdicts/snippets/*.json  { "<card id>": { before, after } }
//            language-neutral before/after pseudocode, stored as the card's "Generic form" example
//        tools/perf-retrieval/verdicts/limits/*.json    { "<card id>": [{ when, use, result }] }
//            cases in which the technique does not help, for the card's "Where it doesn't help" line; `use` is the
//            id of the technique that does better there, or left out. An entry replaces the first measured
//            sentence in the card's pitfall. Links to a card that was folded or dropped follow its replacement
// Writes references/cards/<prefix>.md, references/examples/<prefix>.md, references/benchmarks.md
//
//            winner may be "original": the technique was slower than the plain code
//
// The cards are the source of truth: texts in them are corrected after a merge. So limits and snippets of earlier projects only fill
// cards that have none yet; those of the project named in prepare-dedupe.mjs (NEW_PROJECTS), the one being merged, are always written.
//
// Safe to re-run: verdicts whose card is already gone are skipped. Run `library.mjs build` afterwards.

import { readFileSync, writeFileSync, readdirSync, existsSync, mkdirSync } from 'node:fs';
import { join, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';
import { loadLibrary, REFS, limitLinks } from './library.mjs';
import { cardsFileText } from './add-projects.mjs';

const HERE = dirname(fileURLToPath(import.meta.url));
const dry = process.argv.includes('--dry');
const load = (sub) => {
  const dir = join(HERE, 'verdicts', sub);
  if (!existsSync(dir)) return [];
  return readdirSync(dir).filter((f) => f.endsWith('.json')).sort().map((f) => JSON.parse(readFileSync(join(dir, f), 'utf8')));
};
const merging = new Set([...(/NEW_PROJECTS = \[([\s\S]*?)\n\];/.exec(readFileSync(join(HERE, 'prepare-dedupe.mjs'), 'utf8'))?.[1] ?? '').matchAll(/prefix: '([^']+)'/g)].map((m) => m[1]));
/** [id, value, whether it comes from the project being merged] of each entry of a kind of verdict. */
const entriesOf = (sub) => {
  const dir = join(HERE, 'verdicts', sub);
  if (!existsSync(dir)) return [];
  return readdirSync(dir).filter((f) => f.endsWith('.json')).sort().flatMap((f) => Object.entries(JSON.parse(readFileSync(join(dir, f), 'utf8'))).map(([id, v]) => [id, v, merging.has(f.slice(0, -5))]));
};
const prefixOf = (id) => id.slice(0, id.lastIndexOf('-'));

const library = loadLibrary();
const byId = new Map(library.flatMap((p) => p.cards).map((c) => [c.id, c]));
const projectOf = new Map(library.map((p) => [p.prefix, p]));
const touched = new Set();
const removed = new Set();

// Examples files: prefix -> { order: [id], sections: Map(id -> { title, blocks: [text] }) }
const exDir = join(REFS, 'examples');
const examples = new Map();
const exTouched = new Set();
const exFile = (prefix) => {
  if (examples.has(prefix)) return examples.get(prefix);
  const file = { sections: new Map() };
  const path = join(exDir, `${prefix}.md`);
  if (existsSync(path)) {
    for (const part of readFileSync(path, 'utf8').replace(/\r\n/g, '\n').split(/^(?=## )/m).slice(1)) {
      const m = /^## ([a-z0-9]+-\d+) — (.*)\n/.exec(part);
      if (!m) throw new Error(`${prefix}.md: bad section heading: ${part.slice(0, 60)}`);
      const blocks = part.slice(m[0].length).split(/^(?=### )/m).map((b) => b.trim()).filter(Boolean);
      file.sections.set(m[1], { title: m[2], blocks });
    }
  }
  examples.set(prefix, file);
  return file;
};
const moveExamples = (from, to) => {
  const src = exFile(prefixOf(from));
  const s = src.sections.get(from);
  if (!s) return;
  src.sections.delete(from); exTouched.add(prefixOf(from));
  if (!to) return;
  const dst = exFile(prefixOf(to));
  const real = s.blocks.filter((b) => !b.startsWith('### Generic form'));
  // A canonical without a generic snippet inherits the duplicate's; one that has its own keeps it.
  const generic = s.blocks.filter((b) => b.startsWith('### Generic form'));
  const has = dst.sections.get(to)?.blocks.some((b) => b.startsWith('### Generic form'));
  if (!real.length && (has || !generic.length)) return;
  if (!dst.sections.has(to)) dst.sections.set(to, { title: byId.get(to).title, blocks: [] });
  if (!has) dst.sections.get(to).blocks.unshift(...generic.slice(0, 1));
  dst.sections.get(to).blocks.push(...real); exTouched.add(prefixOf(to));
};

// 1. Folds.
let folded = 0;
for (const { dup, canonical } of load('fold').flat()) {
  const d = byId.get(dup), c = byId.get(canonical);
  if (!d || removed.has(dup)) continue;
  if (!c || removed.has(canonical) || dup === canonical) { console.log(`fold skipped: ${dup} -> ${canonical}`); continue; }
  if (c.source !== d.source && !c.also.includes(d.source)) c.also.push(d.source);
  for (const a of d.also) if (a !== c.source && !c.also.includes(a)) c.also.push(a);
  c.evidence += ` • Also seen in ${d.source} (${d.id}): ${d.evidence}`;
  moveExamples(dup, canonical);
  removed.add(dup); touched.add(d.prefix); touched.add(c.prefix); folded++;
}

// 2. Benchmark verdicts. The record of every verdict ever applied lives in the verdict files, so
// benchmarks.md is rebuilt from them in full each run.
const lines = [];
let dropped = 0;
for (const v of load('prune').flat()) {
  const original = v.winner === 'original'; // the technique lost to the plain code it replaces
  lines.push(`- ${original ? 'the plain original' : v.winner} beat ${v.drop} | ${v.start} | ${v.result}`);
  const d = byId.get(v.drop);
  if (!d || removed.has(v.drop)) continue;
  if (!original && (!byId.has(v.winner) || removed.has(v.winner))) { console.log(`prune skipped, winner missing: ${v.drop} -> ${v.winner}`); lines.pop(); continue; }
  moveExamples(v.drop, null);
  removed.add(v.drop); touched.add(d.prefix); dropped++;
}

// 3. Generic snippets.
let snippets = 0;
for (const [id, s, now] of entriesOf('snippets')) {
  const c = byId.get(id);
  if (!c || removed.has(id) || !s.before || !s.after) continue;
  const f = exFile(c.prefix);
  if (!f.sections.has(id)) f.sections.set(id, { title: c.title, blocks: [] });
  const sec = f.sections.get(id);
  if (!now && sec.blocks.some((b) => b.startsWith('### Generic form'))) continue;
  const block = ['### Generic form', 'Before:', '```text', s.before.trimEnd(), '```', 'After:', '```text', s.after.trimEnd(), '```'].join('\n');
  const rest = sec.blocks.filter((b) => !b.startsWith('### Generic form'));
  if (sec.blocks.length === rest.length + 1 && sec.blocks[0] === block) continue;
  sec.blocks = [block, ...rest]; exTouched.add(c.prefix); snippets++;
}

// 4. Limits: where a technique does not help, and what to use there.
const successor = new Map();
for (const { dup, canonical } of load('fold').flat()) successor.set(dup, canonical);
for (const v of load('prune').flat()) if (v.winner !== 'original') successor.set(v.drop, v.winner);
const living = (id) => {
  for (const seen = new Set(); !byId.has(id) || removed.has(id); id = successor.get(id)) {
    if (!successor.has(id) || seen.has(id)) return null;
    seen.add(id);
  }
  return id;
};
const setLimits = (c, text) => { if (c.limits !== text) { c.limits = text; touched.add(c.prefix); return true; } return false; };
let limits = 0;
const limitText = (id, entries) => entries.map(({ when, use, result }) => {
  const to = use && living(use);
  if (use && !to) console.log(`limits: ${id} links to ${use}, which has no card; link left out`);
  return `${when}: ${to && to !== id ? `use \`${to}\` (${byId.get(to).title}); ` : ''}${result}`;
}).join(' • ');
for (const [id, entries, now] of entriesOf('limits')) {
  const c = byId.get(id);
  if (!c || removed.has(id) || !entries.length || (!now && c.limits)) continue;
  // The first measured sentence is the old form of the limit; sentences after it are advice and stay.
  const [plain, measured = ''] = c.pitfall.split(/\s*Measured for this catalogue[^:]*: /);
  const advice = measured.split(/(?<=[.)]) (?=[A-Z])/).slice(1).join(' ');
  const pitfall = [plain, advice].filter(Boolean).join(' ') || '—';
  if (pitfall !== c.pitfall) { c.pitfall = pitfall; touched.add(c.prefix); }
  if (setLimits(c, limitText(id, entries))) limits++;
}
// Links in cards whose target has gone since.
for (const c of byId.values()) {
  if (removed.has(c.id) || !c.limits) continue;
  for (const to of limitLinks(c.limits)) if (!byId.has(to) || removed.has(to)) console.log(`limits: ${c.id} still links to ${to}, which has no card`);
}

// Write.
const writes = new Map();
for (const prefix of touched) {
  const p = projectOf.get(prefix);
  writes.set(join(REFS, 'cards', `${prefix}.md`), cardsFileText(p.project, prefix, p.cards.filter((c) => !removed.has(c.id))));
}
const num = (id) => Number(id.slice(id.lastIndexOf('-') + 1));
for (const prefix of exTouched) {
  const f = examples.get(prefix);
  const ids = [...f.sections.keys()].sort((a, b) => num(a) - num(b));
  const header = `# Before/after examples for ${prefix} cards (${ids.length} cards)\n\n` +
    'Each `## <card id>` section holds one or more examples. A "Generic form" example is language-neutral pseudocode of the technique; ' +
    'the others are real changes, cut down to the lines that show the technique and distilled from the cited commits, not verbatim. Fetch one card\'s examples with:\n' +
    `awk '/^## ${prefix}-NNN /{p=1;print;next} /^## /{p=0} p' ${prefix}.md\n\n`;
  writes.set(join(exDir, `${prefix}.md`), header + ids.map((id) => `## ${id} — ${f.sections.get(id).title}\n\n${f.sections.get(id).blocks.join('\n\n')}`).join('\n\n') + '\n');
}
writes.set(join(REFS, 'benchmarks.md'),
  `# Head-to-head results (${lines.length})\n\nWhen two techniques optimise the same starting point, both were implemented against the same naive function and timed; ` +
  'the loser has no card. Format: `winner beat loser | shared starting point | measured result`.\n\n' + lines.join('\n') + '\n');

console.log(`${folded} folded, ${dropped} dropped after benchmarks, ${snippets} generic snippets written, ${limits} "where it doesn't help" lines written, ${writes.size} files ${dry ? 'would change' : 'written'}`);
if (!dry) for (const [path, text] of writes) { mkdirSync(dirname(path), { recursive: true }); writeFileSync(path, text); }
