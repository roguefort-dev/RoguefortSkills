// Upgrade paths: one page for each problem, from paths/*.txt (written) and paths/measured/*.json (timings). Format and rules: paths/FORMAT.md
//   node paths.mjs measure <file>...   take the timings of benchmark runs ("##### <program>" before each output)
//   node paths.mjs measure-gpu <folder>   take the timings of the graphics benchmarks (benchmarks/gpu/results-local)
//   node paths.mjs show <program>...   versions with their numbers, and the best ones for each measured case
//   node paths.mjs check [file.txt]    test the rules (only the pages of one source file, if given)
//   node paths.mjs build               write references/paths/ and the links from cards and index to it
import fs from 'fs'; import path from 'path'; import { fileURLToPath } from 'url'
const here = path.dirname(fileURLToPath(import.meta.url)), src = path.join(here, 'paths'), refs = path.join(here, '../../skills/perf-opportunities/references'), out = path.join(refs, 'paths'), mdir = path.join(src, 'measured')
const [cmd = 'check', ...args] = process.argv.slice(2), read = f => fs.readFileSync(f, 'utf8').replace(/\r/g, '')
const TIME = /^(ps|ns|us|ms|s)( (per|a) .+)?$/, FACETS = ['size', 'shape', 'order', 'hits', 'rate', 'threads', 'use']
const WITHOUT = { avx512: 'on a processor without AVX-512', avx2: 'on a processor without AVX2', bmi2: 'on a processor without BMI2', threads: 'on one thread', layout: 'if the storage order is given', memory: 'if memory is tight', 'varies-time': 'if the input is secret', approximate: 'if the result must be exact', unsafe: 'if the input is not known to be harmless' }
const NEEDS = { avx512: 'Needs AVX-512', avx2: 'Needs AVX2', bmi2: 'Needs BMI2', threads: 'Needs several free threads', layout: 'Needs a storage order of its own', memory: 'Takes more memory', 'varies-time': 'Its time depends on the input: not for secrets', approximate: 'Not exact', unsafe: 'Goes wrong for some inputs' }
const timings = p => { const f = path.join(mdir, p + '.json'); return fs.existsSync(f) ? JSON.parse(read(f)) : null }

