# Before/after examples for lucene cards (50 cards)

Each `## <card id>` section holds one or more examples. A "Generic form" example is language-neutral pseudocode of the technique; the others are real changes, cut down to the lines that show the technique and distilled from the cited commits, not verbatim. Fetch one card's examples with:
awk '/^## lucene-NNN /{p=1;print;next} /^## /{p=0} p' lucene.md

## lucene-001 — Find the best bit width with a histogram of widths and not with the largest values

### Generic form
Before:
```text
fn choose_width(values) { // smallest width that leaves at most LIMIT exceptions
  let largest = [] // kept sorted, LIMIT + 1 entries
  for v in values {
    largest.push(v)
    largest.sort((x, y) => y - x)
    if largest.length > LIMIT + 1 { largest.pop() }
  }
  return bits_needed(largest[LIMIT])
}
```
After:
```text
fn choose_width(values) { // values.length > LIMIT
  let count = array(33, 0)
  for v in values { count[bits_needed(v)] += 1 }
  let width = 32, exceptions = 0
  while width > 0 && exceptions + count[width] <= LIMIT {
    exceptions += count[width] // these values would not fit a smaller width
    width -= 1
  }
  return width
}
```

## lucene-008 — Start with all rows and remove the misses when most rows match

### Generic form
Before:
```text
fn matching(tree, low, high, rows) {
  let set = empty_set(rows)
  visit(tree, v => v >= low && v <= high, id => set.add(id))
  return set
}
```
After:
```text
fn matching(tree, low, high, rows) { // every row must have exactly one value
  let inside = v => v >= low && v <= high
  if tree.length == rows && estimate(tree, inside) > rows / 2 {
    let set = full_set(rows)
    visit(tree, v => !inside(v), id => set.delete(id))
    return set
  }
  let set = empty_set(rows)
  visit(tree, inside, id => set.add(id))
  return set
}
```

## lucene-010 — Tighten inherited bounds with an exact pass every few levels

### Generic form
Before:
```text
fn build(points, box, level) {
  if points.length <= LEAF { return [{ box: box, points: points }] }
  let axis = widest(box), parts = split(points, axis)
  let boxes = cut(box, axis, parts.at) // loose in the other axes
  return [...build(parts.low, boxes[0], level + 1), ...build(parts.high, boxes[1], level + 1)]
}
```
After:
```text
fn build(points, box, level) {
  if points.length <= LEAF { return [{ box: box, points: points }] }
  if level % 4 == 3 { box = bounds_of(points) } // a pass over the points
  let axis = widest(box), parts = split(points, axis)
  let boxes = cut(box, axis, parts.at)
  return [...build(parts.low, boxes[0], level + 1), ...build(parts.high, boxes[1], level + 1)]
}
```

## lucene-018 — After a mismatch, compute the smallest key that could match and jump to it

### Generic form
Before:
```text
fn matches(keys, dfa) { // keys sorted; reads all of them
  return keys.filter(key => dfa.accepts(key))
}
```
After:
```text
fn matches(keys, dfa) { // dfa.step(state, letter): -1 is dead; LETTERS sorted
  let out = [], i = 0
  while i < keys.length {
    let key = keys[i], states = [0]
    for c in key {
      let s = dfa.step(states[states.length - 1], c)
      if s < 0 { break } else { states.push(s) } }
    let good = states.length - 1 // characters that stay alive
    if good == key.length { if dfa.accept[states[good]] { out.push(key) }; i += 1; continue }
    let target = null
    for k in 0..good + 1 { // next string that leaves the dead branch, deepest first
      let at = good - k, c = LETTERS.find(x => x > key[at] && dfa.step(states[at], x) >= 0)
      if c != null { target = key.slice(0, at) + c; break } }
    i = target == null ? keys.length : seek(keys, target, i + 1) }
  return out }
```

## lucene-019 — Translate the pattern into bytes once and match the encoded text directly

### Generic form
Before:
```text
fn matches(pattern, bytes) { // pattern: one [low, high] per position
  let chars = decode_utf8(bytes) // for every candidate
  if chars.length != pattern.length { return false }
  return pattern.every((r, i) => chars[i] >= r[0] && chars[i] <= r[1])
}
```
After:
```text
fn to_bytes(low, high) { // characters below 2048: sequences of byte ranges
  let out = []
  if low < 128 { out.push([[low, min(high, 127)]]) }
  for lead in (max(low, 128) >> 6)..=(high >> 6) { // empty if high < 128
    if high < 128 { break }
    let first = max(low, 128, lead << 6) & 63, last = min(high, (lead << 6) | 63) & 63
    out.push([[192 | lead, 192 | lead], [128 | first, 128 | last]]) }
  return out }
fn matches(compiled, bytes) { // compiled = pattern.map(r => to_bytes(r[0], r[1]))
  let at = 0
  for forms in compiled { // the first byte decides which form can fit
    let f = forms.find(s => s.every((r, k) => bytes[at + k] >= r[0] && bytes[at + k] <= r[1]))
    if f == null { return false }
    at += f.length }
  return at == bytes.length }
```

## lucene-020 — Turn a bounded edit distance into an automaton and remember its steps

