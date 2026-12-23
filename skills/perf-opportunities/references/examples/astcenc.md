# Before/after examples for astcenc cards (41 cards)

Each `## <card id>` section holds one or more examples. A "Generic form" example is language-neutral pseudocode of the technique; the others are real changes, cut down to the lines that show the technique and distilled from the cited commits, not verbatim. Fetch one card's examples with:
awk '/^## astcenc-NNN /{p=1;print;next} /^## /{p=0} p' astcenc.md

## astcenc-001 — Let the first trial's winner bound the search of the later trials

### Generic form
Before:
```text
fn search(options, trials, cost) { // options sorted from coarse to fine
  let best = {cost: inf, option: -1, trial: -1}
  for t in 0..trials {
    for i in 0..length(options) {
      let c = cost(t, options[i])
      if c < best.cost { best = {cost: c, option: i, trial: t} }
    }
  }
  return best
}
```
After:
```text
fn search(options, trials, cost) { // may differ: assumes later trials never want a finer option
  let best = {cost: inf, option: -1, trial: -1}
  let limit = length(options)
  for t in 0..trials {
    for i in 0..limit {
      let c = cost(t, options[i])
      if c < best.cost { best = {cost: c, option: i, trial: t} }
    }
    if t == 0 and best.option >= 0 { limit = best.option + 1 }
  }
  return best
}
```

## astcenc-003 — Leave a family of variants after its first member is far off

### Generic form
Before:
```text
fn best_of_groups(groups, trial) {
  let best = inf
  for group in groups {
    for item in group {
      best = min(best, trial(item))
    }
  }
  return best
}
```
After:
```text
fn best_of_groups(groups, trial, factor) { // same result if no item beats its group's
  let best = inf                           // earlier items by more than the factor
  for group in groups {                    // most likely item first
    for item in group {
      let error = trial(item)
      best = min(best, error)
      if error > best * factor { break }
    }
  }
  return best
}
```

## astcenc-004 — Skip refinement of a candidate that cannot catch up

### Generic form
Before:
```text
fn refine_all(starts, rounds, score, improve) {
  let best = inf
  for start in starts {
    let state = start
    for r in 0..rounds { state = improve(state) }
    best = min(best, score(state))
  }
  return best
}
```
After:
```text
fn refine_all(starts, rounds, score, improve, gain) { // gain: largest factor won per round
  let best = inf                                      // same result if that bound holds
  for start in starts {
    let state = start
    for left in 0..=rounds {
      let error = score(state)
      best = min(best, error)
      if left == rounds or error > best * (1 + gain * (rounds - left)) { break }
      state = improve(state)
    }
  }
  return best
}
```

## astcenc-007 — Drop options that this input cannot use

### Generic form
Before:
```text
fn best_mode(channels, cost) {
  let best = inf
  for c in 0..length(channels) { // a separate track for channel c
    best = min(best, cost(channels, c))
  }
  return best
}
```
After:
```text
fn best_mode(channels, cost) { // cost is never lower than the shared track's for a constant channel
  let best = inf
  for c in 0..length(channels) {
    let lo = inf, hi = -inf // usually known from loading the block
    for v in channels[c] { lo = min(lo, v); hi = max(hi, v) }
    if lo == hi { continue }
    best = min(best, cost(channels, c))
  }
  return best // inf: use the shared track
}
```

## astcenc-009 — Bound the loops by a limit shared by all parts

### Generic form
Before:
```text
fn best_triples(cost, classes, limit) { // part of class k has size 2 * k + 2
  let best = inf
  for a in 0..classes {
    for b in 0..classes {
      for c in 0..classes {
        let size = 2 * (a + b + c) + 6
        if size <= limit { best = min(best, cost[a] + cost[b] + cost[c]) }
      }
    }
  }
  return best
}
```
After:
```text
fn best_triples(cost, classes, limit) { // same order of visits, so the same ties
  let best = inf
  let left = floor((limit - 6) / 2) // class numbers that still fit; negative: none
  for a in 0..min(classes, left + 1) {
    for b in 0..min(classes, left - a + 1) {
      for c in 0..min(classes, left - a - b + 1) {
        best = min(best, cost[a] + cost[b] + cost[c])
      }
    }
  }
  return best
}
```

