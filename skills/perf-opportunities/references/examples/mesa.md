# Before/after examples for mesa cards (33 cards)

Each `## <card id>` section holds one or more examples. A "Generic form" example is language-neutral pseudocode of the technique; the others are real changes, cut down to the lines that show the technique and distilled from the cited commits, not verbatim. Fetch one card's examples with:
awk '/^## mesa-NNN /{p=1;print;next} /^## /{p=0} p' mesa.md

## mesa-002 — Give each expression a shape number and look up the few rules that can fit

### Generic form
Before:
```text
// rules: list of { fits(node), apply(node) }
fn simplify(node) {
  for rule in rules {
    if rule.fits(node) { return rule.apply(node) }
  }
  return node
}
```
After:
```text
// state numbers and both tables come from a generator that read the rules' outlines
fn shape_of(node) {
  let a = node.inputs.length > 0 ? node.inputs[0].shape : 0
  let b = node.inputs.length > 1 ? node.inputs[1].shape : 0
  return next_shape[node.op][a * SHAPES + b]
}
fn simplify(node) {
  node.shape = shape_of(node)               // the inputs were numbered before
  for rule in rules_of_shape[node.shape] {  // usually empty, same order as in "rules"
    if rule.fits(node) { return rule.apply(node) }
  }
  return node
}
```

## mesa-005 — Use one table for all scopes and check visibility after a hit

### Generic form
Before:
```text
// scope: { items, children }; items with equal keys compute the same value
fn dedupe(scope, outer) {
  let table = copy(outer)                 // everything visible here
  for item in scope.items {
    if table.has(item.key) { item.same_as = table.get(item.key) }
    else { table.set(item.key, item) }
  }
  for child in scope.children { dedupe(child, table) }
}
```
After:
```text
// scope.first..=scope.last: numbers of the scope and everything inside, given in walk order
fn encloses(a, b) { return a.first <= b.first and b.last <= a.last }
fn dedupe(scope, table) {                 // the same table for the whole walk
  for item in scope.items {
    let hit = table.get(item.key)
    if hit != undefined and encloses(hit.scope, scope) { item.same_as = hit }
    else { table.set(item.key, item) }
  }
  for child in scope.children { dedupe(child, table) }
}
```

## mesa-009 — Keep the minimum of every 32 entries to find the smallest quickly

### Generic form
Before:
```text
fn lowest(value) {
  let best = 0
  for i in 1..value.length {
    if read(value, i) < read(value, best) { best = i }
  }
  return best
}
fn change(value, i, v) { value[i] = v }
```
After:
```text
// low[c]: position of the smallest entry in chunk c, or -1 if it has to be found again
fn lowest(value, low) {
  let best = -1
  for c in 0..low.length {
    if low[c] < 0 { low[c] = scan(value, c * 32, min((c + 1) * 32, value.length)) }
    if best < 0 or value[low[c]] < value[best] { best = low[c] }
  }
  return best
}
fn change(value, low, i, v) {
  let c = i >> 5
  if low[c] == i { low[c] = -1 }           // the minimum itself changed
  value[i] = v
  if low[c] >= 0 and (v < value[low[c]] or (v == value[low[c]] and i < low[c])) { low[c] = i }
}
```

## mesa-012 — Answer common-ancestor questions with a table of range minima

### Generic form
Before:
```text
fn common(a, b) {                          // nodes know parent and depth
  while a != b {
    if a.depth >= b.depth { a = up(a) } else { b = up(b) }
  }
  return a
}
```
After:
```text
// numbers in preorder; level[0][i] = number of the parent of node i (0 for the root),
// level[k][i] = min of level[0][i .. i + 2^k)
fn build(parents) {
  let level = [parents]
  let w = 1
  while (2 * w) <= parents.length {
    let last = level[level.length - 1]
    let next = []
    for i in 0..parents.length - (2 * w) + 1 { next.push(min(last[i], last[i + w])) }
    level.push(next)
    w = 2 * w
  }
  return level
}
fn common(level, a, b) {
  if a == b { return a }
  let lo = min(a, b) + 1
  let hi = max(a, b) + 1                   // range lo..hi
  let k = log2_floor(hi - lo)
  return min(level[k][lo], level[k][hi - (1 << k)])
}
```

## mesa-013 — Restrict a rewrite to the range where the name can occur

