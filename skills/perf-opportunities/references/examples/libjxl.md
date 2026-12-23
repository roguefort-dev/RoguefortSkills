# Before/after examples for libjxl cards (30 cards)

Each `## <card id>` section holds one or more examples. A "Generic form" example is language-neutral pseudocode of the technique; the others are real changes, cut down to the lines that show the technique and distilled from the cited commits, not verbatim. Fetch one card's examples with:
awk '/^## libjxl-NNN /{p=1;print;next} /^## /{p=0} p' libjxl.md

## libjxl-001 — Count down a run instead of replaying it as copies

### Generic form
Before:
```text
// tokens >= base mean "copy (t - base) items from distance 1"
fn decode(tokens, base, n) {
  let out = [], past = array(64, 0), done = 0, left = 0, next = 0
  while done < n {
    let v = past[(done + 63) & 63]
    if left > 0 { left -= 1 } else {
      let t = tokens[next]
      if t < base { v = t } else { left = t - base - 1 }
      next += 1
    }
    past[done & 63] = v
    push(out, v); done += 1
  }
  return out
}
```
After:
```text
// only valid when every copy has distance 1 and length > 0
fn decode(tokens, base, n) {
  let out = [], value = 0, left = 0, next = 0
  for i in 0..n {
    if left == 0 {
      let t = tokens[next]
      next += 1
      if t < base { value = t }
      left = select(t < base, 1, t - base)
    }
    push(out, value)
    left -= 1
  }
  return out
}
```

## libjxl-007 — Drop collision handling when a collision may mean giving up

### Generic form
Before:
```text
fn distinct_values(items, limit) {
  let seen = new_set()
  for v in items {
    seen.add(v)
    if seen.size > limit { return null }
  }
  return seen
}
```
After:
```text
// items are not 0; null means "too many or a collision", which is safe
fn distinct_values(items, limit) {
  let slots = array(65536, 0), collided = false, count = 0
  for v in items {
    let h = hash16(v)
    collided = collided | (slots[h] != 0 && slots[h] != v)
    slots[h] = v
  }
  if collided { return null }
  for v in slots { count += select(v != 0, 1, 0) }
  if count > limit { return null }
  return slots
}
```

## libjxl-008 — Limit a falloff to the distance where it can still be seen

### Generic form
Before:
```text
fn draw(row, spots) {
  for s in spots {
    for x in 0..length(row) {
      let d = x - s.x
      row[x] += s.weight * exp(0 - d * d / (2 * s.sigma * s.sigma))
    }
  }
}
```
After:
```text
// each spot misses less than tiny per cell; weight > tiny
fn draw(row, spots, tiny) {
  for s in spots {
    let reach = s.sigma * sqrt(2 * log(s.weight / tiny))
    let from = max(0, ceil(s.x - reach))
    let to = min(length(row) - 1, floor(s.x + reach))
    for x in from..=to {
      let d = x - s.x
      row[x] += s.weight * exp(0 - d * d / (2 * s.sigma * s.sigma))
    }
  }
}
```

## libjxl-009 — Find the items that cover a row with an interval tree

### Generic form
Before:
```text
fn active(items, y) {
  let found = []
  for item in items {
    if item.start <= y && y < item.end { push(found, item.id) }
  }
  return found
}
```
After:
```text
// a node holds the items that cover its centre row, sorted in two ways
fn active(node, y) {
  let found = []
  while node != null {
    let before = y < node.centre
    let candidates = select(before, node.by_start, node.by_end_descending)
    for item in candidates {
      if select(before, item.start > y, item.end <= y) { break }
      push(found, item.id)
    }
    node = select(before, node.lower, node.upper)
  }
  return sort_numbers(found)        // back to the original order
}
```

## libjxl-010 — Limit the total amount of work and not each part

### Generic form
Before:
```text
fn accept(groups, limit) {
  if length(groups) > limit { return false }
  for g in groups {
    if g.count > limit { return false }         // limit * limit in total
  }
  return true
}
```
After:
```text
// stricter by design: the sum of all counts is limited
fn accept(groups, limit) {
  if length(groups) > limit { return false }
  let total = 0
  for g in groups {
    if g.count > limit - total { return false }
    total += g.count
  }
  return true
}
```

## libjxl-011 — Start with the smallest blocks and merge while it pays

