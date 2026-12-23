# Before/after examples for vectorscan cards (41 cards)

Each `## <card id>` section holds one or more examples. A "Generic form" example is language-neutral pseudocode of the technique; the others are real changes, cut down to the lines that show the technique and distilled from the cited commits, not verbatim. Fetch one card's examples with:
awk '/^## vectorscan-NNN /{p=1;print;next} /^## /{p=0} p' vectorscan.md

## vectorscan-001 — Search for many strings at once with one table per distance and a few buckets

### Generic form
Before:
```text
fn scan(text, n, patterns, on_match) {
  for end in 1..=n {
    for p in patterns {                    // work per byte grows with the number of patterns
      if ends_with(text, end, p) { on_match(end, p) }
    }
  }
}
```
After:
```text
// table[d][c]: bit b is 0 if some pattern of bucket b has byte c at distance d from its last
// byte, or has no byte there. ends_with also tests that the pattern fits before "end".
fn scan(text, n, table, buckets, on_match) {
  let s0 = 0, s1 = 0                       // "cannot end here" bits for the next two positions
  for i in 0..n {
    let c = text[i]
    let hits = ~(s0 | table[0][c]) & 255   // 8 buckets decided at once
    s0 = s1 | table[1][c]
    s1 = table[2][c]
    while hits != 0 {
      for p in buckets[lowest_bit(hits)] { if ends_with(text, i + 1, p) { on_match(i + 1, p) } }
      hits &= hits - 1
    }
  }
}
```

## vectorscan-002 — Check candidates with one hash of a masked word

### Generic form
Before:
```text
fn confirm(text, end, patterns, on_match) {
  for p in patterns {                          // compares strings byte by byte, one after another
    if ends_with(text, end, p) { on_match(end, p.id) }
  }
}
```
After:
```text
// Patterns have 1 to 4 bytes and 4 bytes before "end" are readable. first[slot] is 0 when no
// pattern hashes there; entries of one slot lie side by side, "more" is 0 on the last one.
fn confirm(text, end, set, on_match) {
  let key = load32(text, end - 4)
  let slot = multiply32(key & set.common_mask, set.factor) >> set.shift
  let e = set.first[slot]
  if e == 0 { return }                         // most false candidates end here
  loop {
    let entry = set.entries[e]
    if (key & entry.mask) == entry.value { on_match(end, entry.id) }
    if entry.more == 0 { return }
    e += 1
  }
}
```

## vectorscan-003 — Divide items among buckets by expected cost, not by number

### Generic form
Before:
```text
fn split(lengths, n, buckets, cost) {          // equal shares: a short pattern spoils a full bucket
  let cuts = []
  for b in 0..=buckets { cuts.push(floor(b * n / buckets)) }
  return cuts                                  // bucket b holds patterns cuts[b]..cuts[b + 1]
}
```
After:
```text
// Lengths are sorted, longest first. cost(shortest, count) estimates the false candidates of one
// bucket. The cuts differ from equal shares by design; the total cost is never higher.
fn split(lengths, n, buckets, cost) {
  let best = [array(n + 1, infinity)], from = [[]]
  best[0][0] = 0
  for b in 1..=buckets {
    best.push(array(n + 1, infinity)); from.push(array(n + 1, 0))
    for end in 0..=n { for start in 0..=end {
      let c = best[b - 1][start] + (start == end ? 0 : cost(lengths[end - 1], end - start))
      if c < best[b][end] { best[b][end] = c; from[b][end] = start }
    } }
  }
  let cuts = [n]
  for k in 0..buckets { cuts.unshift(from[buckets - k][cuts[0]]) }
  return cuts }
```

## vectorscan-006 — Let the fast stage see only the last few bytes of long keys

### Generic form
Before:
```text
fn scan(text, n, patterns, on_match) {
  for end in 1..=n {
    for p in patterns {                        // the fast matcher must hold patterns of any length
      if ends_with(text, end, p) { on_match(end, p) }
    }
  }
}
```
After:
```text
fn prepare(patterns) {
  for p in patterns {
    let cut = max(0, length(p) - 8), tail = p.slice(cut)
    add(by_tail, tail, { pattern: p, head: p.slice(0, cut) })     // patterns may share a tail
  }
}
fn scan(text, n, on_match) {
  for end in 1..=n {
    for hit in matches_ending_at(by_tail, text, end) {            // tails of at most 8 bytes
      for e in hit.users {
        if ends_with(text, end - length(hit.tail), e.head) { on_match(end, e.pattern) }
      }
    }
  }
}
```

