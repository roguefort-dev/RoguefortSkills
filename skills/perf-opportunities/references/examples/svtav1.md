# Before/after examples for svtav1 cards (30 cards)

Each `## <card id>` section holds one or more examples. A "Generic form" example is language-neutral pseudocode of the technique; the others are real changes, cut down to the lines that show the technique and distilled from the cited commits, not verbatim. Fetch one card's examples with:
awk '/^## svtav1-NNN /{p=1;print;next} /^## /{p=0} p' svtav1.md

## svtav1-002 — Search only the part no earlier window covered

### Generic form
Before:
```text
fn best_of_windows(windows, cost) { // windows [from, to) in search order
  let best = inf, at = -1
  for [from, to] in windows {
    for x in from..to {
      let c = cost(x)
      if c < best { best = c; at = x }
    }
  }
  return [best, at]
}
```
After:
```text
fn best_of_windows(windows, cost) { // sorted by start; only the overall best is wanted
  let best = inf, at = -1, done = -inf
  for [from, to] in windows {
    for x in max(from, done)..to { // what lies before done was judged already
      let c = cost(x)
      if c < best { best = c; at = x }
    }
    done = max(done, to)
  }
  return [best, at]
}
```

## svtav1-006 — Let two coarse results decide which fine splits to try

### Generic form
Before:
```text
fn best_shape(cost) {
  let shapes = ["whole", "rows2", "columns2", "rows4", "columns4"]
  let best = inf, pick = ""
  for s in shapes {
    let c = cost(s)
    if c < best { best = c; pick = s }
  }
  return pick
}
```
After:
```text
fn best_shape(cost, percent) { // a heuristic: a skipped shape could have won
  let whole = cost("whole"), rows = cost("rows2"), columns = cost("columns2")
  let best = min(whole, rows, columns), limit = 100 + percent
  let pick = whole == best ? "whole" : rows == best ? "rows2" : "columns2"
  if rows * 100 <= min(whole, columns) * limit {
    let c = cost("rows4")
    if c < best { best = c; pick = "rows4" }
  }
  if columns * 100 <= min(whole, rows) * limit {
    if cost("columns4") < best { pick = "columns4" }
  }
  return pick
}
```

## svtav1-008 — Visit positions coarse to fine when a table has a cap

### Generic form
Before:
```text
fn sample_positions(n, limit) { // which positions enter a table of limited size
  let kept = []
  for p in 0..n {
    if length(kept) == limit { break } // only the start of the range is covered
    kept.push(p)
  }
  return kept
}
```
After:
```text
fn sample_positions(n, limit, size) { // size: power of two; another choice by design
  let kept = []
  for p in 0..n step size { if length(kept) < limit { kept.push(p) } }
  for s in halves(size) { // size/2, size/4, .., 1
    for p in s..n step 2 * s { // only positions no coarser pass has visited
      if length(kept) == limit { return kept }
      kept.push(p)
    }
  }
  return kept
}
```

## svtav1-009 — Use a value that fits the key as its own hash

### Generic form
Before:
```text
fn key_of_square(p, x, y) { // 2x2 samples of 8 bits
  return checksum([p[y][x], p[y][x + 1], p[y + 1][x], p[y + 1][x + 1]])
}
```
After:
```text
fn key_of_square(p, x, y) { // the four bytes are the key: no collisions at this level
  return (p[y][x] | (p[y][x + 1] << 8) | (p[y + 1][x] << 16) | (p[y + 1][x + 1] << 24)) >>> 0
}
```

## svtav1-010 — Check once that half the rows represent the whole

### Generic form
Before:
```text
fn block_error(a, b) {
  let sum = 0
  for y in 0..length(a) { sum += row_error(a[y], b[y]) }
  return sum
}
```
After:
```text
fn half_is_enough(a, b, percent) { // asked once per block, with the first candidate
  let even = 0, odd = 0
  for y in 0..length(a) step 2 { even += row_error(a[y], b[y]) }
  for y in 1..length(a) step 2 { odd += row_error(a[y], b[y]) }
  return abs(even - odd) * 100 <= percent * max(odd, 1)
}
fn block_error(a, b, half) { // an estimate when half is true
  let sum = 0, step = half ? 2 : 1
  for y in 0..length(a) step step { sum += row_error(a[y], b[y]) }
  return sum * step
}
```

## svtav1-011 — Size the search window by what the first look found