## astcenc-010 — Replace data that nobody can see by one constant

### Generic form
Before:
```text
fn encode_blocks(blocks, encode) { // block: {alpha, colour}
  let out = []
  for b in blocks { out.push(encode(b)) }
  return out
}
```
After:
```text
fn encode_blocks(blocks, encode, empty) { // differs by design in blocks that are not visible
  let out = []
  for b in blocks {
    let visible = false
    for v in b.alpha { if v > 0 { visible = true } }
    out.push(visible ? encode(b) : empty)
  }
  return out
}
```

## astcenc-013 — Shrink the key range before a counting sort

### Generic form
Before:
```text
fn order_by(keys, buckets) { // every key is even and less than buckets
  let start = array(buckets + 1, 0)
  for k in keys { start[k + 1] += 1 }
  for b in 0..buckets { start[b + 1] += start[b] }
  let order = array(length(keys), 0)
  for i in 0..length(keys) { order[start[keys[i]]] = i; start[keys[i]] += 1 }
  return order
}
```
After:
```text
fn order_by(keys, buckets) { // same order, half the counters
  let half = ceil(buckets / 2)
  let start = array(half + 1, 0)
  for k in keys { start[k / 2 + 1] += 1 } // better: store the halved key at once
  for b in 0..half { start[b + 1] += start[b] }
  let order = array(length(keys), 0)
  for i in 0..length(keys) { order[start[keys[i] / 2]] = i; start[keys[i] / 2] += 1 }
  return order
}
```

## astcenc-014 — Drop duplicate table entries by comparing a canonical form

### Generic form
Before:
```text
fn unique_patterns(patterns) { // all patterns, relabelled copies included
  return patterns
}
```
After:
```text
fn canonical(pattern) { // labels in order of first appearance
  let name = new Map(), out = []
  for v in pattern { if not name.has(v) { name.set(v, name.size) }; out.push(name.get(v)) }
  return out.join(",") // the real form packs a few bits per label into words
}
fn unique_patterns(patterns) { // fewer entries, the same set of groupings
  let seen = new Set(), out = []
  for p in patterns {
    let key = canonical(p)
    if not seen.has(key) { seen.add(key); out.push(p) }
  }
  return out
}
```

## astcenc-019 — Do not rank candidates when all of them will be tried

### Generic form
Before:
```text
fn candidates(count, keep, score) {
  let order = array(count, 0)
  for i in 0..count { order[i] = i }
  let scores = order.map(score)
  order.sort((a, b) => scores[a] - scores[b])
  return order.slice(0, keep)
}
```
After:
```text
fn candidates(count, keep, score) { // same set; the order differs when all are kept
  let order = array(count, 0)
  for i in 0..count { order[i] = i }
  if keep >= count { return order }
  let scores = order.map(score)
  order.sort((a, b) => scores[a] - scores[b])
  return order.slice(0, keep)
}
```

## astcenc-021 — Skip the indexed load when the array is constant

### Generic form
Before:
```text
fn weighted(index, value, scale) {
  let sum = 0
  for i in index { sum += value[i] * scale[i] }
  return sum
}
```
After:
```text
fn weighted(index, value, scale, scale_is_constant) {
  let sum = 0
  if scale_is_constant {
    for i in index { sum += value[i] } // one indexed load
    return length(index) > 0 ? sum * scale[0] : 0 // floats: rounding may differ
  }
  for i in index { sum += value[i] * scale[i] }
  return sum
}
```

## astcenc-026 — Keep a derived array and patch only what a change touches