## vectorscan-007 — Store a place in a known pattern in place of the raw history

### Generic form
Before:
```text
fn end_of_block(text, n) {                     // keeps the longest possible unfinished match
  let keep = min(n, longest_pattern - 1)       // may be thousands of bytes for each open stream
  return text.slice(n - keep, n)
}
```
After:
```text
// Returns a place in the long patterns; the bytes that matter can be read back from there.
// The text starts with what the last place stands for. "places" maps the hash of WINDOW bytes to
// the places after such bytes, longest first. Starts shorter than WINDOW need a small raw history.
fn end_of_block(text, n) {
  if n < WINDOW { return null }
  let h = hash_of(text, n - WINDOW, WINDOW)
  if !maybe_has(filter, h) { return null }     // the usual end: a few bit tests, nothing stored
  for place in lookup(places, h) {
    if ends_with(text, n, place.pattern.slice(0, place.count)) { return place }
  }
  return null
}
```

## vectorscan-008 — Let a match report everything that it contains

### Generic form
Before:
```text
fn confirm(hits, text, end, buckets, on_match) {
  while hits != 0 {
    let p = buckets[lowest_bit(hits)]          // one pattern per bucket to keep the model short
    hits &= hits - 1
    if ends_with(text, end, p.bytes) { on_match(p.id) }
  }
}
```
After:
```text
// A family is a longest pattern and patterns that it ends with; each pattern is in one family only.
// family.buckets: their bucket bits. The filter never misses a match. The order of reports may differ.
fn confirm(hits, text, end, buckets, on_match) {
  while hits != 0 {
    let family = buckets[lowest_bit(hits)].family
    hits &= ~family.buckets
    let n = common_ending(text, end, family.longest)    // how many last bytes agree, one comparison
    for q in family.members {
      if length(q.bytes) <= n { on_match(q.id) }         // decided for all of them by the same number
    }
  }
}
```

## vectorscan-010 — Look at every second or fourth place when the patterns are long enough

### Generic form
Before:
```text
fn scan(text, n, by_pair, on_match) {          // by_pair: patterns by their last two bytes
  for end in 2..=n {
    for p in by_pair.get(pair(text, end - 2)) { if ends_with(text, end, p) { on_match(end, p) } }
  }
}
```
After:
```text
// All patterns have 3 or more bytes. Each is filed under its last two bytes (skip 0) and under the
// two bytes that begin one earlier (skip 1), so one of any two neighbouring places finds it.
fn scan(text, n, by_pair, on_match) {
  for end in 2..=n step 2 {                    // half the lookups; reports may change their order
    for e in by_pair.get(pair(text, end - 2)) {
      let last = end + e.skip
      if last <= n && ends_with(text, last, e.pattern) { on_match(last, e.pattern) }
    }
  }
}
```

## vectorscan-011 — Build a special matcher when the set of patterns is small

### Generic form
Before:
```text
fn build(patterns) {
  return general_matcher(patterns)            // hash tables and buckets even for one string
}
```
After:
```text
fn build(patterns) {                          // decided once, before any text is seen
  if length(patterns) == 1 { return pair_search(patterns[0]) }
  let best = general_matcher
  let best_score = 0
  for m in small_set_matchers {               // each knows how many strings and bytes it can take
    if length(patterns) > m.most || shortest(patterns) < m.prefix { continue }
    let s = m.score(patterns)
    if s > best_score { best = m.build; best_score = s }
  }
  return best(patterns)
}
```

## vectorscan-012 — Choose the test for a set by the shape of the set

### Generic form
Before:
```text
fn make_test(set) {
  return table_test(set)                         // the general method for every set
}
```
After:
```text
fn make_test(set) {                              // set: list of byte values without repeats
  if length(set) == 1 { return equal_test(set[0], 0xFF) }
  if length(set) == 2 {                          // two values that differ in one bit, like "a", "A"
    let apart = set[0] ^ set[1]
    if popcount(apart) == 1 { return equal_test(set[0] & ~apart, ~apart & 0xFF) }
  }
  let groups = group_by_nibbles(set)
  if length(groups) <= 8 { return nibble_test(groups) }
  return table_test(set)                         // works always, costs most
}
```

## vectorscan-014 — Replace a chain of states by one block compare