### Generic form
Before:
```text
fn window_size(wide) {
  return wide // the same window for every block
}
```
After:
```text
fn window_size(wide, coarse_cost, coarse_offset, quiet_cost, low_cost) { // a heuristic
  if coarse_cost < quiet_cost and abs(coarse_offset) <= 2 {
    return max(3, wide >> 3) // hardly moved and matches well
  }
  if coarse_cost < low_cost { return max(3, wide >> 1) }
  return wide
}
```

## svtav1-015 — Search independent settings separately and combine the best

### Generic form
Before:
```text
fn best_pair(n, cost_u, cost_v, joint_cost) { // joint_cost depends on the signs only
  let best = inf, pick = []
  for su in 0..2 { for sv in 0..2 { for u in 0..n { for v in 0..n {
    let c = cost_u(su, u) + cost_v(sv, v) + joint_cost(su, sv)
    if c < best { best = c; pick = [su, sv, u, v] }
  } } } }
  return [best, pick]
}
```
After:
```text
fn best_of(n, cost, s) { // best value of one plane for one sign
  let best = inf, at = -1
  for i in 0..n { let c = cost(s, i); if c < best { best = c; at = i } }
  return [best, at]
}
fn best_pair(n, cost_u, cost_v, joint_cost) { // 4 * n costs instead of 8 * n * n
  let us = [0, 1].map(s => best_of(n, cost_u, s)), vs = [0, 1].map(s => best_of(n, cost_v, s))
  let best = inf, pick = []
  for su in 0..2 { for sv in 0..2 {
    let c = us[su][0] + vs[sv][0] + joint_cost(su, sv)
    if c < best { best = c; pick = [su, sv, us[su][1], vs[sv][1]] }
  } }
  return [best, pick]
}
```

## svtav1-016 — Refine only the part of the list that carries the value

### Generic form
Before:
```text
fn refine_all(values, order, last, refine) { // order: most important positions first
  for k in 0..last { refine(values, order[k]) }
  return values
}
```
After:
```text
fn refine_all(values, order, last, refine, share) { // a heuristic: the tail stays as it is
  let end = share > 0 ? min(last, max(1, floor(length(values) / share))) : last
  for k in 0..end { refine(values, order[k]) }
  return values
}
```

## svtav1-017 — Estimate from the input to break a feedback loop

### Generic form
Before:
```text
fn rough_costs(source, code) { // code returns [cost, rebuilt block]
  let before = 0, costs = []
  for block in source {
    let r = code(block, before)
    costs.push(r[0])
    before = r[1] // the next block has to wait for this rebuild
  }
  return costs
}
```
After:
```text
fn rough_costs(source, cost_only) { // an estimate: true blocks replace rebuilt ones
  let costs = []
  for i in 0..length(source) { // no inverse steps, and any order would do
    costs.push(cost_only(source[i], i > 0 ? source[i - 1] : 0))
  }
  return costs
}
```

## svtav1-019 — Estimate a long cost from its length alone

### Generic form
Before:
```text
fn rate(values, last, contexts, table) { // values after position last are zero
  let sum = 0
  for i in 0..last { sum += table[contexts(values, i)][min(abs(values[i]), 3)] }
  return sum
}
```
After:
```text
fn rate(values, last, contexts, table, small, base, per_value) { // an estimate when last > small
  if last > small { return base + per_value * last }
  let sum = 0
  for i in 0..last { sum += table[contexts(values, i)][min(abs(values[i]), 3)] }
  return sum
}
```

## svtav1-028 — Compare with a constant without filling a block

### Generic form
Before:
```text
fn flat_error(block, edge) { // edge is not empty
  let sum = 0, guess = array(length(block)), error = 0
  for e in edge { sum += e }
  for i in 0..length(block) { guess[i] = round(sum / length(edge)) }
  for i in 0..length(block) { error += abs(block[i] - guess[i]) }
  return error
}
```
After:
```text
fn flat_error(block, edge) { // edge is not empty
  let sum = 0, error = 0
  for e in edge { sum += e }
  let level = round(sum / length(edge)) // stays in a register
  for v in block { error += abs(v - level) }
  return error
}
```

## svtav1-033 — Do not retry kinds the same place just rejected

### Generic form
Before:
```text
fn choose_for(place, options, cost, last) { // last: place -> option chosen there before
  let best = inf, pick = -1
  for o in options {
    let c = cost(place, o)
    if c < best { best = c; pick = o }
  }
  last[place] = pick
  return pick
}
```
After:
```text
fn choose_for(place, options, cost, last, group) { // a heuristic
  let best = inf, pick = -1, before = last[place]
  for o in options {
    if before != undefined and group(o) != group(before) { continue }
    let c = cost(place, o)
    if c < best { best = c; pick = o }
  }
  last[place] = pick
  return pick
}
```