### Generic form
Before:
```text
// size is a power of two; stops when a single split does not help
fn choose(start, size) {
  let whole = cost(start, size), half = size / 2
  if size == 1 { return whole }
  if whole <= cost(start, half) + cost(start + half, half) { return whole }
  return choose(start, half) + choose(start + half, half)
}
```
After:
```text
// never costs more than the search from the top
fn choose(start, size) {
  let best = array(size, 0), width = 2
  for i in 0..size { best[i] = cost(start + i, 1) }
  while width <= size {
    for i in 0..size step width {
      let split = best[i] + best[i + width / 2]
      best[i] = min(split, cost(start + i, width))
    }
    width = width * 2
  }
  return best[0]
}
```

## libjxl-014 — Sweep a threshold by moving counts from one side to the other

### Generic form
Before:
```text
// samples are [value, symbol]
fn best_split(samples, values, symbols) {
  let best = -1, best_cost = infinity
  for v in 0..values {
    let low = array(symbols, 0), high = array(symbols, 0)
    for s in samples {
      if s[0] <= v { low[s[1]] += 1 } else { high[s[1]] += 1 }
    }
    let c = bits(low) + bits(high)
    if c < best_cost { best = v; best_cost = c }
  }
  return best
}
```
After:
```text
fn best_split(samples, values, symbols) {
  let counts = array(values * symbols, 0), used = array(values, 0)
  let low = array(symbols, 0), high = array(symbols, 0)
  for s in samples {
    counts[s[0] * symbols + s[1]] += 1; used[s[0]] += 1; high[s[1]] += 1
  }
  let best = -1, best_cost = infinity
  for v in 0..values {
    if v > 0 && used[v] == 0 { continue }          // same split as before
    for k in 0..symbols { let n = counts[v * symbols + k]; low[k] += n; high[k] -= n }
    let c = bits(low) + bits(high)
    if c < best_cost { best = v; best_cost = c }
  }
  return best
}
```

## libjxl-017 — Record covered ranges as a difference array

### Generic form
Before:
```text
fn covered_once(ranges, width) {
  let points = new_map()               // ordered map
  for r in ranges {
    points.set(r[0], (points.get(r[0]) ?? 0) + 1)
    points.set(r[1], (points.get(r[1]) ?? 0) - 1)
  }
  let calls = 0
  for x in 0..width {
    calls += points.get(x) ?? 0
    if calls != 1 { return false }
  }
  return true
}
```
After:
```text
// ranges are [start, end) with 0 <= start <= end <= width
fn covered_once(ranges, width) {
  let delta = array(width + 1, 0)
  for r in ranges {
    delta[r[0]] += 1
    delta[r[1]] -= 1
  }
  let calls = 0
  for x in 0..width {
    calls += delta[x]
    if calls != 1 { return false }
  }
  return true
}
```

## libjxl-018 — Learn from the counter whether a key is new

### Generic form
Before:
```text
fn collect(items) {
  let seen = new_set(), counts = new_map(), order = []
  for v in items {
    if !seen.has(v) { seen.add(v); push(order, v) }
    counts.set(v, (counts.get(v) ?? 0) + 1)
  }
  return [order, counts]
}
```
After:
```text
fn collect(items) {
  let counts = new_map(), order = []
  for v in items {
    let n = (counts.get(v) ?? 0) + 1
    counts.set(v, n)
    if n == 1 { push(order, v) }
  }
  return [order, counts]
}
```

## libjxl-020 — Ask whether a whole region decodes to one value, then fill it

### Generic form
Before:
```text
fn decode_plane(d, ctx, out) {
  for i in 0..length(out) {
    out[i] = read_symbol(d, ctx)
  }
}
```
After:
```text
// a code with one symbol takes no bits, so the reader does not move
fn decode_plane(d, ctx, out) {
  let code = d.codes[ctx]
  if length(code) == 1 {
    fill(out, code[0])
    return
  }
  for i in 0..length(out) {
    out[i] = read_symbol(d, ctx)
  }
}
```

## libjxl-026 — Cut a decision tree down by what is known for the whole block

### Generic form
Before:
```text
fn label_row(root, fixed, row, out) {
  for x in 0..length(row) {
    let node = root
    while node.leaf == null {
      let v = select(node.input == VARYING, row[x], fixed[node.input])
      node = select(v > node.split, node.more, node.less)
    }
    out[x] = node.leaf
  }
}
```
After:
```text
fn cut(node, fixed) {
  if node.leaf != null { return node }
  let known = select(fixed[node.input] > node.split, node.more, node.less)
  if node.input != VARYING { return cut(known, fixed) }
  return test_node(node.split, cut(node.more, fixed), cut(node.less, fixed))
}
fn label_row(root, fixed, row, out) {
  let small = cut(root, fixed)
  for x in 0..length(row) {
    let node = small
    while node.leaf == null { node = select(row[x] > node.split, node.more, node.less) }
    out[x] = node.leaf
  }
}
```