### Generic form
Before:
```text
// A chain: state first + k goes to first + k + 1 on symbols[k] and to other[c] on any other byte c.
fn walk(text, i, n, chain, k) {
  while i < n && k < chain.width {
    let s = chain.rows[k][text[i]]               // one dependent lookup for each byte
    i += 1
    if s != chain.first + k + 1 { return [s, i] }
    k += 1
  }
  return [chain.first + k, i]
}
```
After:
```text
fn walk(text, i, n, chain, k) {
  while i < n && k < chain.width {
    let count = min(16, min(n - i, chain.width - k))
    let same = equal_prefix(text, i, chain.symbols, k, count)        // one vector compare
    i += same
    k += same
    if same < count { return [chain.other[text[i]], i + 1] }         // rows are not stored at all
  }
  return [chain.first + k, i]
}
```

## vectorscan-015 — Advance all active states of a machine with a few shifts

### Generic form
Before:
```text
fn step(active, c, count) {                       // active: list of 0 or 1 for each state
  let next = array(count, 0)
  for s in 0..count {
    if active[s] == 0 { continue }
    for t in successors[s] { if accepts[t].has(c) { next[t] = 1 } }
  }
  return next
}
```
After:
```text
// One bit for each state, numbered so that most edges go a short way up. can_shift[d]: states with
// an edge to state + distance[d]. All other edges belong to "special" states.
fn step(active, c) {
  let next = 0
  for d in 0..length(distance) { next |= (active & can_shift[d]) << distance[d] }
  let rest = active & special
  while rest != 0 {                               // few states have such edges
    next |= targets[lowest_bit(rest)]
    rest &= rest - 1
  }
  return next & reach[c]                          // states that accept byte c
}
```

## vectorscan-016 — Keep one timestamp where only one can matter

### Generic form
Before:
```text
// Does some start lie "least" to "most" bytes back? The text between is known to be in the class.
fn add_start(at) { starts.push(at) }              // grows with the number of starts
fn has_match(now, least, most) {
  for at in starts {
    if now - at >= least && now - at <= most { return true }
  }
  return false
}
```
After:
```text
// Two frequent forms need a single number: no upper limit, or no lower limit.
let kept = null
fn add_start(at, no_upper_limit) {                // starts arrive in rising order
  if no_upper_limit { if kept == null { kept = at } }        // the first one lasts longest
  else { kept = at }                              // least is 0: only the latest one matters
}
fn has_match(now, least, most) {                  // most is infinity, or least is 0
  return kept != null && now - kept >= least && now - kept <= most
}
```

## vectorscan-018 — Let many counters share one scan of the input

### Generic form
Before:
```text
fn run(text, n, counters, on_match) {             // all counters wait for bytes of the same class
  for c in counters {
    for i in 0..n {                               // the same bytes are classified again and again
      if !in_class(text[i]) { break }
      let run = i + 1 + c.before                  // bytes of the class since its start
      if run >= c.least && run <= c.most { on_match(i, c.id) }
    }
  }
}
```
After:
```text
fn run(text, n, counters, on_match) {
  let stop = find_outside(text, 0, n)             // one fast search: first byte not in the class
  for c in counters {
    let from = max(0, c.least - c.before - 1)
    let to = min(stop, c.most - c.before)
    for i in from..to { on_match(i, c.id) }       // the places follow without reading the text
  }
}
```

## vectorscan-019 — Shorten the input from the end before running the machine

### Generic form
Before:
```text
fn scan(text, n) {
  return run_machine(text, n)                     // reads the whole text, reports matches by place
}
```
After:
```text
// last_bytes: every match ends with one of these bytes. shortest: length of the shortest match.
fn scan(text, n) {
  let end = n
  while end > 0 && !last_bytes.has(text[end - 1]) { end -= 1 }        // fast search from the end
  if end < shortest { return [] }                 // no machine, no set-up
  return run_machine(text, end)
}
```

## vectorscan-023 — Prove that a machine is dead by counting bytes

### Generic form
Before:
```text
fn catch_up(text, from, to, m) {
  for i in from..to {
    if m.state == DEAD { return }
    m.state = next(m.state, text[i])
  }
}
```
After:
```text
// It is proven when the machine is built: any "limit" bytes of the class kill it, wherever they are.
fn catch_up(text, from, to, m) {
  let start = max(from, to - 256)
  if count_in_class(text, start, to) >= limit {  // vector compare and popcount, no state needed
    m.state = DEAD
    return
  }
  for i in from..to {
    if m.state == DEAD { return }
    m.state = next(m.state, text[i])
  }
}
```