### Generic form
Before:
```text
fn rename(blocks, old, name) {
  for b in blocks {
    for i in 0..b.uses.length {
      if read(b, i) == old { b.uses[i] = name }
    }
  }
}
```
After:
```text
// range: first and last position with "old"; b.start: position of the block's first use
fn rename(blocks, old, name, range) {
  for b in blocks {
    if b.start + b.uses.length <= range.first { continue }
    if b.start > range.last { break }
    for i in max(0, range.first - b.start)..min(b.uses.length, range.last - b.start + 1) {
      if read(b, i) == old { b.uses[i] = name }
    }
  }
}
```

## mesa-015 — When merging lists without repeats, search only the earlier lists

### Generic form
Before:
```text
fn merge(lists) {
  let out = []
  for l in lists {
    for x in l { if not found(out, out.length, x) { out.push(x) } }
  }
  return out
}
```
After:
```text
fn merge(lists) {                          // no repeats inside a list
  let out = []
  for l in lists {
    if out.length == 0 { out = l.slice(); continue }
    let older = out.length
    for x in l { if not found(out, older, x) { out.push(x) } }
  }
  return out
}
```

## mesa-020 — Try all tile shapes and take the one with the fewest tiles

### Generic form
Before:
```text
fn layout(w, h, area, step) {              // sizes are multiples of step
  let tw = align(w, step)
  let th = align(h, step)
  let nx = 1
  let ny = 1
  while tw * th > area {
    if tw > max(step, th) { nx += 1; tw = align(ceil(w / nx), step) }
    else { ny += 1; th = align(ceil(h / ny), step) }
  }
  return { tw, th, count: nx * ny }
}
```
After:
```text
fn layout(w, h, area, step) {              // area >= step * step
  let best = nil
  for k in 1..=align(w, step) / step {
    let tw = k * step
    let th = min(floor(area / tw / step) * step, align(h, step))
    if th == 0 { continue }
    let count = ceil(w / tw) * ceil(h / th)
    let skew = abs(tw - th)
    if best == nil or count < best.count or (count == best.count and skew < best.skew) {
      best = { tw, th, count, skew }
    }
  }
  return best
}
```

## mesa-026 — Save and restore only what was ever changed

### Generic form
Before:
```text
fn save(s) { return copy_all(s.fields) }
fn restore(s, saved) { s.fields = copy_all(saved) }
fn write(s, i, v) { s.fields[i] = v }
```
After:
```text
fn write(s, i, v) { s.fields[i] = v; s.touched |= 1 << i }
fn save(s) {
  let out = { mask: s.touched, values: [] }
  for i in bits(s.touched) { out.values.push(s.fields[i]) }
  return out
}
fn restore(s, saved) {
  for i in bits(s.touched & ~saved.mask) { s.fields[i] = INITIAL }
  let k = 0
  for i in bits(saved.mask) { s.fields[i] = saved.values[k]; k += 1 }
  s.touched = saved.mask
}
```

## mesa-027 — Keep a history of how an object was used and skip impossible searches

### Generic form
Before:
```text
fn replace(ctx, old, now) {
  for t in ctx.tables {                    // vertex, constant, storage, stream ...
    for i in 0..t.length { if probe(t, i) == old { t[i] = now } }
  }
}
fn put(ctx, kind, i, obj) { ctx.tables[kind][i] = obj }
```
After:
```text
fn put(ctx, kind, i, obj) {
  ctx.tables[kind][i] = obj
  obj.history |= 1 << kind
}
fn replace(ctx, old, now) {
  for kind in 0..ctx.tables.length {
    if (old.history & (1 << kind)) == 0 { continue }
    let t = ctx.tables[kind]
    for i in 0..t.length { if probe(t, i) == old { t[i] = now } }
  }
  now.history |= old.history
}
```

## mesa-059 — Hash an address with a few shifts

### Generic form
Before:
```text
fn hash_address(p) {
  let h = 2166136261
  for i in 0..4 {                          // one multiplication per byte
    h = mul32(h ^ ((p >>> (8 * i)) & 255), 16777619)
  }
  return h
}
```
After:
```text
// p: address as a number, aligned to 4 bytes
fn hash_address(p) {
  return ((p >>> 2) ^ (p >>> 6) ^ (p >>> 10) ^ (p >>> 14)) >>> 0
}
```

## mesa-063 — Hand out registers in rotation to avoid false dependencies

### Generic form
Before:
```text
fn take(free) {
  let i = free.indexOf(true)               // always the lowest free register
  if i >= 0 { free[i] = false }
  return i
}
```
After:
```text
fn take(free, state) {                     // state.next: where the last search ended
  for k in 0..free.length {
    let i = (state.next + k) % free.length
    if free[i] {
      free[i] = false
      state.next = i + 1
      return i
    }
  }
  return -1
}
```

## mesa-065 — Search for a divisor only up to the square root

