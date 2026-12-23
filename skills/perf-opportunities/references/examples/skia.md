# Before/after examples for skia cards (33 cards)

Each `## <card id>` section holds one or more examples. A "Generic form" example is language-neutral pseudocode of the technique; the others are real changes, cut down to the lines that show the technique and distilled from the cited commits, not verbatim. Fetch one card's examples with:
awk '/^## skia-NNN /{p=1;print;next} /^## /{p=0} p' skia.md

## skia-001 — Walk a convex shape with one left edge and one right edge

### Generic form
Before:
```text
fn fill_rows(edges, height, span) {  // edges: {top, bottom, x, step}, convex shape
  for y in 0..height {
    let crossings = []
    for e in edges {
      if e.top <= y && y < e.bottom { crossings.push(e.x + e.step * (y - e.top)) }
    }
    crossings.sort((a, b) => a - b)
    for i in 0..length(crossings) step 2 { span(y, crossings[i], crossings[i + 1]) }
  }
}
```
After:
```text
// left and right: chains sorted by top, each covering the same rows without gaps
fn fill_convex(left, right, span) {
  let l = 0, r = 0
  while l < length(left) && r < length(right) {
    let a = left[l], b = right[r]
    let y = max(a.top, b.top), end = min(a.bottom, b.bottom)
    let xa = a.x + a.step * (y - a.top), xb = b.x + b.step * (y - b.top)
    while y < end { span(y, xa, xb); xa += a.step; xb += b.step; y += 1 }
    if a.bottom == end { l += 1 }
    if b.bottom == end { r += 1 }
  }
}
```

## skia-002 — Join or cancel vertical edges as they are added

### Generic form
Before:
```text
fn add_edges(input) {  // each edge: {x, top, bottom, wind}, wind is +1 or -1
  let edges = []
  for e in input { edges.push({ ...e }) }
  return edges
}
```
After:
```text
fn add_edges(input) {
  let edges = []
  for e in input {
    let last = edges[length(edges) - 1], same_x = last && last.x == e.x
    if same_x && last.wind == e.wind && (last.bottom == e.top || last.top == e.bottom) {
      last.top = min(last.top, e.top); last.bottom = max(last.bottom, e.bottom)
    } else if same_x && last.wind != e.wind && last.top == e.top && last.bottom == e.bottom {
      edges.pop()  // equal extent, opposite direction: no effect on any row
    } else {
      edges.push({ ...e })
    }
  }
  return edges  // fewer edges, same winding sum for every x and row
}
```

## skia-003 — Drop items that lie wholly past the side that cannot affect the result

### Generic form
Before:
```text
fn coverage(edges, rows, width) {  // edge: {x, top, bottom, wind}
  let out = []
  for y in 0..rows {
    let active = edges.filter(e => e.top <= y && y < e.bottom).sort((a, b) => a.x - b.x)
    let winding = 0, i = 0
    for x in 0..width {
      while i < length(active) && active[i].x <= x { winding += active[i].wind; i += 1 }
      out.push(winding != 0)
    }
  }
  return out
}
```
After:
```text
fn coverage(edges, rows, width) {
  let kept = edges.filter(e => e.x < width)  // left of the area must stay: it sets the winding
  let out = []
  for y in 0..rows {
    let active = kept.filter(e => e.top <= y && y < e.bottom).sort((a, b) => a.x - b.x)
    let winding = 0, i = 0
    for x in 0..width {
      while i < length(active) && active[i].x <= x { winding += active[i].wind; i += 1 }
      out.push(winding != 0)
    }
  }
  return out
}
```

## skia-006 — Give rectangles their own entry point through every layer