### Generic form
Before:
```text
fn within(word, other, limit) { // the full table for each pair
  let row = array(word.length + 1, 0).map((_, i) => i)
  for c in other {
    let next = [row[0] + 1]
    for i in 1..word.length + 1 {
      next.push(min(row[i] + 1, next[i - 1] + 1, row[i - 1] + (word[i - 1] == c ? 0 : 1)))
    }
    row = next
  }
  return row[word.length] <= limit
}
```
After:
```text
fn within(word, other, limit, steps) { // steps: a Map kept for this word and limit
  let state = array(word.length + 1, 0).map((_, i) => min(i, limit + 1)).join()
  for c in other { // letters that are not in the word are all alike
    let key = state + "|" + (word.includes(c) ? c : "")
    if !steps.has(key) {
      let row = state.split(",").map(Number), next = [min(row[0] + 1, limit + 1)]
      for i in 1..word.length + 1 {
        let d = row[i - 1] + (word[i - 1] == c ? 0 : 1)
        next.push(min(row[i] + 1, next[i - 1] + 1, d, limit + 1))
      }
      steps.set(key, min(...next) > limit ? "" : next.join()) }
    state = steps.get(key)
    if state == "" { return false } } // no way back
  return Number(state.split(",")[word.length]) <= limit }
```

## lucene-023 — Start a merged index from the largest existing one and insert only the rest

### Generic form
Before:
```text
fn merge(parts) { // parts: { items, index }
  let index = new_index()
  for part in parts { for item in part.items { index.insert(item) } }
  return index
}
```
After:
```text
fn merge(parts) { // at least one part
  let first = parts[0]
  for part in parts { if part.items.length > first.items.length { first = part } }
  let index = first.index.copy(rename) // new numbers, same links
  for part in parts {
    if part == first { continue }
    for item in part.items { index.insert(item) }
  }
  return index
}
```

## lucene-024 — Insert a small covering set first and place the other nodes next to it

### Generic form
Before:
```text
fn join(big, small) {
  for v in 0..small.size {
    let found = big.search(small.item(v), [big.entry]) // from far away
    big.add(small.item(v), found)
  }
}
```
After:
```text
fn join(big, small, cover) { // cover: nodes, each other node has a neighbour in it
  let place = new Map()
  for v in cover {
    let found = big.search(small.item(v), [big.entry])
    place.set(v, big.add(small.item(v), found))
  }
  for v in 0..small.size {
    if place.has(v) { continue }
    let starts = small.links(v).filter(u => place.has(u)).map(u => place.get(u))
    let found = big.search(small.item(v), starts) // close to the goal
    place.set(v, big.add(small.item(v), found))
  }
}
```

## lucene-025 — Ask each part for its likely share of the results, then go on where it was too little

### Generic form
Before:
```text
fn best(parts, k) {
  let all = []
  for part in parts { all.push(...part.top(k)) }
  return all.sort((x, y) => y - x).slice(0, k)
}
```
After:
```text
fn best(parts, k) { // part.top(n): its n best, sorted
  let total = parts.map(p => p.size).reduce((x, y) => x + y, 0)
  let found = parts.map(p => {
    let mean = k * p.size / total
    let margin = MARGIN * sqrt(mean * (1 - p.size / total))
    return p.top(max(1, min(k, floor(mean + margin))))
  })
  let limit = found.flat().sort((x, y) => y - x)[k - 1] ?? -INFINITY
  for i in 0..parts.length { // all its answers are good: it may have more
    let last = found[i][found[i].length - 1]
    if found[i].length > 0 && last >= limit { found[i] = parts[i].top(k) }
  }
  return found.flat().sort((x, y) => y - x).slice(0, k)
}
```

## lucene-026 — With a filter, score only allowed nodes and step over the others to their neighbours

### Generic form
Before:
```text
fn expand(graph, node, allowed, seen, limit) { // scores all, keeps the allowed
  let out = []
  for n in graph[node] {
    if seen.has(n) { continue }
    seen.add(n)
    let s = score(n)
    out.push([n, s, allowed.has(n)])
  }
  return out
}
```
After:
```text
fn expand(graph, node, allowed, seen, limit) {
  let chosen = [], blocked = []
  for n in graph[node] {
    if seen.has(n) { continue }
    seen.add(n)
    if allowed.has(n) { chosen.push(n) } else { blocked.push(n) }
  }
  for b in blocked { // neighbours of the neighbours
    for n in graph[b] {
      if chosen.length >= limit { break }
      if !seen.has(n) { seen.add(n); if allowed.has(n) { chosen.push(n) } }
    }
  }
  return chosen.map(n => [n, score(n), true]) }
```

## lucene-027 — Give an approximate search a budget and change to the exact scan when it is spent

### Generic form
Before:
```text
fn search(graph, allowed, k) {
  return graph.walk(allowed, k, INFINITY).top // may visit nearly everything
}
```
After:
```text
fn search(graph, allowed, k) { // allowed: a set with a known size
  if allowed.size <= k { return scan(allowed, k) }
  let result = graph.walk(allowed, k, allowed.size)
  if result.complete { return result.top }
  return scan(allowed, k)
}
```