### Generic form
Before:
```text
fn relax(grid, taps, accept) { // taps[i]: list of [grid index, weight]
  let seen = []
  for g in 0..length(grid) {
    for i in 0..length(taps) {
      let v = 0
      for [k, w] in taps[i] { v += grid[k] * w }
      seen.push(v)
    }
    grid[g] += accept(g)
  }
  return seen
}
```
After:
```text
fn relax(grid, taps, users, accept) { // users[g]: list of [item, weight], the reverse of taps
  let full = array(length(taps), 0), seen = []
  for i in 0..length(taps) { for [k, w] in taps[i] { full[i] += grid[k] * w } }
  for g in 0..length(grid) {
    for i in 0..length(taps) { seen.push(full[i]) }
    let d = accept(g)
    if d != 0 {
      grid[g] += d
      for [i, w] in users[g] { full[i] += d * w } // integers: no drift
    }
  }
  return seen
}
```

## astcenc-027 — Store derived values with the entry, and reorder only indices

### Generic form
Before:
```text
fn use_all(list, keys, decode, capacity) { // list of keys, most recent first
  let sum = 0
  for key in keys {
    for k in list { sum += decode(k) } // decoded again at each visit
    let at = list.indexOf(key)
    if at >= 0 { list.splice(at, 1) } else if length(list) == capacity { list.pop() }
    list.unshift(key)
  }
  return sum
}
```
After:
```text
fn use_all(entries, order, keys, decode, capacity) { // capacity > 0; entries never move
  let sum = 0
  for key in keys {
    for id in order { sum += entries[id].decoded }
    let at = order.findIndex(id => entries[id].key == key)
    let id = at >= 0 ? order.splice(at, 1)[0]
           : length(order) < capacity ? length(order) : order.pop()
    if at < 0 { entries[id] = {key: key, decoded: decode(key)} }
    order.unshift(id)
  }
  return sum
}
```

## astcenc-029 — Solve inputs with a small value range exactly by table

### Generic form
Before:
```text
fn encode(values, search) {
  return search(values)
}
```
After:
```text
fn encode(values, search, code_for) { // code_for[span][offset]: code or -1
  let lo = inf, hi = -inf
  for v in values { lo = min(lo, v); hi = max(hi, v) }
  let span = hi - lo
  if length(values) == 0 or span >= length(code_for) { return search(values) }
  let codes = array(length(values), 0)
  for i in 0..length(values) {
    codes[i] = code_for[span][values[i] - lo]
    if codes[i] < 0 { return search(values) }
  }
  return {lo: lo, hi: hi, codes: codes} // differs by design: exact where search may not be
}
```

## astcenc-031 — Compute packed sizes from a scale and a divisor in a table

### Generic form
Before:
```text
fn size_in_bits(n, level) { // level: {bits, kind}
  if level.kind == "five" { return n * level.bits + ceil(n * 8 / 5) }
  if level.kind == "three" { return n * level.bits + ceil(n * 7 / 3) }
  return n * level.bits
}
```
After:
```text
fn make_entry(level) { // once per level; divisor is 2 * code + 1: 1, 3 or 5
  if level.kind == "five" { return {scale: 5 * level.bits + 8, code: 2} }
  if level.kind == "three" { return {scale: 3 * level.bits + 7, code: 1} }
  return {scale: level.bits, code: 0}
}
fn size_in_bits(n, entry) {
  let divisor = 2 * entry.code + 1
  return floor((entry.scale * n + divisor - 1) / divisor)
}
```

## astcenc-032 — Test a running error sum at one or two points, not at each step

### Generic form
Before:
```text
fn error_or_limit(diff, weight, limit) {
  let sum = 0
  for i in 0..length(diff) {
    sum += diff[i] * diff[i] * weight[i]
  }
  return sum < limit ? sum : limit
}
```
After:
```text
fn error_or_limit(diff, weight, limit) { // weights are not negative
  let n = length(diff), sum = 0
  let first = min(n, 16)
  for i in 0..first { sum += diff[i] * diff[i] * weight[i] }
  if sum >= limit { return limit } // the rest can only add
  for i in first..n { sum += diff[i] * diff[i] * weight[i] }
  return sum < limit ? sum : limit
}
```

## astcenc-033 — Pick the cheaper end first, then update the best once