## libjxl-028 — Remember dependencies so that a jump decodes only what it needs

### Generic form
Before:
```text
fn show(entries, target) {
  let results = []
  for i in 0..=target {
    push(results, decode(entries[i], results))
  }
  return results[target]
}
```
After:
```text
// entries[i].uses lists earlier entries, recorded in the first pass
fn show(entries, target) {
  let needed = array(target + 1, false), results = array(target + 1, null)
  needed[target] = true
  for k in 0..=target {
    let i = target - k
    if needed[i] { for u in entries[i].uses { needed[u] = true } }
  }
  for i in 0..=target {
    if needed[i] { results[i] = decode(entries[i], results) }
  }
  return results[target]
}
```

## libjxl-030 — Resolve special codes into a table once per setup

### Generic form
Before:
```text
fn copy_distance(code, offsets, width) {
  if code < length(offsets) {
    let o = offsets[code]
    return max(1, o.dx + width * o.dy)
  }
  return code - length(offsets) + 1
}
```
After:
```text
// special: number of codes with a meaning of their own, at most 128
fn prepare(offsets, width) {
  let table = array(128, 0)                  // a power of two
  for i in 0..length(offsets) {
    table[i] = max(1, offsets[i].dx + width * offsets[i].dy)
  }
  return table
}
fn copy_distance(code, table, special) {
  let near = table[code & 127]               // in bounds for every code
  return select(code < special, near, code - special + 1)   // no jump
}
```

## libjxl-032 — Clamp a value to a small range and look up its class

### Generic form
Before:
```text
fn class_of(v, thresholds) {
  let c = 0
  for t in thresholds {
    if v > t { c += 1 }
  }
  return c
}
```
After:
```text
// low is not greater than the first threshold, high is greater than the last
fn build(thresholds, low, high) {
  let table = array(high - low + 1, 0)
  for v in low..=high {
    for t in thresholds { if v > t { table[v - low] += 1 } }
  }
  return table
}
fn class_of(v, table, low, high) {
  return table[min(max(v, low), high) - low]
}
```

## libjxl-037 — Store two candidates in one table row and pick with a mask

### Generic form
Before:
```text
fn look_up(table, slot) {
  let row = slot >> 4, pos = slot & 15, e = table[row]
  if pos >= e.cutoff {
    return [e.right_symbol, e.right_offset + pos, e.right_freq]
  }
  return [row, pos, e.left_freq]
}
```
After:
```text
// each row also holds xor_freq = left_freq ^ right_freq
fn look_up(table, slot) {
  let row = slot >> 4, pos = slot & 15, e = table[row]
  let mask = 0 - (pos >= e.cutoff)       // all ones or all zeros
  let symbol = row ^ ((row ^ e.right_symbol) & mask)
  let offset = pos + (e.right_offset & mask)
  let freq = e.left_freq ^ (e.xor_freq & mask)
  return [symbol, offset, freq]
}
```

## libjxl-047 — Decide a clamp from the inputs so that the sum may wrap

### Generic form
Before:
```text
// inputs are 16-bit, the sum needs a wider type
fn predict(a, b, c) {
  let sum = a + b - c
  return max(min(a, b), min(max(a, b), sum))
}
```
After:
```text
// every value stays in 16 bits, wrap16 is plain 16-bit arithmetic
fn predict(a, b, c) {
  let low = min(a, b), high = max(a, b)
  let sum = wrap16(wrap16(a + b) - c)       // may wrap, then it is not used
  let upper = select(c < low, high, sum)
  return select(c > high, low, upper)
}
```

## libjxl-055 — Drop build targets that rarely help

### Generic form
Before:
```text
targets = plain, sse2, ssse3, sse4, avx2, avx512, avx512_zen4
```
After:
```text
option(ENABLE_AVX512 "faster on some processors, larger file" OFF)
targets = plain, sse2, sse4, avx2     // ssse3 without sse4 is rare
if ENABLE_AVX512: targets += avx512
```

## libjxl-057 — Link small tools to the shared library