### Generic form
Before:
```text
const SUB = 4  // sub-rows and sub-columns per pixel
fn cover_rect(x0, x1, y0, y1, w, h) {  // borders in sub-pixels
  let cover = array(w * h, 0)
  for sy in y0..y1 {
    for sx in x0..x1 { cover[floor(sy / SUB) * w + floor(sx / SUB)] += 1 }
  }
  return cover
}
```
After:
```text
fn cover_rect(x0, x1, y0, y1, w, h) {
  let cover = array(w * h, 0), column = array(w, 0)
  for sx in x0..x1 { column[floor(sx / SUB)] += 1 }  // one sub-row, computed once
  for y in floor(y0 / SUB)..ceil(y1 / SUB) {
    let rows = min(y1, (y + 1) * SUB) - max(y0, y * SUB)  // 4 for all middle rows
    for x in 0..w { cover[y * w + x] = column[x] * rows }
  }
  return cover
}
```

## skia-007 — Write sorted input straight into the result instead of merging pieces

### Generic form
Before:
```text
fn union_runs(a, b) {  // sorted disjoint [start, end) runs, touching runs are joined
  let all = [...a, ...b].sort((p, q) => p[0] - q[0]), out = []
  for [start, end] in all {
    let last = out[length(out) - 1]
    if last && start <= last[1] { last[1] = max(last[1], end) } else { out.push([start, end]) }
  }
  return out
}
fn from_pieces(pieces) {
  let result = []
  for piece in pieces { result = union_runs(result, [piece]) }  // walks the whole result
  return result
}
```
After:
```text
fn from_pieces(pieces) {  // pieces sorted by start and disjoint
  let result = []
  for [start, end] in pieces {
    let last = result[length(result) - 1]
    if last && start == last[1] { last[1] = end } else { result.push([start, end]) }
  }
  return result
}
```

## skia-009 — Recognise a simple shape before converting it to the general form

### Generic form
Before:
```text
fn stroke_rect(x0, y0, x1, y1, r, W, H) {  // r: half the line width, square corners
  let image = array(W * H, 0)
  for y in 0..H {
    for x in 0..W {
      let outer = x >= x0 - r && x < x1 + r && y >= y0 - r && y < y1 + r
      let inner = x >= x0 + r && x < x1 - r && y >= y0 + r && y < y1 - r
      if outer && !inner { image[y * W + x] = 1 }
    }
  }
  return image
}
```
After:
```text
fn stroke_rect(x0, y0, x1, y1, r, W, H) {
  let image = array(W * H, 0)
  let bar = (l, t, rgt, btm) => {
    for y in max(0, t)..min(H, btm) { for x in max(0, l)..min(W, rgt) { image[y * W + x] = 1 } }
  }
  if x1 - x0 <= 2 * r || y1 - y0 <= 2 * r { bar(x0 - r, y0 - r, x1 + r, y1 + r); return image }
  bar(x0 - r, y0 - r, x1 + r, y0 + r)
  bar(x0 - r, y1 - r, x1 + r, y1 + r)
  bar(x0 - r, y0 + r, x0 + r, y1 - r)
  bar(x1 - r, y0 + r, x1 + r, y1 - r)
  return image
}
```

## skia-011 — Limit the number of grid cells, not only their size

### Generic form
Before:
```text
fn make_grid(width, height, cell) {
  return { cols: max(1, ceil(width / cell)), rows: max(1, ceil(height / cell)), cw: cell, ch: cell }
}
fn touched(grid, r) {
  return (floor(r.x1 / grid.cw) - floor(r.x0 / grid.cw) + 1) *
         (floor(r.y1 / grid.ch) - floor(r.y0 / grid.ch) + 1)
}
```
After:
```text
fn make_grid(width, height, cell) {
  let cols = min(MAX_CELLS, max(1, ceil(width / cell)))
  let rows = min(MAX_CELLS, max(1, ceil(height / cell)))
  // cells grow on large surfaces, so results are more conservative by design
  return { cols, rows, cw: max(cell, width / cols), ch: max(cell, height / rows) }
}
fn touched(grid, r) {
  return (floor(r.x1 / grid.cw) - floor(r.x0 / grid.cw) + 1) *
         (floor(r.y1 / grid.ch) - floor(r.y0 / grid.ch) + 1)
}
```

