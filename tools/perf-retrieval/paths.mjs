// Builds references/paths/ (one upgrade path for each problem) from paths/*.txt and the timings in paths/measured.json.
// node paths.mjs build            write the pages and the index
// node paths.mjs check            the same tests, nothing written
// node paths.mjs measure <file>   take the timings of a benchmark run ("##### <program>" before each output) into measured.json
//
// Source format:  == program | P problem | <n> sign with `ids` | > case => <n> ; case pattern [; !excluded versions] [; @unit] [; note] | N note
// A pattern may start with base: or native: to use one build only.
import fs from 'fs'; import path from 'path'; import { fileURLToPath } from 'url'
const here = path.dirname(fileURLToPath(import.meta.url)), src = path.join(here, 'paths'), refs = path.join(here, '../../skills/perf-opportunities/references'), out = path.join(refs, 'paths')
const mfile = path.join(src, 'measured.json'), cmd = process.argv[2] || 'build'
const measured = fs.existsSync(mfile) ? JSON.parse(fs.readFileSync(mfile, 'utf8')) : {}
if (cmd === 'measure') {
  let p, build = 0
  const put = (v, c, x, u = 'ns', hi = 0) => { const d = measured[p]; if (d.cases[c] && d.cases[c].unit !== u) c += ' (' + u + ')'; let k = d.versions.indexOf(v); if (k < 0) k = d.versions.push(v) - 1; const e = d.cases[c] ??= { unit: u, ...(hi ? { high: 1 } : {}), base: {}, native: {} }; const b = e[build ? 'native' : 'base']; b[k] = x }
  for (const l of fs.readFileSync(process.argv[3], 'utf8').split(/\r?\n/)) {
    let m
    if (m = l.match(/^#{5} (\S+)/)) { p = m[1]; measured[p] = { versions: [], cases: {} }; build = 0 }
    else if (/^== native/.test(l)) build = 1
    else if (l.startsWith('@bench')) { const o = JSON.parse(l.slice(7)); const k = measured[p].versions.indexOf(o.variant); put(o.variant, o.case, o.value, o.unit, /high/.test(o.better || '')) }
    // three programs from before the common output format
    else if (m = l.match(/^(length \S+): range test ([\d.]+) \(not vectorised ([\d.]+)\) table ([\d.]+) signed\+xor ([\d.]+) word ([\d.]+)/)) [['not vectorised', 3], ['range test', 2], ['table', 4], ['signed+xor', 5], ['word', 6]].forEach(([v, i]) => put(v, m[1], +m[i]))
    else if (m = l.match(/^(live .*?): ignore dead ([\d.]+), capnp-011 ([\d.]+), grow-full ([\d.]+), shift back ([\d.]+)/)) ['ignore dead', 'capnp-011', 'grow-full', 'shift back'].forEach((v, i) => put(v, m[1], +m[i + 2]))
    else if (p === 'rows-inside-time-window' && l.includes(' | ')) { if (!measured[p].versions.length) measured[p].versions = ['scan back', 'search all', 'search rest', 'two cursors', 'doubled steps', 'once per time']; const [c, ...r] = l.split(' | '); for (const x of r) { m = x.match(/^(.*?) ([\d.]+) \(/); put(m[1], c.trim(), +m[2]) } }
  }
  fs.writeFileSync(mfile, '{\n' + Object.keys(measured).sort().map(k => JSON.stringify(k) + ':' + JSON.stringify(measured[k])).join(',\n') + '\n}\n'); console.log(Object.keys(measured).length, 'programs'); process.exit()
}
const cards = {}; for (const f of fs.readdirSync(path.join(refs, 'cards'))) for (const m of fs.readFileSync(path.join(refs, 'cards', f), 'utf8').matchAll(/^### (\S+) (.*)$/gm)) cards[m[1]] = m[2].trim().replace(/^[|:-]\s*/, '')
const L = i => String.fromCharCode(65 + i), sg = x => x >= 100 ? x.toFixed(0) : x >= 10 ? x.toFixed(0) : x.toFixed(x < 1.995 ? 2 : 1).replace(/^(\d\.\d)0$/, '$1')
let bad = 0, warn = 0; const err = s => { bad++; console.log('ERROR', s) }, wrn = s => { warn++; console.log('look ', s) }
const paths = []
for (const f of fs.readdirSync(src).filter(f => f.endsWith('.txt')).sort()) { let q; for (const l of fs.readFileSync(path.join(src, f), 'utf8').split(/\r?\n/)) { let m; if (m = l.match(/^== (\S+)/)) paths.push(q = { slug: m[1], v: [], best: [], notes: [] }); else if (m = l.match(/^P (.*)/)) q.problem = m[1]; else if (m = l.match(/^N (.*)/)) q.notes.push(m[1]); else if (m = l.match(/^(\d+) (.*)/)) { if (+m[1] !== q.v.length) err(`${q.slug}: version ${m[1]} out of order`); const ids = [...m[2].matchAll(/^((?:`[^`]+` ?)*)/g)][0][1].match(/[a-z0-9]+-\d{3}/g) || []; q.v.push({ ids, sign: m[2].replace(/^(?:`[^`]+` ?)+/, '') }) } else if (m = l.match(/^> (.*?) => (\d+) ; (.*)$/)) { const [pat, ...r] = m[3].split(' ; '); const b = { when: m[1], to: +m[2], pat, not: [], unit: null, note: '' }; for (const x of r) if (x[0] === '!') b.not = x.slice(1).split(',').map(Number); else if (x[0] === '@') b.unit = x.slice(1); else b.note = x; q.best.push(b) } else if (l.trim()) err(`${f}: ${l}`) } }
const pages = {}, idx = [], byId = {}
for (const q of paths) {
  const d = measured[q.slug]; if (!d) { err(`${q.slug}: no timings`); continue }
  if (q.v.length > d.versions.length) err(`${q.slug}: more versions than measured`)
  const all = q.v.flatMap(v => v.ids).concat([...(q.notes.join(' ') + q.best.map(b => b.note).join(' ')).matchAll(/`([a-z0-9]+-\d{3})`/g)].map(m => m[1])); for (const i of all) { if (!cards[i]) err(`${q.slug}: no card ${i}`); (byId[i] ??= new Set).add(q.slug) }
  const lines = []
  for (const b of q.best) {
    const m = b.pat.match(/^(base|native):(.*)$/), builds = m ? [m[1]] : ['base', 'native'], re = new RegExp(m ? m[2] : b.pat), R = {}, W = {}; let n = 0, worst = [1]
    for (const [c, e] of Object.entries(d.cases)) { if (!re.test(c)) continue; if (b.unit ? !e.unit.startsWith(b.unit) : !/^(ns|ps|us|ms|s)$/.test(e.unit)) continue
      for (const w of builds) { const t = e[w][b.to]; if (t === undefined || t === null) continue; n++; for (const [k, x] of Object.entries(e[w])) { if (+k === b.to || b.not.includes(+k) || x === null || +k >= q.v.length) continue; const r = e.high ? t / x : x / t; (R[k] ??= []).push(r); if (r < 0.9 && r < (W[k]?.[0] ?? 1)) W[k] = [r, c.replace(/: ns.*$/, ''), w]; if (1 / r > worst[0]) worst = [1 / r, k, c, w] } } }
    if (!n) { err(`${q.slug}: "${b.when}" matches no case`); continue }
    if (worst[0] > 1.25) wrn(`${q.slug} > ${b.when}: ${L(+worst[1])} is ${worst[0].toFixed(2)}x better in [${worst[2]}] ${worst[3]}`)
    const from = Object.entries(R).map(([k, r]) => { const a = Math.min(...r), z = Math.max(...r); return `${L(+k)} ${sg(a) === sg(z) ? sg(a) : sg(a) + '-' + sg(z)}x` }).join(', '), but = Object.entries(W).map(([k, [, c, w]]) => `${L(+k)} (most in "${c}", ${w === 'base' ? 'plain x86-64' : 'all instructions'})`).join(', ')
    const t = q.v[b.to]; lines.push(`- ${b.when}: **${L(b.to)}**${t.ids.length ? ' (' + t.ids.map(i => '`' + i + '`').join(' + ') + ')' : ' (as described above)'}. ${b.unit ? 'Better than' : 'Faster than'} ${from}.${but ? ' Slower in some cases than ' + but + '.' : ''}${b.note ? ' ' + b.note[0].toUpperCase() + b.note.slice(1) + '.' : ''}`)
  }
  const title = q.slug.replace(/-/g, ' ')
  pages[q.slug] = `# ${title[0].toUpperCase() + title.slice(1)}\n\nProblem: ${q.problem}\n\n## Versions\n\n${q.v.map((v, i) => `- **${L(i)}**${v.ids.length ? ' ' + v.ids.map(i => '`' + i + '`').join(' + ') : ''}: ${v.sign}`).join('\n')}\n\n## Go straight to\n\n${lines.join('\n')}\n${q.notes.length ? '\n## Notes\n\n' + q.notes.map(n => '- ' + n).join('\n') + '\n' : ''}`
  idx.push(`- \`${q.slug}\` | ${q.problem} | ${[...new Set(all)].sort().join(' ')}`)
}
for (const [s, t] of Object.entries(pages)) for (const m of t.matchAll(/the path `([^`]+)`|, for .*? `([a-z-]+)`/g)) { const x = m[1] || m[2]; if (!pages[x]) err(`${s}: no path ${x}`) }
console.log(`${Object.keys(pages).length} paths, ${Object.keys(byId).length} cards, ${paths.reduce((a, q) => a + q.v.length, 0)} versions, ${paths.reduce((a, q) => a + q.best.length, 0)} targets; ${bad} errors, ${warn} to look at`)
if (cmd === 'build' && !bad) {
  fs.mkdirSync(out, { recursive: true }); for (const f of fs.readdirSync(out)) if (f !== 'README.md' && !pages[f.replace(/\.md$/, '')]) fs.unlinkSync(path.join(out, f))
  for (const [s, t] of Object.entries(pages)) fs.writeFileSync(path.join(out, s + '.md'), t)
  fs.writeFileSync(path.join(out, 'README.md'), `# Upgrade paths (${idx.length})\n\nOne page for each problem that several techniques solve. A page lists the versions the code may have now, from the plain original to the best, and names the version to go to directly for each case. Every number is the time of a version divided by the time of the target, measured on one machine (Ryzen 9 7900X, builds for plain x86-64 and for all its instructions; in both builds some versions are functions written for AVX2 or AVX-512, which a program can choose at run time); below 1 means that version was faster in some case.\n\nFormat: \`page\` | problem | techniques on it\n\n${idx.sort().join('\n')}\n`)
}
process.exit(bad ? 1 : 0)
