# Before/after examples for harfbuzz cards (34 cards)

Each `## <card id>` section holds one or more examples. A "Generic form" example is language-neutral pseudocode of the technique; the others are real changes, cut down to the lines that show the technique and distilled from the cited commits, not verbatim. Fetch one card's examples with:
awk '/^## harfbuzz-NNN /{p=1;print;next} /^## /{p=0} p' harfbuzz.md

## harfbuzz-002 — Summarise the input once and skip whole passes over it

### Generic form
Before:
```text
fn run_passes(items, passes) {
  for pass in passes {
    scan(items, pass)
  }
  return items
}
```
After:
```text
// Each pass has pass.masks, a summary of all items it can react to.
fn may_meet(a, b) { return (a[0] & b[0]) != 0 and (a[1] & b[1]) != 0 }
fn run_passes(items, passes) {
  let present = summarise(items)
  for pass in passes {
    if not may_meet(present, pass.masks) { continue }
    if scan(items, pass) { present = summarise(items) }
  }
  return items
}
```

## harfbuzz-003 — Give every candidate list a summary of the second key it needs

### Generic form
Before:
```text
fn find_pair(lists, first, second) {
  let rules = lists[first]
  for rule in rules {
    if rule.second == second { return rule.value }
  }
  return none
}
```
After:
```text
fn summarise_second(rules) {
  let mask = 0
  for rule in rules { mask |= 1 << (rule.second & 31) }
  return mask
}
// masks[first] = summarise_second(lists[first])
fn find_pair(lists, masks, first, second) {
  if (masks[first] & (1 << (second & 31))) == 0 { return none }
  for rule in lists[first] {
    if rule.second == second { return rule.value }
  }
  return none
}
```

## harfbuzz-004 — Fetch the next items once and compare them inside the rule loop

### Generic form
Before:
```text
fn apply_rules(rules, input, at) {
  for rule in rules {
    if match_full(rule, input, at) { return rule.result }
  }
  return none
}
```
After:
```text
// next_index steps over ignorable items and returns input.length at the end.
fn apply_rules(rules, input, at) {
  let i1 = next_index(input, at)
  let i2 = i1 < input.length ? next_index(input, i1) : i1
  for rule in rules {
    let n = rule.keys.length
    if n >= 1 and (i1 >= input.length or rule.keys[0] != input[i1]) { continue }
    if n >= 2 and (i2 >= input.length or rule.keys[1] != input[i2]) { continue }
    if match_full(rule, input, at) { return rule.result }
  }
  return none
}
```

## harfbuzz-005 — After a mismatch, skip the following rules with the same first key

### Generic form
Before:
```text
fn first_match(rules, input_item, rest_matches) {
  for i in 0..rules.length {
    if key_matches(rules[i].first, input_item) and rest_matches(rules[i]) { return i }
  }
  return -1
}
```
After:
```text
fn first_match(rules, input_item, rest_matches) {
  let i = 0
  while i < rules.length {
    let key = rules[i].first
    if key_matches(key, input_item) {
      if rest_matches(rules[i]) { return i }
      i += 1
    } else {
      i += 1
      while i < rules.length and rules[i].first == key { i += 1 }
    }
  }
  return -1
}
```

## harfbuzz-006 — Skip a state machine when the input cannot start or complete an action

### Generic form
Before:
```text
fn run_all(machines, input, actions) {
  for m in machines { drive(m, input, actions) }
  return actions
}
```
After:
```text
fn collect_completers(m) {           // symbols that act in some reachable state
  let found = new_set()
  let queue = [0]
  let seen = new_set().add(0)
  for state in queue {               // the queue grows while it is walked
    for symbol in 0..m.width {
      let entry = m.rows[state][symbol]
      if entry.acts { found.add(symbol) }
      if not seen.has(entry.next) { seen.add(entry.next); queue.push(entry.next) }
    }
  }
  return found
}
// starters: symbols that act in state 0 or leave it.  meets(input, set): any symbol in the set?
fn may_act(m, input) { return meets(input, m.starters) and meets(input, m.completers) }
```

## harfbuzz-007 — Stay in a tight loop while a state machine does nothing