## vectorscan-031 — Combine a run-time set with a mask made at build time

### Generic form
Before:
```text
fn finish(active, words, machines) {
  for w in 0..words {
    let x = active[w]
    while x != 0 {
      let m = w * 32 + lowest_bit(x)
      x &= x - 1
      if machines[m].acts_at_end { end_of(m) }   // loads a record for each active machine
    }
  }
}
```
After:
```text
// plan: the words that hold machines which act at the end, with a mask, built once.
fn finish(active, plan) {
  for p in plan {                                // usually short, empty if no machine cares
    let x = active[p.word] & p.mask
    while x != 0 {
      end_of(p.word * 32 + lowest_bit(x))
      x &= x - 1
    }
  }
}
```

## vectorscan-032 — When a group splits, renumber the smaller part

### Generic form
Before:
```text
fn split(groups, group_of, g, marked) {          // marked: set of members
  let hit = groups[g].filter(marked_member), rest = groups[g].filter(unmarked_member)
  if length(hit) == 0 || length(rest) == 0 { return -1 }
  groups[g] = rest
  groups.push(hit)
  for m in hit { group_of[m] = length(groups) - 1 }          // may be nearly the whole group
  return length(groups) - 1
}
```
After:
```text
fn split(groups, group_of, g, marked) {          // numbers of the parts differ by design
  let hit = groups[g].filter(marked_member), rest = groups[g].filter(unmarked_member)
  if length(hit) == 0 || length(rest) == 0 { return -1 }
  let small = length(hit) < length(rest) ? hit : rest
  groups[g] = length(hit) < length(rest) ? rest : hit        // the larger part keeps its number
  groups.push(small)
  for m in small { group_of[m] = length(groups) - 1 }        // each member moves log2(n) times at most
  return length(groups) - 1
}
```

## vectorscan-034 — Hash a cheap property when an exact test follows

### Generic form
Before:
```text
fn group_equal(nodes) {
  let groups = map_of_lists()
  for v in nodes {
    groups.add(hash_all(v.kind, all_reports(v.graph)), v)    // walks and collects a whole graph
  }
  return split_by_full_compare(groups)
}
```
After:
```text
fn group_equal(nodes) {
  let groups = map_of_lists()
  for v in nodes {
    let g = v.graph                              // equal graphs list their nodes in the same order
    groups.add(hash_all(v.kind, g.node_count, first_of(g.nodes, 4)), v)    // the size and a few parts
  }
  return split_by_full_compare(groups)           // the exact test is there anyway
}
```

## vectorscan-037 — Remove what is not wanted before copying, not while copying

### Generic form
Before:
```text
fn redirect(graph, region, copies) {             // edges into the region will lead to every copy
  for to in copies {
    for v in region {
      for u in graph.into(v) {
        if region.has(u) { continue }            // asked for each edge, again for each copy
        graph.add(u, to)
      }
    }
  }
  for v in region { graph.drop(v) }
}
```
After:
```text
fn redirect(graph, region, copies) {             // no copy lies in the region
  let border = []
  for v in region {
    for u in graph.into(v) { if !region.has(u) { border.push(u) } }    // each edge is asked once
  }
  for to in copies { for u in border { graph.add(u, to) } }            // no test, no walk of the region
  for v in region { graph.drop(v) }
}
```

## vectorscan-039 — Send many-to-many edges through one shared node

### Generic form
Before:
```text
fn wire_optional(sources, copies, target) {      // up to "copies" optional steps, then target
  let edges = []
  for s in sources { for k in 0..copies { edges.push([s, k]) } }     // sources times copies
  for k in 1..copies { edges.push([k - 1, k]) }
  for s in sources { edges.push([s, target]) }
  edges.push([copies - 1, target])
  return edges
}
```
After:
```text
fn wire_optional(sources, copies, target) {      // copies >= 1; the copies are equal to each other
  let edges = []
  for s in sources { edges.push([s, 0]) }        // each source has two edges: step 0 or none at all
  for s in sources { edges.push([s, target]) }
  for k in 2..copies { edges.push([0, k]) }      // only the first copy may jump ahead
  for k in 1..copies { edges.push([k - 1, k]) }
  if copies > 1 { edges.push([0, target]) }
  edges.push([copies - 1, target])
  return edges
}
```

## vectorscan-040 — Build a machine for many strings from a prefix tree