### Generic form
Before:
```text
fn next_divisor(d, n) {                  // smallest divisor of n above d, for 1 <= d < n
  let i = d + 1
  while (n % i) != 0 { i += 1 }
  return i
}
```
After:
```text
fn next_divisor(d, n) {
  let i = d + 1
  while i <= floor(n / i) {              // candidates up to the root
    if (n % i) == 0 { return i }
    i += 1
  }
  let k = min(d, floor(n / d))
  while k > 1 {                          // small partners, going down
    if (n % k) == 0 and floor(n / k) > d { return floor(n / k) }
    k -= 1
  }
  return n
}
```

## mesa-066 — Work out a regular count with a formula instead of trying all pairs

### Generic form
Before:
```text
// most positions of a run of length a that can touch one run of length b
fn worst_overlap(a, b, positions) {
  let worst = 0
  for q in 0..positions - b + 1 {
    let n = 0
    for p in 0..positions - a + 1 {
      if p < q + b and q < p + a { n += 1 }
    }
    worst = max(worst, n)
  }
  return worst
}
```
After:
```text
// needs room on both sides: positions >= (2 * a) + b
fn worst_overlap(a, b) {
  return a + b - 1
}
```

## mesa-069 — Factor a constant so that two narrow multiplications suffice

### Generic form
Before:
```text
// mul16(a, b): 32-bit a times 16-bit b, lower 32 bits
fn times_100000(a) {
  let high = mul16(a, 1)                   // 100000 = 1 * 65536 + 34464
  let low = mul16(a, 34464)
  return add32(high << 16, low)
}
```
After:
```text
fn times_100000(a) {
  return mul16(mul16(a, 400), 250)         // 100000 = 400 * 250
}
```

## mesa-076 — Remove min and max operands that can never decide the result

### Generic form
Before:
```text
fn level(x) {
  let inner = max(min(x, 255), 0)          // from one helper
  return max(min(inner, 128), 16)          // from another
}
```
After:
```text
fn level(x) {
  return max(min(x, 128), 16)              // limits of 255 and 0 can never decide
}
```

## mesa-077 — Replace a condition by its known value inside the branch

### Generic form
Before:
```text
fn shade(is_metal, base, light) {
  if is_metal {
    let spec = is_metal ? base : 4
    return light * spec + (is_metal ? 0 : base)
  }
  return light * base + (is_metal ? 7 : 1)
}
```
After:
```text
fn shade(is_metal, base, light) {
  if is_metal { return light * base }
  return light * base + 1
}
```

## mesa-083 — Build several variants and choose by estimated throughput

### Generic form
Before:
```text
fn choose(variants) {                      // sorted by width
  return variants[variants.length - 1]     // the widest
}
```
After:
```text
fn throughput(v) {                         // items per cycle
  let busy = {}
  for op in v.ops { busy[op.unit] = (busy[op.unit] ?? 0) + op.cycles }
  return v.width / max(...Object.values(busy))       // the busiest unit is the limit
}
fn choose(variants) {
  let best = variants[0]
  for v in variants { if throughput(v) > throughput(best) { best = v } }
  return best
}
```

## mesa-101 — Copy only the referenced items if an index list touches few

### Generic form
Before:
```text
fn prepare(items, index) {
  let lo = min(...index)
  let hi = max(...index)
  return { data: upload(items.slice(lo, hi + 1)), index: index.map(i => i - lo) }
}
```
After:
```text
fn prepare(items, index) {
  let lo = min(...index)
  let hi = max(...index)
  if hi - lo + 1 > 4 * index.length and index.length > 32 {
    return { data: upload(index.map(i => items[i])), index: nil }      // used in order
  }
  return { data: upload(items.slice(lo, hi + 1)), index: index.map(i => i - lo) }
}
```

## mesa-106 — Take many small objects from slabs and find the dead ones by marking

### Generic form
Before:
```text
// every object is linked to its owner so that it can be freed with it
fn make(ctx, size) { let p = general_alloc(size + 40); link(ctx, p); return p }
fn clean_up(ctx, reachable) {
  let old = ctx.all
  ctx.all = []
  for p in old {
    if reachable.has(p) { link(ctx, p) } else { general_free(p) }
  }
}
```
After:
```text
fn make(ctx, size) {
  let c = (size + 15) >> 4                 // classes of 16 bytes; larger sizes go elsewhere
  if ctx.free[c].length == 0 { add_slab(ctx, c) }
  let p = ctx.free[c].pop()
  p.used = true
  return p
}
fn clean_up(ctx, reachable) {
  for p in reachable { p.mark = true }
  for slot in ctx.slots {
    if slot.used and not slot.mark { slot.used = false; ctx.free[slot.cls].push(slot) }
    slot.mark = false
  }
}
```

