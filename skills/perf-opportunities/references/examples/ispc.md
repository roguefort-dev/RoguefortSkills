# Before/after examples for ispc cards (22 cards)

Each `## <card id>` section holds one or more examples. A "Generic form" example is language-neutral pseudocode of the technique; the others are real changes, cut down to the lines that show the technique and distilled from the cited commits, not verbatim. Fetch one card's examples with:
awk '/^## ispc-NNN /{p=1;print;next} /^## /{p=0} p' ispc.md

## ispc-001 — Give each lane its own histogram and its own part of the input

### Generic form
Before:
```text
fn sort_by_byte(v) { // stable, one element after the other
  let next = array(257, 0), out = array(length(v), 0)
  for i in 0..length(v) { next[(v[i] & 255) + 1] += 1 }
  for d in 0..256 { next[d + 1] += next[d] }
  for i in 0..length(v) { let d = v[i] & 255; out[next[d]] = v[i]; next[d] += 1 }
  return out
}
```
After:
```text
fn sort_by_byte(v, lanes) { // the loops over lane run side by side
  let n = length(v), out = array(n, 0), next = grid(lanes, 256), at = 0
  let from = lane => floor(n * lane / lanes)
  for lane in 0..lanes { for i in from(lane)..from(lane + 1) { next[lane][v[i] & 255] += 1 } }
  for d in 0..256 { for lane in 0..lanes { // digit first, then lane: keeps the order
    let c = next[lane][d]; next[lane][d] = at; at += c
  } }
  for lane in 0..lanes { for i in from(lane)..from(lane + 1) {
    let d = v[i] & 255; out[next[lane][d]] = v[i]; next[lane][d] += 1
  } }
  return out
}
```

## ispc-003 — Continue after a change instead of starting the scan again

### Generic form
Before:
```text
fn rewrite(items, simplify) { // simplify returns undefined if there is nothing to do
  let again = true
  while again {
    again = false
    for i in 0..length(items) {
      let better = simplify(items[i])
      if better != undefined { items[i] = better; again = true; break } // from the start
    }
  }
}
```
After:
```text
fn rewrite(items, simplify) { // a rewrite does not enable rewrites of earlier items
  let next = 0
  while next < length(items) {
    let i = next
    next += 1 // moved on before the item is touched
    let better = simplify(items[i])
    while better != undefined { items[i] = better; better = simplify(items[i]) }
  }
}
```

## ispc-005 — Build a short list per tile before the work per element

### Generic form
Before:
```text
fn shade(values, lights, size) { // values along a line, lights: [centre, reach]
  let out = array(length(values), 0)
  for i in 0..length(values) {
    for [c, reach] in lights { // all lights for every element
      let d = abs(values[i] - c)
      if d < reach { out[i] += reach - d }
    }
  }
  return out
}
```
After:
```text
fn shade(values, lights, size) { // size: elements per tile, > 0
  let out = array(length(values), 0)
  for t in 0..length(values) step size {
    let part = values.slice(t, t + size), lo = min(...part), hi = max(...part)
    let near = lights.filter(l => l[0] + l[1] > lo and l[0] - l[1] < hi) // once per tile
    for i in 0..length(part) {
      for [c, reach] in near {
        let d = abs(part[i] - c)
        if d < reach { out[t + i] += reach - d }
      }
    }
  }
  return out
}
```

## ispc-006 — Ship the standard library compiled and load only what is used

### Generic form
Before:
```text
fn compile_program(source, library_text) {
  let library = parse(library_text)      // every time, all of it
  let program = parse(source)
  return emit([...library, ...program]) // unused functions go all the way
}
```
After:
```text
let prebuilt = new Map() // name -> function, stored when the compiler is built
fn compile_program(source, library_text) {
  let program = parse(source), have = new Set(program.map(f => f.name))
  for f in program { // grows while it is walked
    for name in f.calls {
      if not have.has(name) { have.add(name); program.push(prebuilt.get(name)) }
    }
  }
  return emit(program)
}
fn build(library_text) { for f in parse(library_text) { prebuilt.set(f.name, f) } }
```

## ispc-008 — Rotate and shift lanes with one shuffle whose pattern comes from a table

### Generic form
Before:
```text
fn rotate(v, by) { // through memory, by may be negative
  let n = length(v), twice = [...v, ...v]
  let k = ((by % n) + n) % n, out = array(n, 0)
  for i in 0..n { out[i] = twice[k + i] } // load across two stores
  return out
}
```
After:
```text
let pattern = grid(8, 8) // filled once
fn prepare() { for k in 0..8 { for i in 0..8 { pattern[k][i] = (i + k) & 7 } } }
fn shuffle(v, index) { return index.map(at => v[at]) } // one instruction
fn rotate(v, by) { // 8 lanes, by may be negative
  return shuffle(v, pattern[by & 7])
}
```