## lucene-028 — Start a search from results that another method has already found

### Generic form
Before:
```text
fn search(graph, query) { return graph.walk(query, [graph.entry]) }
```
After:
```text
fn search(graph, query, hints) { // hints may be empty or poor
  let starts = hints.filter(n => graph.has(n))
  if starts.length == 0 { starts = [graph.entry] }
  return graph.walk(query, starts)
}
```

## lucene-029 — Store per block the few inputs that could give the best score

### Generic form
Before:
```text
fn block_best(block, formula) { // reads every entry
  let best = 0
  for e in block { best = max(best, formula(e.freq, e.length)) }
  return best
}
```
After:
```text
fn pairs_to_store(block) { // not beaten: no pair has freq >= and length <=
  let sorted = block.slice().sort((x, y) => x.length - y.length || y.freq - x.freq)
  let keep = [], top = 0
  for e in sorted { // the shortest first; a longer one needs a higher freq
    if e.freq > top { keep.push({ freq: e.freq, length: e.length }); top = e.freq }
  }
  return keep
}
fn block_best(pairs, formula) { // formula: rises with freq, falls with length
  let best = 0
  for e in pairs { best = max(best, formula(e.freq, e.length)) }
  return best
}
```

## lucene-030 — Skip all candidates whose best possible sum cannot reach the list of the best

### Generic form
Before:
```text
fn best(terms, k) { // term: { doc, max, next(target), score() }
  let top = new_top(k)
  loop {
    let doc = min(...terms.map(t => t.doc))
    if doc == END { return top.list() }
    let sum = 0
    for t in terms { if t.doc == doc { sum += t.score(); t.next(doc + 1) } }
    top.offer(doc, sum)
  }
}
```
After:
```text
fn best(terms, k) { // scores > 0
  let top = new_top(k)
  loop {
    terms.sort((x, y) => x.doc - y.doc)
    let i = 0, reach = terms[0].max // the best sum for documents up to terms[i].doc
    while i + 1 < terms.length && reach <= top.bar() { i += 1; reach += terms[i].max }
    let doc = terms[i].doc
    if doc == END || reach <= top.bar() { return top.list() }
    if terms[0].doc < doc { // no document before this one can qualify
      for t in terms { if t.doc < doc { t.next(doc) } }
      continue
    }
    let sum = 0
    for t in terms { if t.doc == doc { sum += t.score(); t.next(doc + 1) } }
    top.offer(doc, sum) } }
```

## lucene-031 — Let only the strong terms produce candidates and look up the weak ones

### Generic form
Before:
```text
fn best(terms, docs, k) {
  let top = new_top(k)
  for doc in 0..docs {
    let sum = 0
    for t in terms { sum += t.score(doc) } // 0 if the term is absent
    if sum > 0 { top.offer(doc, sum) }
  }
  return top.list()
}
```
After:
```text
fn best(terms, docs, k) { // t.max: the highest score of the term
  let top = new_top(k), order = terms.slice().sort((x, y) => x.max - y.max)
  let reach = [0]
  for t in order { reach.push(reach[reach.length - 1] + t.max) } // sums of maxima
  for doc in 0..docs {
    let strong = 0 // terms before this index can not qualify alone
    while strong < order.length && reach[strong + 1] <= top.bar() { strong += 1 }
    let sum = 0
    for i in strong..order.length { sum += order[i].score(doc) }
    if sum == 0 { continue }
    let i = strong - 1
    while i >= 0 && sum + reach[i + 1] > top.bar() { sum += order[i].score(doc); i -= 1 }
    if i < 0 { top.offer(doc, sum) }
  }
  return top.list() }
```

## lucene-036 — Ask how far the current run of matches goes and take it in one step

### Generic form
Before:
```text
fn without(limit, excluded, visit_range) {
  let doc = 0
  while doc < limit {
    let next = min(excluded.next_at(doc), limit)
    if next > doc { visit_range(doc, next) }
    doc = next + 1 // passes over one excluded id
  }
}
```
After:
```text
fn without(limit, excluded, visit_range) {
  let doc = 0
  while doc < limit {
    let next = min(excluded.next_at(doc), limit)
    if next > doc { visit_range(doc, next) }
    doc = next < limit ? excluded.run_end(next) : limit // over the whole run
  }
}
```

## lucene-038 — Treat an optional part as required once the rest alone cannot reach the bar

### Generic form
Before:
```text
fn best(required, optional, k) { // Maps from id to score; sorted ids
  let top = new_top(k)
  for doc in required.ids {
    top.offer(doc, required.score(doc) + optional.score(doc)) // 0 if absent
  }
  return top.list()
}
```
After:
```text
fn best(required, optional, k) {
  let top = new_top(k), doc = required.next(0)
  while doc != END {
    if required.max <= top.bar() { // alone it is not enough any more
      let other = optional.next(doc)
      if other != doc { doc = other == END ? END : required.next(other); continue }
    }
    top.offer(doc, required.score(doc) + optional.score(doc))
    doc = required.next(doc + 1)
  }
  return top.list()
}
```

