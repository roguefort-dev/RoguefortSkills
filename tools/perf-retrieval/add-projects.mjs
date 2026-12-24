#!/usr/bin/env node
// Add the new projects' cards and before/after examples to the library.
//
//   node tools/perf-retrieval/add-projects.mjs [--dry]
//
// Reads  .cache/work/dedupe/new-cards.json     (from prepare-dedupe.mjs)
//        .cache/work/dedupe/bucket-NN.out.txt   (duplicate decisions: "<new id> = <canonical id>  # reason")
// Writes skills/perf-opportunities/references/cards/<prefix>.md      new cards; folded ones are appended to their canonical card
//        skills/perf-opportunities/references/examples/<prefix>.md   before/after examples, keyed by canonical card id
//
// Run `library.mjs build` afterwards to regenerate index/ and README.md.

import { readFileSync, writeFileSync, readdirSync, mkdirSync, existsSync } from 'node:fs';
import { join, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';
import { loadLibrary, REFS, LIMITS_PREFIX } from './library.mjs';
import { NEW_PROJECTS } from './prepare-dedupe.mjs';

const HERE = dirname(fileURLToPath(import.meta.url));

const ROOT = join(dirname(fileURLToPath(import.meta.url)), '..', '..');
const DEDUPE = join(ROOT, '.cache', 'work', 'dedupe');
const dry = process.argv.includes('--dry');

// Projects whose distilled code examples are not shipped in the skill
// (kept in .cache/work/examples-unshipped instead). See LICENSES.md.
const UNSHIPPED_EXAMPLES = new Set(['VOLK']);

export function cardLines(c) {
  const meta = [`Lens: ${c.lens}`, `Source: ${c.source}`];
  if (c.also.length) meta.push(`Also: ${c.also.join(', ')}`);
  return [
    `### ${c.id} — ${c.title}`,
    meta.join(' · '),
    `Principle: ${c.principle}`,
    `Why it is faster: ${c.why}`,
    `Applies elsewhere: ${c.applies}`,
    `Watch out: ${c.pitfall}`,
    `Seen in ${c.source}: ${c.evidence}`,
    ...(c.limits ? [LIMITS_PREFIX + c.limits] : []),
  ];
}

export function cardsFileText(project, prefix, cards) {
  return `# ${project} — technique cards (${cards.length})\n\nEach card is 7 lines, or 8 when it has a "Where it doesn't help" line. Fetch one with: grep -A 7 "^### ${prefix}-NNN " ${prefix}.md\n\n` +
    cards.map((c) => cardLines(c).join('\n')).join('\n\n') + '\n';
}

function main() {
  const library = loadLibrary();
  const existing = new Map(library.flatMap((p) => p.cards).map((c) => [c.id, c]));
  const fresh = JSON.parse(readFileSync(join(DEDUPE, 'new-cards.json'), 'utf8')).map((c) => ({ ...c, also: [] }));
  const freshById = new Map(fresh.map((c) => [c.id, c]));

  // Duplicate decisions.
  const target = new Map();
  const problems = [];
  for (const f of readdirSync(DEDUPE).filter((f) => /^bucket-\d+\.out\.txt$/.test(f)).sort()) {
    for (const line of readFileSync(join(DEDUPE, f), 'utf8').split(/\r?\n/)) {
      const m = /^\s*([a-z0-9]+-\d+)\s*=\s*([a-z0-9]+-\d+)/.exec(line);
      if (!m) continue;
      const [, from, to] = m;
      if (!freshById.has(from)) { problems.push(`${f}: left side ${from} is not a new card`); continue; }
      if (!freshById.has(to) && !existing.has(to)) { problems.push(`${f}: ${to} does not exist`); continue; }
      if (from === to) continue;
      if (target.has(from)) { problems.push(`${f}: ${from} already folded into ${target.get(from)}`); continue; }
      target.set(from, to);
    }
  }
  const resolve = (id) => {
    const seen = new Set([id]);
    while (target.has(id)) {
      id = target.get(id);
      if (seen.has(id)) { problems.push(`fold cycle through ${id}`); return null; }
      seen.add(id);
    }
    return id;
  };

  // Fold duplicates into their canonical card.
  const touchedPrefixes = new Set();
  const exampleHome = new Map(); // new card id -> canonical id
  let intoExisting = 0, intoNew = 0;
  for (const c of fresh) {
    const canon = resolve(c.id);
    if (canon === null) continue;
    exampleHome.set(c.id, canon);
    if (canon === c.id) continue;
    const host = existing.get(canon) ?? freshById.get(canon);
    // A card is credited to a project once, however many of its cards fold in.
    if (host.source !== c.source && !host.also.includes(c.source)) host.also.push(c.source);
    host.evidence += ` • Also seen in ${c.source} (${c.id}): ${c.evidence}`;
    if (existing.has(canon)) { intoExisting++; touchedPrefixes.add(host.prefix); } else intoNew++;
    c.folded = true;
  }
  if (problems.length) { for (const p of problems) console.error(p); process.exit(1); }

  // Card files.
  const writes = new Map();
  for (const p of NEW_PROJECTS) {
    const cards = fresh.filter((c) => c.prefix === p.prefix && !c.folded);
    writes.set(join(REFS, 'cards', `${p.prefix}.md`), cardsFileText(p.name, p.prefix, cards));
    console.log(`${p.name}: ${cards.length} cards kept, ${fresh.filter((c) => c.prefix === p.prefix && c.folded).length} folded into other cards`);
  }
  for (const proj of library) {
    if (!touchedPrefixes.has(proj.prefix)) continue;
    writes.set(join(REFS, 'cards', `${proj.prefix}.md`), cardsFileText(proj.project, proj.prefix, proj.cards));
  }

  // Example files, keyed by canonical card id.
  const titleOf = (id) => (existing.get(id) ?? freshById.get(id)).title;
  const blocks = new Map(); // canonical id -> [text]
  const unshipped = new Map();
  const inheritedPath = join(HERE, 'verdicts', 'snippets', 'aa-inherited.json');
  const inherited = existsSync(inheritedPath) ? JSON.parse(readFileSync(inheritedPath, 'utf8')) : {};
  const hasGeneric = (id) => {
    const path = join(REFS, 'examples', `${id.slice(0, id.lastIndexOf('-'))}.md`);
    if (!existsSync(path)) return false;
    const part = readFileSync(path, 'utf8').split(/^(?=## [a-z0-9]+-\d+ —)/m).find((x) => x.startsWith(`## ${id} `));
    return !!part && part.includes('\n### Generic form');
  };
  for (const c of fresh) {
    const p = NEW_PROJECTS.find((x) => x.prefix === c.prefix);
    const canon = exampleHome.get(c.id);
    // A card folded into an existing card leaves that card's examples file alone. Its generic snippet is
    // recorded in verdicts/snippets/aa-inherited.json when that card has none; prune.mjs then writes it.
    if (existing.has(canon)) {
      const g = c.examples.find((e) => e.generic);
      if (g && !inherited[canon] && !hasGeneric(canon)) inherited[canon] = { before: g.before, after: g.after };
      continue;
    }
    for (const e of c.examples) {
      // One generic form per card: the canonical card keeps its own.
      if (e.generic && canon !== c.id) continue;
      const fence = e.language === 'cpp' ? 'cpp' : e.language === 'asm' ? 'asm' : e.language === 'python' ? 'python' : e.language === 'cmake' ? 'cmake' : 'c';
      const text = e.generic ? ['### Generic form', 'Before:', '```text', e.before, '```', 'After:', '```text', e.after, '```'].join('\n') : [
        `### ${p.name} ${e.commit} ${e.date} · \`${e.file}\`${e.function && e.function !== '-' ? ` · \`${e.function}\`` : ''}`,
        `Signal: ${e.signal}`,
        `Source: ${p.url}/commit/${e.commit} (${p.license})`,
        'Before:', '```' + fence, e.before, '```',
        'After:', '```' + fence, e.after, '```',
      ].join('\n');
      const bucket = UNSHIPPED_EXAMPLES.has(p.name) ? unshipped : blocks;
      if (!bucket.has(canon)) bucket.set(canon, []);
      bucket.get(canon).push(text);
    }
  }
  const exampleFiles = (bucket) => {
    const byPrefix = new Map();
    for (const id of [...bucket.keys()].sort()) {
      const prefix = id.slice(0, id.lastIndexOf('-'));
      if (!byPrefix.has(prefix)) byPrefix.set(prefix, []);
      byPrefix.get(prefix).push(`## ${id} — ${titleOf(id)}\n\n${bucket.get(id).join('\n\n')}`);
    }
    return byPrefix;
  };
  const header = (prefix, n) => `# Before/after examples for ${prefix} cards (${n} cards)\n\n` +
    'Each `## <card id>` section holds one or more examples. A "Generic form" example is language-neutral pseudocode of the technique; ' +
    'the others are real changes, cut down to the lines that show the technique and distilled from the cited commits, not verbatim. Fetch one card\'s examples with:\n' +
    `awk '/^## ${prefix}-NNN /{p=1;print;next} /^## /{p=0} p' ${prefix}.md\n\n`;
  for (const [prefix, parts] of exampleFiles(blocks)) writes.set(join(REFS, 'examples', `${prefix}.md`), header(prefix, parts.length) + parts.join('\n\n') + '\n');
  writes.set(inheritedPath, JSON.stringify(inherited, null, 1) + '\n');
  const unshippedDir = join(ROOT, '.cache', 'work', 'examples-unshipped');
  for (const [prefix, parts] of exampleFiles(unshipped)) writes.set(join(unshippedDir, `${prefix}.md`), header(prefix, parts.length) + parts.join('\n\n') + '\n');

  console.log(`${fresh.length} new cards: ${fresh.length - intoExisting - intoNew} added, ${intoExisting} folded into existing cards, ${intoNew} folded into other new cards`);
  console.log(`${[...blocks.values()].flat().length} examples shipped across ${blocks.size} cards; ${[...unshipped.values()].flat().length} kept unshipped`);
  if (dry) { console.log(`dry run: ${writes.size} files would be written`); return; }
  for (const [path, text] of writes) { mkdirSync(dirname(path), { recursive: true }); writeFileSync(path, text); }
  console.log(`wrote ${writes.size} files`);
}

if (process.argv[1] && fileURLToPath(import.meta.url) === process.argv[1]) main();