## svtav1-049 — Test a whole group of running sums halfway

### Generic form
Before:
```text
fn best_of_group(block, line, p, best) { // eight neighbouring positions, n even
  let n = length(block), at = -1
  let sums = array(8)
  for i in 0..n {
    for k in 0..8 { sums[k] += abs(block[i] - line[p + k + i]) }
  }
  for k in 0..8 {
    if sums[k] < best { best = sums[k]; at = p + k }
  }
  return [best, at] // at = -1: nothing better here
}
```
After:
```text
fn best_of_group(block, line, p, best) { // eight neighbouring positions, n even
  let n = length(block), at = -1
  let sums = array(8)
  for i in 0..n {
    if i == n / 2 and min(...sums) >= best { return [best, -1] } // terms only add
    for k in 0..8 { sums[k] += abs(block[i] - line[p + k + i]) }
  }
  for k in 0..8 {
    if sums[k] < best { best = sums[k]; at = p + k }
  }
  return [best, at] // at = -1: nothing better here
}
```

## svtav1-051 — Stop refining once a coarser result is empty

### Generic form
Before:
```text
fn best_depth(block, depths, encode) { // encode returns [cost, nonzero values]
  let best = inf, pick = -1
  for d in 0..depths {
    let r = encode(block, d)
    if r[0] < best { best = r[0]; pick = d }
  }
  return pick
}
```
After:
```text
fn best_depth(block, depths, encode) { // a heuristic: assumes an empty result stays best
  let best = inf, pick = -1
  for d in 0..depths {
    let r = encode(block, d)
    if r[0] < best {
      best = r[0]; pick = d
      if r[1] == 0 { break } // finer splits only add their own overhead
    }
  }
  return pick
}
```

## svtav1-067 — Serve the other axis through a transpose

### Generic form
Before:
```text
fn predict(edge, angle, width, height, from_left) {
  if from_left { return kernel_left(edge, angle, width, height) } // a second family
  return kernel_above(edge, angle, width, height)
}
```
After:
```text
fn predict(edge, angle, width, height, from_left) { // less code, slightly slower
  if from_left { return transpose(kernel_above(edge, angle, height, width)) }
  return kernel_above(edge, angle, width, height)
}
```

## svtav1-090 — Scan back over the zeros and clear on the way

### Generic form
Before:
```text
fn quantise(values, limit, one) { // length is a multiple of 8
  let out = array(length(values)), last = -1
  for i in 0..length(values) {
    if abs(values[i]) >= limit { out[i] = one(values[i]); last = i }
  }
  return [out, last + 1]
}
```
After:
```text
fn quantise(values, limit, one, out) { // out holds old data; same length
  let n = length(values), last = -1
  while n > 0 and max(...values.slice(n - 8, n).map(abs)) < limit {
    n -= 8
    for i in n..(n + 8) { out[i] = 0 } // the chunk is in cache already
  }
  for i in 0..n {
    out[i] = 0
    if abs(values[i]) >= limit { out[i] = one(values[i]); last = i }
  }
  return [out, last + 1]
}
```

## svtav1-092 — Use −1 for “none” in a masked maximum

### Generic form
Before:
```text
fn last_nonzero(flags, position) { // returns a count: 0 when nothing is set
  let top = 0
  for i in 0..length(flags) {
    top = max(top, flags[i] ? position[i] + 1 : 0) // an add for every lane
  }
  return top
}
```
After:
```text
fn last_nonzero(flags, position) {
  let top = -1
  for i in 0..length(flags) {
    top = max(top, position[i] | (flags[i] ? 0 : -1)) // all ones is -1: just a mask
  }
  return top + 1 // one add at the end
}
```

## svtav1-093 — Flip the top bit to fit a mixed-sign product

### Generic form
Before:
```text
fn product_sum(s, r) { // both 0..=255
  let sum = 0
  for i in 0..length(s) { sum += int16(s[i]) * int16(r[i]) } // widened first
  return sum
}
```
After:
```text
fn product_sum(s, r) { // both 0..=255
  let sum = 0, plain_sum = 0
  for i in 0..length(s) {
    let t = int8(s[i] ^ 128) // s - 128, prepared once if s is used often
    sum += t * r[i] // signed times unsigned byte: a single instruction
    plain_sum += r[i]
  }
  return sum + 128 * plain_sum
}
```