## skia-012 — Shrink the data before a very wide filter

### Generic form
Before:
```text
fn wide_blur(src, radius) {
  return blur(src, radius)  // cost: length * radius
}
```
After:
```text
fn wide_blur(src, radius) {  // an approximation by design
  if radius <= MAX_RADIUS || length(src) < 2 { return blur(src, radius) }
  let n = length(src), half = []
  for i in 0..n step 2 { half.push((src[i] + src[min(i + 1, n - 1)]) / 2) }
  let small = wide_blur(half, radius / 2)
  return src.map((v, i) => {  // linear interpolation back to full size
    let x = max(0, (i - 0.5) / 2), k = min(floor(x), length(small) - 1)
    let next = min(k + 1, length(small) - 1)
    return small[k] + (small[next] - small[k]) * (x - k)
  })
}
```

## skia-013 — Evaluate the inner sum once per column and reuse it

### Generic form
Before:
```text
fn profile(count, kernel, column) {  // column(x): expensive vertical sum at x
  let out = []
  for i in 0..count {
    let sum = 0
    for k in 0..length(kernel) { sum += kernel[k] * column(i + k) }
    out.push(sum)
  }
  return out
}
```
After:
```text
fn profile(count, kernel, column) {
  let columns = []
  if count > 0 { for x in 0..count + length(kernel) - 1 { columns.push(column(x)) } }
  let out = []
  for i in 0..count {
    let sum = 0
    for k in 0..length(kernel) { sum += kernel[k] * columns[i + k] }
    out.push(sum)
  }
  return out
}
```

## skia-016 — Use a cheaper test that may say no too often

### Generic form
Before:
```text
fn keep_convex_flag(shape, matrix) {
  if !matrix.scale_translate { return false }
  return shape.convex && (exact_is_rect(shape) || exact_is_round_rect(shape))
}
```
After:
```text
fn keep_convex_flag(shape, matrix) {
  if !shape.convex || !matrix.scale_translate { return false }
  let p = shape.points  // may be false for some valid shapes: the flag is then recomputed
  for i in 1..length(p) {
    if p[i - 1][0] != p[i][0] && p[i - 1][1] != p[i][1] { return false }
  }
  return true
}
```

## skia-017 — Track the dense low ids in a bit array before the hash table

### Generic form
Before:
```text
fn first_time(seen, id) {
  if seen.table.has(id) { return false }
  seen.table.add(id)
  return true
}
```
After:
```text
const SMALL = 512
fn first_time(seen, id) {  // seen.bits: 16 words of 32 bits
  if id < SMALL {
    let word = id >> 5, bit = 1 << (id & 31)
    if seen.bits[word] & bit { return false }
    seen.bits[word] |= bit
    return true
  }
  if seen.table.has(id) { return false }
  seen.table.add(id)
  return true
}
```

## skia-019 — Let the first pass record where the second pass must look

### Generic form
Before:
```text
fn take_minimum(cursors) {  // cursors: positions in sorted streams, advanced in place
  let least = Infinity
  for c in cursors { least = min(least, c.value()) }
  for c in cursors { if c.value() == least { c.next() } }
  return least
}
```
After:
```text
fn take_minimum(cursors) {
  let least = Infinity, first = 0, last = -1
  for i in 0..length(cursors) {
    let v = cursors[i].value()
    if v < least { least = v; first = i; last = i } else if v == least { last = i }
  }
  for i in first..=last { if cursors[i].value() == least { cursors[i].next() } }
  return least
}
```

## skia-028 — Emit simple steps and let the consumer combine them

### Generic form
Before:
```text
fn emit_clip(out, shapes, intersect) {
  if length(shapes) == 0 { return }
  let combined = shapes[0]
  for s in shapes.slice(1) { combined = intersect(combined, s) }  // costly geometry
  out.push(['clip', combined])
}
```
After:
```text
fn emit_clip(out, shapes) {  // the format intersects successive clips by itself
  for s in shapes { out.push(['clip', s]) }
}
```