### Generic form
Before:
```text
fn shrink(lo, hi, cost_lo, cost_hi, error) {
  let best = {error: inf, lo: 0, hi: 0}
  let e1 = error + cost_lo, e2 = error + cost_hi
  if e1 < best.error { best = {error: e1, lo: lo + 1, hi: hi} }
  if e2 < best.error { best = {error: e2, lo: lo, hi: hi - 1} }
  return best
}
```
After:
```text
fn shrink(lo, hi, cost_lo, cost_hi, error) {
  let low_first = cost_lo <= cost_hi // ties drop the low end, as before
  let cost = low_first ? cost_lo : cost_hi
  return {error: error + cost,
          lo: low_first ? lo + 1 : lo,
          hi: low_first ? hi : hi - 1}
}
```

## astcenc-034 — Compute the new value with selects and branch once on "changed"

### Generic form
Before:
```text
fn adjust(value, up, down, prev, next, apply) { // up, down: change of the error
  if up < 0 and up < down {
    apply(value, next); return next
  } else if down < 0 {
    apply(value, prev); return prev
  }
  return value
}
```
After:
```text
fn adjust(value, up, down, prev, next, apply) { // prev and next differ from value
  let target = value
  if down < 0 { target = prev }
  if up < 0 and up < down { target = next }
  if target != value { apply(value, target) } // the only unpredictable branch
  return target
}
```

## astcenc-036 — Compare two groupings by xor and popcount, and count each mismatch once

### Generic form
Before:
```text
fn mismatch(a, b, n) { // labels 0 and 1 per item; the labels may be swapped
  let direct = 0, swapped = 0
  for i in 0..n {
    if a[i] != b[i] { direct += 1 }
    if a[i] != 1 - b[i] { swapped += 1 }
  }
  return min(direct, swapped)
}
```
After:
```text
fn mask_of(labels, n) { // stored ready for the table side; n <= 64
  let mask = 0n
  for i in 0..n { if labels[i] == 0 { mask |= 1n << BigInt(i) } }
  return mask
}
fn mismatch(mask_a, mask_b, n) {
  let m = popcount(mask_a ^ mask_b)
  return min(m, n - m) // n - m: the count with the labels swapped
}
```

## astcenc-038 — Convert an integer to a small float through the big float format

### Generic form
Before:
```text
fn to_half(p) { // p in 1..65535, truncating
  let e = 0
  while (p >> (e + 1)) != 0 { e += 1 } // position of the leading bit
  let mantissa = e >= 10 ? (p >> (e - 10)) : (p << (10 - e))
  return ((e - 1) << 10) | (mantissa & 1023) // the value p / 65536
}
```
After:
```text
fn to_half(p) { // for p >= 4, where the result is a normal number
  let bits = float_bits(p) // convert, then view as an integer
  // exponent: subtract 16 for the division by 65536, and 112 for the smaller bias
  return (bits - ((16 + 112) << 23)) >> 13
}
```

## astcenc-039 — Score a small change by its quadratic, not by recomputing the error

### Generic form
Before:
```text
fn best_step(error, slope, d) { // error[i]: current difference; the step adds d * slope[i]
  let stay = 0, down = 0, up = 0
  for i in 0..length(error) {
    let e = error[i], s = slope[i] * d
    stay += e * e
    down += (e - s) * (e - s)
    up += (e + s) * (e + s)
  }
  if up < stay and up < down { return 1 }
  return down < stay ? -1 : 0
}
```
After:
```text
fn best_step(error, slope, d) { // equal over real numbers; rounding differs
  let a = 0, b = 0
  for i in 0..length(error) {
    a += error[i] * slope[i]
    b += slope[i] * slope[i]
  }
  let up = d * (2 * a + d * b) // change of the error
  let down = d * (d * b - 2 * a)
  if up < 0 and up < down { return 1 }
  return down < 0 ? -1 : 0
}
```

## astcenc-040 — Derive complementary sums after the loop