### Generic form
Before:
```text
fn build(strings) {
  let all = machine_for(strings[0])              // one machine for each string ...
  for k in 1..length(strings) { all = product(all, machine_for(strings[k])) }     // ... and products
  return all
}
```
After:
```text
fn build(strings) {
  let nodes = trie_of(strings), queue = [0]      // node: { next: list by class, reports, back }
  for v in queue {                               // in order of depth; the queue grows meanwhile
    let node = nodes[v], back = nodes[node.back]
    if v != 0 { node.reports.push(...back.reports) }
    for c in 0..classes {
      let to = node.next[c]
      if to == null { node.next[c] = v == 0 ? 0 : back.next[c]; continue }
      nodes[to].back = v == 0 ? 0 : back.next[c] // longest proper suffix that is in the trie
      queue.push(to)
    }
  }
  return nodes
}
```

## vectorscan-042 — Remove paths that are too long for the limit

### Generic form
Before:
```text
fn build_small(graph, limit) {                   // used only for texts of at most "limit" bytes
  return make_table(graph)                       // also holds paths that need more bytes
}
```
After:
```text
fn build_small(graph, limit) {
  let from_start = distances(graph.edges, graph.start)       // least bytes to reach a node
  let to_end = distances(reversed(graph.edges), graph.end)   // least bytes from it to a match
  let kept = graph.edges.filter(fits_in_limit)
  return make_table({ edges: kept, start: graph.start, end: graph.end })
  fn fits_in_limit(e) {
    return from_start[e.from] + 1 + to_end[e.to] <= limit
  }
}
```

## vectorscan-045 — Test "is anybody waiting for this" before checking a candidate

### Generic form
Before:
```text
fn on_candidates(hits, text, end, buckets, rules) {
  while hits != 0 {
    let p = buckets[lowest_bit(hits)]
    hits &= hits - 1
    if ends_with(text, end, p) {               // full check first ...
      if rules.wants(p) { rules.fire(end, p) } // ... and then nobody is waiting for it
    }
  }
}
```
After:
```text
// p.groups: the rules that use p, one bit each. rules.live() has a bit for each rule that waits.
fn on_candidates(hits, text, end, buckets, rules) {
  let live = rules.live()
  while hits != 0 {
    let p = buckets[lowest_bit(hits)]
    hits &= hits - 1
    if (p.groups & live) == 0 { continue }     // one test, before any text is read
    if ends_with(text, end, p) {
      rules.fire(end, p)
      live = rules.live()                      // a match may switch groups on or off
    }
  }
}
```

## vectorscan-047 — Pack and unpack only the counters that are in use

### Generic form
Before:
```text
fn save(active, counters, out) {
  for k in 0..length(counters) { out[k] = pack(counters[k]) }        // also for states that are off
}
fn load(active, packed) {
  let counters = []
  for k in 0..length(packed) { counters.push(unpack(packed[k])) }
  return counters
}
```
After:
```text
fn save(active, counters, out) {                  // bit k of active: counter k is in use
  let rest = active & has_counter
  while rest != 0 {                               // often nothing at all
    let k = lowest_bit(rest)
    out[k] = pack(counters[k])
    rest &= rest - 1
  }
}
fn load(active, packed) {                         // entries that are off stay undefined, nobody reads
  let counters = [], rest = active & has_counter
  while rest != 0 { let k = lowest_bit(rest); counters[k] = unpack(packed[k]); rest &= rest - 1 }
  return counters
}
```

## vectorscan-051 — Switch off candidates whose answer is already given

### Generic form
Before:
```text
fn on_candidate(c, place) {
  if !confirm(c, place) { return }               // still done for rules that have fired already
  if done[c.rule] == 1 { return }                // each rule reports once in a scan
  done[c.rule] = 1
  report(c.rule, place)
}
```
After:
```text
// live starts with a bit for each group; left[g] starts with the number of rules in group g.
fn on_candidate(c, place) {
  if (live & (1 << c.group)) == 0 { return }     // one test in front of all the work
  if !confirm(c, place) { return }
  if done[c.rule] == 1 { return }
  done[c.rule] = 1
  report(c.rule, place)
  left[c.group] -= 1
  if left[c.group] == 0 { live &= ~(1 << c.group) }          // at 0 the scan itself can stop
}
```

## vectorscan-056 — Clear a large set by clearing one word