### Generic form
Before:
```text
fn drive(m, input, act) {
  let state = 0
  for i in 0..input.length {
    let entry = m.rows[state][class_of(m, input[i])]
    if entry.action != 0 { act(entry.action, i) }
    state = entry.next
  }
  return state
}
```
After:
```text
fn drive(m, input, act) {
  let state = 0
  let i = 0
  while i < input.length {
    let c = class_of(m, input[i++])
    let entry = m.rows[state][c]
    if state == 0 and entry.next == 0 and entry.action == 0 {
      while i < input.length and class_of(m, input[i]) == c { i += 1 }
      continue
    }
    if entry.action != 0 { act(entry.action, i - 1) }
    state = entry.next
  }
  return state
}
```

## harfbuzz-012 — Cap the length of ranges for information that is only a hint

### Generic form
Before:
```text
fn mark_all(items, ranges) {
  for r in ranges {
    for i in r.start..r.end { items[i].hint = true }
  }
}
```
After:
```text
// Consumers may only rely on hints that are set. LIMIT is a documented constant.
fn mark_all(items, ranges) {
  for r in ranges {
    if r.end - r.start > LIMIT { continue }
    for i in r.start..r.end { items[i].hint = true }
  }
}
```

## harfbuzz-014 — Insert sorted runs with one page lookup per page

### Generic form
Before:
```text
fn add_all(set, ids) {
  for id in ids { page_for(set, id >> 9)[(id & 511) >> 5] |= 1 << (id & 31) }
  return true
}
```
After:
```text
// Returns false for input that is not ascending. The ids before the violation stay added.
fn add_all(set, ids) {
  let i = 0
  let previous = -1
  while i < ids.length {
    let major = ids[i] >> 9
    let page = page_for(set, major)          // once per page
    while i < ids.length and (ids[i] >> 9) == major {
      if ids[i] < previous { return false }
      previous = ids[i]
      page[(ids[i] & 511) >> 5] |= 1 << (ids[i++] & 31)
    }
  }
  return true
}
```

## harfbuzz-022 — Remove duplicate rows by sorting an index when hashing is not safe

### Generic form
Before:
```text
fn unique(rows) {
  let seen = new_map()
  let out = []
  for row in rows {
    let key = content_key(row)
    if not seen.has(key) { seen.set(key, true); out.push(row) }
  }
  return out
}
```
After:
```text
fn unique(rows) {
  let order = rows.map((row, i) => i)
  sort_by(order, (a, b) => compare_rows(rows[a], rows[b]) or a - b)
  let duplicate = filled(rows.length, false)
  for i in 1..order.length {
    if compare_rows(rows[order[i - 1]], rows[order[i]]) == 0 { duplicate[order[i]] = true }
  }
  return rows.filter((row, i) => not duplicate[i])
}
```

## harfbuzz-025 — Answer many queries with one walk over the ranges

### Generic form
Before:
```text
fn assign(items, records) {
  let out = new_map()
  for item in items {
    for i in 0..records.length {
      if records[i].first <= item and item <= records[i].last { out.set(item, i); break }
    }
  }
  return out
}
```
After:
```text
fn assign(items, records) {
  let out = new_map()
  let open = sorted_set(items)
  for i in 0..records.length {
    if records[i].first > records[i].last { continue }
    for item in open.range(records[i].first, records[i].last) { out.set(item, i) }
    open.remove_range(records[i].first, records[i].last)
  }
  return out
}
```

## harfbuzz-031 — Reduce a value when it is made, not when it is used

### Generic form
Before:
```text
fn blend_op(stack, count, weights) {
  for i in 0..count { stack[i] = { base: stack[i], deltas: take_deltas(i), done: false } }
}
fn pop(stack, weights) {
  let v = stack.pop()
  if not v.done { v.base += dot(v.deltas, weights); v.done = true }
  return v.base
}
```
After:
```text
fn blend_op(stack, count, weights) {
  for i in 0..count { stack[i] += dot(take_deltas(i), weights) }
}
fn pop(stack, weights) {
  return stack.pop()
}
```

## harfbuzz-032 — Record runs of bytes instead of tokens when only few places change

