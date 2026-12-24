# Before/after examples for stockfish cards (20 cards)

Each `## <card id>` section holds one or more examples. A "Generic form" example is language-neutral pseudocode of the technique; the others are real changes, cut down to the lines that show the technique and distilled from the cited commits, not verbatim. Fetch one card's examples with:
awk '/^## stockfish-NNN /{p=1;print;next} /^## /{p=0} p' stockfish.md

## stockfish-007 — Note while writing which blocks are not empty

### Generic form
Before:
```text
fn produce(values) {
  let out = array(length(values))
  for i in 0..length(values) { out[i] = max(values[i], 0) }
  return { out: out }
}
fn consume(p) {
  let sum = 0
  for b in 0..length(p.out) / 4 {
    if block_is_zero(p.out, b) { continue }                 // reads the buffer a second time
    sum += work(p.out, b)
  }
  return sum
}
```
After:
```text
// at most 32 blocks, so that one word holds all marks
fn produce(values) {
  let out = array(length(values))
  let marks = 0
  for i in 0..length(values) {
    out[i] = max(values[i], 0)
    if out[i] != 0 { marks = marks | (1 << (i >> 2)) }      // vector compare in real code
  }
  return { out: out, marks: marks }
}
fn consume(p) {
  let sum = 0
  let m = p.marks
  while m != 0 { sum += work(p.out, lowest_bit(m)); m = m & (m - 1) }
  return sum
}
```

## stockfish-010 — Start from the few candidates and look at the gap

### Generic form
Before:
```text
// items that are the only one between home and an attacker
fn shields(home, attackers, occupied) {
  let near = exact_reach(home, occupied) & occupied           // first expansion
  let behind = exact_reach(home, occupied & ~near)            // second, without the first hits
  let out = 0
  for a in members(behind & attackers & ~near) { out = out | (GAP[home][a] & occupied) }
  return out
}
```
After:
```text
fn shields(home, attackers, occupied) {
  let out = 0
  for a in members(REACH[home] & attackers) {                 // on a line with home: few
    let gap = GAP[home][a] & occupied
    if gap != 0 and (gap & (gap - 1)) == 0 { out = out | gap }
  }
  return out
}
```

## stockfish-011 — Build the condition into the generator

### Generic form
Before:
```text
fn king_moves(place, own, state) {
  let out = []
  for to in members(STEPS[place] & ~own) {
    if not is_attacked(to, state) { out.push(to) }      // a full test per candidate
  }
  return out
}
```
After:
```text
fn king_moves(place, own, state) {
  let allowed = STEPS[place] & ~own & ~state.attacked   // set kept with the state
  return members(allowed)
}
```

## stockfish-017 — Stop the recursion one level earlier

### Generic form
Before:
```text
fn count(state, depth) {
  if depth == 0 { return 1 }
  let sum = 0
  for m in moves(state) {
    apply(state, m)
    sum += count(state, depth - 1)
    undo(state, m)
  }
  return sum
}
```
After:
```text
fn count(state, depth) {
  if depth == 0 { return 1 }
  let list = moves(state)
  if depth == 1 { return length(list) }          // the leaves are not visited
  let sum = 0
  for m in list {
    apply(state, m)
    sum += count(state, depth - 1)
    undo(state, m)
  }
  return sum
}
```

## stockfish-018 — Look up the difference of two hashes

### Generic form
Before:
```text
fn one_step_apart(state, other_hash) {
  for s in possible_steps(state) {                     // generate and try all
    if (state.hash ^ KEY[s.from] ^ KEY[s.to]) == other_hash { return true }
  }
  return false
}
```
After:
```text
// STEP_OF: map from KEY[from] ^ KEY[to] to the step, for all steps that exist at all
fn one_step_apart(state, other_hash) {
  let s = STEP_OF.get(state.hash ^ other_hash)         // one lookup, usually a miss
  return s != null and is_possible(state, s)
}
```

## stockfish-020 — Restore saved values instead of computing them back

### Generic form
Before:
```text
fn apply(s, d) { s.sum += d; s.hash = mix(s.hash, d) }
fn undo(s, d) {
  s.sum -= d
  s.hash = unmix(s.hash, d)                 // as expensive as the way forward
  s.largest = find_largest(s)               // cannot be inverted, computed again
}
```
After:
```text
fn apply(s, d) {
  let old = s.top
  s.top = { sum: old.sum + d, hash: mix(old.hash, d), largest: max(old.largest, d), before: old }
}
fn undo(s, d) { s.top = s.top.before }      // one pointer
```

## stockfish-021 — Send easy inputs to a smaller model

### Generic form
Before:
```text
fn estimate(x) {
  return large_model(x)                      // the same effort for clear cases
}
```
After:
```text
// approximate: the small model may differ slightly from the large one
fn estimate(x) {
  if abs(cheap_measure(x)) > CLEAR { return small_model(x) }     // made for such inputs
  return large_model(x)
}
```

## stockfish-023 — Order a fixpoint iteration so that results flow forward