## ispc-018 — Let a float subtraction normalise small half-precision numbers

### Generic form
Before:
```text
fn widen_half(h) { // returns the bits of the 32-bit float
  let sign = (h & 0x8000) * 65536, e = (h >> 10) & 31, f = h & 0x3ff
  if e == 31 { return sign + 0x7f800000 + f * 8192 }
  if e == 0 {
    if f == 0 { return sign }
    e = 1
    while f < 1024 { f = f * 2; e -= 1 } // a variable number of steps
    f = f - 1024
  }
  return sign + (e + 112) * 8388608 + f * 8192
}
```
After:
```text
fn widen_half(h) { // returns the bits of the 32-bit float
  let sign = (h & 0x8000) * 65536
  let o = (h & 0x7fff) << 13
  let e = o & (0x7c00 << 13)
  o = o + (112 << 23)                                   // new exponent bias
  let top = o + (112 << 23)                             // infinity and NaN
  let small = to_bits(from_bits(o + (1 << 23)) - 2 ** -14) // zero and subnormal
  return sign + (e == (0x7c00 << 13) ? top : e == 0 ? small : o)
}
```

## ispc-019 — Narrow to half precision with one multiplication by a power of two

### Generic form
Before:
```text
fn narrow_float(bits) { // nearest result, ties to even
  let sign = (bits >>> 16) & 0x8000, a = bits & 0x7fffffff
  if a > 0x7f800000 { return sign | 0x7e00 } // NaN
  if a == 0x7f800000 { return sign | 0x7c00 }
  let e = (a >> 23) - 112, f = a & 0x7fffff
  if e >= 31 { return sign | 0x7c00 } // too large
  if e <= 0 { return sign | nearest_even((a >> 23 ? 8388608 + f : 0) / 2 ** (14 - e)) }
  return sign | ((e << 10) + nearest_even(f / 8192)) // may carry into the exponent
}
```
After:
```text
fn narrow_float(bits) {
  let sign = (bits >>> 16) & 0x8000, a = bits & 0x7fffffff
  let scaled = to_bits(f32(from_bits(a) * 2 ** -112)) // exponent moved
  let nearest = scaled + 0xfff + ((scaled >> 13) & 1) // ties to even after the shift
  let o = min(nearest, 31 << 23)                      // too large becomes infinity
  let special = a > 0x7f800000 ? 0x7e00 : 0x7c00
  return sign | (a < 0x7f800000 ? o >>> 13 : special)
}
```

## ispc-025 — Detect an overflowing product from its halves instead of dividing

### Generic form
Before:
```text
fn multiply(a, b) { // unsigned 64-bit, saturating
  if b != 0n and a > max64 / b { return max64 } // a division every time
  return a * b
}
```
After:
```text
fn multiply(a, b) { // unsigned 64-bit, saturating
  let ah = a >> 32n, bh = b >> 32n
  if ah != 0n and bh != 0n { return max64 }
  let low = 0xffffffffn
  let cross = ah * (b & low) + bh * (a & low) // one of the two terms is zero
  if cross > low { return max64 }
  let sum = (cross << 32n) + (a & low) * (b & low)
  return sum > max64 ? max64 : sum // in 64 bits: the addition wrapped
}
```

## ispc-032 — Resolve missing parts from the specific module, then from its parent

### Generic form
Before:
```text
fn link(needed, modules, target) { // every module is complete
  let m = modules.get(target), out = new Map()
  for name in needed { out.set(name, m.parts.get(name)) }
  return out
}
```
After:
```text
fn link(needed, modules, target) { // a module holds only what differs from its parent
  let out = new Map(), missing = [...needed], at = target
  while length(missing) > 0 and at != undefined {
    let m = modules.get(at) // loaded only when reached
    for name in missing { if m.parts.has(name) { out.set(name, m.parts.get(name)) } }
    missing = missing.filter(name => not out.has(name))
    at = m.parent
  }
  return out
}
```

## ispc-033 — Remove what nothing reaches before the expensive passes

### Generic form
Before:
```text
fn process(parts, roots, passes) { // parts: name -> names it uses
  let users = new Set([...parts.values()].flat())
  let kept = [...parts.keys()].filter(p => users.has(p) or roots.includes(p)) // used by anything
  let work = 0
  for pass in passes { for p in kept { pass(p); work += 1 } }
  return work
}
```
After:
```text
fn process(parts, roots, passes) {
  let live = new Set(roots) // a set that is walked while it grows
  for p in live { for q in parts.get(p) { live.add(q) } }
  let work = 0
  for pass in passes { for p in live { pass(p); work += 1 } }
  return work
}
```