### Generic form
Before:
```text
fn rewrite(tokens, renumber) {
  let out = []
  for t in tokens {
    if t.is_call { for b in encode_call(renumber(t.target)) { out.push(b) } }
    else { for b in t.bytes { out.push(b) } }
  }
  return out
}
```
After:
```text
fn segments(tokens) {                       // done once, reused for each output
  let list = []
  for t in tokens {
    let last = list.length - 1
    if t.is_call or last < 0 or list[last].is_call { list.push(copy_of(t)) }
    else { append(list[last].bytes, t.bytes) }        // in practice: extend a length
  }
  return list
}
fn rewrite(list, renumber) {
  let out = []
  for s in list { append(out, s.is_call ? encode_call(renumber(s.target)) : s.bytes) }
  return out
}
```

## harfbuzz-035 — Update a range count from the new elements only

### Generic form
Before:
```text
fn add_group(state, group) {
  for v in group { state.set.add(v) }
  let ranges = 0
  for v in state.set { if not state.set.has(v - 1) { ranges += 1 } }
  state.ranges = ranges
}
```
After:
```text
// ranges_of(group): its maximal runs. No element of group is in the set yet.
fn add_group(state, group) {
  for r in ranges_of(group) {
    state.ranges += 1
    if state.set.has(r.first - 1) { state.ranges -= 1 }
    if state.set.has(r.last + 1) { state.ranges -= 1 }
  }
  for v in group { state.set.add(v) }
}
```

## harfbuzz-037 — Use the visiting order to shrink the key of a duplicate check

### Generic form
Before:
```text
fn report(parents) {
  let seen = new_set()
  let out = []
  for p in parents {
    for child in p.children {
      let key = p.id + ":" + child
      if not seen.has(key) { seen.add(key); out.push([p.id, child]) }
    }
  }
  return out
}
```
After:
```text
// Each parent id occurs once in parents.
fn report(parents) {
  let seen = new_set()
  let out = []
  for p in parents {
    seen.clear()
    for child in p.children {
      if not seen.has(child) { seen.add(child); out.push([p.id, child]) }
    }
  }
  return out
}
```

## harfbuzz-039 — Optimise only the parts that this change has touched

### Generic form
Before:
```text
fn plan_merges(groups) {
  let pairs = []
  for i in 0..groups.length {
    for j in i + 1..groups.length {
      if gain(groups[i], groups[j]) > 0 { pairs.push([i, j]) }
    }
  }
  return pairs
}
```
After:
```text
// Unchanged groups keep the encoding they had. The plan may miss some merges.
fn plan_merges(groups) {
  let pairs = []
  for i in 0..groups.length {
    if not groups[i].changed { continue }
    for j in i + 1..groups.length {
      if groups[j].changed and gain(groups[i], groups[j]) > 0 { pairs.push([i, j]) }
    }
  }
  return pairs
}
```

## harfbuzz-042 — Fill the rest of a row once nothing changes any more

### Generic form
Before:
```text
fn row(changes, width) {
  let delta = filled(width, 0)
  for c in changes { delta[c.at] += c.by }
  let out = filled(width, 0)
  let sum = 0
  for x in 0..width { sum += delta[x]; out[x] = to_byte(sum) }
  return out
}
```
After:
```text
fn row(changes, width, delta) {          // delta: all zero, reused for every row
  let low = width
  let high = -1
  for c in changes { delta[c.at] += c.by; low = min(low, c.at); high = max(high, c.at) }
  let out = filled(width, 0)
  let sum = 0
  for x in low..=high { sum += delta[x]; out[x] = to_byte(sum); delta[x] = 0 }
  if sum != 0 and high >= 0 { out.fill(to_byte(sum), high + 1, width) }
  return out
}
```

## harfbuzz-043 — Fold the part outside the window into one update

### Generic form
Before:
```text
fn add_span(cells, first, last, step) {
  for c in first..last {
    if c < 0 { cells[0] += step }                   // still counts for all visible cells
    else if c < cells.length { cells[c] += step }
  }
}
```
After:
```text
// cells is not empty, first <= last.
fn add_span(cells, first, last, step) {
  if first < 0 {
    cells[0] += step * (min(last, 0) - first)
    first = 0
  }
  for c in first..min(last, cells.length) { cells[c] += step }
}
```

## harfbuzz-044 — Replace a curve outside the view by its chord