## svtav1-094 — Build an edge mask by comparing lane numbers

### Generic form
Before:
```text
fn inside_mask(offset, width, at_left, at_right) { // eight lanes
  let mask = []
  for c in 0..8 {
    let outside = (at_left and c + offset < 0) or (at_right and c + offset >= width)
    mask.push(outside ? 0 : 255) // byte stores, then a wider load
  }
  return mask
}
```
After:
```text
fn inside_mask(offset, width, at_left, at_right) { // small values, no wrap
  let lane = [0, 1, 2, 3, 4, 5, 6, 7] // a constant
  let from = at_left ? -offset : -128
  let to = at_right ? width - offset : 127
  return lane.map(c => (c >= from ? 255 : 0) & (c < to ? 255 : 0)) // two compares
}
```

## svtav1-095 — Run the inside in narrow lanes, without the marker value

### Generic form
Before:
```text
fn smooth(row) { // 8-bit row, widened so that 65535 can mean "outside"
  let wide = [65535, ...row, 65535], out = []
  for i in 1..=length(row) {
    let sum = 2 * wide[i]
    for v in [wide[i - 1], wide[i + 1]] { sum += v == 65535 ? wide[i] : v }
    out.push(sum >> 2)
  }
  return out
}
```
After:
```text
fn smooth(row) { // stays in 8-bit storage
  let n = length(row), out = array(n)
  if n == 0 { return out }
  for i in 1..n - 1 { out[i] = (2 * row[i] + row[i - 1] + row[i + 1]) >> 2 } // no test
  let last = n - 1
  out[0] = (3 * row[0] + (row[1] ?? row[0])) >> 2 // the edges get their own code
  out[last] = (3 * row[last] + (row[last - 1] ?? row[last])) >> 2
  return out
}
```

## svtav1-098 — Vectorise leftover columns across the positions

### Generic form
Before:
```text
fn add_tail(block, line, from, sums) { // the last 1 to 3 columns, 8 positions
  for p in 0..8 {
    for i in from..length(block) { sums[p] += abs(block[i] - line[p + i]) }
  }
  return sums
}
```
After:
```text
fn add_tail(block, line, from, sums) { // the last 1 to 3 columns, 8 positions
  for i in from..length(block) {
    let v = block[i] // one value against eight neighbours: a full vector
    for p in 0..8 { sums[p] += abs(v - line[p + i]) }
  }
  return sums
}
```

## svtav1-102 — Split ten-bit samples into an eight-bit and a two-bit plane

### Generic form
Before:
```text
fn store(samples) { // 0..=1023, 16 bits each
  return samples.slice()
}
fn load(stored, n) { return stored }
```
After:
```text
fn store(samples) { // the count is a multiple of four; 10 bits each
  let high = samples.map(v => v >> 2), low = []
  for i in 0..length(samples) step 4 {
    let [a, b, c, d] = samples.slice(i, i + 4).map(v => v & 3)
    low.push((a << 6) | (b << 4) | (c << 2) | d)
  }
  return [high, low] // the high plane alone serves every 8-bit kernel
}
fn load(stored, n) {
  let [high, low] = stored
  return high.map((v, i) => (v << 2) | ((low[i >> 2] >> (6 - 2 * (i & 3))) & 3))
}
```

## svtav1-106 — Pack results back to back when one thread writes

### Generic form
Before:
```text
fn place(parts, largest) { // room for the largest part everywhere: any order works
  let pool = [], start = []
  for i in 0..length(parts) {
    start.push(i * largest)
    for k in 0..length(parts[i]) { pool[i * largest + k] = parts[i][k] }
  }
  return [pool, start]
}
```
After:
```text
fn place(parts, largest) { // one thread writes the parts in turn
  let pool = [], start = [], used = 0
  for p in parts {
    start.push(used)
    for k in 0..length(p) { pool[used + k] = p[k] }
    used += length(p) // memory after this point is never touched
  }
  return [pool, start]
}
```

## svtav1-107 — Share one entry between all inner cells

### Generic form
Before:
```text
fn build(columns, rows, describe) { // describe depends on the distance to the edges
  let table = []
  for y in 0..rows { for x in 0..columns { table.push(describe(x, y)) } }
  return (x, y) => table[y * columns + x]
}
```
After:
```text
fn build(columns, rows, describe) { // only the last row and column can differ
  let inner = columns > 1 and rows > 1 ? describe(0, 0) : undefined
  let right = array(rows).map((z, y) => describe(columns - 1, y))
  let bottom = array(columns).map((z, x) => describe(x, rows - 1))
  return (x, y) => x == columns - 1 ? right[y] : y == rows - 1 ? bottom[x] : inner
}
```