## skia-030 — Decide which steps are needed from the inside out

### Generic form
Before:
```text
fn plan(src, dst) {
  let steps = [
    { op: 'decode', curve: src.curve }, { op: 'matrix', from: src.gamut, to: dst.gamut },
    { op: 'encode', curve: invert_curve(dst.curve) },  // expensive to build
  ]
  if src.gamut == dst.gamut { steps.splice(1, 1) }
  if length(steps) == 2 && src.curve == dst.curve { steps = [] }
  return steps
}
```
After:
```text
fn plan(src, dst) {
  let gamut = src.gamut != dst.gamut
  if !gamut && src.curve == dst.curve { return [] }
  let steps = [{ op: 'decode', curve: src.curve }]
  if gamut { steps.push({ op: 'matrix', from: src.gamut, to: dst.gamut }) }
  steps.push({ op: 'encode', curve: invert_curve(dst.curve) })
  return steps
}
```

## skia-039 — Compute a minimal version and stretch its constant middle

### Generic form
Before:
```text
fn blurred_box(size, r) {  // 1D box of ones, window 2r + 1, size >= 2r + 1
  let out = []
  for x in -r..size + r {
    let sum = 0
    for k in x - r..=x + r { if k >= 0 && k < size { sum += 1 } }
    out.push(sum)
  }
  return out
}
```
After:
```text
fn blurred_box(size, r) {
  let small = blur_small(2 * r + 1, r)  // could come from a cache keyed by r alone
  let half = 2 * r, middle = small[half]
  let out = small.slice(0, half)
  for x in 0..size + 2 * r - 2 * half { out.push(middle) }
  return out.concat(small.slice(length(small) - half))
}
```

## skia-043 — Keep the limits in the space where the test is done

### Generic form
Before:
```text
fn is_hidden(state, box) {
  if state.local_window == null {  // reset by each change of the transform
    let inv = invert(state.matrix)
    state.local_window = map_box(inv, state.window)
  }
  let w = state.local_window
  return box[2] <= w[0] || box[0] >= w[2] || box[3] <= w[1] || box[1] >= w[3]
}
```
After:
```text
fn is_hidden(state, box) {
  let b = map_box(state.matrix, box), w = state.window  // window changes rarely
  return !(b[2] > w[0] && b[0] < w[2] && b[3] > w[1] && b[1] < w[3])  // NaN counts as hidden
}
```

## skia-046 — Do not cache items that are too large to be reused

### Generic form
Before:
```text
fn draw(item, cache) {  // cache: {map, bytes, limit}
  let image = cache.map.get(item.key)
  if image == null {
    image = render(item)
    if cache.bytes + item.size > cache.limit { cache.map.clear(); cache.bytes = 0 }
    cache.map.set(item.key, image); cache.bytes += item.size
  }
  return image
}
```
After:
```text
const MAX_ITEM = 256
fn draw(item, cache) {
  if item.size > MAX_ITEM { return render(item) }  // directly, leaves the cache alone
  let image = cache.map.get(item.key)
  if image == null {
    image = render(item)
    if cache.bytes + item.size > cache.limit { cache.map.clear(); cache.bytes = 0 }
    cache.map.set(item.key, image); cache.bytes += item.size
  }
  return image
}
```

## skia-049 — Mark objects that will be used only once

### Generic form
Before:
```text
fn draw_path(path, cache, build) {
  let mesh = cache.get(path.id)
  if mesh == null { mesh = build(path); cache.set(path.id, mesh) }
  return mesh
}
```
After:
```text
fn draw_path(path, cache, build) {
  if path.temporary { return build(path) }  // set where a path is made for one call
  let mesh = cache.get(path.id)
  if mesh == null { mesh = build(path); cache.set(path.id, mesh) }
  return mesh
}
```

## skia-056 — Keep a bitmap of values for which the expensive rule never applies