### Generic form
Before:
```text
link(plugin, codec-static, codec_threads-static)
```
After:
```text
// the plugin uses only the public interface
link(plugin, codec, codec_threads)
```

## libjxl-058 — Build only what a slow check needs

### Generic form
Before:
```text
configure --sanitizer=memory
build all
run tests
```
After:
```text
configure --sanitizer=memory \
          --third-party-tests=off --third-party-examples=off \
          --install=off
build all
run tests
```

## libjxl-060 — Join variable length codes pairwise in lanes before writing

### Generic form
Before:
```text
// each code has at most 8 bits, bits < 2^length
fn write_four(w, bits, lengths) {
  for i in 0..4 {
    put(w, bits[i], lengths[i])
  }
}
```
After:
```text
fn join(low_bits, low_length, high_bits, high_length) {
  return [low_bits | (high_bits << low_length), low_length + high_length]
}
fn write_four(w, bits, lengths) {
  // both joins of the first level run in one vector operation
  let a = join(bits[0], lengths[0], bits[1], lengths[1])
  let b = join(bits[2], lengths[2], bits[3], lengths[3])
  let c = join(a[0], a[1], b[0], b[1])       // at most 32 bits
  put(w, c[0], c[1])
}
```

## libjxl-062 — Keep a small float table in registers as byte planes

### Generic form
Before:
```text
// 0 <= index[i] < 8
fn read_table(table, index, out) {
  for i in 0..length(index) {
    out[i] = table[index[i]]        // one load per lane
  }
}
```
After:
```text
fn split_table(table) {
  let low = array(8, 0), high = array(8, 0)
  for i in 0..8 {
    low[i] = bits_of_float(table[i]) & 65535
    high[i] = bits_of_float(table[i]) >> 16
  }
  return [low, high]                // two registers of 16 bytes
}
fn read_table(planes, index, out) {
  for i in 0..length(index) {       // one vector lane per i
    let bits = planes[0][index[i]] | (planes[1][index[i]] << 16)
    out[i] = float_of_bits(bits)
  }
}
```

## libjxl-063 — Look for runs only in steps of a whole chunk

### Generic form
Before:
```text
// code is a list of [copies of the last value, literal items]
fn encode(items) {
  let code = [], run = 0, last = 0
  for v in items {
    if v == last { run += 1; continue }
    push(code, [run, [v]])
    run = 0
    last = v
  }
  push(code, [run, []])
  return code
}
```
After:
```text
// length(items) is a multiple of 16; the code differs, the decoded items do not
fn encode(items) {
  let code = [], run = 0, last = 0
  for i in 0..length(items) step 16 {
    let chunk = load16(items, i)
    if all_equal(chunk, last) { run += 16; continue }
    push(code, [run, chunk])
    run = 0
    last = chunk[15]
  }
  push(code, [run, []])
  return code
}
```

## libjxl-069 — Make the mirrored neighbours of the last vector with a shuffle

### Generic form
Before:
```text
fn right_neighbours(row, out) {
  let n = length(row)
  for x in 0..n {
    let i = x + 1
    if i >= n { i = 2 * n - 1 - i }       // mirror with the edge repeated
    out[x] = row[i]
  }
}
```
After:
```text
// length(row) is a multiple of 4 and not 0
fn right_neighbours(row, out) {
  let last = length(row) - 4
  for x in 0..last step 4 {
    store4(out, x, load4(row, x + 1))
  }
  let v = load4(row, last)
  store4(out, last, [v[1], v[2], v[3], v[3]])     // one permutation
}
```

## libjxl-076 — Change one shared state on the way down and undo it on return

### Generic form
Before:
```text
fn check(tree, i, ranges) {
  let n = tree[i]
  if n.leaf { return true }
  if n.value < ranges[n.key].low || n.value >= ranges[n.key].high {
    return false
  }
  let a = deep_copy(ranges), b = deep_copy(ranges)
  a[n.key].low = n.value + 1
  b[n.key].high = n.value
  return check(tree, n.left, a) && check(tree, n.right, b)
}
```
After:
```text
fn check(tree, i, ranges) {              // ranges is unchanged on return
  let n = tree[i]
  if n.leaf { return true }
  let r = ranges[n.key], low = r.low, high = r.high
  if n.value < low || n.value >= high { return false }
  r.low = n.value + 1
  let ok = check(tree, n.left, ranges)
  r.low = low
  r.high = n.value
  ok = ok && check(tree, n.right, ranges)
  r.high = high
  return ok
}
```

## libjxl-093 — Do the step that enlarges the data last