### Generic form
Before:
```text
fn flatten(c, view, depth, emit) {
  if depth == 0 or is_flat(c) { emit(c.start, c.end); return }
  let halves = split(c)
  flatten(halves[0], view, depth - 1, emit)
  flatten(halves[1], view, depth - 1, emit)
}
```
After:
```text
// The lines differ from the plain form outside the view, the crossings seen inside do not.
fn flatten(c, view, depth, emit, inside) {
  if not inside {
    let box = control_box(c)
    if is_outside(box, view) { emit(c.start, c.end); return }
    inside = is_within(box, view)
  }
  if depth == 0 or is_flat(c) { emit(c.start, c.end); return }
  let halves = split(c)
  flatten(halves[0], view, depth - 1, emit, inside)
  flatten(halves[1], view, depth - 1, emit, inside)
}
```

## harfbuzz-050 — Cache the count per block and recount only changed blocks

### Generic form
Before:
```text
fn set_bit(block, i) { block.words[i >> 5] |= 1 << (i & 31) }
fn total(blocks) {
  let n = 0
  for b in blocks { for w in b.words { n += count_ones(w) } }
  return n
}
```
After:
```text
fn set_bit(block, i) {
  block.words[i >> 5] |= 1 << (i & 31)
  block.count = UNKNOWN
}
fn total(blocks) {
  let n = 0
  for b in blocks {
    if b.count == UNKNOWN {
      b.count = 0
      for w in b.words { b.count += count_ones(w) }
    }
    n += b.count
  }
  return n
}
```

## harfbuzz-052 — Step over the unneeded part of a packed stream by runs

### Generic form
Before:
```text
fn last_values(bytes, count, needed) {
  let all = []
  let p = 0
  while all.length < count {
    let run = bytes[p]
    p += 1
    for k in 0..run { all.push(bytes[p + k]) }
    p += run
  }
  return all.slice(count - needed)
}
```
After:
```text
// Runs hold bytes[p] values each and add up to count. needed <= count.
fn last_values(bytes, count, needed) {
  let out = []
  let p = 0
  let i = 0
  while i < count {
    let run = bytes[p]
    p += 1
    let skip = max(0, min(run, count - needed - i))
    for k in skip..run { out.push(bytes[p + k]) }
    p += run
    i += run
  }
  return out
}
```

## harfbuzz-060 — Do not meter work of constant size

### Generic form
Before:
```text
fn check_header(state, at, size) {
  if at + size > state.length { return false }
  state.budget -= size
  return state.budget > 0
}
```
After:
```text
// Only for headers of constant size. Arrays with a length from the input are still charged.
fn check_header(state, at, size) {
  return at + size <= state.length
}
```

## harfbuzz-066 — Pack tag and value of a cache entry into one word

### Generic form
Before:
```text
fn cached(cache, key) {
  lock(cache)
  let value = cache.map.get(key)
  if value == none {
    value = slow_lookup(key)
    cache.map.set(key, value)
  }
  unlock(cache)
  return value
}
```
After:
```text
// KEY_BITS - SLOT_BITS + VALUE_BITS must leave the empty word unused. EMPTY has all bits set.
fn cached(slots, key) {
  let slot = key & ((1 << SLOT_BITS) - 1)
  let tag = key >> SLOT_BITS
  if (key >> KEY_BITS) == 0 {
    let word = slots[slot]          // relaxed atomic load
    if (word >> VALUE_BITS) == tag { return word & ((1 << VALUE_BITS) - 1) }
  }
  let value = slow_lookup(key)
  if (key >> KEY_BITS) == 0 and (value >> VALUE_BITS) == 0 {
    slots[slot] = (tag << VALUE_BITS) | value   // relaxed atomic store
  }
  return value
}
```

## harfbuzz-068 — Shrink cache entries to the part of the result that is used

### Generic form
Before:
```text
// 16-bit entries: 8 bits of tag, 8 bits of index.
fn is_member(cache, key) {
  let index = cache.get(key)
  if index == none {
    index = find_index(key)
    cache.put(key, index < 0 ? ABSENT : index)
    return index >= 0
  }
  return index != ABSENT
}
```
After:
```text
// 8-bit entries: 7 bits of tag, 1 bit of result. Keys must fit in 7 + log2(slots) bits.
fn is_member(bytes, key) {
  let slot = key & SLOT_MASK
  let tag = key >> SLOT_BITS
  let entry = bytes[slot]
  if tag < 127 and (entry >> 1) == tag { return (entry & 1) == 1 }
  let found = find_index(key) >= 0
  if tag < 127 { bytes[slot] = (tag << 1) | (found ? 1 : 0) }
  return found
}
```

