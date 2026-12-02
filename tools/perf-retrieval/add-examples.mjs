#!/usr/bin/env node
// Validate the examples distilled for an existing project's cards (prompts/example.md)
// and merge them into references/examples/<prefix>.md.
//
//   node tools/perf-retrieval/add-examples.mjs <project-name> <repo-folder> <repo-url> <license> [--dry]
//
// Reads  .cache/work/<repo>-examples/batch-NN.tsv        what was asked for
//        .cache/work/<repo>-examples/out/batch-NN.txt    what the agents wrote
// Writes skills/perf-opportunities/references/examples/<prefix>.md  (existing sections are kept; a commit is never added twice)

import { readFileSync, writeFileSync, readdirSync, existsSync, mkdirSync } from 'node:fs';
import { join, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';
import { loadLibrary, REFS } from './library.mjs';

const ROOT = join(dirname(fileURLToPath(import.meta.url)), '..', '..');
const args = process.argv.slice(2).filter((a) => !a.startsWith('--'));
const dry = process.argv.includes('--dry');
const [project, repo, url, license] = args;
if (!license) { console.error('usage: add-examples.mjs <project-name> <repo-folder> <repo-url> <license> [--dry]'); process.exit(1); }
const proj = loadLibrary().find((p) => p.project === project);
const titles = new Map(proj.cards.map((c) => [c.id, c.title]));
const dir = join(ROOT, '.cache', 'work', `${repo}-examples`);

const asked = new Set();
for (const f of readdirSync(dir).filter((f) => /^batch-\d+\.tsv$/.test(f))) {
  for (const l of readFileSync(join(dir, f), 'utf8').split('\n')) if (l) { const [card, hash] = l.split('\t'); asked.add(`${card} ${hash}`); }
}

const problems = [], records = [], skips = [];
const seen = new Set();
for (const f of readdirSync(join(dir, 'out')).filter((f) => /^batch-\d+\.txt$/.test(f)).sort()) {
  for (const chunk of readFileSync(join(dir, 'out', f), 'utf8').replace(/\r\n/g, '\n').split(/^=====\s*$/m)) {
    if (!chunk.trim()) continue;
    const [head, rest = ''] = chunk.split(/^--- before\s*$/m);
    const field = (k) => (new RegExp(`^${k}: ?(.*)$`, 'm').exec(head) ?? [])[1]?.trim();
    const card = field('card'), commit = field('commit');
    const key = `${card} ${commit}`;
    if (!asked.has(key)) { problems.push(`${f}: ${key} was not asked for`); continue; }
    if (seen.has(key)) { problems.push(`${f}: ${key} appears twice`); continue; }
    seen.add(key);
    if (field('skip')) { skips.push(`${key}: ${field('skip')}`); continue; }
    const [before, after] = rest.split(/^--- after\s*$/m).map((s) => s?.replace(/^\n+|\s+$/g, ''));
    const rec = { card, commit, date: field('date'), signal: field('signal'), language: field('language'), file: field('file'), function: field('function'), before, after };
    const missing = ['date', 'signal', 'language', 'file', 'before', 'after'].filter((k) => !rec[k]);
    if (missing.length) { problems.push(`${f}: ${key} missing ${missing.join(', ')}`); continue; }
    if (before.includes('```') || after.includes('```')) { problems.push(`${f}: ${key} contains a code fence`); continue; }
    records.push(rec);
  }
}
for (const k of asked) if (!seen.has(k)) problems.push(`no record for ${k}`);

// Existing file -> sections.
const path = join(REFS, 'examples', `${proj.prefix}.md`);
const sections = new Map(); // id -> [block text]
if (existsSync(path)) {
  const text = readFileSync(path, 'utf8').replace(/\r\n/g, '\n');
  for (const sec of text.split(/^## /m).slice(1)) {
    const id = sec.split(' ', 1)[0];
    sections.set(id, sec.split(/^### /m).slice(1).map((b) => '### ' + b.trimEnd()));
  }
}
const FENCE = { c: 'c', cpp: 'cpp', asm: 'asm', python: 'python', perl: 'perl', cmake: 'cmake', m4: 'm4' };
let added = 0;
for (const r of records) {
  const blocks = sections.get(r.card) ?? [];
  if (blocks.some((b) => b.startsWith(`### ${project} ${r.commit} `))) continue;
  const fence = FENCE[r.language] ?? '';
  blocks.push([
    `### ${project} ${r.commit} ${r.date} · \`${r.file}\`${r.function && r.function !== '-' ? ` · \`${r.function}\`` : ''}`,
    `Signal: ${r.signal.replace(/\s+/g, ' ')}`,
    `Source: ${url}/commit/${r.commit} (${license})`,
    'Before:', '```' + fence, r.before, '```',
    'After:', '```' + fence, r.after, '```',
  ].join('\n'));
  sections.set(r.card, blocks);
  added++;
}
const ids = [...sections.keys()].sort();
const out = `# Before/after examples for ${proj.prefix} cards (${ids.length} cards)\n\n` +
  'Each `## <card id>` section holds one or more real changes, cut down to the lines that show the technique. ' +
  'They are distilled from the cited commits, not verbatim. Fetch one card\'s examples with:\n' +
  `awk '/^## ${proj.prefix}-NNN /{p=1;print;next} /^## /{p=0} p' ${proj.prefix}.md\n\n` +
  ids.map((id) => `## ${id} — ${titles.get(id) ?? '?'}\n\n${sections.get(id).join('\n\n')}`).join('\n\n') + '\n';

for (const p of problems) console.log(p);
console.log(`${project}: ${records.length} examples parsed, ${skips.length} skipped by the agents, ${problems.length} problems`);
for (const s of skips) console.log(`  skip ${s}`);
console.log(`${added} examples added; ${ids.length} of ${proj.cards.length} cards now have an example`);
if (!dry && !problems.length) { mkdirSync(dirname(path), { recursive: true }); writeFileSync(path, out); console.log(`wrote ${path}`); }