### Generic form
Before:
```text
fn upsample_2x2(rows, out) {
  let wide = []
  for row in rows { push(wide, double_width(row)) }
  for y in 0..length(wide) {
    let next = wide[min(y + 1, length(wide) - 1)]
    push(out, wide[y])
    push(out, average(wide[y], next))        // on full width
  }
}
```
After:
```text
fn upsample_2x2(rows, out) {
  for y in 0..length(rows) {
    let next = rows[min(y + 1, length(rows) - 1)]
    let middle = average(rows[y], next)      // on half width
    push(out, double_width(rows[y]))
    push(out, double_width(middle))
  }
}
```

## libjxl-096 — Replace a statistic of the whole input by a constant to allow streaming

### Generic form
Before:
```text
fn quantise_all(rows, out) {
  let highest = 1
  for row in rows { highest = max(highest, strength(row)) }
  for row in rows {                         // needs all rows again
    push(out, quantise(row, highest / max(1, strength(row))))
  }
}
```
After:
```text
// results differ slightly; TYPICAL comes from tests on many inputs
fn quantise_all(rows, out) {
  for row in rows {
    push(out, quantise(row, TYPICAL / max(1, strength(row))))
  }
}
```

## libjxl-103 — Number the parts and write them in the order they are ready

### Generic form
Before:
```text
fn write_all(finished, out) {
  let waiting = new_map(), next = 0
  for part in finished {                     // in order of completion
    waiting.set(part.number, part.data)
    while waiting.has(next) {
      push(out, waiting.get(next)); waiting.delete(next); next += 1
    }
  }
}
fn read_all(out) { return out }
```
After:
```text
fn write_all(finished, out) {
  for part in finished { push(out, [part.number, part.data]) }
}
fn read_all(out) {
  let parts = array(length(out), null)
  for entry in out { parts[entry[0]] = entry[1] }
  return parts
}
```

## libjxl-110 — Append one bit stream to another by whole shifted words

### Generic form
Before:
```text
// w.rest holds w.bits valid bits, 0 <= w.bits < 8
fn append(w, data) {
  for v in data {
    let joined = w.rest | (v << w.bits)
    push(w.out, joined & 255)
    w.rest = joined >> 8
  }
}
```
After:
```text
// 0 < w.bits < 8, length(data) is a multiple of 4
fn append(w, data) {
  let n = length(data), back = 32 - w.bits
  if n == 0 { return }
  push32(w.out, w.rest | (load32(data, 0) << w.bits))
  for i in 4..n step 4 {
    // the word before is read again, so no step waits for another one
    push32(w.out, (load32(data, i - 4) >> back) | (load32(data, i) << w.bits))
  }
  w.rest = load32(data, n - 4) >> back
}
```

## libjxl-112 — Give every independent part its own statistics

### Generic form
Before:
```text
fn total_bits(parts, symbols) {
  let all = array(symbols, 0)
  for part in parts { for v in part { all[v] += 1 } }
  let lengths = code_lengths(all), bits = 0        // waits for all parts
  for part in parts { for v in part { bits += lengths[v] } }
  return bits
}
```
After:
```text
fn total_bits(parts, symbols) {
  let bits = 0
  for part in parts {
    let own = array(symbols, 0)
    for v in part { own[v] += 1 }
    let lengths = code_lengths(own)
    for v in part { bits += lengths[v] }           // plus its code table
  }
  return bits
}
```

## libjxl-115 — Blur with a recursive filter whose cost does not grow with the radius

### Generic form
Before:
```text
// each wave has a weight and an angle with cos(angle * radius) == 0
fn blur(x, radius, waves, out) {
  for i in 0..length(x) {
    out[i] = 0
    for k in 0 - radius..=radius {
      for wave in waves {
        out[i] += wave.weight * cos(wave.angle * k) * at(x, i + k)
      }
    }
  }
}
```
After:
```text
fn blur(x, radius, waves, out) {       // at() is 0 outside x
  for i in 0..length(x) { out[i] = 0 }
  for wave in waves {
    let edge = wave.weight * cos(wave.angle * (radius - 1))
    let turn = 2 * cos(wave.angle), last = 0, before_last = 0
    for i in 1 - radius..length(x) {
      let input = at(x, i + radius - 1) + at(x, i - radius - 1)
      let y = turn * last - before_last + edge * input
      if i >= 0 { out[i] += y }
      before_last = last
      last = y
    }
  }
}
```