## harfbuzz-070 — Estimate lookup costs once and give the limited cache to the costliest

### Generic form
Before:
```text
fn assign_cache(tables) {
  return tables.length > 0 ? 0 : -1     // the first table gets the only cache
}
```
After:
```text
fn lookup_cost(table) {
  if table.direct_index { return 1 }
  return bit_length(table.range_count)  // steps of a binary search
}
fn assign_cache(tables) {
  let best = -1
  let best_cost = MIN_USEFUL_COST - 1
  for i in 0..tables.length {
    let cost = lookup_cost(tables[i])
    if cost > best_cost { best = i; best_cost = cost }
  }
  return best
}
```

## harfbuzz-081 — Trade table size for fewer lookup levels

### Generic form
Before:
```text
fn lookup(code) {                       // three levels of 4 bits, 2 values per byte
  let a = top[code >> 8]
  let b = middle[a * 16 + ((code >> 4) & 15)]
  return (leaf[b * 8 + ((code & 15) >> 1)] >> ((code & 1) * 4)) & 15
}
```
After:
```text
fn lookup(code) {                       // two levels, 1 value per byte
  return wide_leaf[wide_top[code >> 6] * 64 + (code & 63)]
}
```

## harfbuzz-096 — Compute a record size without building its parts

### Generic form
Before:
```text
fn record_size(record, axes) {
  let parts = []
  if record.flags & HAS_PEAK { parts.push(view(record, axes)) }
  if record.flags & HAS_RANGE { parts.push(view(record, axes)); parts.push(view(record, axes)) }
  return 4 + parts.reduce((sum, p) => sum + p.length * 2, 0)
}
```
After:
```text
fn record_size(record, axes) {
  if (record.flags & (HAS_PEAK | HAS_RANGE)) == 0 { return 4 }
  let lists = ((record.flags & HAS_PEAK) != 0 ? 1 : 0) + ((record.flags & HAS_RANGE) != 0 ? 2 : 0)
  return 4 + lists * axes * 2
}
```

## harfbuzz-098 — Handle fully clear and fully opaque pixels first

### Generic form
Before:
```text
fn fill(row, mask, colour, alpha) {
  for x in 0..mask.length {
    let a = div255(mask[x] * alpha)
    row[x] = div255(colour * a) + div255(row[x] * (255 - a))
  }
}
```
After:
```text
fn fill(row, mask, colour, alpha) {
  if alpha == 0 { return }
  for x in 0..mask.length {
    if mask[x] == 0 { continue }
    if mask[x] == 255 and alpha == 255 { row[x] = colour; continue }
    let a = div255(mask[x] * alpha)
    row[x] = div255(colour * a) + div255(row[x] * (255 - a))
  }
}
```

## harfbuzz-102 — Set a wrapped range of mask bits with one subtraction

### Generic form
Before:
```text
fn add_range(mask, first, last) {
  for key in first..=last {
    mask |= 1 << (key & 31)
  }
  return mask >>> 0
}
```
After:
```text
// first <= last. Unsigned 32-bit arithmetic that wraps.
fn add_range(mask, first, last) {
  if last - first >= 31 { return ALL_ONES }
  let low = (1 << (first & 31)) >>> 0
  let high = (1 << (last & 31)) >>> 0
  let run = high + (high - low) - (high < low ? 1 : 0)
  return (mask | run) >>> 0
}
```

## harfbuzz-105 — Compute the needed number of steps from an error formula

### Generic form
Before:
```text
fn pieces(third_difference, tolerance, limit) {
  for n in 2..=limit {
    if attempt_error(third_difference, n) <= tolerance { return n }
  }
  return none
}
```
After:
```text
// factor(n): worst error per unit, derived once. Here the attempts need no curve at all.
fn pieces(third_difference, tolerance, limit) {
  for n in 2..=limit {
    if third_difference * factor(n) <= tolerance * n * n * n { return n }
  }
  return none
}
```

## harfbuzz-122 — Check strided fields for real overlap before leaving the batch path