## mesa-117 — Take many references at once and hand them out privately

### Generic form
Before:
```text
fn give(owner) {
  fetch_add(owner.obj, "refs", 1)
  return owner.obj
}
fn close(owner) { release(owner.obj, 1) }
fn release(obj, n) { if fetch_add(obj, "refs", -n) == n { obj.freed = true } }
```
After:
```text
fn give(owner) {                           // owner belongs to one thread
  if owner.private == 0 {
    fetch_add(owner.obj, "refs", 1000)
    owner.private = 1000
  }
  owner.private -= 1
  return owner.obj
}
fn close(owner) {                          // the unused ones and the owner's own reference
  release(owner.obj, owner.private + 1)
  owner.private = 0
}
fn release(obj, n) { if fetch_add(obj, "refs", -n) == n { obj.freed = true } }
```

## mesa-128 — End a repeated round at the step that changed something last

### Generic form
Before:
```text
fn run_until_stable(steps, state) {
  let changed = true
  while changed {
    changed = false
    for step in steps {
      if step(state) { changed = true }
    }
  }
}
```
After:
```text
// every step must be idempotent: running it again at once changes nothing
fn run_until_stable(steps, state) {
  let last = -1
  let changed = true
  while changed {
    changed = false
    for i in 0..steps.length {
      if i == last { return }           // all other steps ran since then without a change
      if steps[i](state) {
        changed = true
        last = i
      }
    }
  }
}
```

## mesa-140 — Measure a periodic flush from the last one, whoever caused it

### Generic form
Before:
```text
fn step(ctx, must_flush) {
  ctx.n += 1
  if must_flush { flush(ctx) }
  if ctx.n % 20 == 0 { flush(ctx) }        // even right after another flush
}
fn flush(ctx) { ctx.flushed.push(ctx.n) }
```
After:
```text
fn step(ctx, must_flush) {
  ctx.n += 1
  ctx.since += 1
  if must_flush or ctx.since >= 20 { flush(ctx) }
}
fn flush(ctx) {
  ctx.flushed.push(ctx.n)
  ctx.since = 0
}
```

## mesa-142 — Use measurements of the previous run to choose the method

### Generic form
Before:
```text
fn choose(pass) {
  return pass.draws > 5 ? "tiles" : "direct"         // knows nothing about the pixels
}
```
After:
```text
// history: pass key -> last sample counts, written when a pass has finished
fn choose(pass, history) {
  let h = history.get(pass.key)
  if h == undefined { return pass.draws > 5 ? "tiles" : "direct" }
  let avg = h.reduce((a, b) => a + b, 0) / h.length
  return avg * pass.cost_per_sample > TILE_OVERHEAD ? "tiles" : "direct"
}
```

## mesa-148 — Test a stored total for plausibility and rebuild it if it is wrong

### Generic form
Before:
```text
fn insert(c, key, size) {
  while c.total + size > c.limit and evict_one(c) { }
  if c.total + size > c.limit { return false }       // for ever, if the total is wrong
  c.files.set(key, size)
  c.total += size
  return true
}
```
After:
```text
fn insert(c, key, size) {
  while c.total + size > c.limit {
    if c.total > c.disk_size or not evict_one(c) {
      c.total = recount(c)                 // walks the directory, very rare
      if c.files.size == 0 { break }
    }
  }
  if size > c.limit { return false }
  c.files.set(key, size)
  c.total += size
  return true
}
```

## mesa-156 — Separate the test from the update to allow an early rejection

### Generic form
Before:
```text
fn draw(items, depth, writes) {
  let out = []
  for it in items {
    let c = shade(it)                      // may cancel: nil
    if c == nil or it.z >= depth[it.p] { continue }
    if writes { depth[it.p] = it.z }
    out.push(c)
  }
  return out
}
```
After:
```text
fn draw(items, depth, writes) {
  let out = []
  for it in items {
    if it.z >= depth[it.p] { continue }    // correct also if shade would cancel
    let c = shade(it)
    if c == nil { continue }
    if writes { depth[it.p] = it.z }       // still after shade
    out.push(c)
  }
  return out
}
```

## mesa-157 — Keep the farthest depth of each block and reject whole blocks