## ispc-037 — When lanes only leave a loop, clear them straight from the live mask

### Generic form
Before:
```text
fn iterations(start, limit, rounds) {
  let n = length(start), v = [...start], count = array(n, 0), live = array(n, true)
  for r in 0..rounds {
    let left = array(n, false) // lanes that break in this round
    for i in 0..n { if live[i] and v[i] > limit { left[i] = true } }
    for i in 0..n { if live[i] and not left[i] { v[i] = v[i] * 2 + 1; count[i] += 1 } }
    for i in 0..n { live[i] = live[i] and not left[i] } // merge
  }
  return count
}
```
After:
```text
fn iterations(start, limit, rounds) {
  let n = length(start), v = [...start], count = array(n, 0), live = array(n, true)
  for r in 0..rounds {
    for i in 0..n { live[i] = live[i] and not (v[i] > limit) } // the break itself
    for i in 0..n { if live[i] { v[i] = v[i] * 2 + 1; count[i] += 1 } }
  }
  return count
}
```

## ispc-038 — Skip the blend for values that lanes switched off outside cannot see

### Generic form
Before:
```text
fn region(on, x, out) { // on: lanes active on entry
  let n = length(x), t = array(n, 0)
  for i in 0..n { t[i] = on[i] ? x[i] * 3 : t[i] }     // blend
  for i in 0..n { t[i] = on[i] ? t[i] + 1 : t[i] }     // blend
  for i in 0..n { out[i] = on[i] ? t[i] : out[i] }     // visible outside
}
```
After:
```text
fn region(on, x, out) { // x * 3 must be safe to compute for inactive lanes too
  let n = length(x), t = array(n, 0)
  for i in 0..n { t[i] = x[i] * 3 }                    // move
  for i in 0..n { t[i] = t[i] + 1 }                    // move
  for i in 0..n { out[i] = on[i] ? t[i] : out[i] }     // still masked
}
```

## ispc-039 — Use load, blend, store instead of a masked store where the whole vector is yours

### Generic form
Before:
```text
fn set_some(local, mask, v) { // local: a whole vector on the stack
  for i in 0..length(v) {
    if mask[i] { local[i] = v[i] } // one test and one store per lane
  }
}
```
After:
```text
fn set_some(local, mask, v) { // every lane of local is readable, writable and private
  let old = [...local]
  for i in 0..length(v) { local[i] = mask[i] ? v[i] : old[i] } // one load, select, store
}
```

## ispc-042 — Fill the lanes from a small square tile instead of a long row

### Generic form
Before:
```text
fn order(w, h) { // groups of 16 points in the order they are processed
  let groups = []
  for y in 0..h {
    for x in 0..w step 16 {
      let g = []
      for i in x..min(x + 16, w) { g.push([i, y]) }
      groups.push(g)
    }
  }
  return groups
}
```
After:
```text
fn order(w, h) { // the same points, grouped as 4 x 4 tiles
  let groups = []
  for y in 0..h step 4 {
    for x in 0..w step 4 {
      let g = []
      for j in y..min(y + 4, h) {
        for i in x..min(x + 4, w) { g.push([i, j]) }
      }
      groups.push(g)
    }
  }
  return groups
}
```

## ispc-043 — Run the body once per distinct value, with all lanes that share it

### Generic form
Before:
```text
fn apply(kind, x, run) { // one call per lane
  let out = array(length(x), 0)
  for i in 0..length(x) { out[i] = run(kind[i], [x[i]])[0] }
  return out
}
```
After:
```text
fn apply(kind, x, run) { // run(k, values): one vector call for a single kind
  let out = array(length(x), 0), left = x.map((v, i) => i)
  while length(left) > 0 {
    let k = kind[left[0]]
    let group = left.filter(i => kind[i] == k) // one vector compare
    let r = run(k, group.map(i => x[i]))
    for j in 0..length(group) { out[group[j]] = r[j] }
    left = left.filter(i => kind[i] != k)
  }
  return out
}
```

## ispc-047 — Merge scattered reads into a few wide loads and shuffles

### Generic form
Before:
```text
fn read(a, base, offsets) { // one load per element
  return offsets.map(o => a[base + o])
}
```
After:
```text
fn read(a, base, offsets) { // offsets are constants; the plan is made by the compiler
  let sorted = [...new Set(offsets)].sort((p, q) => p - q), blocks = [], i = 0
  while i < length(sorted) {
    let from = sorted[i], width = 8, j = i
    let last = sorted.filter(o => o < from + 8).pop()
    while width > 1 and last < from + width / 2 { width = width / 2 } // smallest that fits
    blocks.push([from, a.slice(base + from, base + from + width)]) // one load
    while j < length(sorted) and sorted[j] < from + width { j += 1 }
    i = j
  }
  return offsets.map(o => pick(blocks, o)) // shuffles
}
```