### Generic form
Before:
```text
fn clear(set) { fill(set.leaf, 0, 32, 0) }       // every word, for every scan
fn add(set, i) { set.leaf[floor(i / 32)] |= 1 << (i % 32) }
fn remove(set, i) { set.leaf[floor(i / 32)] &= ~(1 << (i % 32)) }
fn has(set, i) { return ((set.leaf[floor(i / 32)] >> (i % 32)) & 1) == 1 }
```
After:
```text
// A root bit says "this leaf word is valid", not "it holds a member". 32 leaf words, one root word.
fn clear(set) { set.root = 0 }
fn add(set, i) {
  let w = floor(i / 32), bit = 1 << (i % 32)
  if (set.root & (1 << w)) == 0 {
    set.root |= 1 << w
    set.leaf[w] = bit                            // first use: overwrite whatever was there
  } else { set.leaf[w] |= bit }
}
fn remove(set, i) { if valid(set, i) { set.leaf[floor(i / 32)] &= ~(1 << (i % 32)) } }  // root stays
fn has(set, i) { return valid(set, i) && ((set.leaf[floor(i / 32)] >> (i % 32)) & 1) == 1 }
fn valid(set, i) { return (set.root & (1 << floor(i / 32))) != 0 }
```

## vectorscan-065 — Test membership in any set of bytes with small tables

### Generic form
Before:
```text
fn is_member(member, c) {
  return member[c] == 1                          // 256 entries do not fit a register lookup
}
```
After:
```text
fn prepare(member) {                             // the low half picks a byte of 8 flags
  let lower = array(16, 0), upper = array(16, 0)
  for c in 0..256 {
    let bit = member[c] << ((c >> 4) & 7)
    if c < 128 { lower[c & 15] |= bit } else { upper[c & 15] |= bit }
  }
  return [lower, upper]
}
fn is_member(tables, c) {                        // for 16 or more bytes at once, any set of bytes
  let flags = c < 128 ? tables[0][c & 15] : tables[1][c & 15]    // two lookups and an OR
  let wanted = 1 << ((c >> 4) & 7)                               // the third lookup, or a shift
  return (flags & wanted) != 0
}
```

## vectorscan-070 — Let bytes outside the buffer pass a word test

### Generic form
Before:
```text
fn fits(text, n, at, want, care) {               // 4 bytes from "at"; bytes behind n come later
  for k in 0..4 {
    if at + k < 0 { return false }
    if at + k >= n { continue }                  // not known yet
    if (text[at + k] & care[k]) != want[k] { return false }
  }
  return true
}
```
After:
```text
fn fits(text, n, at, want, care) {               // want and care as 32-bit words
  if at < 0 { return false }
  if at >= n { return true }
  let known = 0xFFFFFFFF, data = 0
  if at + 4 <= n { data = load32(text, at) }     // the common case costs one load
  else {
    let cut = 8 * (at + 4 - n)                   // bits of the word that lie behind the end: 8, 16 or 24
    if n >= 4 { data = load32(text, n - 4) >> cut }      // the last 4 bytes, moved down; zeros come in
    else { data = load_some(text, at, n - at) }  // very short text: byte by byte, the rest is 0
    known = known >> cut
  }
  return (((data & care) ^ want) & known) == 0   // unknown bytes cannot fail the test
}
```

## vectorscan-077 — Handle the busy states in registers and the rest in a table

### Generic form
Before:
```text
fn run(text, n, s) {
  for i in 0..n { s = table[s * 256 + text[i]] }  // same cost in the few states that see most bytes
  return s
}
```
After:
```text
// States 0 to hot - 1 (15 at most) are the busy ones. hot_columns gives "hot" for a step that
// leaves them, and "hot" stays "hot".
fn run(text, n, s) {
  let i = 0
  while i < n {
    if s < hot {
      let from = s, k = s
      while i < n && k < hot { from = k; k = hot_columns[text[i]][k]; i += 1 }     // shuffles
      s = k < hot ? k : table[from * 256 + text[i - 1]]      // the leaving step, from the table
    } else {
      s = table[s * 256 + text[i]]; i += 1
    }
  }
  return s
}
```

## vectorscan-080 — Replace a list of compares by one mask and one compare