## svtav1-119 — Cut coarser when several jobs are in flight

### Generic form
Before:
```text
fn grid_for(columns, rows, jobs_in_flight, cores) {
  return [columns, rows] // every job can feed all cores alone
}
```
After:
```text
fn grid_for(columns, rows, jobs_in_flight, cores) { // bands as wide as the picture
  if jobs_in_flight > 1 and rows * jobs_in_flight >= 2 * cores { return [1, rows] }
  return [columns, rows] // few pieces around: keep the fine grid
}
```

## svtav1-121 — Run the whole pipeline in one thread on one core

### Generic form
Before:
```text
fn stage_thread(stage) { // one operating system thread per stage
  loop {
    let item = stage.input.wait_and_pop() // lock, sleep, wake
    if item == undefined { return }
    stage.work(item)
  }
}
```
After:
```text
fn run_stages(stages) { // called by the user's own thread; stage inputs are plain lists
  let busy = true
  while busy {
    busy = false
    for s in stages {
      while length(s.input) > 0 { // drain one stage before the next: warm code
        s.work(s.input.shift())
        busy = true
      }
    }
  }
}
```

## svtav1-123 — Add workers to the slowest stage

### Generic form
Before:
```text
fn plan_workers(stages, total) { // the same share for every stage
  return stages.map(s => max(1, floor(total / length(stages))))
}
```
After:
```text
fn plan_workers(stages, total) { // cost: measured time per item; total >= stage count
  let count = array(length(stages), 1)
  for k in length(stages)..total {
    let slow = 0 // the stage with the lowest throughput right now
    for i in 1..length(stages) {
      if stages[i].cost / count[i] > stages[slow].cost / count[slow] { slow = i }
    }
    count[slow] += 1
  }
  return count
}
```

## svtav1-125 — Compute only the outputs that are kept

### Generic form
Before:
```text
fn low_part(x, keep) { // cosine transform; only the lowest frequencies are used
  let n = length(x), out = array(n)
  for k in 0..n {
    for i in 0..n { out[k] += x[i] * cos((2 * i + 1) * k * pi / (2 * n)) }
  }
  return out.slice(0, keep)
}
```
After:
```text
fn low_part(x, keep) { // keep <= n
  let n = length(x), out = array(keep)
  for k in 0..keep {
    for i in 0..n { out[k] += x[i] * cos((2 * i + 1) * k * pi / (2 * n)) }
  }
  return out // a second pass over the other axis then has fewer lines to do as well
}
```

## svtav1-126 — Measure dropped data before reordering it

### Generic form
Before:
```text
fn keep_quarter(m, k) { // m: n x n; returns the kept k x k corner and what was dropped
  let t = transpose(m), n = length(m), dropped = 0
  for y in 0..n { for x in 0..n {
    if y >= k or x >= k { dropped += t[y][x] * t[y][x] }
  } }
  return [t.slice(0, k).map(r => r.slice(0, k)), dropped]
}
```
After:
```text
fn keep_quarter(m, k) { // both regions map onto themselves when transposed
  let n = length(m), dropped = 0
  for y in 0..n { for x in 0..n {
    if y >= k or x >= k { dropped += m[y][x] * m[y][x] }
  } }
  return [transpose(m.slice(0, k).map(r => r.slice(0, k))), dropped]
}
```

## svtav1-128 — Derive neighbouring results in one pass

### Generic form
Before:
```text
fn half_errors(source, line) { // line[i + 1] lies under source[i]
  let left = 0, right = 0
  for i in 0..length(source) { left += abs(source[i] - ((line[i] + line[i + 1] + 1) >> 1)) }
  for i in 0..length(source) { right += abs(source[i] - ((line[i + 1] + line[i + 2] + 1) >> 1)) }
  return [left, right]
}
```
After:
```text
fn half_errors(source, line) { // line[i + 1] lies under source[i]
  let left = 0, right = 0
  let before = (line[0] + line[1] + 1) >> 1
  for i in 0..length(source) {
    let after = (line[i + 1] + line[i + 2] + 1) >> 1
    left += abs(source[i] - before)
    right += abs(source[i] - after)
    before = after // the right half sample is the next one's left
  }
  return [left, right]
}
```