### Generic form
Before:
```text
fn cluster_starts(units, next_boundary) {  // next_boundary: slow library rule
  let starts = [], i = 0
  while i < length(units) {
    starts.push(i)
    i = next_boundary(units, i)
  }
  return starts
}
```
After:
```text
fn stands_alone(unit) { return (ALONE[unit >> 5] >>> (unit & 31)) & 1 }
fn cluster_starts(units, next_boundary) {
  // ALONE: no two members of the set are ever joined by the rule
  let starts = [], i = 0, n = length(units)
  while i < n {
    starts.push(i)
    let simple = i + 1 == n || (stands_alone(units[i]) && stands_alone(units[i + 1]))
    i = simple ? i + 1 : next_boundary(units, i)
  }
  return starts
}
```

## skia-057 — Transpose a sparse table and store few-valued rows with 2-bit codes

### Generic form
Before:
```text
fn next_state(table, state, input) {  // table[input][state], 16 bits per cell
  return table[input][state]
}
```
After:
```text
fn pack(table, states) {  // rows by state; full rows stay as they are
  return list_of(states, s => {
    let cells = table.map(row => row[s])
    let values = [...new Set(cells.filter(v => v != 0))]
    if length(values) > 3 { return { full: cells } }
    let bits = array(ceil(length(cells) / 16), 0)  // 16 codes per word
    cells.forEach((v, i) => { bits[i >> 4] |= (values.indexOf(v) + 1) << ((i & 15) * 2) })
    return { values, bits }
  })
}
fn next_state(packed, state, input) {
  let row = packed[state]; if row.full { return row.full[input] }
  let code = (row.bits[input >> 4] >>> ((input & 15) * 2)) & 3
  return code == 0 ? 0 : row.values[code - 1]
}
```

## skia-058 — Snap almost-full and almost-empty values to the fast case

### Generic form
Before:
```text
fn blend_row(dst, src, cover, work) {
  for i in 0..length(dst) {
    if cover[i] == 0 { continue }
    if cover[i] == 255 { dst[i] = src[i]; continue }
    work.blends += 1
    dst[i] = round((src[i] * cover[i] + dst[i] * (255 - cover[i])) / 255)
  }
}
```
After:
```text
fn blend_row(dst, src, cover, work) {  // differs by at most 8 steps of 255 by design
  for i in 0..length(dst) {
    let c = cover[i]
    if c < 8 { continue }
    if c > 247 { dst[i] = src[i]; continue }
    work.blends += 1
    dst[i] = round((src[i] * c + dst[i] * (255 - c)) / 255)
  }
}
```

## skia-060 — Check a batch for NaN and infinity with one accumulated product

### Generic form
Before:
```text
fn bounds(xs) {  // returns null if any value is NaN or infinite; xs is not empty
  let lo = xs[0], hi = xs[0]
  for x in xs {
    if !is_finite(x) { return null }
    lo = min(lo, x)
    hi = max(hi, x)
  }
  return [lo, hi]
}
```
After:
```text
fn bounds(xs) {
  let lo = xs[0], hi = xs[0], zero = 0
  for x in xs {
    zero *= x  // stays 0 (or -0) while all values are finite, else becomes NaN for good
    lo = min(lo, x)
    hi = max(hi, x)
  }
  return zero == 0 ? [lo, hi] : null
}
```

## skia-071 — Accept one step of error if the end points stay exact

### Generic form
Before:
```text
fn scale(value, alpha) {  // both in 0..=255
  let x = value * alpha + 128
  return (x + (x >> 8)) >> 8
}
```
After:
```text
fn scale(value, alpha) {  // within 1 of the exact result, by design
  return (value * alpha + 255) >> 8  // exact if value or alpha is 0 or 255
}
```

## skia-072 — Factor out shared weights so each multiply is done once