### Generic form
Before:
```text
fn is_hit(pairs, v) {                            // v: two neighbouring bytes as one 16-bit value
  for p in pairs { if v == p { return true } }   // one comparison for each pair
  return false
}
```
After:
```text
fn prepare(pairs) {                              // pairs: 1 or more values without repeats
  let all_ones = 0xFFFF, any_one = 0
  for p in pairs { all_ones &= p; any_one |= p }
  let free = any_one ^ all_ones                  // bits in which the pairs differ
  if length(pairs) != (1 << popcount(free)) { return null }    // some combination is missing
  return { mask: ~free & 0xFFFF, value: all_ones }
}
fn is_hit(test, v) { return (v & test.mask) == test.value }
```

## vectorscan-081 — Check eight bytes at once, some for equality and some for inequality

### Generic form
Before:
```text
fn check4(data, want, care, differ) {            // lists of 4 bytes; differ[k]: must not be equal
  for k in 0..4 {
    let equal = (data[k] & care[k]) == want[k]
    if equal == differ[k] { return false }       // up to 4 branches
  }
  return true
}
```
After:
```text
// The same as 32-bit words. differ has 0xFF in the bytes that must not be equal.
fn check4(data, want, care, differ) {
  let x = (data & care) ^ want                   // a byte is 0 where the data is as wanted
  if (x & ~differ) != 0 { return false }         // some byte should be equal and is not
  let nonzero = ((x & 0x7F7F7F7F) + 0x7F7F7F7F) | x             // top bit of each byte: not 0
  return (~nonzero & differ & 0x80808080) == 0   // no carry can leave a byte
}
```

## vectorscan-084 — Filter for many strings with 16-entry tables that live in registers

### Generic form
Before:
```text
fn scan(text, n, patterns, on_match) {
  for i in 0..n {
    for p in patterns { if starts_with(text, n, i, p) { on_match(i, p) } }
  }
}
```
After:
```text
// lo[j][v] and hi[j][v]: bit g is set if byte j of a pattern in group g has the low (high) half v.
// Every pattern has two or more bytes.
fn scan(text, n, lo, hi, groups, on_match) {
  for i in 0..n - 1 {                      // 16 or more positions per step: tables sit in registers
    let c = text[i], d = text[i + 1]
    let hits = lo[0][c & 15] & hi[0][c >> 4] & lo[1][d & 15] & hi[1][d >> 4]
    while hits != 0 {                      // rare: check the few patterns of the group
      for p in groups[lowest_bit(hits)] { if starts_with(text, n, i, p) { on_match(i, p) } }
      hits &= hits - 1
    }
  }
}
```

## vectorscan-089 — Do two small lookups in one wide register

### Generic form
Before:
```text
// Bit g of both tables stands for group g of the class. block: 16 bytes.
fn groups_of(block, low_table, high_table) {
  let low = lookup(low_table, low_halves(block))             // 16 lanes
  let high = lookup(high_table, high_halves(block))          // 16 more lanes, one more instruction
  return and_lanes(low, high)
}
```
After:
```text
// both_tables: 32 bytes, the low table and behind it the high table. Built once for each class.
fn groups_of(block, both_tables) {
  let index = join(low_halves(block), high_halves(block))    // 32 lanes
  let found = lookup_in_halves(both_tables, index)           // each half uses its own 16 entries
  return and_lanes(first_half(found), second_half(found))
}
```

## vectorscan-092 — Use the variable form of an instruction, not a switch over constants

### Generic form
Before:
```text
fn shift_lanes(v, count) {                       // a fixed shift wants its count in the code
  if count == 0 { return v }
  if count == 1 { return shift_left_by_1(v) }
  if count == 2 { return shift_left_by_2(v) }
  if count == 3 { return shift_left_by_3(v) }    // and one more line for each count to 31
  return zero_lanes()
}
```
After:
```text
fn shift_lanes(v, count) {
  if known_when_compiled(count) { return shift_left_fixed(v, count) }
  return shift_left_each(v, spread(count))       // count in every lane; 32 or more gives 0
}
```

## vectorscan-093 — Run a small state machine with register shuffles

### Generic form
Before:
```text
fn run(text, n, state) {
  for i in 0..n {
    state = table[state * classes + class_of[text[i]]]      // the address depends on the last load
  }
  return state
}
```
After:
```text
// At most 16 states. columns[c]: 16 bytes, the next state for each state on byte c. Its address
// needs only the text, so the loads run ahead; the state goes through one register lookup.
fn run(text, n, state) {
  let v = array(16, state)
  for i in 0..n {
    let column = columns[text[i]]                 // load, does not wait for the state
    for k in 0..16 { v[k] = column[v[k]] }        // one shuffle instruction
  }
  return v[0]
}
```