### Generic form
Before:
```text
fn moments(w, x) {
  let ll = 0, lr = 0, rr = 0, xl = 0, xr = 0
  for i in 0..length(w) {
    let r = w[i], l = 1 - r
    ll += l * l; lr += l * r; rr += r * r
    xl += l * x[i]; xr += r * x[i]
  }
  return [ll, lr, rr, xl, xr]
}
```
After:
```text
fn moments(w, x) { // equal over real numbers; rounding differs
  let n = length(w), sum_r = 0, rr = 0, sum_x = 0, xr = 0
  for i in 0..n {
    let r = w[i]
    sum_r += r; rr += r * r
    sum_x += x[i]; xr += r * x[i] // sum_x is often known already as the mean
  }
  let lr = sum_r - rr
  return [n - 2 * sum_r + rr, lr, rr, sum_x - xr, xr]
}
```

## astcenc-042 — Round to integers so that float sums are exact in any order

### Generic form
Before:
```text
fn total(values) { // fixed order: the same result on every machine
  let sum = array(4, 0)
  for i in 0..length(values) {
    sum[i % 4] = f32(sum[i % 4] + f32(values[i]))
  }
  return f32(f32(sum[0] + sum[1]) + f32(sum[2] + sum[3]))
}
```
After:
```text
fn total(values, lanes) { // differs by design: values rounded, then any lane count is exact
  // need: largest value * length(values) <= 16777216
  let sum = array(lanes, 0)
  for i in 0..length(values) {
    sum[i % lanes] = f32(sum[i % lanes] + round(values[i]))
  }
  let all = 0
  for lane in 0..lanes { all = f32(all + sum[lane]) }
  return all
}
```

## astcenc-043 — Find the extremes once if the mapping keeps the order

### Generic form
Before:
```text
fn low_error(x, scale, offset) { // summed error of the items in the lowest bucket
  let low = inf, error = 0
  for v in x {
    let q = round(v * scale + offset)
    let e = v * scale + offset - q
    if q < low { low = q; error = 0 } // restart
    if q == low { error += e * e }
  }
  return [low, error]
}
```
After:
```text
fn low_error(x, x_min, scale, offset) { // scale >= 0; x_min computed once for all calls
  if length(x) == 0 { return [inf, 0] }
  let low = round(x_min * scale + offset), error = 0
  for v in x {
    let q = round(v * scale + offset)
    let e = v * scale + offset - q
    error += q == low ? e * e : 0
  }
  return [low, error]
}
```

## astcenc-045 — Approximate atan2 with one division and a short formula

### Generic form
Before:
```text
fn angle(y, x) { // x and y not both zero
  return atan2(y, x)
}
```
After:
```text
fn angle(y, x) { // approximate: absolute error under 0.006
  let ax = abs(x), ay = abs(y)
  let n = min(ax, ay), d = max(ax, ay)
  let a = n * d / (d * d + 0.28 * n * n) // z / (1 + 0.28 * z * z) for z = n / d
  a = ay > ax ? 1.5707963 - a : a
  a = x < 0 ? 3.1415927 - a : a
  return y < 0 ? -a : a
}
```

## astcenc-050 — Multiply probabilities and take one logarithm

### Generic form
Before:
```text
fn cost(counts, totals, symbols) { // bias keeps unseen symbols finite
  let bits = 0
  for k in 0..length(symbols) {
    bits += log2((totals[k] + 256 * BIAS) / (counts[k][symbols[k]] + BIAS))
  }
  return bits
}
```
After:
```text
fn cost(counts, totals, symbols) { // equal up to rounding
  let above_line = 1, below_line = 1
  for k in 0..length(symbols) {
    above_line *= totals[k] + 256 * BIAS
    below_line *= counts[k][symbols[k]] + BIAS
  }
  return log2(above_line / below_line)
}
```

## astcenc-052 — Turn off unneeded float guarantees one by one

### Generic form
Before:
```text
// config
flags: -O3
       -fno-unsafe-math-optimizations   // on some versions this also assumes traps
       -ffp-contract=off                // no fused multiply-add: equal results everywhere
```
After:
```text
// config
flags: -O3
       -fno-unsafe-math-optimizations
       -fno-trapping-math               // put after the flag that may switch traps on
       -fno-math-errno                  // square root becomes one instruction
       -ffp-contract=off
```