if (cmd === 'measure-gpu') { // one JSON line for each case and run; only undisturbed runs of the newest program on the discrete card count, a time is the median of its runs
  const CARD = 'Radeon RX 6800 XT', DELAY = ['data-sent-to-a-kernel', 'end-of-a-job-on-the-device', 'jobs-that-touch-different-buffers', 'urgent-job-behind-long-work'], // here the question is how long the host is held up or waits for a result: "returned", not the whole run; the plans of jobs-that-touch-different-buffers repeat, and "returned" is the time of one
     med = x => { x.sort((a, b) => a - b); return x[x.length >> 1] }; let n = 0
  for (const f of fs.readdirSync(args[0]).filter(f => f.endsWith('.jsonl'))) {
    const all = read(path.join(args[0], f)).split('\n').filter(Boolean).map(l => JSON.parse(l)).filter(r => r.device === CARD && !r.disturbed && r.mode === 'fast'), runs = all.filter(r => r.digest === all.at(-1).digest); if (!runs.length) continue
    const d = { gpu: CARD.replace('Radeon ', ''), versions: [], cases: {} }, x = {}
    for (const r of [...runs].sort((a, b) => Object.values(b.series)[0].length - Object.values(a.series)[0].length)) for (const s of DELAY.includes(f.slice(0, -6)) && r.series.returned ? ['returned'] : r.series.device ? ['device'] : ['wall']) for (const v of r.series[s] || []) { if (!d.versions.includes(v.version)) d.versions.push(v.version); ((x[r.case] ??= {})[d.versions.indexOf(v.version)] ??= []).push(v.us) }
    for (const c in x) d.cases[c] = { unit: 'us', base: Object.fromEntries(Object.entries(x[c]).map(([k, v]) => [k, +med(v).toPrecision(4)])), native: {} }
    fs.mkdirSync(mdir, { recursive: true }); fs.writeFileSync(path.join(mdir, f.replace('.jsonl', '.json')), `{"gpu":${JSON.stringify(d.gpu)},"versions":${JSON.stringify(d.versions)},"cases":{\n${Object.entries(d.cases).map(([k, v]) => JSON.stringify(k) + ':' + JSON.stringify(v)).join(',\n')}}}\n`); n++
  }
  console.log(n + ' programs'); process.exit()
}
if (cmd === 'measure') {
  fs.mkdirSync(mdir, { recursive: true }); let p, d, build = 0, n = 0, empty = []
  const save = () => { if (!p) return; if (d.versions.length) { fs.writeFileSync(path.join(mdir, p + '.json'), `{"versions":${JSON.stringify(d.versions)},"cases":{\n${Object.entries(d.cases).map(([k, v]) => JSON.stringify(k) + ':' + JSON.stringify(v)).join(',\n')}\n}}\n`); n++ } else empty.push(p) }
  const put = (v, c, x, u = 'ns', hi = 0) => { if (d.cases[c] && d.cases[c].unit !== u) c += ' (' + u + ')'; let k = d.versions.indexOf(v); if (k < 0) k = d.versions.push(v) - 1; const e = d.cases[c] ??= { unit: u, ...(hi ? { high: 1 } : {}), base: {}, native: {} }; e[build ? 'native' : 'base'][k] = +(+x).toPrecision(4) }
  for (const f of args) for (const l of read(f).split('\n')) {
    let m
    if (m = l.match(/^#{5} (\S+)/)) { save(); p = m[1]; d = { versions: [], cases: {} }; build = 0 }
    else if (/^== native/.test(l)) build = 1
    else if (l.startsWith('@bench')) { let o; try { o = JSON.parse(l.slice(7)) } catch { console.log('unreadable line in', p); continue } put(o.variant, o.case, o.value, o.unit, /high/.test(o.better || '')) }
    // programs from before the common output format
    else if (m = l.match(/^(length \S+): range test ([\d.]+) \(not vectorised ([\d.]+)\) table ([\d.]+) signed\+xor ([\d.]+) word ([\d.]+)/)) [['not vectorised', 3], ['range test', 2], ['table', 4], ['signed+xor', 5], ['word', 6]].forEach(([v, i]) => put(v, m[1], m[i]))
    else if (m = l.match(/^(live .*?): ignore dead ([\d.]+), capnp-011 ([\d.]+), grow-full ([\d.]+), shift back ([\d.]+)/)) ['ignore dead', 'capnp-011', 'grow-full', 'shift back'].forEach((v, i) => put(v, m[1], m[i + 2]))
    else if (p === 'rows-inside-time-window' && l.includes(' | ')) { if (!d.versions.length) d.versions = ['scan back', 'search all', 'search rest', 'two cursors', 'doubled steps', 'once per time']; const [c, ...r] = l.split(' | '); for (const x of r) { m = x.match(/^(.*?) ([\d.]+) \(/); put(m[1], c.trim(), m[2]) } }
  }
  save(); console.log(`${n} programs${empty.length ? `; no timings in the common format: ${empty.join(' ')}` : ''}`); process.exit()
}
const cells = (d, re, unit) => { const r = []; for (const [c, e] of Object.entries(d.cases)) if (re.test(c) && (unit ? e.unit.startsWith(unit) : TIME.test(e.unit))) for (const w of ['base', 'native']) if (Object.keys(e[w]).length) r.push({ c, w, unit: e.unit, high: e.high, t: e[w] }); return r }
if (cmd === 'show') {
  for (const p of args) { const d = timings(p); if (!d) { console.log(p, ': no timings'); continue } console.log(`== ${p}\n${d.versions.map((v, i) => `  ${i}: ${v}`).join('\n')}`)
    for (const [c, e] of Object.entries(d.cases)) console.log(`  [${c}] (${e.unit}${e.high ? ', higher is better' : ''}) ` + ['base', 'native'].map(w => { const r = Object.entries(e[w]).filter(x => x[1] !== null).sort((a, b) => e.high ? b[1] - a[1] : a[1] - b[1]); return r.slice(0, 5).map(([k, x]) => `${k}:${(r[0][1] === x ? 1 : e.high ? r[0][1] / x : x / r[0][1]).toFixed(2)}`).join(' ') }).join(' || ')) }
  process.exit()
}

const cards = {}, lens = {}; for (const f of fs.readdirSync(path.join(refs, 'cards'))) for (const m of read(path.join(refs, 'cards', f)).matchAll(/^### (\S+) — (.*)\nLens: (\S+)/gm)) { cards[m[1]] = m[2]; lens[m[1]] = m[3] }
let bad = 0; const err = (q, s) => { if (only && q && q.file !== only) return; bad++; console.log('ERROR', q ? q.slug + ':' : '', s) }
const only = cmd === 'check' && args[0] ? path.basename(args[0]) : null
const L = i => i < 26 ? String.fromCharCode(65 + i) : 'A' + String.fromCharCode(39 + i), sg = x => x >= 9.95 ? x.toFixed(0) : x >= 1.995 ? x.toFixed(1) : x.toFixed(2)
const pages = []
for (const file of fs.readdirSync(src).filter(f => f.endsWith('.txt') && f !== 'moved.txt' && f !== 'known-ids.txt').sort()) { let q
  for (const l of read(path.join(src, file)).split('\n')) { let m; if (!l.trim() || l.startsWith('#')) continue
    if (m = l.match(/^== ([a-z0-9-]+)$/)) pages.push(q = { slug: m[1], file, program: m[1], v: [], cases: [], unused: [], near: [], notes: [], own: {} })
    else if (!q) err(null, `${file}: ${l}`)
    else if (m = l.match(/^M (\S+)$/)) q.program = m[1]
    else if (m = l.match(/^P (.+)/)) q.problem = m[1]
    else if (m = l.match(/^K (.+)/)) q.words = m[1].split(', ')
    else if (m = l.match(/^S (same|within .+)$/)) q.same = m[1]
    else if (m = l.match(/^A ([a-z0-9-]+) \| (.+)/)) q.own[m[1]] = m[2]
    else if (m = l.match(/^(\d+) (?:\{([^}]*)\} )?((?:`[^`]+` )*)(.+)/)) q.v.push({ n: +m[1], needs: m[2] ? m[2].split(/[ ,]+/) : [], ids: m[3].match(/[a-z0-9]+-\d{3}/g) || [], sign: m[4] })
    else if (m = l.match(/^> (.+?) \| (.+?)(?: \| @([^|]+?))?(?: \| (.+))?$/)) q.cases.push({ when: m[1], pat: m[2], unit: m[3], note: m[4] })
    else if (m = l.match(/^U (.+?) \| (.+)/)) q.unused.push(m[1])
    else if (m = l.match(/^X (\S+) \| (.+)/)) q.near.push({ slug: m[1], why: m[2] })
    else if (m = l.match(/^N (.+)/)) q.notes.push(m[1])
    else err(q, `cannot read: ${l.slice(0, 100)}`) } }
const by = Object.fromEntries(pages.map(q => [q.slug, q])), re = (q, s) => { try { return new RegExp(s) } catch (e) { err(q, `pattern ${s}: ${e.message}`); return /$^/ } }

// the target for some measured cells among some versions: smallest mean, within 10% the simplest
function pick(q, cs, vs) {
  const ok = vs.filter(v => cs.every(c => typeof c.t[v.n] === 'number')); if (!ok.length || !cs.length) return null
  const cost = v => Math.exp(cs.reduce((a, c) => { const x = ok.map(o => Math.max(c.t[o.n], 1e-9)), t = Math.max(c.t[v.n], 1e-9); return a + Math.log(c.high ? Math.max(...x) / t : t / Math.min(...x)) }, 0) / cs.length)
  const s = ok.map(v => ({ v, k: cost(v) })), min = Math.min(...s.map(x => x.k)); const near = cs.some(c => c.high || !TIME.test(c.unit)) ? 1.01 : 1.1, parts = v => v === q.v[0] ? 0 : Math.max(1, v.ids.length)
  return { best: s.filter(x => x.k <= min * near).sort((a, b) => a.v.needs.length - b.v.needs.length || parts(a.v) - parts(b.v) || a.k - b.k || a.v.n - b.v.n)[0].v, cost: v => s.find(x => x.v === v)?.k / min }
}
const name = (q, v) => `**${L(q.v.indexOf(v))}**${v.ids.length ? ' (' + v.ids.map(i => '`' + i + '`').join(' + ') + ')' : ''}`
function gains(q, cs, t, vs) {
  const R = [], but = []; for (const v of vs) { if (v === t) continue; let a = Infinity, z = 0, at; for (const c of cs) { if (typeof c.t[v.n] !== 'number') continue; const r = c.high ? c.t[t.n] / c.t[v.n] : c.t[v.n] / c.t[t.n]; if (!isFinite(r)) continue; if (r < a) { a = r; at = c } if (r > z) z = r } if (!at) continue; R.push(`${L(q.v.indexOf(v))} ${sg(a) === sg(z) ? sg(a) : sg(a) + '-' + sg(z)}x`); if (a < 0.9) but.push(`${L(q.v.indexOf(v))} in "${at.c}"${/Nothing was timed/.test(JSON.stringify(q)) ? '' : timings(q.program)?.gpu ? '' : at.w === 'base' ? ' (compiled for plain x86-64)' : ' (compiled with AVX-512)'}`) }
  return (R.length ? ` Gain over ${R.join(', ')}.` : '') + (but.length ? ` Slower than ${but.join(', ')}.` : '')
}
function advice(q, cs) { // lines { d: depth, s } : target, split by build if they disagree, below it the targets for readers who cannot meet its needs
  const say = (cs, vs, d, lead) => { const all = pick(q, cs, vs); if (!all) return []
    const p = ['base', 'native'].map(w => [w, cs.filter(c => c.w === w)]).filter(x => x[1].length).map(([w, c]) => [w, c, pick(q, c, vs)])
    if (p.length === 2 && p[0][2] && p[1][2] && p[0][2].best !== p[1][2].best && p.some(([, , r]) => r.cost(all.best) > 1.1)) return [{ d, s: lead.trim() }, ...p.flatMap(([w, c, r]) => one(c, vs, r.best, d + 1, w === 'base' ? 'Compiled for plain x86-64: ' : 'Compiled with AVX-512 allowed: '))]
    return one(cs, vs, all.best, d, lead) }
  const one = (cs, vs, t, d, lead) => { const n = t.needs[0]; let rest = []
    if (n) { const v = vs.filter(v => !v.needs.includes(n) && !(n === 'avx2' && v.needs.includes('avx512'))), base = /^avx/.test(n) ? cs.filter(c => c.w === 'base') : cs; if (base.length) rest = say(base, v, d + 1, `${(q.own[n] || WITHOUT[n] || n).replace(/^./, c => c.toUpperCase())}: `) } // the native build uses AVX-512 everywhere, so only the plain one speaks for machines without it
    return [{ d, s: `${lead}${name(q, t)}.${gains(q, cs, t, vs)}` }, ...rest] }
  return say(cs, q.v, 0, '')
}
// search words: usual names of the subject that the problem line lacks. A word on many pages helps no search
const WORD_PAGES = 25, wordPages = {}; for (const q of pages) for (const w of new Set(q.words || [])) wordPages[w] = (wordPages[w] || 0) + 1
const plain = s => (' ' + s.toLowerCase().replace(/[^a-z0-9+#]+/g, ' ').trim() + ' ').replace(/ ([a-z]{3,})(?= )/g, (_, w) => { const u = w.replace(/(ations?|ions?|ings?|ed|ers?|es|s|e)$/, ''); return ' ' + (u.length >= 3 ? u : w) }).replace(/([a-z])\1(?= )/g, '$1')
function checkWords(q) {
  const k = q.words, line = `${q.slug} | ${q.problem}`.toLowerCase()
  if (k.length > 5 || k.join(', ').length > 60) err(q, 'K: more than 5 search words or 60 characters')
  for (const w of k) { if (!/^[a-z0-9][a-z0-9_+#/. ()^-]*$/.test(w)) err(q, `K: "${w}" is not in small letters`); else if (line.includes(w)) err(q, `K: "${w}" stands in the name or the problem line already`); else if (k.filter(x => plain(x) === plain(w)).length > 1) err(q, `K: "${w}" stands twice`); else if (wordPages[w] > WORD_PAGES) err(q, `K: "${w}" stands on ${wordPages[w]} pages, more than ${WORD_PAGES}`) }
}
const text = {}, loses = {}
for (const q of pages) {
  const d = timings(q.program); if (!d) { err(q, `no timings of ${q.program}`); continue }
  if (pages.filter(x => x.slug === q.slug).length > 1) err(q, 'two pages with this name')
  if (!q.problem) err(q, 'no P line'); if (!q.same) err(q, 'no S line (rule 1)'); if (q.words) checkWords(q); if (q.v.length < 2) err(q, 'fewer than two versions')
  for (const v of q.v) { if (!d.versions[v.n]) err(q, `version ${v.n} was not measured`); for (const i of v.ids) if (!cards[i]) err(q, `no card ${i}`); for (const a of v.needs) if (!WITHOUT[a] && !q.own[a]) err(q, `unknown condition {${a}}`)
    const said = (d.versions[v.n] || '').match(/(?<!not |what )\b[a-z0-9]+-\d{3}\b/g) || []; for (const i of said) if (cards[i] && !v.ids.includes(i)) err(q, `version ${v.n} was measured as ${i}, which its line does not name`) }
  for (const v of q.v) if (/^[{`]/.test(v.sign)) err(q, `version ${v.n}: conditions belong into one pair of braces, before the ids`)
  if (new Set(q.v.map(v => v.n)).size !== q.v.length) err(q, 'a version number stands twice')
  for (const m of q.notes.concat(q.near.map(x => x.why)).join(' ').matchAll(/`([a-z0-9]+-\d{3})`/g)) if (!cards[m[1]]) err(q, `no card ${m[1]}`)
  for (const x of q.near) if (!by[x.slug]) err(q, `X: no page ${x.slug}`)
  // rule 3
  const mine = q.v.map(v => v.n), times = Object.entries(d.cases).filter(([, e]) => TIME.test(e.unit) && ['base', 'native'].some(w => mine.filter(n => typeof e[w][n] === 'number').length > 1)).map(([c]) => c)
  for (const c of q.cases) { c.re = re(q, c.pat); for (const f of c.when.split(/; /)) if (!FACETS.includes(f.split(':')[0]) || !f.includes(': ')) err(q, `case "${c.when}": "${f}" does not start with one of ${FACETS.join(', ')}`) }
  const un = q.unused.map(u => re(q, u)); for (const c of times) { const n = q.cases.filter(x => !x.unit && x.re.test(c)); if (n.length > 1) err(q, `[${c}] belongs to ${n.length} cases: ${n.map(x => x.when).join(' / ')}`); if (!n.length && !un.some(u => u.test(c))) err(q, `[${c}] belongs to no case`) }
  if (!q.cases.length) err(q, 'no case')
  const lines = []
  for (const c of q.cases) { const cs = cells(d, c.re, c.unit).filter(x => mine.filter(n => typeof x.t[n] === 'number').length > 1); if (!cs.length) { err(q, `case "${c.when}" matches nothing that was measured`); continue } const a = advice(q, cs); if (!a.length) { err(q, `case "${c.when}": no version was measured everywhere`); continue } a[0].s = `${c.when}${c.unit ? ` (${c.unit === '%' ? (cs.some(x => x.high) ? 'highest share' : 'lowest share') : (cs.some(x => x.high) ? 'most ' : 'fewest ') + c.unit})` : ''}: ${a[0].s}`.trimEnd() + (c.note ? ` ${c.note[0].toUpperCase()}${c.note.slice(1)}${/[.!?]$/.test(c.note) ? '' : '.'}` : ''); lines.push(...a.map(x => '  '.repeat(x.d) + '- ' + x.s)) }
  if (q.cases.filter(c => !c.unit).length > 1) { const cs = cells(d, new RegExp(''), null).filter(x => !un.some(u => u.test(x.c)) && mine.filter(n => typeof x.t[n] === 'number').length > 1), r = pick(q, cs, q.v.filter(v => !v.needs.length)); if (r) lines.push(`- Anything else: ${name(q, r.best)}, the best over all measured cases without special needs.${gains(q, cs, r.best, [q.v[0]])}`) }
  const t = q.slug.replace(/-/g, ' '), notes = q.near.map(x => `- See the path \`${x.slug}\` ${/^(if|when|for|to)\b/.test(x.why) ? '' : 'if '}${x.why}${/\.$/.test(x.why) ? '' : '.'}`).concat(q.notes.map(n => '- ' + n), q.same === 'same' ? [] : [`- Not exactly the same result: ${q.same}.`])
  const need = v => v.needs.length ? ' ' + v.needs.map(a => (NEEDS[a] || `Not ${q.own[a]}`) + '.').join(' ') : ''
  text[q.slug] = `# ${t[0].toUpperCase() + t.slice(1)}\n\nProblem: ${q.problem}\n${q.words ? `\nSearch words: ${q.words.join(', ')}\n` : ''}${d.gpu ? `\nA compute kernel, timed on a graphics card (${d.gpu}), not on a processor.\n` : ''}\n## Versions\n\n${q.v.map((v, i) => `- **${L(i)}**${v.ids.length ? ' ' + v.ids.map(i => '`' + i + '`').join(' + ') : ''}: ${v.sign}${need(v) ? '.' + need(v) : ''}`).join('\n')}\n\n## Go straight to\n\n${lines.join('\n')}\n${notes.length ? '\n## Notes\n\n' + notes.join('\n') + '\n' : ''}`
}
const idsOf = q => [...new Set(q.v.flatMap(v => v.ids))].sort(), on = {}; for (const q of pages) for (const i of idsOf(q)) (on[i] ??= []).push(q.slug)
// rule 5
for (let i = 0; i < pages.length; i++) for (let j = 0; j < i; j++) { const a = idsOf(pages[i]), b = idsOf(pages[j]), k = a.filter(x => b.includes(x)).length; if ((k >= 3 || (k >= 2 && k >= 0.6 * Math.min(a.length, b.length))) && !pages[i].near.some(x => x.slug === pages[j].slug) && !pages[j].near.some(x => x.slug === pages[i].slug)) err(pages[i], `shares ${k} techniques with ${pages[j].slug} (${pages[j].file}): merge them or tell them apart with X`) }
// rule 5, by the words: rare search words two pages share, and half as much for rare words of name and problem line. A word counts more the fewer pages have it
const lineWords = q => new Set(plain(q.slug + ' ' + q.problem).trim().split(' ').filter(w => w.length > 2)), sets = pages.map(q => [new Set(q.words || []), lineWords(q)]), linePages = {}
for (const [, s] of sets) for (const w of s) linePages[w] = (linePages[w] || 0) + 1
const rare = n => Math.log2(pages.length / n), sum = (ws, n) => ws.reduce((a, w) => a + rare(n[w]), 0)
for (let i = 0; i < pages.length; i++) for (let j = 0; j < i; j++) {
  const k = [...sets[i][0]].filter(w => sets[j][0].has(w)); if (k.length < 2) continue
  const p = [...sets[i][1]].filter(w => sets[j][1].has(w) && linePages[w] <= 250), score = sum(k, wordPages) + sum(p, linePages) / 2
  if (score >= (k.length >= 3 || k.length >= 0.6 * Math.min(sets[i][0].size, sets[j][0].size) ? 24 : 28) && !pages[i].near.some(x => x.slug === pages[j].slug) && !pages[j].near.some(x => x.slug === pages[i].slug)) err(pages[i], `looks like ${pages[j].slug} (${pages[j].file}), both have ${k.join(', ')}: tell them apart with X, or change a search word that misleads`)
}
// rule 6
const moved = {}; const mf = path.join(src, 'moved.txt'); if (fs.existsSync(mf)) for (const l of read(mf).split('\n')) { const m = l.match(/^(\S+) -> (\S+)/); if (m) moved[m[1]] = m[2] }
const kf = path.join(src, 'known-ids.txt'), last = i => { const s = new Set; while (moved[i] && !s.has(i)) { s.add(i); i = moved[i] } return i }
if (fs.existsSync(kf)) for (const i of read(kf).split(/\s+/).filter(Boolean)) if (!cards[i] && !(cards[last(i)] || last(i) === 'none')) err(null, `${i} has left the library: say where to in paths/moved.txt ("${i} -> other-id" or "${i} -> none")`)
// rule 2: links in "Where it doesn't help" go to the page that holds both cards
const cardFiles = {}; let turned = 0, left = 0
for (const f of fs.readdirSync(path.join(refs, 'cards'))) { let id; cardFiles[f] = read(path.join(refs, 'cards', f)).split('\n').map(l => { const m = l.match(/^### (\S+) /); if (m) id = m[1]; if (!l.startsWith("Where it doesn't help: ")) return l; return l.replace(/use `([a-z0-9]+-\d{3,})` \((?:[^()]|\([^()]*\))*\)/g, (s, to) => { const p = (on[id] || []).filter(x => (on[to] || []).includes(x)); if (!p.length) { left++; return s } turned++; return `see the path \`${p[0]}\`` }) }).join('\n') }
for (const f in cardFiles) for (const m of cardFiles[f].matchAll(/see the path `([a-z0-9-]+)`/g)) if (!text[m[1]]) err(null, `cards/${f} names the page ${m[1]}, which does not exist`)
if (cmd === 'check' && turned) err(null, `${turned} card links can go to a page: run build`)
console.log(`${Object.keys(text).length} pages, ${Object.keys(on).length} cards on them, ${bad} errors; ${left} links from card to card are left (no page holds both)`)
if (args.includes('--print')) for (const s of args.slice(1)) if (text[s]) console.log(text[s]); if (bad) process.exit(1)
if (cmd === 'build') {
  fs.mkdirSync(out, { recursive: true }); for (const f of fs.readdirSync(out)) if (f.endsWith('.md') && f !== 'README.md' && !text[f.slice(0, -3)]) fs.unlinkSync(path.join(out, f))
  const put = (f, s) => { if (!fs.existsSync(f) || read(f) !== s) fs.writeFileSync(f, s) }
  for (const [s, t] of Object.entries(text)) put(path.join(out, s + '.md'), t)
  for (const [f, s] of Object.entries(cardFiles)) put(path.join(refs, 'cards', f), s)
  put(path.join(src, 'on-pages.json'), JSON.stringify(on, Object.keys(on).sort(), 0) + '\n'); put(kf, Object.keys(cards).sort().join('\n') + '\n')
  // a page stands in the list of the lens that most of its techniques have
  const lists = {}, also = {}; for (const q of pages) { const n = {}; for (const i of idsOf(q)) n[lens[i]] = (n[lens[i]] || 0) + 1; const l = Object.entries(n).sort((a, b) => b[1] - a[1] || (a[0] < b[0] ? -1 : 1))[0]?.[0] || 'other'; (lists[l] ??= []).push(q); for (const o in n) if (o !== l) also[o] = (also[o] || 0) + 1 }
  for (const o in also) lists[o] ??= []
  const by_lens = path.join(out, 'by-lens'); fs.mkdirSync(by_lens, { recursive: true }); for (const f of fs.readdirSync(by_lens)) if (!lists[f.slice(0, -3)]) fs.unlinkSync(path.join(by_lens, f))
  for (const [l, s] of Object.entries(lists)) put(path.join(by_lens, l + '.md'), `# Problems: ${l} (${s.length})\n\nFormat: \`page | problem | search words\`. The page is ../<page>.md. "(graphics card)" marks work that was timed on one.\n\n${s.map(q => `- ${q.slug} | ${q.problem}${/A compute kernel, timed on a graphics card/.test(text[q.slug]) ? ' (graphics card)' : ''}${q.words ? ` | ${q.words.join(', ')}` : ''}`).sort().join('\n')}\n${also[l] ? `\nPages in other lists that use a technique of this lens: ${also[l]}. The lines of ../../index/${l}.md name them.\n` : ''}`)
  put(path.join(out, 'README.md'), `# Upgrade paths (${pages.length})\n\nOne page for each problem that several techniques solve. A page lists the versions the code may have now, from the plain original to the best, and names the version to go to directly for each case. A gain is the time of a version divided by the time of the target, measured on one machine (Ryzen 9 7900X, one build for plain x86-64 and one with AVX-512 allowed; in both some versions are functions written for AVX2 or AVX-512, which a program can choose at run time); below 1 means that version was faster in some case. Pages about compute kernels say so and were timed on a graphics card (RX 6800 XT, Vulkan, one build). Targets are calculated from the timings: the smallest mean time, and among versions within 10% the simplest.\n\nThe problems stand in one list for each lens; a page is in the list of the lens that most of its techniques have. A line ends with a few usual names of the subject, so that a text search over all lists (\`grep -i\` in \`by-lens/\`) finds the page. The lines of \`../index/\` name the pages of each technique.\n\n| List | Pages |\n|---|---|\n${Object.keys(lists).sort().map(l => `| [${l}](by-lens/${l}.md) | ${lists[l].length} |`).join('\n')}\n`)
}