### Generic form
Before:
```text
fn bilinear(tl, tr, bl, br, wx, wy) {  // weights 0..=16, samples 0..=255
  return (tl * (16 - wx) * (16 - wy) + tr * wx * (16 - wy)
        + bl * (16 - wx) * wy + br * wx * wy) >> 8
}
```
After:
```text
fn bilinear(tl, tr, bl, br, wx, wy) {
  let left = (tl << 4) + (bl - tl) * wy    // each column mixed in y: one multiply
  let right = (tr << 4) + (br - tr) * wy
  return ((left << 4) + (right - left) * wx) >> 8
}
```

## skia-073 — Compute floor by converting to integer and back

### Generic form
Before:
```text
fn floor_all(values) {
  let out = []
  for v in values { out.push(library_floor(v)) }
  return out
}
```
After:
```text
fn floor_all(values) {  // every |v| < 2^31, no NaN
  let out = []
  for v in values {
    let t = v | 0                 // truncates toward zero
    out.push(t - (t > v ? 1 : 0))  // compare mask turned into a subtraction
  }
  return out
}
```

## skia-077 — Use the simple closed form when the matrix class is known

### Generic form
Before:
```text
fn invert(m) {  // m: scale sx sy sz, translate tx ty tz, no other terms
  return {
    sx: 1 / m.sx, sy: 1 / m.sy, sz: 1 / m.sz,
    tx: -m.tx / m.sx, ty: -m.ty / m.sy, tz: -m.tz / m.sz,
  }
}
```
After:
```text
fn invert(m) {  // translation can differ in the last bit
  let ix = 1 / m.sx, iy = 1 / m.sy, iz = 1 / m.sz
  return { sx: ix, sy: iy, sz: iz, tx: -m.tx * ix, ty: -m.ty * iy, tz: -m.tz * iz }
}
```

## skia-081 — Remove empty brackets and one-item layers from a recorded list

### Generic form
Before:
```text
fn optimize(ops) { return ops }  // played back as recorded
```
After:
```text
fn optimize(ops) {
  let out = []
  for op in ops {
    let a = out[length(out) - 1], b = out[length(out) - 2]
    if op.type != 'restore' || !a { out.push(op); continue }
    if a.type == 'save' {
      out.pop()  // nothing was drawn in between
    } else if a.type == 'draw' && a.alpha == 1 && b && b.type == 'layer' {
      out.length -= 2
      out.push({ ...a, alpha: b.alpha })  // one opaque draw takes the layer alpha
    } else { out.push(op) }
  }
  return out
}
```

## skia-082 — Judge inlining by body size times number of calls

### Generic form
Before:
```text
fn choose(functions, limit) {  // function: {name, size, calls, callees}
  return functions.filter(f => f.size <= limit).map(f => f.name)
}
```
After:
```text
fn choose(functions, limit, budget) {  // callees come before their callers
  let chosen = [], spent = 0, size = {}
  for f in functions {  // f.callees: one name for each call in the body
    size[f.name] = f.size
    for g in f.callees { if chosen.includes(g) { size[f.name] += size[g] } }  // copied in already
    if f.calls == 1 { chosen.push(f.name); continue }
    let cost = size[f.name] * f.calls
    if cost > limit || spent + cost > budget { continue }
    spent += cost
    chosen.push(f.name)
  }
  return chosen  // other choices by design
}
```

## skia-100 — Count the nodes of a bulk-built tree and allocate them together

### Generic form
Before:
```text
fn build(boxes, fan) {
  let level = boxes.map((b, i) => ({ lo: b[0], hi: b[1], item: i }))  // each node on its own
  while length(level) > 1 {
    let next = []
    for i in 0..length(level) step fan {
      let kids = level.slice(i, i + fan)
      let lo = min(...kids.map(k => k.lo)), hi = max(...kids.map(k => k.hi))
      next.push({ lo, hi, kids })
    }
    level = next
  }
  return level[0]
}
```
After:
```text
fn build(boxes, fan) {  // fan >= 2; node i owns nodes i * fan ... of the level before
  let n = length(boxes), total = n
  for (let m = n; m > 1;) { m = ceil(m / fan); total += m }
  let lo = new Float64Array(total), hi = new Float64Array(total)  // all nodes at once
  boxes.forEach((b, i) => { lo[i] = b[0]; hi[i] = b[1] })
  for (let from = 0, size = n; size > 1; from += size, size = ceil(size / fan)) {
    for i in 0..size {
      let p = from + size + floor(i / fan), first = i % fan == 0
      lo[p] = first ? lo[from + i] : min(lo[p], lo[from + i])
      hi[p] = first ? hi[from + i] : max(hi[p], hi[from + i])
    }
  }
  return { lo, hi, n }
}
```