## astcenc-057 — Assign items to the nearest centre with lanes of items

### Generic form
Before:
```text
fn assign(xs, ys, centres) {
  let label = array(length(xs), 0)
  for i in 0..length(xs) {
    let best = inf
    for c in 0..length(centres) {
      let dx = xs[i] - centres[c].x, dy = ys[i] - centres[c].y
      let d = dx * dx + dy * dy
      if d < best { best = d; label[i] = c }
    }
  }
  return label
}
```
After:
```text
fn assign(xs, ys, centres) {
  let n = length(xs), label = array(n, 0), best = array(n, inf)
  for c in 0..length(centres) {
    for i in 0..n { // lanes: load 8 of xs and 8 of ys
      let dx = xs[i] - centres[c].x, dy = ys[i] - centres[c].y
      let d = dx * dx + dy * dy
      let closer = d < best[i] // strict: the first centre wins a tie
      best[i] = closer ? d : best[i]
      label[i] = closer ? c : label[i]
    }
  }
  return label
}
```

## astcenc-066 — Let the load widen narrow data

### Generic form
Before:
```text
fn load_four_lists(lists, at) { // 4 bytes from each of 4 lists
  let out = array(16, 0)
  for l in 0..4 {
    for k in 0..4 { out[l * 4 + k] = lists[l][at + k] } // widen, then insert lanes
  }
  return out
}
```
After:
```text
fn load_four_lists(lists, at) {
  let bytes = array(4, 0)
  for l in 0..4 { bytes[l] = load_word(lists[l], at) } // one 32-bit load per list
  return widen_bytes(bytes) // one widening step, or none if the lookup takes bytes
}
```

## astcenc-071 — Interpolate byte weights with a byte lookup and a dot-product instruction

### Generic form
Before:
```text
fn infill(grid, index, weight, count) { // 4 taps per item, any numbers
  let out = []
  for i in 0..count {
    let v = 0
    for k in 0..4 { v += grid[index[i * 4 + k]] * weight[i * 4 + k] }
    out.push(v)
  }
  return out
}
```
After:
```text
fn dot4(a, b) { // the instruction: four byte products added in one lane
  return a[0] * b[0] + a[1] * b[1] + a[2] * b[2] + a[3] * b[3]
}
fn infill(grid, index, weight, count) { // grid <= 255, weights <= 16 that add up to 16
  let out = []
  for i in 0..count { // all lanes of a vector at once
    let bytes = index.slice(i * 4, i * 4 + 4).map(k => grid[k]) // one shuffle
    out.push(dot4(bytes, weight.slice(i * 4, i * 4 + 4)))
  }
  return out
}
```

## astcenc-074 — Sort a table so that each subset you need is a prefix

### Generic form
Before:
```text
fn sum_fast(entries, value) { // level 0 is used by every phase
  let sum = 0
  for e in entries {
    if e.level > 0 { continue }
    sum += value(e.id)
  }
  return sum
}
```
After:
```text
fn arrange(entries, levels) { // once: stable, so the order inside a band stays
  let sorted = [], count = array(levels, 0)
  for level in 0..levels {
    for e in entries { if e.level == level { sorted.push(e) } }
    count[level] = length(sorted) // entries up to and including this level
  }
  return {entries: sorted, count: count}
}
fn sum_fast(t, value) {
  let sum = 0
  for i in 0..t.count[0] { sum += value(t.entries[i].id) }
  return sum
}
```

## astcenc-077 — Pack a two-dimensional table by its real row length

### Generic form
Before:
```text
fn make(rows, max_columns) { // fixed stride for the largest case
  let t = array(length(rows) * max_columns, 0)
  for r in 0..length(rows) { for c in 0..length(rows[r]) { t[r * max_columns + c] = rows[r][c] } }
  return {data: t, stride: max_columns}
}
fn at(t, r, c) { return t.data[r * t.stride + c] }
```
After:
```text
fn make(rows) {
  let stride = 0
  for r in rows { stride = max(stride, length(r)) } // the longest row of this instance
  let t = array(length(rows) * stride, 0)
  for r in 0..length(rows) { for c in 0..length(rows[r]) { t[r * stride + c] = rows[r][c] } }
  return {data: t, stride: stride}
}
fn at(t, r, c) { return t.data[r * t.stride + c] }
```