## vectorscan-095 — Store a table row as a few differences from another row

### Generic form
Before:
```text
fn next(state, c) {
  return full[state * classes + c]               // a whole row, though most rows are nearly equal
}
```
After:
```text
// States from 0 to plain_count - 1 have a full row. Each of the others names one of them as its
// parent and lists the few classes (8 at most) for which it goes somewhere else.
fn next(state, c) {
  if state < plain_count { return full[state * classes + c] }
  let r = records[state - plain_count]
  let hits = 0
  for k in 0..r.count { if r.symbols[k] == c { hits |= 1 << k } }    // one vector compare
  if hits != 0 { return r.targets[lowest_bit(hits)] }
  return full[r.parent * classes + c]            // a parent never has a parent of its own
}
```

## vectorscan-097 — Store distances with an upper limit, not absolute positions

### Generic form
Before:
```text
fn save(at, now) { return at }                    // absolute place in the stream: 64 bits
fn load(saved, now) { return at_distance(now, now - saved) }
```
After:
```text
// Only distances up to "most" can still match, so all larger ones may look alike. The value is
// at most most + 1 and needs only that many bits.
fn save(at, now) { return min(now - at, most + 1) }
fn load(saved, now) { return at_distance(now, saved) }
```

## vectorscan-100 — Turn initialisation into a list of stores that is made in advance

### Generic form
Before:
```text
fn init(state) {
  fill(state, 0, STATE_BYTES, 0)                 // everything, though most of it is guarded
  for key in initial_keys { set_bit(state, key, 1) }         // one read, change, write for each
}
```
After:
```text
fn make_plan() {                                 // once: the words that a reader may look at first
  let wanted = array(STATE_BYTES, 0), plan = []
  for key in initial_keys { set_bit(wanted, key, 1) }
  for at in 0..STATE_BYTES step 4 {
    if !guarded[at / 4] { plan.push({ at, value: load32(wanted, at) }) }
  }
  return plan
}
fn init(state, plan) {
  for p in plan { store32(state, p.at, p.value) }            // a few plain stores
}
```

## vectorscan-105 — Reuse a table that already exists as part of another one

### Generic form
Before:
```text
fn add_table(blob, table) {
  let at = length(blob)
  blob.push(...table)                            // the same content may be there many times
  return at
}
```
After:
```text
fn add_table(blob, table) {                      // tables are never written after the build
  let known = places.get(key_of(table))
  if known != null { return known }              // the same table was added before
  let at = find_sequence(blob, table)            // or it is a part of what is there, -1 if not
  if at < 0 {
    at = length(blob)
    blob.push(...table)
  }
  places.set(key_of(table), at)
  return at
}
```

## vectorscan-115 — Serialise a sparse structure block by block, valid ones only

### Generic form
Before:
```text
fn compress(set, out) {                          // set.root: which leaf words are valid
  out.push(set.root)
  for w in 0..32 { out.push(set.leaf[w]) }       // also words whose content means nothing
}
```
After:
```text
fn compress(set, out) {
  let root = 0
  for w in 0..32 { if valid(set, w) && set.leaf[w] != 0 { root |= 1 << w } }  // drop empty ones too
  out.push(root)
  for w in 0..32 { if (root & (1 << w)) != 0 { out.push(set.leaf[w]) } }
}
fn expand(source, set) {
  let at = 1
  set.root = source[0]
  for w in 0..32 { if valid(set, w) { set.leaf[w] = source[at]; at += 1 } }
}
fn valid(set, w) { return (set.root & (1 << w)) != 0 }
```

## vectorscan-117 — Pack state by gathering only the bits that can be set

### Generic form
Before:
```text
fn save(words, count, out) {
  for k in 0..count { out.push(words[k]) }       // 32 bits for each word, used or not
}
```
After:
```text
// can_be_set[k]: bits of word k that may be 1 when a block ends. Known from the build.
fn save(words, count, out) {
  let buffer = bit_writer(out)
  for k in 0..count {
    let packed = gather_bits(words[k], can_be_set[k])        // moves the masked bits together
    buffer.put(packed, popcount(can_be_set[k]))
  }
  buffer.flush()
}
fn load(source, count) {
  let words = [], buffer = bit_reader(source)
  for k in 0..count { words.push(spread_bits(buffer.get(popcount(can_be_set[k])), can_be_set[k])) }
  return words
}
```