## ispc-048 — Check at run time whether all lanes want the same elements

### Generic form
Before:
```text
fn cells(a, index, steps) { // eight values around each lane's position
  let sum = 0
  for s in 0..steps {
    for lane in 0..length(index) {
      for c in 0..8 { sum += a[index[lane] + s * lane + c] } // gathers
    }
  }
  return sum
}
```
After:
```text
fn cells(a, index, steps) {
  let sum = 0, together = length(index) > 0
  for s in 0..steps {
    let at = index.map((v, lane) => v + s * lane)
    together = together and at.every(v => v == at[0]) // not tried again after a failure
    if together {
      for c in 0..8 { sum += a[at[0] + c] * length(at) } // scalar loads
    } else {
      for lane in 0..length(at) { for c in 0..8 { sum += a[at[lane] + c] } }
    }
  }
  return sum
}
```

## ispc-050 — Build a wide shuffle from permutes of both halves and a select

### Generic form
Before:
```text
fn shuffle(v, index) { // 16 lanes, one by one
  let out = array(16, 0)
  for i in 0..16 { out[i] = v[index[i]] } // extract and insert
  return out
}
```
After:
```text
fn permute(half, index) { return index.map(at => half[at & 7]) } // one instruction, low 3 bits
fn shuffle(v, index) { // 0 <= index < 16
  let low = v.slice(0, 8), high = v.slice(8, 16), out = []
  for part in 0..2 {
    let ix = index.slice(part * 8, part * 8 + 8)
    let p = permute(low, ix), q = permute(high, ix)
    for i in 0..8 { out.push(ix[i] < 8 ? p[i] : q[i]) } // one select
  }
  return out
}
```

## ispc-051 — Test whether all lanes are equal by comparing them with one lane

### Generic form
Before:
```text
fn all_equal(v, mask) { // no active lane: false
  let seen = false, first = 0
  for i in 0..length(v) {
    if (mask >> i) & 1 {
      if not seen { first = v[i]; seen = true }
      else if v[i] != first { return false }
    }
  }
  return seen
}
```
After:
```text
fn all_equal(v, mask) { // up to 30 lanes
  if mask == 0 { return false }
  let first = v[lowest_bit(mask)], same = 0 // extract and broadcast
  for i in 0..length(v) { same = same | ((v[i] == first ? 1 : 0) << i) } // one compare
  let every = 2 ** length(v) - 1
  return (same | (every ^ mask)) == every // inactive lanes count as equal
}
```

## ispc-052 — Add up bytes with the instruction for sums of absolute differences

### Generic form
Before:
```text
fn sum(bytes) { // length is a multiple of 16
  let total = 0
  for i in 0..length(bytes) { total += widen(bytes[i]) } // 8 to 32 bits: four vectors
  return total
}
```
After:
```text
fn sum(bytes) { // length is a multiple of 16
  let part = [0, 0] // two 64-bit lanes
  for i in 0..length(bytes) step 16 {
    let s = sum_abs_diff(bytes.slice(i, i + 16), array(16, 0)) // one instruction
    part[0] += s[0]; part[1] += s[1]
  }
  return part[0] + part[1]
}
```

## ispc-056 — Replace a table by a short polynomial when every lane needs its own entry

### Generic form
Before:
```text
fn decode(v) { // v: 0..255; table has 256 entries
  let out = array(length(v), 0)
  for i in 0..length(v) { out[i] = table[v[i]] } // one load per lane
  return out
}
```
After:
```text
fn decode(v) { // relative error against the exact curve about 5e-4
  let out = array(length(v), 0)
  for i in 0..length(v) {
    let x = v[i], p = c[0]
    for k in 1..6 { p = p * x + c[k] } // unrolled: five multiply-adds
    out[i] = x < 10.31475 ? x / (255 * 12.92) : p
  }
  return out
}
```

## ispc-072 — Turn a bit gather with a constant mask into a few shifts

### Generic form
Before:
```text
fn collect(x, mask) { // bits of x under the mask, moved together
  let out = 0, k = 0
  for i in 0..32 {
    if (mask >>> i) & 1 { out = out | (((x >>> i) & 1) << k); k += 1 }
  }
  return out >>> 0
}
fn even_bits(x) { return collect(x, 0x55555555) }
```
After:
```text
fn even_bits(x) { // the steps left over for the mask 0x55555555
  x = x & 0x55555555
  x = (x | (x >>> 1)) & 0x33333333
  x = (x | (x >>> 2)) & 0x0f0f0f0f
  x = (x | (x >>> 4)) & 0x00ff00ff
  x = (x | (x >>> 8)) & 0x0000ffff
  return x >>> 0
}
```