### Generic form
Before:
```text
fn may_overlap(a_at, a_size, b_at, b_size, stride, count) {
  if count == 0 { return false }
  let a_end = a_at + (count - 1) * stride + a_size
  let b_end = b_at + (count - 1) * stride + b_size
  return a_end > b_at and b_end > a_at
}
```
After:
```text
fn may_overlap(a_at, a_size, b_at, b_size, stride, count) {
  if count == 0 { return false }
  let a_end = a_at + (count - 1) * stride + a_size
  let b_end = b_at + (count - 1) * stride + b_size
  if a_end <= b_at or b_end <= a_at { return false }
  if stride == 0 { return true }
  let gap = abs(a_at - b_at) % stride
  let low_size = a_at <= b_at ? a_size : b_size
  let high_size = a_at <= b_at ? b_size : a_size
  return not (gap >= low_size and stride - gap >= high_size)
}
```

## harfbuzz-131 — Keep back references as counts per parent

### Generic form
Before:
```text
fn add_parent(node, p) { node.parents.push(p) }
fn remove_parent(node, p) {
  let i = node.parents.indexOf(p)
  if i >= 0 { node.parents.splice(i, 1) }
}
fn incoming(node) { return node.parents.length }
fn is_shared(node) { return new_set(node.parents).size > 1 }
```
After:
```text
fn add_parent(node, p) {
  node.total += 1
  node.parents.set(p, (node.parents.get(p) or 0) + 1)
}
fn remove_parent(node, p) {
  let count = node.parents.get(p) or 0
  if count == 0 { return }
  node.total -= 1
  if count > 1 { node.parents.set(p, count - 1) } else { node.parents.delete(p) }
}
fn incoming(node) { return node.total }
fn is_shared(node) { return node.parents.size > 1 }
```

## harfbuzz-144 — Give each pixel a short list of the curves near it

### Generic form
Before:
```text
fn winding(curves, x, y) {
  let sum = 0
  for c in curves { sum += crossing(c, x, y) }      // 0 unless c.y0 <= y < c.y1
  return sum
}
```
After:
```text
fn build(curves, low, high, count) {
  let bands = Array.from(filled(count, 0), () => [])
  let scale = count / (high - low)
  for c in curves {
    let from = clamp(floor((c.y0 - low) * scale), 0, count - 1)
    let to = clamp(floor((c.y1 - low) * scale), 0, count - 1)
    for b in from..=to { bands[b].push(c) }
  }
  return { bands: bands, low: low, scale: scale }
}
fn winding(index, x, y) {
  let b = clamp(floor((y - index.low) * index.scale), 0, index.bands.length - 1)
  return index.bands[b].reduce((sum, c) => sum + crossing(c, x, y), 0)
}
```

## harfbuzz-145 — Sort by extent, leave early, and walk from the shorter side

### Generic form
Before:
```text
fn crossings(items, x) {
  let sum = 0
  for it in items { if it.x > x { sum += it.sign } }
  return sum
}
```
After:
```text
fn build(items) {
  let right = sorted_descending(items)
  let split = items.length > 0 ? right[items.length >> 1].x : 0
  return { right: right, left: right.slice().reverse(), split: split }
}
// Only for items whose signs add up to zero, as in a closed outline.
fn crossings(list, x) {
  let sum = 0
  if x >= list.split {
    for it in list.right { if it.x <= x { break }; sum += it.sign }
    return sum
  }
  for it in list.left { if it.x > x { break }; sum -= it.sign }
  return sum
}
```

## harfbuzz-148 — Compute exact pixel coverage with a running sum along the row

### Generic form
Before:
```text
fn row_coverage(pieces, width) {
  let out = filled(width, 0)
  for x in 0..width {
    for p in pieces {
      if p.cell < x { out[x] += p.height }
      else if p.cell == x { out[x] += p.height * (1 - p.mean_x) }
    }
  }
  return out
}
```
After:
```text
// Pieces are clipped to one cell each. mean_x: mean position inside the cell, 0 to 1.
fn row_coverage(pieces, width) {
  let height = filled(width, 0)
  let area = filled(width, 0)
  for p in pieces {
    height[p.cell] += p.height
    area[p.cell] += p.height * p.mean_x
  }
  let out = []
  let sum = 0
  for x in 0..width { sum += height[x]; out.push(sum - area[x]) }
  return out
}
```