### Generic form
Before:
```text
fn solve(next, goal) {                            // next[i]: where i leads to
  let known = array(length(next), false)
  known[goal] = true
  let changed = true
  while changed {
    changed = false
    for i in 0..length(next) {                    // entries near the goal come last
      if not known[i] and known[next[i]] { known[i] = true; changed = true }
    }
  }
  return known
}
```
After:
```text
fn solve(next, goal) {
  let known = array(length(next), false)
  known[goal] = true
  let changed = true
  while changed {
    changed = false
    for k in 0..length(next) {
      let i = length(next) - 1 - k                // from the goal outwards
      if not known[i] and known[next[i]] { known[i] = true; changed = true }
    }
  }
  return known
}
```

## stockfish-028 — Produce candidates in stages and stop when one suffices

### Generic form
Before:
```text
fn first_accepted(state, remembered) {
  let all = generate_all(state)
  sort_by_score(all)                               // complete before the first test
  for c in with_first(all, remembered) {
    if accept(c) { return c }
  }
  return null
}
```
After:
```text
fn first_accepted(state, remembered) {
  if remembered != null and accept(remembered) { return remembered }   // nothing generated
  for stage in [generate_good, generate_rest] {
    let list = stage(state)                        // only when it is reached
    sort_by_score(list)                            // good ones score above all of the rest
    for c in list {
      if c != remembered and accept(c) { return c }
    }
  }
  return null
}
```

## stockfish-035 — Step back once to give the parent the expensive result

### Generic form
Before:
```text
// change: list of signed amounts that lead from the parent to this child
fn data_of_child(parent, child) {
  if parent.data != null { child.data = apply(parent.data, child.change) }
  else { child.data = from_scratch(child.items) }        // each sibling comes here again
  return child.data
}
```
After:
```text
fn data_of_child(parent, child) {
  if parent.data != null { child.data = apply(parent.data, child.change) }
  else {
    child.data = from_scratch(child.items)
    parent.data = undo(child.data, child.change)         // exact inverse, serves the siblings
  }
  return child.data
}
```

## stockfish-036 — Refresh from the last state seen in the same bucket

### Generic form
Before:
```text
fn refresh(tables, cache, bucket, items) {        // the bucket selects another weight table
  let sums = copy(tables[bucket].bias)
  for f in 0..length(items) {                     // items[f] is 1 if item f is present
    if items[f] == 1 { add_row(sums, tables[bucket].rows[f], 1) }
  }
  return sums
}
```
After:
```text
// cache[bucket] starts as { items: all zero, sums: copy of the bias }
fn refresh(tables, cache, bucket, items) {
  let entry = cache[bucket]
  for f in 0..length(items) {
    if items[f] != entry.items[f] {               // only what differs from the last visit
      add_row(entry.sums, tables[bucket].rows[f], items[f] - entry.items[f])
      entry.items[f] = items[f]
    }
  }
  return copy(entry.sums)
}
```

## stockfish-038 — Age cache entries with a small generation counter

### Generic form
Before:
```text
fn new_round(cache) {
  for i in 0..length(cache.slots) { cache.slots[i] = null }   // useful entries are lost
}
fn victim(cache, bucket) { return lowest_worth(cache, bucket, e => e.worth) }
```
After:
```text
fn new_round(cache) {                                // entries stay valid; reuse is intended
  cache.round = (cache.round + 1) & 31
}
fn victim(cache, bucket) {
  return lowest_worth(cache, bucket, e => e.worth - (8 * age(cache, e)))
}
fn age(cache, e) { return (cache.round - e.round) & 31 }     // right across the wrap
```

## stockfish-041 — Store the expensive part before the whole result is ready

### Generic form
Before:
```text
fn search(cache, key) {
  let e = cache.get(key)
  if e != null { return e.result }
  let base = costly_base(key)                     // lost if we leave early
  if hopeless(base) { return null }
  let result = long_search(key, base)
  cache.set(key, { base: base, result: result })
  return result
}
```
After:
```text
fn search(cache, key) {
  let e = cache.get(key)
  if e != null and e.result != null { return e.result }
  let base = 0
  if e != null { base = e.base }
  else {
    base = costly_base(key)
    cache.set(key, { base: base, result: null })  // at once, the result is still missing
  }
  if hopeless(base) { return null }
  let result = long_search(key, base)
  cache.set(key, { base: base, result: result })
  return result
}
```

## stockfish-052 — Find a multiplier that turns scattered bits into an index

### Generic form
Before:
```text
fn lookup(word, mask) {
  let index = 0
  let place = 0
  while mask != 0 {                              // gathers the bits one by one
    let b = lowest_bit(mask)
    index = index | (((word >> b) & 1) << place)
    place += 1
    mask = mask & (mask - 1)
  }
  return RESULT[index]
}
```
After:
```text
fn lookup(word, mask) {
  return TABLE[low64((word & mask) * MAGIC) >> SHIFT]
}
fn accept(magic, inputs, results) {              // run once per candidate
  let table = new_map()
  for i in 0..length(inputs) {
    let k = low64(inputs[i] * magic) >> SHIFT
    if table.has(k) and table.get(k) != results[i] { return null }
    table.set(k, results[i])
  }
  return table
}
```