## astcenc-078 — Drop a pre-joined copy if following the index is cheap

### Generic form
Before:
```text
fn make(index, weight) {
  return {index: index, joined: index.map(i => weight[i])} // copy per instance
}
fn total(t, weight, value) {
  let sum = 0
  for k in 0..length(t.index) { sum += t.joined[k] * value[t.index[k]] }
  return sum
}
```
After:
```text
fn make(index, weight) {
  return {index: index}
}
fn total(t, weight, value) {
  let sum = 0
  for i in t.index { sum += weight[i] * value[i] }
  return sum
}
```

## astcenc-081 — Do not overwrite the input during a trial, so nothing must be restored

### Generic form
Before:
```text
fn best_error(source, trials, decode) {
  let work = source.slice(), best = inf
  for t in 0..trials {
    for i in 0..length(source) { work[i] = source[i] } // restore
    for i in 0..length(work) { work[i] = decode(t, i) }
    let error = 0
    for i in 0..length(work) { error += (work[i] - source[i]) * (work[i] - source[i]) }
    best = min(best, error)
  }
  return best
}
```
After:
```text
fn best_error(source, trials, decode) {
  let best = inf
  for t in 0..trials {
    let error = 0
    for i in 0..length(source) {
      let d = decode(t, i) - source[i]
      error += d * d
    }
    best = min(best, error)
  }
  return best
}
```

## astcenc-087 — Seed the history of each work item from samples of its own data

### Generic form
Before:
```text
fn run(items, chunk, step) { // one history through all chunks: strictly serial
  let history = new Map(), out = []
  for i in 0..length(items) { out.push(step(history, items[i])) }
  return out
}
```
After:
```text
fn run_chunk(items, start, count, step, samples) { // differs by design: a new history
  let history = new Map(), out = [], state = (start * 2654435 + 1) | 1 // seed: position, not thread
  for s in 0..min(samples, count) {
    state = next_random(state); step(history, items[start + state % count])
  }
  for i in start..start + count { out.push(step(history, items[i])) }
  return out
}
fn run(items, chunk, step, samples, order) { // order: any order of the chunks
  let parts = []
  for c in order {
    parts[c] = run_chunk(items, c * chunk, min(chunk, length(items) - c * chunk), step, samples)
  }
  return parts.flat()
}
```

## astcenc-092 — Spend a smaller search budget on easy items

### Generic form
Before:
```text
fn search(first_error, budget, trial) {
  let best = first_error
  for i in 0..budget {
    best = min(best, trial(i))
  }
  return best
}
```
After:
```text
fn search(first_error, budget, trial, easy_error, easy_budget) { // may differ on easy items
  let count = first_error <= easy_error ? min(budget, easy_budget) : budget
  let best = first_error
  for i in 0..count { // best candidates first
    best = min(best, trial(i))
  }
  return best
}
```

## astcenc-095 — Merge the fields of a group and write them at once

### Generic form
Before:
```text
fn put_group(put, low, code, bits) { // 5 values: low bits, with parts of an 8-bit code between
  put(low[0], bits); put(code & 3, 2)
  put(low[1], bits); put((code >> 2) & 3, 2)
  put(low[2], bits); put((code >> 4) & 1, 1)
  put(low[3], bits); put((code >> 5) & 3, 2)
  put(low[4], bits); put((code >> 7) & 1, 1)
}
```
After:
```text
fn put_group(put, low, code, bits) { // bits <= 6; first field in the lowest bits
  let m = (1 << bits) - 1
  put((low[0] & m) | ((code & 3) << bits), bits + 2)
  put((low[1] & m) | (((code >> 2) & 3) << bits), bits + 2)
  put((low[2] & m) | (((code >> 4) & 1) << bits), bits + 1)
  put((low[3] & m) | (((code >> 5) & 3) << bits), bits + 2)
  put((low[4] & m) | (((code >> 7) & 1) << bits), bits + 1)
}
```