## lucene-041 — Merge the short lists into a bit set and keep the few long ones as they are

### Generic form
Before:
```text
fn union(lists, limit) { // pours everything into one set
  let set = new_set(limit)
  for l in lists { for id in l.read_all() { set.add(id) } }
  return { next: id => set.next(id) }
}
```
After:
```text
fn union(lists, limit) {
  let sorted = lists.slice().sort((x, y) => y.length - x.length)
  let long = sorted.slice(0, 16), set = new_set(limit)
  for l in sorted.slice(16) { for id in l.read_all() { set.add(id) } }
  return {
    next: id => min(set.next(id), ...long.map(l => l.next(id))) // jumps in each
  }
}
```

## lucene-043 — Find a nearly largest entry through the number of leading zeros

### Generic form
Before:
```text
fn take_largest(list) { // looks at all entries
  let best = 0
  for i in 1..list.length { if list[i].weight > list[best].weight { best = i } }
  return list.splice(best, 1)[0]
}
```
After:
```text
fn add(q, entry) { // weight >= 1; q.used is a 64-bit word, bit i = slot i
  let slot = leading_zeros(entry.weight)
  while slot < 64 && bit(q.used, slot) { slot += 1 } // or one bit operation
  if slot < 64 { q.slots[slot] = entry; q.used = set_bit(q.used, slot) }
  else { q.rest.push(entry) }
}
fn take_large(q) {
  if q.used == 0n { return q.rest.pop() }
  let slot = first_set_bit(q.used)
  q.used = clear_bit(q.used, slot)
  return q.slots[slot]
}
```

## lucene-046 — Give similar records neighbouring numbers by repeated halving

### Generic form
Before:
```text
fn order(records) { return records } // numbers in the order of arrival
```
After:
```text
fn order(records) { // records: lists of distinct term numbers
  if records.length < 2 * SMALLEST { return records }
  let half = records.length >> 1
  let left = records.slice(0, half), right = records.slice(half)
  for round in 0..20 {
    let l = count_terms(left), r = count_terms(right)
    left.sort((x, y) => gain(y, l, r) - gain(x, l, r)) // wants to move most
    right.sort((x, y) => gain(y, r, l) - gain(x, r, l))
    let i = 0
    while i < half && gain(left[i], l, r) + gain(right[i], r, l) > 1e-9 {
      let t = left[i]; left[i] = right[i]; right[i] = t; i += 1
    }
  }
  return [...order(left), ...order(right)]
}
```

## lucene-047 — Find the best completions by following the cheapest path first

### Generic form
Before:
```text
fn complete(node, k) { // collects every word below the prefix
  let all = []
  visit(node, word => all.push(word))
  return all.sort((x, y) => x.cost - y.cost).slice(0, k)
}
```
After:
```text
fn complete(node, k) { // node.best: the lowest cost below this node
  let out = [], queue = new_queue() // the smallest cost first
  queue.push({ cost: node.best, node: node })
  while out.length < k && queue.size() > 0 {
    let e = queue.pop()
    if e.word { out.push(e.word); continue }
    if e.node.word { queue.push({ cost: e.node.word.cost, word: e.node.word }) }
    for child in e.node.children { queue.push({ cost: child.best, node: child }) }
  }
  return out
}
```

## lucene-052 — Stop an approximate search when its best list has not improved for a while

### Generic form
Before:
```text
fn search(rounds, k) { // each round: a list of new scores
  let best = []
  for scores in rounds { best = keep_top([...best, ...scores], k) }
  return best
}
```
After:
```text
fn search(rounds, k, patience) {
  let best = [], quiet = 0
  for scores in rounds {
    let before = best
    best = keep_top([...best, ...scores], k)
    let changed = best.filter((v, i) => v != before[i]).length
    if best.length == k && changed <= 0.05 * k { quiet += 1 } else { quiet = 0 }
    if quiet > patience { break }
  }
  return best
}
```

## lucene-053 — Do not build an index for a part so small that a scan costs the same

### Generic form
Before:
```text
fn add(part, item) {
  part.items.push(item)
  part.index.insert(item) // a costly search for each item
}
```
After:
```text
fn add(part, item) {
  part.items.push(item)
  if part.index { part.index.insert(item); return }
  if part.items.length > expected_visits(part.items.length) {
    part.index = new_index() // from now on it pays
    for old in part.items { part.index.insert(old) }
  }
}
fn search(part, query) {
  return part.index ? part.index.search(query) : scan(part.items, query)
}
```

## lucene-063 — Widen the window until the cost of setting it up is spread over enough work

### Generic form
Before:
```text
fn scan(borders, end, work) { // borders: the natural window ends, rising
  let at = 0
  for border in borders {
    let to = min(border, end)
    if to > at { set_up(at, to); work(at, to); at = to }
  }
}
```
After:
```text
fn scan(borders, end, work) { // work returns the number of useful items
  let at = 0, size = 1, windows = 0, items = 0
  for border in borders {
    let to = min(border, end)
    if to < min(end, at + size) { continue } // too small: join with the next one
    set_up(at, to)
    items += work(at, to)
    at = to
    windows += 1
    size = items < windows * TARGET ? min(size * 2, LARGEST) : 1
  }
}
```