## stockfish-095 — Sort a short list by counting larger items

### Generic form
Before:
```text
fn order(values) {
  let out = copy(values)
  for i in 1..length(out) {
    let x = out[i]
    let k = i
    while k > 0 and out[k - 1] < x { out[k] = out[k - 1]; k -= 1 }   // length unpredictable
    out[k] = x
  }
  return out
}
```
After:
```text
fn order(values) {
  let out = array(length(values))
  for i in 0..length(values) {
    let rank = 0
    for k in 0..length(values) {                       // a few vector compares
      rank += int(values[k] > values[i]) + int(values[k] == values[i] and k < i)
    }
    out[rank] = values[i]
  }
  return out
}
```

## stockfish-096 — Insert into a sorted vector with one compare and one shift

### Generic form
Before:
```text
fn insert(sorted, count, x) {              // descending order
  let k = count
  while k > 0 and sorted[k - 1] < x {      // one step per smaller item
    sorted[k] = sorted[k - 1]
    k -= 1
  }
  sorted[k] = x
}
```
After:
```text
// lanes: a register with 16 lanes; unused ones hold the smallest number
fn insert(lanes, count, x) {
  let smaller = less_mask(lanes, x)               // one compare: a run of bits at the end
  let below = shift_lanes_up(lanes, x)            // each lane gets its neighbour, lane 0 gets x
  for i in 0..16 {                                // one masked minimum
    if ((smaller >> i) & 1) == 1 { lanes[i] = min(x, below[i]) }
  }
}
```

## stockfish-098 — Merge two running arrays that are only read as a sum

### Generic form
Before:
```text
fn add_a(state, row) { for j in 0..length(row) { state.a[j] += row[j] } }
fn add_b(state, row) { for j in 0..length(row) { state.b[j] += row[j] } }
fn read(state) {
  let out = array(length(state.a))
  for j in 0..length(out) { out[j] = clamp(state.a[j] + state.b[j], 0, 255) }
  return out
}
```
After:
```text
fn add_a(state, row) { for j in 0..length(row) { state.sum[j] += row[j] } }
fn add_b(state, row) { for j in 0..length(row) { state.sum[j] += row[j] } }
fn read(state) {
  let out = array(length(state.sum))
  for j in 0..length(out) { out[j] = clamp(state.sum[j], 0, 255) }
  return out
}
```

## stockfish-099 — Reorder elements so that zeros fall into the same block

### Generic form
Before:
```text
fn blocks_to_process(input) {                       // elements in the order of the training
  let n = 0
  for b in 0..length(input) / 4 {
    if any_nonzero(slice(input, b * 4, (b * 4) + 4)) { n += 1 }
  }
  return n
}
```
After:
```text
// samples: recorded inputs. Offline: fill place after place with the element that adds least.
fn choose_order(samples, count) {
  let order = []
  let left = range(count)
  let active = array(length(samples), false)        // samples that need the current block
  while length(left) > 0 {
    if length(order) % 4 == 0 { active = array(length(samples), false) }
    let best = least(left, e => new_samples(samples, active, e))
    for s in 0..length(samples) { if samples[s][best] != 0 { active[s] = true } }
    order.push(best)
    remove(left, best)
  }
  return order          // the inputs and the weights are both stored in this order
}
```

## stockfish-122 — Let threads run the same search and share a cache

### Generic form
Before:
```text
fn solve(problem, threads) {
  let parts = divide(problem)                   // unequal parts, idle threads at the end
  run_parallel(threads, (t) => work_on(parts[t]))
  return combine(parts)
}
```
After:
```text
fn solve(problem, threads) {
  let cache = shared_table()                    // no locks; entries carry a check
  run_parallel(threads, (t) => search(problem.root, cache, t))
  return cache.get(problem.root)
}
fn search(node, cache, t) {
  let known = cache.get(node)
  if known != null { return known }
  let r = node.value
  for c in order_for_thread(node.children, t) { r = max(r, search(c, cache, t)) }
  cache.set(node, r)
  return r
}
```

## stockfish-129 — Step through all subsets of a mask with one subtraction

### Generic form
Before:
```text
fn subsets(mask) {
  let out = []
  for n in 0..(1 << popcount(mask)) {
    let s = 0
    let left = mask
    let k = n
    while left != 0 {                          // spreads the bits of n over the mask
      if (k & 1) == 1 { s = s | (1 << lowest_bit(left)) }
      left = left & (left - 1)
      k = k >> 1
    }
    out.push(s)
  }
  return out
}
```
After:
```text
fn subsets(mask) {
  let out = []
  let s = 0
  loop {
    out.push(s)
    s = low64(s - mask) & mask                 // the borrow runs through the gaps
    if s == 0 { return out }
  }
}
```