### Generic form
Before:
```text
fn draw_block(depth, at, z_of) {
  let drawn = 0
  for i in 0..64 {
    let z = z_of(i)
    if z < read(depth, at + i) { depth[at + i] = z; drawn += 1 }
  }
  return drawn
}
```
After:
```text
// far[b]: never smaller than any depth in block b
fn draw_block(depth, far, at, z_of, zmin, zmax) {    // zmin <= z_of(i) <= zmax
  let b = at >> 6
  if zmin >= far[b] { return 0 }
  let drawn = 0
  for i in 0..64 {
    let z = z_of(i)
    if z < read(depth, at + i) { depth[at + i] = z; drawn += 1 }
  }
  far[b] = min(far[b], zmax)               // this draw covers the whole block
  return drawn
}
```

## mesa-158 — Discard small triangles that lie between the sample points

### Generic form
Before:
```text
fn visible(tris) {
  return tris                              // the rasteriser finds out one by one
}
```
After:
```text
// pixel centres lie at k + 0.5
fn visible(tris) {
  return tris.filter(t => {
    let x0 = ceil(min(t.ax, t.bx, t.cx) - 0.5)       // first centre inside the bounds
    let x1 = floor(max(t.ax, t.bx, t.cx) - 0.5)      // last centre inside the bounds
    let y0 = ceil(min(t.ay, t.by, t.cy) - 0.5)
    let y1 = floor(max(t.ay, t.by, t.cy) - 0.5)
    return x0 <= x1 and y0 <= y1
  })
}
```

## mesa-159 — Clip only what exceeds the number range, and cut the rest per pixel

### Generic form
Before:
```text
fn prepare(poly, w, h) {
  if inside(poly, 0, 0, w, h) { return poly }
  return clip(poly, 0, 0, w, h)            // new corners
}
```
After:
```text
// GUARD: largest coordinate the rasteriser can represent
fn prepare(poly, w, h) {
  if inside(poly, -GUARD, -GUARD, GUARD, GUARD) { return poly }     // scissor: rows and row ends are limited once
  return clip(poly, 0, 0, w, h)
}
```

## mesa-169 — Put as many items into a group as its resources allow

### Generic form
Before:
```text
fn items_per_group(item) {
  return 1
}
```
After:
```text
fn items_per_group(item) {                 // sizes of one item, all > 0
  let n = floor(LANES / item.lanes)
  n = min(n, floor(SHARED_BYTES / (item.in_bytes + item.out_bytes)))
  n = min(n, floor(OUTPUT_BYTES / item.out_bytes))
  return max(1, min(n, MEASURED_MAX))
}
```

## mesa-170 — Choose the walking order by what the job writes

### Generic form
Before:
```text
fn run_groups(nx, ny, nz, work) {          // depth fastest, for every job
  for y in 0..ny { for x in 0..nx { for z in 0..nz { work(x, y, z) } } }
}
```
After:
```text
fn run_groups(nx, ny, nz, work, writes_volume) {
  if not writes_volume {
    for y in 0..ny { for x in 0..nx { for z in 0..nz { work(x, y, z) } } }
  } else {
    for z in 0..nz { for y in 0..ny { for x in 0..nx { work(x, y, z) } } }
  }
}
```

## mesa-172 — Skip lookups whose results only neighbour pixels would need

### Generic form
Before:
```text
fn lookup(tex, quad, coords) {             // quad.live: pixels really drawn
  return coords.map(c => fetch(tex, c))
}
```
After:
```text
// skip_helpers: set by the compiler if no slope depends on the result
fn lookup(tex, quad, coords, skip_helpers) {
  return coords.map((c, i) => {
    if skip_helpers and not quad.live[i] { return 0 }
    return fetch(tex, c)
  })
}
```

## mesa-178 — Read uncached memory with streaming loads into a normal buffer

### Generic form
Before:
```text
fn read_back(src, n) {
  let out = []
  for i in 0..n { out.push(plain_load4(src, i)) }    // one bus access each
  return out
}
```
After:
```text
// src aligned to 16 bytes, n a multiple of 4 words
fn read_back(src, n) {
  let out = []
  for i in 0..n / 4 { out.push(...stream_load16(src, 4 * i)) }     // one bus access per line
  return out
}
```

## mesa-179 — Flush cache lines with the unordered instruction and one fence

### Generic form
Before:
```text
fn invalidate(cpu, start, size) {
  for line in lines_of(start, size) { cpu.flush_ordered(line) }
  cpu.fence()
}
```
After:
```text
fn invalidate(cpu, start, size) {
  if not cpu.has_unordered { return invalidate_old(cpu, start, size) }
  cpu.fence()                              // earlier writes first
  for line in lines_of(start, size) { cpu.flush_unordered(line) }
  cpu.fence()                              // all flushes finished
}
fn invalidate_old(cpu, start, size) {
  for line in lines_of(start, size) { cpu.flush_ordered(line) }
  cpu.fence()
}
```