## lucene-067 — Remember the bucket of each entry between counting and moving

### Generic form
Before:
```text
fn distribute(ids, k) { // ids point to keys elsewhere in memory
  let count = array(ALPHABET + 2, 0)
  for id in ids { count[bucket(id, k) + 1] += 1 }
  for b in 0..ALPHABET + 1 { count[b + 1] += count[b] } // start of each bucket
  let out = array(ids.length, 0)
  for id in ids { let b = bucket(id, k); out[count[b]] = id; count[b] += 1 }
  return out
}
```
After:
```text
fn distribute(ids, k, spare) { // spare: at least ids.length numbers
  let count = array(ALPHABET + 2, 0)
  for i in 0..ids.length {
    spare[i] = bucket(ids[i], k) // the only visit to the key
    count[spare[i] + 1] += 1
  }
  for b in 0..ALPHABET + 1 { count[b + 1] += count[b] }
  let out = array(ids.length, 0)
  for i in 0..ids.length { out[count[spare[i]]] = ids[i]; count[spare[i]] += 1 }
  return out
}
```

## lucene-077 — Classify the cells of a grid once and test points through a table

### Generic form
Before:
```text
fn count(points, shape) {
  return points.filter(p => shape.contains(p.x, p.y)).length // all edges
}
```
After:
```text
fn count(points, shape, box, cell) { // cell: size; box: whole cells
  let cols = (box.x1 - box.x0) / cell, rows = (box.y1 - box.y0) / cell
  let kind = array(cols * rows, 0)
  for i in 0..kind.length {
    let x = box.x0 + (i % cols) * cell, y = box.y0 + floor(i / cols) * cell
    kind[i] = shape.relate(x, y, x + cell, y + cell) // INSIDE, OUTSIDE, BORDER
  }
  return points.filter(p => {
    if p.x < box.x0 || p.x >= box.x1 || p.y < box.y0 || p.y >= box.y1 { return false }
    let k = kind[floor((p.y - box.y0) / cell) * cols + floor((p.x - box.x0) / cell)]
    return k == BORDER ? shape.contains(p.x, p.y) : k == INSIDE
  }).length
}
```

## lucene-080 — Fill the queue with placeholders so that it is always full

### Generic form
Before:
```text
fn collect(hits, k) { // hits: [id, score], rising ids
  let queue = new_queue() // the smallest score on top
  for hit in hits {
    if queue.size() < k { queue.push(hit) }
    else if hit[1] > queue.top()[1] { queue.replace_top(hit) }
  }
  return queue.drain_best_first()
}
```
After:
```text
fn collect(hits, k) { // k >= 1; real scores are above -INFINITY
  let queue = new_queue()
  for i in 0..k { queue.push([END, -INFINITY]) }
  for hit in hits {
    if hit[1] > queue.top()[1] { queue.replace_top(hit) } // the only test
  }
  return queue.drain_best_first().filter(h => h[0] != END)
}
```

## lucene-086 — Process one list for a whole window before you go to the next list

### Generic form
Before:
```text
fn window(terms, docs) { // for each document, all terms
  let out = []
  for doc in docs {
    let sum = 0
    for t in terms { sum += t.weight * t.freq(doc) }
    out.push(sum)
  }
  return out
}
```
After:
```text
fn window(terms, docs) { // for each term, all documents
  let sums = array(docs.length, 0), freqs = array(docs.length, 0)
  for t in terms {
    t.read_all(docs, freqs) // fills the array in one call
    for i in 0..docs.length { sums[i] += t.weight * freqs[i] } // vectorises
  }
  return sums
}
```

## lucene-090 — Store vectors as small integers and correct the product with one stored sum

### Generic form
Before:
```text
fn product(x, y) {
  let sum = 0
  for i in 0..x.length { sum += x[i] * y[i] } // floats
  return sum
}
```
After:
```text
fn store(x, low, step) { // value is about low + step * code
  let codes = x.map(v => min(127, max(0, floor((v - low) / step + 0.5))))
  let total = codes.reduce((s, c) => s + c, 0)
  return { codes: codes, extra: low * step * total + x.length * low * low / 2 }
}
fn product(a, b, step) {
  let sum = 0
  for i in 0..a.codes.length { sum += a.codes[i] * b.codes[i] } // bytes
  return step * step * sum + a.extra + b.extra
}
```

## lucene-091 — Unpack the query once and leave the stored values packed during the product

### Generic form
Before:
```text
fn product(query, packed) { // unpacks each stored vector first
  let half = packed.length, open = array(2 * half, 0)
  for i in 0..half { open[i] = packed[i] >> 4; open[i + half] = packed[i] & 15 }
  let sum = 0
  for i in 0..open.length { sum += query[i] * open[i] }
  return sum
}
```
After:
```text
fn product(query, packed) { // query: first the high halves, then the low ones
  let half = packed.length, sum = 0
  for i in 0..half {
    sum += query[i] * (packed[i] >> 4) + query[i + half] * (packed[i] & 15)
  }
  return sum
}
```