## astcenc-097 — Move the last wide load back so that it stays in the buffer

### Generic form
Before:
```text
fn read_bits(data, at, count) { // byte by byte near the end
  let value = 0
  for i in 0..count {
    let p = at + i
    value |= ((data[p >> 3] >> (p & 7)) & 1) << i
  }
  return value
}
```
After:
```text
fn read_bits(data, at, count) { // length(data) >= 8, count <= 24, at + count within data
  let byte = min(at >> 3, length(data) - 8) // never past the last full word
  let word = load_word64(data, byte)
  return extract(word, at - 8 * byte, count) // the shift grows by the bytes moved back
}
```

## astcenc-098 — Compare parts of a packed block through a mask

### Generic form
Before:
```text
fn same_tail(a, b, n) { // compare the top n of 32 bits one by one
  for i in 32 - n..32 {
    if ((a >> i) & 1) != ((b >> i) & 1) { return false }
  }
  return true
}
```
After:
```text
fn top_mask(n) { // n in 0..=32; a shift by the full width is not defined
  return n == 0 ? 0 : (-1 << (32 - n))
}
fn same_tail(a, b, n) {
  return ((a ^ b) & top_mask(n)) == 0
}
fn combine(head, tail, n) { // low bits from head, top n bits from tail
  return (head & ~top_mask(n)) | (tail & top_mask(n))
}
```

## astcenc-101 — Clamp a vertical filter once per row, not per pixel

### Generic form
Before:
```text
fn vertical(img, w, h, k, r) {
  let out = array(w * h, 0)
  for y in 0..h { for x in 0..w {
    let sum = 0, total = 0
    for j in -r..=r {
      if y + j >= 0 and y + j < h { sum += k[j + r] * img[(y + j) * w + x]; total += k[j + r] }
    }
    out[y * w + x] = sum / total
  } }
  return out
}
```
After:
```text
fn vertical(img, w, h, k, r) {
  let out = array(w * h, 0)
  for y in 0..h {
    let first = -min(y, r), last = min(h - 1 - y, r), total = 0
    for j in first..=last { total += k[j + r] }
    let scale = 1 / total
    for x in 0..w { // whole vectors
      let sum = 0
      for j in first..=last { sum += k[j + r] * img[(y + j) * w + x] }
      out[y * w + x] = sum * scale
    }
  }
  return out
}
```

## astcenc-104 — Fix the shape of float accumulators to get equal results on all targets

### Generic form
Before:
```text
fn sum(x, width) { // the result depends on the width
  let part = array(width, 0)
  for i in 0..length(x) { part[i % width] = f32(part[i % width] + x[i]) }
  let total = 0
  for lane in 0..width { total = f32(total + part[lane]) }
  return total
}
```
After:
```text
fn sum(x, width) { // width: a multiple of 4; the same result for each
  let acc = array(4, 0)
  for i in 0..length(x) step width {
    for part in 0..width / 4 { // add the 4-lane parts one after the other
      for lane in 0..4 {
        let k = i + part * 4 + lane
        if k < length(x) { acc[lane] = f32(acc[lane] + x[k]) }
      }
    }
  }
  return f32(f32(acc[0] + acc[2]) + f32(acc[1] + acc[3]))
}
```

## astcenc-105 — Make threads span all processor groups on big machines

### Generic form
Before:
```text
fn place(threads, groups) { // groups: CPUs in each; all threads stay in the first one
  let used = groups.map(g => 0)
  used[0] = min(threads, groups[0])
  return used // busy CPUs per group
}
```
After:
```text
fn place(threads, groups) {
  let used = groups.map(g => 0)
  let left = threads
  for g in 0..length(groups) { // fill group after group
    used[g] = min(left, groups[g])
    left -= used[g]
  }
  return used
}
```