## skia-119 — Align to what the hardware needs, not to a multiple of the item size

### Generic form
Before:
```text
fn place_all(sizes, alignment) {
  let at = 0, offsets = []
  for size in sizes {
    let step = lcm(alignment, size)
    at = ceil(at / step) * step
    offsets.push(at)
    at += size
  }
  return { offsets, used: at }
}
```
After:
```text
fn place_all(sizes, alignment) {  // alignment is a power of two; bound by byte offset
  let at = 0, offsets = []
  for size in sizes {
    at = (at + alignment - 1) & ~(alignment - 1)
    offsets.push(at)
    at += size
  }
  return { offsets, used: at }  // other offsets, same guarantees
}
```

## skia-120 — Let one batch refer to several sources

### Generic form
Before:
```text
fn make_batches(draws) {  // draw: {texture, quad}
  let batches = []
  for d in draws {
    let last = batches[length(batches) - 1]
    if last && last.texture == d.texture { last.quads.push(d.quad) }
    else { batches.push({ texture: d.texture, quads: [d.quad] }) }
  }
  return batches
}
```
After:
```text
fn make_batches(draws, slots) {  // slots: textures per draw call, e.g. 4 or 8
  let batches = []
  for d in draws {
    let last = batches[length(batches) - 1]
    let slot = last ? last.textures.indexOf(d.texture) : -1
    if last && slot < 0 && length(last.textures) < slots {
      slot = last.textures.push(d.texture) - 1 }
    if !last || slot < 0 {
      last = { textures: [d.texture], quads: [] }; slot = 0
      batches.push(last)
    }
    last.quads.push([d.quad, slot])
  }
  return batches
}
```

## skia-122 — Write relative and rounded numbers in text formats

### Generic form
Before:
```text
fn write_trace(events) {  // times in microseconds since boot
  return '[' + events.map(e =>
    '{"name":"' + e.name + '","cat":"' + e.category + '","ts":' + e.start +
    ',"dur":' + e.length + ',"tid":' + e.thread + '}').join(',') + ']'
}
```
After:
```text
fn write_trace(events) {  // times relative and rounded, ids renumbered, by design
  let base = events.reduce((m, e) => min(m, e.start), Infinity), ids = new Map()
  let short = x => String(round(x * 1000) / 1000)  // 3 digits
  let id = t => { if (!ids.has(t)) ids.set(t, ids.size + 1); return ids.get(t) }
  return '[' + events.map(e =>
    '{"name":"' + e.name + '","ts":' + short(e.start - base) +
    ',"dur":' + short(e.length) + ',"tid":' + id(e.thread) + '}').join(',') + ']'
}
```

## skia-123 — Write a ring buffer twice so windows are contiguous

### Generic form
Before:
```text
fn filter(input, kernel) {
  let size = length(kernel), ring = array(size, 0), head = 0, out = []
  for x in input {
    ring[head] = x
    head = (head + 1) % size  // now the oldest sample
    let sum = 0
    for k in 0..size { sum += kernel[k] * ring[(head + k) % size] }
    out.push(sum)
  }
  return out
}
```
After:
```text
fn filter(input, kernel) {
  let size = length(kernel), ring = array(2 * size, 0), head = 0, out = []
  for x in input {
    ring[head] = x
    ring[head + size] = x
    head += 1
    if head == size { head = 0 }
    let sum = 0
    for k in 0..size { sum += kernel[k] * ring[head + k] }
    out.push(sum)
  }
  return out
}
```