## lucene-101 — Collect ids in a list first and change to a bit set at a threshold

### Generic form
Before:
```text
fn collect(lists, limit) {
  let set = new_bits(limit) // cleared and scanned in full, even for ten ids
  for ids in lists { for id in ids { set.add(id) } }
  return set.to_sorted()
}
```
After:
```text
fn collect(lists, limit, may_repeat) {
  let found = [], set = null
  for ids in lists {
    if set == null && found.length + ids.length > limit / 128 {
      set = new_bits(limit)
      for id in found { set.add(id) }
    }
    if set == null { found.push(...ids) }
    else { for id in ids { set.add(id) } }
  }
  if set != null { return set.to_sorted() }
  return may_repeat ? unique(radix_sort(found)) : radix_sort(found)
}
```

## lucene-102 — Fill leaves completely so that child positions need no pointers

### Generic form
Before:
```text
fn build(values, from, to) { // values sorted, not empty
  if to - from <= LEAF { return { values: values.slice(from, to) } }
  let mid = (from + to) >> 1
  return { split: values[mid], left: build(values, from, mid), right: build(values, mid, to) }
}
fn find(node, x) { // the values of the leaf that may hold x
  while node.left { node = x < node.split ? node.left : node.right }
  return node.values
}
```
After:
```text
fn build(values) { // splits[k]: first value of leaf k + 1
  let splits = []
  for i in 1..ceil(values.length / LEAF) { splits.push(values[i * LEAF]) }
  return { splits: splits, values: values } // all leaves full but the last
}
fn find(tree, x) {
  let first = 0, count = tree.splits.length + 1 // leaves of this subtree
  while count > 1 {
    let left = left_leaves(count) // a fixed rule: largest power of two below count
    if x < tree.splits[first + left - 1] { count = left }
    else { first += left; count -= left }
  }
  return tree.values.slice(first * LEAF, first * LEAF + LEAF)
}
```

## lucene-104 — Fill a large bit filter first and fold it to the right size afterwards

### Generic form
Before:
```text
fn build(keys, target) { // keeps all keys to learn their number
  let size = 1
  while size * target < keys.length { size = size * 2 }
  let set = array(size, 0)
  for key in keys { set[hash(key) & (size - 1)] = 1 }
  return set
}
```
After:
```text
fn build(stream, large, target) { // large: a power of two
  let set = array(large, 0), count = 0
  for key in stream { set[hash(key) & (large - 1)] = 1; count += 1 }
  let size = 1
  while size < large && size * target < count { size = size * 2 }
  let folded = array(size, 0)
  for i in 0..large { if set[i] == 1 { folded[i & (size - 1)] = 1 } }
  return folded
}
```

## lucene-105 — Group sorted keys into blocks by shared prefix and index only the prefixes

### Generic form
Before:
```text
fn find(index, key) { // index: every key with its value, in memory
  let low = 0, high = index.length - 1
  while low <= high {
    let mid = (low + high) >> 1
    if index[mid][0] == key { return index[mid][1] }
    if index[mid][0] < key { low = mid + 1 } else { high = mid - 1 }
  }
  return null
}
```
After:
```text
fn build(pairs, prefix, index) { // index: Map from prefix to block
  if pairs.length <= MAX { index.set(prefix, rest_of(pairs, prefix)); return }
  let here = pairs.filter(p => p[0] == prefix), groups = new Map()
  for p in pairs {
    let head = p[0].slice(0, prefix.length + 1)
    if head != prefix { groups.set(head, [...(groups.get(head) ?? []), p]) }
  }
  if here.length > 0 { index.set(prefix, rest_of(here, prefix)) }
  for [head, group] in groups { build(group, head, index) } }
fn find(index, key) { // longest prefix that has a block
  let n = key.length
  while n > 0 && !index.has(key.slice(0, n)) { n -= 1 }
  return read_block(index.get(key.slice(0, n)), key.slice(n)) } // null if no such block
```

## lucene-108 — Pad a file so that large arrays start at a page or cache-line border

### Generic form
Before:
```text
fn write_block(file, vectors) {
  let start = file.length
  for v in vectors { file.push(...v) }
  return start
}
```
After:
```text
fn write_block(file, vectors) { // ALIGN: a power of two, such as 64 or 4096
  while (file.length & (ALIGN - 1)) != 0 { file.push(0) }
  let start = file.length // goes into the header
  for v in vectors { file.push(...v) }
  return start
}
```

## lucene-110 — Give each heap node three children to make the heap flatter

### Generic form
Before:
```text
fn sink(heap, i, count) { // two children
  let value = heap[i]
  loop {
    let c = 2 * i + 1
    if c >= count { break }
    if c + 1 < count && heap[c + 1] < heap[c] { c += 1 }
    if heap[c] >= value { break }
    heap[i] = heap[c]; i = c
  }
  heap[i] = value
}
```
After:
```text
fn sink(heap, i, count) { // WAYS children, for example 3
  let value = heap[i]
  loop {
    let first = WAYS * i + 1, best = first
    if first >= count { break }
    for c in first + 1..min(first + WAYS, count) {
      if heap[c] < heap[best] { best = c }
    }
    if heap[best] >= value { break }
    heap[i] = heap[best]; i = best // one move per level
  }
  heap[i] = value
}
```

## lucene-111 — Count in a hash map when hits are few, and in an array when they are many

### Generic form
Before:
```text
fn count(hits, category, categories) {
  let counts = array(categories, 0) // cleared for each query
  for h in hits { counts[category[h]] += 1 }
  let out = []
  for c in 0..categories { if counts[c] > 0 { out.push([c, counts[c]]) } }
  return out
}
```
After:
```text
fn count(hits, category, categories) {
  if hits.length >= category.length / 10 { return count_dense(hits, category, categories) }
  let counts = new Map()
  for h in hits {
    let c = category[h]
    counts.set(c, (counts.get(c) ?? 0) + 1)
  }
  return [...counts].sort((x, y) => x[0] - y[0]) // only used categories
}
```

## lucene-112 — Store children directly before their parent and join by position

### Generic form
Before:
```text
fn parents_of(children, parents) { // a join through keys
  let by_key = new Map()
  for p in parents { by_key.set(p.key, p.row) }
  let found = new Set()
  for c in children { found.add(by_key.get(c.parent_key)) }
  return [...found].sort((x, y) => x - y)
}
```
After:
```text
fn parents_of(child_rows, is_parent) { // sorted rows; the parent ends its block
  let out = [], i = 0
  while i < child_rows.length {
    let p = child_rows[i] + 1
    while !is_parent[p] { p += 1 } // next set bit, 64 rows per step
    out.push(p)
    while i < child_rows.length && child_rows[i] < p { i += 1 } // one family
  }
  return out
}
```

## lucene-114 — Store the few exceptions and not the many normal rows

### Generic form
Before:
```text
fn remove_deleted(matches, live) { // 32 rows per word; one bit per row
  for w in 0..matches.length { matches[w] &= live[w] }
}
```
After:
```text
fn build(deleted, words) { // word number -> bits; only used words
  let sparse = new Map()
  for row in deleted {
    let w = row >> 5
    sparse.set(w, (sparse.get(w) ?? 0) | (1 << (row & 31)))
  }
  return sparse
}
fn remove_deleted(matches, sparse) {
  for [w, bits] in sparse { matches[w] &= ~bits }
}
```

## lucene-116 — Use a plain array during the busy phase and pack it afterwards

### Generic form
Before:
```text
fn flush(old_to_new, rows) {
  let map = pack(old_to_new) // small, but slow to read
  for r in rows { write(map.get(r)) }
  return map
}
```
After:
```text
fn flush(old_to_new, rows) {
  let map = old_to_new // a plain array of integers
  for r in rows { write(map[r]) } // one load per row
  return pack(map) // the form that is kept
}
```

## lucene-128 — Put several small parts into one task and give large parts their own

### Generic form
Before:
```text
fn tasks(parts) { return parts.map(p => [p]) } // one task per part
```
After:
```text
fn tasks(parts) { // MAX_ROWS, MAX_PARTS: limits of one group
  let out = [], group = [], rows = 0
  for p in parts.slice().sort((x, y) => y.rows - x.rows) {
    if p.rows > MAX_ROWS { out.push([p]); continue }
    group.push(p)
    rows += p.rows
    if group.length >= MAX_PARTS || rows > MAX_ROWS {
      out.push(group); group = []; rows = 0
    }
  }
  if group.length > 0 { out.push(group) }
  return out
}
```

## lucene-131 — Merge tiny new parts before readers open them, with a time limit

### Generic form
Before:
```text
fn open_view(store) {
  store.flush()
  return store.parts.slice() // with all tiny parts
}
```
After:
```text
fn open_view(store, limit) {
  store.flush()
  let view = store.parts.slice()
  for m in store.start_merges(p => p.rows < TINY) { // small parts only
    if m.wait_until(limit) { // the limit is common to all
      view = view.filter(p => !m.inputs.includes(p))
      view.push(m.output)
    }
  }
  return view
}
```

## lucene-132 — Put the entry that allows a skip directly in front of the block it describes

### Generic form
Before:
```text
fn first_at_least(list, target) { // skip table stored apart from the blocks
  let b = 0
  while b < list.table.length && list.table[b].last < target { b += 1 }
  if b == list.table.length { return END }
  return scan(list.blocks, list.table[b].start, target)
}
```
After:
```text
fn first_at_least(stream, target) { // [last, size, block...] per block, in groups
  let at = 0
  while at < stream.length { // a group: last id, its size, then its blocks
    if stream[at] < target { at += 2 + stream[at + 1]; continue }
    at += 2
    while stream[at] < target { at += 2 + stream[at + 1] } // the same per block
    return scan(stream, at + 2, target)
  }
  return END
}
```

## lucene-135 — Write merged data once and build the index from the finished file

### Generic form
Before:
```text
fn merge(parts, disk) {
  let temp = disk.create(), out = disk.create()
  for x in parts.flat() { temp.write(x) } // only for the build
  for x in temp.all() { out.write(x) }
  let index = build(i => temp.read(i), temp.length())
  disk.remove(temp)
  return { data: out, index: index }
}
```
After:
```text
fn merge(parts, disk) {
  let out = disk.create()
  for x in parts.flat() { out.write(x) }
  out.close() // finished: from now on it can be read
  let index = build(i => out.read(i), out.length())
  return { data: out, index: index }
}
```

## lucene-137 — Keep small new files in memory until they must be durable

### Generic form
Before:
```text
fn create(fs, name, expected) { return fs.disk.create(name) }
fn sync(fs, names) { for n in names { fs.disk.sync(n) } }
```
After:
```text
fn create(fs, name, expected) {
  let small = expected <= LARGEST && fs.memory.size() <= BUDGET
  return (small ? fs.memory : fs.disk).create(name)
}
fn sync(fs, names) {
  for n in names {
    if fs.memory.has(n) { // reaches the disk only if it lives this long
      fs.disk.write_all(n, fs.memory.read(n))
      fs.memory.remove(n)
    }
    fs.disk.sync(n)
  }
}
```

## lucene-141 — Ask for prefetching less often when the data was in memory each time

### Generic form
Before:
```text
fn prefetch(file, range) {
  file.advise(range) // a system call each time
}
```
After:
```text
fn prefetch(file, range, reader) { // reader.calls is private, file.hits shared
  reader.calls += 1
  if file.hits >= ENOUGH && (reader.calls & 255) != 0 { return }
  if file.is_loaded(range) {
    if file.hits < ENOUGH { file.hits += 1 } // no write once it is enough
    return
  }
  if file.hits != 0 { file.hits = 0 }
  file.advise(range)
}
```

## lucene-142 — Order the sections of a file by size, smallest first

### Generic form
Before:
```text
fn pack(sections) { // in any order, such as that of a hash set
  let at = 0, table = []
  for s in sections { table.push([s.name, at]); at += s.length }
  return table
}
```
After:
```text
fn pack(sections) {
  let at = 0, table = []
  for s in sections.slice().sort((x, y) => x.length - y.length) {
    table.push([s.name, at])
    at += s.length
  }
  return table
}
```

## lucene-145 — Pack a block for its common values and patch the few large ones afterwards

### Generic form
Before:
```text
fn encode(values) { // width of the largest value for all of them
  let width = 0
  for v in values { width = max(width, bits_needed(v)) }
  return { width: width, low: values.slice(), patches: [] }
}
fn decode(block) { return block.low.slice() }
```
After:
```text
fn encode(values) { // 32-bit values; MAX_PATCHES is small, for example 7
  let largest = values.slice().sort((x, y) => y - x)
  let top = bits_needed(largest[0])
  let width = max(bits_needed(largest[MAX_PATCHES]), top - 8, 0) // patch in a byte
  let low = [], patches = []
  for i in 0..values.length { // more values than MAX_PATCHES
    low.push(width == 32 ? values[i] : values[i] % (1 << width))
    if bits_needed(values[i]) > width { patches.push([i, values[i] >>> width]) }
  }
  return { width: width, low: low, patches: patches }
}
fn decode(block) {
  let out = block.low.slice()
  for p in block.patches { out[p[0]] = out[p[0]] | (p[1] << block.width) }
  return out }
```

## lucene-152 — Write numbers with the high bits first where a later step shares prefixes

### Generic form
Before:
```text
fn encode(value) { // low 7 bits first
  let out = []
  while value >= 128 { out.push((value & 127) | 128); value = value >>> 7 }
  out.push(value)
  return out
}
```
After:
```text
fn encode(value) { // high bits first; 0 <= value < 2^31
  let out = [], groups = max(1, ceil(bits_needed(value) / 7))
  for g in 0..groups {
    let shift = 7 * (groups - 1 - g), more = g + 1 < groups ? 128 : 0
    out.push(((value >>> shift) & 127) | more)
  }
  return out
}
fn decode(bytes) {
  let value = 0
  for b in bytes { value = (value << 7) | (b & 127) }
  return value
}
```

## lucene-153 — Pack text with a small alphabet into six bits per character with plain loops

### Generic form
Before:
```text
fn pack(codes) { return codes.slice() } // one byte per character
fn unpack(bytes, n) { return bytes.slice(0, n) }
```
After:
```text
fn pack(codes) { // every code < 64, length n; four codes fill three bytes
  let n = codes.length, k = ceil(n / 4) * 3, third = k / 3, out = codes.slice(0, k)
  for i in k..n { // the last quarter hides in the two free high bits
    let c = codes[i], j = i - k
    out[j] = out[j] | ((c & 3) << 6)
    out[j + third] = out[j + third] | (((c >> 2) & 3) << 6)
    out[j + 2 * third] = out[j + 2 * third] | ((c >> 4) << 6)
  }
  return out }
fn unpack(bytes, n) {
  let k = ceil(n / 4) * 3, third = k / 3, out = bytes.slice(0, n).map(b => b & 63)
  for i in k..n { let j = i - k
    out[i] = (bytes[j] >> 6) | ((bytes[j + third] >> 6) << 2)
      | ((bytes[j + 2 * third] >> 6) << 4) }
  return out }
```
