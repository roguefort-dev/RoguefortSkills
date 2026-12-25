# Before/after examples for bevy cards (70 cards)

Each `## <card id>` section holds one or more examples. A "Generic form" example is language-neutral pseudocode of the technique; the others are real changes, cut down to the lines that show the technique and distilled from the cited commits, not verbatim. Fetch one card's examples with:
awk '/^## bevy-NNN /{p=1;print;next} /^## /{p=0} p' bevy.md

## bevy-002 — Remove many items starting from the end of the list

### Generic form
Before:
```text
fn destroy_children(parent, destroy) {
  for child in parent.children.slice() {
    let at = parent.children.indexOf(child)
    parent.children.splice(at, 1)      // shifts everything behind it
    destroy(child)
  }
}
```
After:
```text
fn destroy_children(parent, destroy) {
  // differs by design: children are destroyed last to first
  for child in parent.children.slice().reverse() {
    let at = parent.children.lastIndexOf(child)
    parent.children.splice(at, 1)      // nothing behind it
    destroy(child)
  }
}
```

## bevy-004 — Ask a small bit filter before comparing every pair

### Generic form
Before:
```text
fn first_conflict(sets) {
  for i in 0..length(sets) {
    for j in 0..i { if overlaps(sets[i], sets[j]) { return i } }
  }
  return -1
}
```
After:
```text
fn mask(id) { return (1 << ((id * 7) & 31)) | (1 << ((id >> 3) & 31)) }
fn first_conflict(sets) {
  let seen = 0  // bit filter over all ids so far
  for i in 0..length(sets) {
    let bits = 0
    for id in sets[i] { bits |= mask(id) }
    let maybe = false
    for id in sets[i] { if (seen & mask(id)) == mask(id) { maybe = true } }
    for j in 0..(maybe ? i : 0) { if overlaps(sets[i], sets[j]) { return i } }
    seen |= bits
  }
  return -1
}
```

## bevy-005 — Start a conjunctive search from the rarest required key

### Generic form
Before:
```text
fn matching(groups, required) {
  let out = []
  for g in 0..length(groups) {
    if required.every(k => groups[g].has(k)) { out.push(g) }
  }
  return out
}
```
After:
```text
fn matching(groups, required, index) {
  // index: key -> ascending list of groups with that key; required is not empty
  let best = null
  for k in required {
    let candidates = index.get(k) || []
    if best == null || length(candidates) < length(best) { best = candidates }
  }
  let out = []
  for g in best { if required.every(k => groups[g].has(k)) { out.push(g) } }
  return out
}
```

## bevy-007 — Find the topmost changed nodes and update only their subtrees

### Generic form
Before:
```text
fn update(tree, changed) {
  for i in 0..length(tree.parent) {          // parents come before children
    let p = tree.parent[i]
    tree.world[i] = tree.local[i] + (p < 0 ? 0 : tree.world[p])
  }
}
```
After:
```text
fn update(tree, changed) {
  let covered = array(length(tree.parent), null)  // is a changed node at or over this node?
  for c in changed { covered[c] = true }
  let roots = changed.filter(c => !lookup(tree, covered, tree.parent[c]))
  for r in roots { spread(tree, r, tree.parent[r] < 0 ? 0 : tree.world[tree.parent[r]]) }
}
fn lookup(tree, covered, n) {
  if n < 0 { return false }
  if covered[n] == null { covered[n] = lookup(tree, covered, tree.parent[n]) }  // stored on the way
  return covered[n]
}
fn spread(tree, n, base) {
  tree.world[n] = base + tree.local[n]
  for k in tree.children[n] { spread(tree, k, tree.world[n]) }
}
```

## bevy-009 — Bound a deforming object by its parts, not by its points

### Generic form
Before:
```text
fn bounds(points, shift) {
  // points: position, two parts, weight of the first; parts move by shift
  let lo = Infinity, hi = -Infinity
  for p in points {
    let x = (p.w * (p.x + shift[p.a])) + ((1 - p.w) * (p.x + shift[p.b]))
    lo = min(lo, x); hi = max(hi, x)
  }
  return [lo, hi]
}
```
After:
```text
fn prepare(points, parts) {
  let boxes = array(parts, 0).map(() => [Infinity, -Infinity])       // once per asset
  for p in points { for j in [p.a, p.b] {
    boxes[j][0] = min(boxes[j][0], p.x); boxes[j][1] = max(boxes[j][1], p.x)
  } }
  return boxes
}
fn bounds(boxes, shift) {
  // differs by design: may be larger than the exact bounds, never smaller
  let lo = Infinity, hi = -Infinity
  for j in 0..length(boxes) { lo = min(lo, boxes[j][0] + shift[j]); hi = max(hi, boxes[j][1] + shift[j]) }
  return [lo, hi]
}
```

## bevy-017 — Solve the inside range per row when shapes get wider

### Generic form
Before:
```text
fn fill(edges, x0, x1, y0, y1) {
  // edges [a, b, c]: inside where (a * x) + (b * y) + c >= 0 for all; bounds inclusive
  let out = []
  for y in y0..=y1 { for x in x0..=x1 {
    if edges.every(e => (e[0] * x) + (e[1] * y) + e[2] >= 0) { out.push([x, y]) }
  } }
  return out
}
```
After:
```text
fn fill(edges, x0, x1, y0, y1) {
  if x1 - x0 <= 4 { return fill_box(edges, x0, x1, y0, y1) }
  let out = []
  for y in y0..=y1 {
    let lo = x0, hi = x1
    for e in edges {
      let rest = (e[1] * y) + e[2]
      if e[0] > 0 { lo = max(lo, ceil(-rest / e[0])) }
      else if e[0] < 0 { hi = min(hi, floor(rest / -e[0])) }
      else if rest < 0 { hi = lo - 1 }
    }
    for x in lo..=hi { out.push([x, y]) }
  }
  return out
}
```

## bevy-019 — Test a wide hierarchy before single elements

### Generic form
Before:
```text
fn hits(tree, lo, hi) {
  // elements are ranges [min, max]
  let out = []
  for i in 0..length(tree.items) {
    if tree.items[i][0] <= hi && tree.items[i][1] >= lo { out.push(i) }
  }
  return out
}
```
After:
```text
fn hits(tree, lo, hi) {
  let out = [], queue = [tree.root]
  while length(queue) > 0 {
    let node = queue.pop()
    for c in node.children {                         // up to 8, tested together
      if c.min > hi || c.max < lo { continue }
      if c.item != undefined { out.push(c.item) } else { queue.push(c) }
    }
  }
  return out.sort((x, y) => x - y)
}
```

## bevy-020 — End weak work at random and raise the weight of the rest

### Generic form
Before:
```text
fn trace(steps, keep) {
  let sum = 0, weight = 1
  for s in steps { sum += weight * s; weight *= keep }      // each step is expensive
  return sum
}
```
After:
```text
fn trace(steps, keep, random) {
  // differs by design: noisy, but with the same expected value; 0 < keep <= 1
  let sum = 0, weight = 1
  for s in steps {
    sum += weight * s; weight *= keep
    let p = min(1, weight)
    if random() > p { break }
    weight /= p
  }
  return sum
}
```

## bevy-021 — March in coarse steps, then refine the crossing by bisection

### Generic form
Before:
```text
fn find(f, steps) {
  // f > 0 before the surface, f <= 0 behind it; t from 0 to 1
  for i in 1..=steps { if f(i / steps) <= 0 { return i / steps } }
  return null
}
```
After:
```text
fn find(f, coarse, fine) {
  // may miss features thinner than a coarse step
  let lo = 0
  for i in 1..=coarse {
    let hi = i / coarse
    if f(hi) <= 0 {
      for k in 0..fine { let mid = (lo + hi) / 2; if f(mid) <= 0 { hi = mid } else { lo = mid } }
      return hi
    }
    lo = hi
  }
  return null
}
```

## bevy-022 — Resolve a tree bottom-up with a counter per parent

### Generic form
Before:
```text
fn resolve(children) {
  let done = new_map(), left = children.map((c, i) => i)
  while length(left) > 0 {
    let i = left.find(k => children[k].every(c => done.has(c)))
    done.set(i, combine(i, children[i].map(c => done.get(c))))
    left = left.filter(k => k != i)
  }
  return done
}
```
After:
```text
fn resolve(children) {
  // children form a forest: one parent at most, no cycles
  let n = length(children), done = new_map(), parent = array(n, -1), queue = []
  let open = children.map(c => length(c))
  for i in 0..n {
    for c in children[i] { parent[c] = i }
    if open[i] == 0 { queue.push(i) }
  }
  for i in queue {                            // grows while it is read
    done.set(i, combine(i, children[i].map(c => done.get(c))))
    let p = parent[i]
    if p >= 0 { open[p] -= 1; if open[p] == 0 { queue.push(p) } }
  }
  return done
}
```

## bevy-023 — Give each output its own list of the graph nodes it needs

### Generic form
Before:
```text
fn evaluate(graph, target) {
  let value = array(length(graph), 0)
  for i in 0..length(graph) {                          // children before parents
    let n = graph[i]
    if n.source != null { value[i] = n.source.has(target) ? n.source.get(target) : 0 }
    for c in n.children { value[i] += n.weight * value[c] }
  }
  return value[length(graph) - 1]
}
```
After:
```text
fn prepare(graph, target) {                            // once per target and graph change
  let used = graph.map(n => n.source != null && n.source.has(target)), list = []
  for i in 0..length(graph) {
    let children = graph[i].children.filter(c => used[c])
    if used[i] || length(children) > 0 { used[i] = true; list.push([i, children]) }
  }
  return list
}
fn evaluate(graph, target, list, value) {              // value: reused scratch array
  value[length(graph) - 1] = 0
  for [i, children] in list {
    value[i] = graph[i].source != null ? graph[i].source.get(target) : 0
    for c in children { value[i] += graph[i].weight * value[c] } }
  return value[length(graph) - 1]
}
```

## bevy-024 — Find neighbours through a map from shared key to owners

### Generic form
Before:
```text
fn shared_counts(groups) {
  let out = new_map()
  for i in 0..length(groups) { for j in (i + 1)..length(groups) {
    let n = groups[i].filter(k => groups[j].includes(k)).length
    if n > 0 { out.set(i + "," + j, n) }
  } }
  return sorted(out)
}
```
After:
```text
fn shared_counts(groups) {
  // no key twice in one group
  let owners = new_map(), out = new_map()
  for i in 0..length(groups) { for k in groups[i] {
    if !owners.has(k) { owners.set(k, []) }
    owners.get(k).push(i)                              // ascending, i only grows
  } }
  for [k, list] in owners {
    for a in 0..length(list) { for b in (a + 1)..length(list) {
      let pair = list[a] + "," + list[b]
      out.set(pair, (out.get(pair) || 0) + 1)
    } }
  }
  return sorted(out)                                   // map order is not a stable result
}
```

## bevy-025 — Renumber a small subset before running an algorithm on it

### Generic form
Before:
```text
fn degrees(edges, total) {
  let count = array(total, 0)                 // the size of the whole mesh, for each part
  for [a, b] in edges { count[a] += 1; count[b] += 1 }
  let out = []
  for v in 0..total { if count[v] > 0 { out.push([v, count[v]]) } }
  return out
}
```
After:
```text
fn degrees(edges, total) {
  let ids = new_map(), old = []
  let local = v => { if (!ids.has(v)) { ids.set(v, length(old)); old.push(v) } return ids.get(v) }
  let small = edges.map(e => [local(e[0]), local(e[1])])
  let count = array(length(old), 0)
  for [a, b] in small { count[a] += 1; count[b] += 1 }
  return sorted(old.map((v, i) => [v, count[i]]))
}
```

## bevy-026 — Compare the generation first and leave before any other work

### Generic form
Before:
```text
fn update(view, world) {
  let general = is_empty(view.required)       // scans a bit set that grows with the program
  if view.seen == world.generation { return }
  add_new(view, world, general)
  view.seen = world.generation
}
```
After:
```text
fn update(view, world) {
  if view.seen == world.generation { return }  // one compare in the steady state
  let general = is_empty(view.required)
  add_new(view, world, general)
  view.seen = world.generation
}
```

## bevy-027 — Keep the newest change stamp of a block to skip the block

### Generic form
Before:
```text
fn changed_since(blocks, last, f) {
  for block in blocks {
    for i in 0..length(block.stamps) {
      if block.stamps[i] > last { f(block.items[i]) }
    }
  }
}
fn write(block, i, value, now) { block.items[i] = value; block.stamps[i] = now }
```
After:
```text
fn changed_since(blocks, last, f) {
  for block in blocks {
    if block.newest <= last { continue }   // whole block is old
    for i in 0..length(block.stamps) {
      if block.stamps[i] > last { f(block.items[i]) }
    }
  }
}
fn write(block, i, value, now) {
  block.items[i] = value; block.stamps[i] = now
  if block.newest < now { block.newest = now }   // never moves back; use atomic max with threads
}
```

## bevy-030 — Separate a field that always changes from one that rarely does

### Generic form
Before:
```text
fn frame(items, seen) {
  let work = 0
  for x in items {
    x.in_view = is_in_view(x)
    x.changed = true                     // hides whether 'inherited' changed
  }
  for x in items { if x.changed { propagate(x.inherited, seen); work += 1; x.changed = false } }
  return work
}
```
After:
```text
fn frame(items, seen) {
  let work = 0
  for x in items { x.view.in_view = is_in_view(x) }          // a record without readers of 'changed'
  for x in items {
    // set only when the inherited value is written
    if x.inherited_changed { propagate(x.inherited, seen); work += 1; x.inherited_changed = false }
  }
  return work
}
```

## bevy-031 — Copy a value to its history only if the history is older

### Generic form
Before:
```text
fn keep_previous(items, now) {
  for x in items { x.previous = x.current.slice() }     // 48 bytes for each element
}
```
After:
```text
fn keep_previous(items, now) {
  for x in items {
    if x.changed_at > x.copied_at {
      x.previous = x.current.slice()
      x.copied_at = now
    }
  }
}
```

## bevy-033 — Switch to the full pass when too much has changed

### Generic form
Before:
```text
fn refresh(out, source, changed) {
  for i in changed { out[i] = convert(source[i]) }      // random order, one lookup each
}
```
After:
```text
fn refresh(out, source, changed) {
  let limit = floor(length(source) / 4)
  let seen = 0
  for i in changed { seen += 1; if seen > limit { break } }   // stops early
  if seen > limit {
    for i in 0..length(source) { out[i] = convert(source[i]) }
  } else {
    for i in changed { out[i] = convert(source[i]) }
  }
}
```

## bevy-041 — Pack many small uploads into one buffer with aligned ranges

### Generic form
Before:
```text
fn upload_all(blocks, align) {
  return blocks.map(b => ({ buffer: upload(b), at: 0, size: length(b) }))
}
```
After:
```text
fn upload_all(blocks, align) {
  let all = []
  let ranges = blocks.map(b => {
    while length(all) % align != 0 { all.push(0) }
    let at = length(all)
    for v in b { all.push(v) }
    return { at: at, size: length(b) }
  })
  let buffer = length(all) > 0 ? upload(all) : null
  return ranges.map(r => ({ buffer: buffer, at: r.at, size: r.size }))
}
```

## bevy-044 — Remember where a change of shape leads

### Generic form
Before:
```text
fn after_adding(world, layout, group) {
  let ids = sort_unique(layout.ids.concat(group.ids))   // every time
  return find_or_create(world, ids)
}
```
After:
```text
fn after_adding(world, layout, group) {
  let known = layout.edges.get(group.id)
  if known { return known }
  let ids = sort_unique(layout.ids.concat(group.ids))
  let target = find_or_create(world, ids)
  layout.edges.set(group.id, target)
  return target
}
```

## bevy-045 — Keep a prepared query and add only what is new

### Generic form
Before:
```text
fn run(world, wanted) {
  let matched = []
  for g in 0..length(world.groups) { if world.groups[g].has(wanted) { matched.push(g) } }
  return visit(world, matched)
}
```
After:
```text
fn run(world, wanted, cache) {
  // cache = { seen: 0, matched: [] } lives as long as the world; groups are never removed
  for g in cache.seen..length(world.groups) {
    if world.groups[g].has(wanted) { cache.matched.push(g) }
  }
  cache.seen = length(world.groups)
  return visit(world, cache.matched)
}
```

## bevy-050 — Cache by position in a flat hash table with a check value

### Generic form
Before:
```text
fn value_at(cache, p, cell) {
  return compute(cell_centre(p, cell))                 // for each query
}
```
After:
```text
fn value_at(cache, p, cell) {
  let q = floor(p / cell), check = max(1, hash_b(q)), at = hash_a(q) & (length(cache.check) - 1)
  for step in 0..3 {
    let seen = compare_and_swap(cache.check, at, 0, check)       // returns the old value
    if seen == 0 { cache.value[at] = compute(cell_centre(p, cell)) }
    if seen == 0 || seen == check { cache.life[at] = 30; return cache.value[at] }
    at = hash_a(at) & (length(cache.check) - 1)
  }
  return compute(cell_centre(p, cell))                 // no room: work without the cache
}
fn age(cache, i) {                                     // each entry in each round; frees unused ones
  if cache.life[i] > 0 { cache.life[i] -= 1; if cache.life[i] == 0 { cache.check[i] = 0 } }
}
```

## bevy-051 — Keep the result of each subtree with the input it was computed for

### Generic form
Before:
```text
fn measure(node, width) {
  let height = own_height(node, width)
  for child in node.children { height += measure(child, width - node.indent) }
  return height
}
fn change(node, text) { node.text = text }
```
After:
```text
fn measure(node, width) {
  if node.known && node.for_width == width { return node.height }
  let height = own_height(node, width)
  for child in node.children { height += measure(child, width - node.indent) }
  node.known = true; node.for_width = width; node.height = height
  return height
}
fn change(node, text) {
  node.text = text
  // an unknown ancestor may still have known parents, so go up to the root
  while node != null { node.known = false; node = node.parent }
}
```

## bevy-054 — Index the value directly when it is no larger than the index

### Generic form
Before:
```text
fn get(set, id) {
  if id >= length(set.sparse) { return NONE }
  let at = set.sparse[id]
  if at == NONE { return NONE }
  return set.dense[at]        // second dependent load
}
```
After:
```text
fn get(set, id) {
  // the value is as small as an index, NONE is no valid value
  if id >= length(set.values) { return NONE }
  return set.values[id]
}
```

## bevy-055 — Precompute integrals over the few variables they depend on

### Generic form
Before:
```text
fn light(points, sun) {
  let sum = 0
  for p in points {
    let depth = 0
    for k in 0..64 { depth += density(p + ((k + 0.5) * (1 - p) / 64)) * (1 - p) / 64 }     // to the top
    sum += exp(-depth)
  }
  return sum
}
```
After:
```text
fn make_table(n) {
  return array(n + 1, 0).map((x, i) => exp(-depth_to_top(i / n)))     // the loop over 64 steps
}
fn light(points, table) {
  // approximation: linear interpolation; heights from 0 to 1
  let n = length(table) - 1, sum = 0
  for p in points {
    let i = min(floor(p * n), n - 1), t = (p * n) - i
    sum += (table[i] * (1 - t)) + (table[i + 1] * t)
  }
  return sum
}
```

## bevy-056 — Give each target an id from its path and loop over targets

### Generic form
Before:
```text
fn apply(root, curves, t) {
  for [path, curve] in curves {               // path: names joined by "/"
    let node = root
    for name in path.split("/") {
      node = node && node.children.find(c => c.name == name)
    }
    if node { node.value = curve(t) }
  }
}
```
After:
```text
fn load(node, path, targets) {                // once; sibling names are unique
  for c in node.children {
    let p = path == "" ? c.name : path + "/" + c.name
    targets.push([hash(p), c]); load(c, p, targets)
  }
}
fn apply(targets, curves_by_id, t) {
  parallel for [id, node] in targets {
    let curve = curves_by_id.get(id)
    if curve { node.value = curve(t) }
  }
}
```

## bevy-058 — Test once per block whether the indirection is the identity

### Generic form
Before:
```text
fn visit(group, table, f) {
  for i in 0..length(group.rows) { f(table[group.rows[i]]) }
}
```
After:
```text
fn visit(group, table, f) {
  // group.rows holds distinct rows of table; the order of visits may differ
  if length(group.rows) == length(table) {
    for row in 0..length(table) { f(table[row]) }
    return
  }
  for i in 0..length(group.rows) { f(table[group.rows[i]]) }
}
```

## bevy-061 — Dispatch on the input length and decode fixed-size arrays

### Generic form
Before:
```text
fn parse_colour(text) {
  if length(text) == 3 { text = [...text].map(c => c + c).join("") }
  if length(text) != 6 { return null }
  let out = []
  for i in 0..6 step 2 {
    let v = parse_hex(text.slice(i, i + 2)); if v == null { return null }
    out.push(v)
  }
  return out
}
```
After:
```text
fn parse_colour(text) {
  let n = length(text)
  if n == 3 { return pack(text, 0, 0, 1, 1, 2, 2) }
  if n == 6 { return pack(text, 0, 1, 2, 3, 4, 5) }
  return null
}
fn pack(text, a, b, c, d, e, f) {
  let r = (digit(text, a) * 16) + digit(text, b), g = (digit(text, c) * 16) + digit(text, d)
  let h = (digit(text, e) * 16) + digit(text, f)
  // a bad digit is NaN and spreads through the sum
  return r + g + h >= 0 ? [r, g, h] : null
}
```

## bevy-063 — Hash dense ids with one multiplication that fills the bits the table reads

### Generic form
Before:
```text
fn hash32(id) {
  // the table takes its 7-bit tag from the top of the low 32 bits,
  // which are the top bits of the id: equal for all small ids
  return low32(id * 0x9E3779B900000001n)
}
```
After:
```text
fn hash32(id) {
  // differs by design: bits 25..32 of the result now come from the mixed upper half
  let h = low64(id * 0x9E3779B900000001n)
  return low32(h ^ ((h >> 25n) & 0xFE000000n))
}
```

## bevy-064 — Compare wrapping stamps by age, with a rare sweep that caps the age

### Generic form
Before:
```text
fn is_newer(stamp, last_run, now) {
  // 64-bit stamps: 8 bytes per element, never wrap
  return stamp > last_run
}
```
After:
```text
fn is_newer(stamp, last_run, now) {
  // 32-bit stamps; sweep() runs at least every SWEEP ticks
  let age = u32(now - stamp)
  let since_run = min(u32(now - last_run), MAX_AGE)
  return since_run > age           // changes older than MAX_AGE are forgotten by design
}
fn sweep(stamps, now) {
  for i in 0..length(stamps) {
    if u32(now - stamps[i]) > MAX_AGE { stamps[i] = u32(now - MAX_AGE) }
  }
}
// MAX_AGE = 2^32 - 1 - (2 * SWEEP - 1)
```

## bevy-066 — Offer a version without the transform for identity callers

### Generic form
Before:
```text
fn in_half_space(plane, c, h, m) {
  // m: three columns and a translation
  let reach = 0, s = plane[3]
  for i in 0..3 {
    reach += abs((plane[0] * m[i][0]) + (plane[1] * m[i][1]) + (plane[2] * m[i][2])) * h[i]
    s += plane[i] * ((m[0][i] * c[0]) + (m[1][i] * c[1]) + (m[2][i] * c[2]) + m[3][i])
  }
  return s > reach
}
```
After:
```text
fn in_half_space(plane, c, h) {
  // only for the identity transform
  let reach = 0, s = plane[3]
  for i in 0..3 {
    reach += abs(plane[i]) * h[i]
    s += plane[i] * c[i]
  }
  return s > reach
}
```

## bevy-067 — Transform one corner and add edge vectors for the other seven

### Generic form
Before:
```text
fn corners(m, lo, size) {
  let out = []
  for i in 0..8 {
    let p = [lo[0] + ((i & 1) * size[0]), lo[1] + (((i >> 1) & 1) * size[1]), lo[2] + ((i >> 2) * size[2]), 1]
    out.push(mul(m, p))                         // 16 products each
  }
  return out
}
```
After:
```text
fn corners(m, lo, size) {
  let sx = mul(m, [size[0], 0, 0, 0]), sy = mul(m, [0, size[1], 0, 0]), sz = mul(m, [0, 0, size[2], 0])
  let p0 = mul(m, [lo[0], lo[1], lo[2], 1])
  let p1 = add(p0, sx)
  let p2 = add(p0, sy), p3 = add(p1, sy)
  let p4 = add(p0, sz), p5 = add(p1, sz)
  let p6 = add(p2, sz), p7 = add(p3, sz)
  return [p0, p1, p2, p3, p4, p5, p6, p7]
}
```

## bevy-069 — Invert a rotation by transposing it

### Generic form
Before:
```text
fn inverse(r, t) {
  // r: three rows of a rotation, t: translation
  return general_inverse([[...r[0], t[0]], [...r[1], t[1]], [...r[2], t[2]], [0, 0, 0, 1]])
}
```
After:
```text
fn inverse(r, t) {
  // only for rotations: no scale or shear
  let col = i => [r[0][i], r[1][i], r[2][i]]
  let row = i => { let c = col(i); return [...c, -((c[0] * t[0]) + (c[1] * t[1]) + (c[2] * t[2]))] }
  return [row(0), row(1), row(2), [0, 0, 0, 1]]
}
```

## bevy-070 — Build a basis around a unit vector without roots or branches

### Generic form
Before:
```text
fn basis(z) {
  let helper = abs(z[1]) < 0.99 ? [0, 1, 0] : [1, 0, 0]
  let x = normalize(cross(helper, z))
  return [x, cross(z, x)]
}
```
After:
```text
fn basis(z) {
  // unit vector; differs by design: another, equally valid pair of vectors
  let s = copy_sign(1, z[2])                  // -0 gives -1
  let a = -1 / (s + z[2])
  let b = z[0] * z[1] * a
  return [[1 + (s * z[0] * z[0] * a), s * b, -s * z[0]], [b, s + (z[1] * z[1] * a), -z[1]]]
}
```

## bevy-071 — Replace acos by a short formula when small errors are fine

### Generic form
Before:
```text
fn angle(x) { return acos(x) }
```
After:
```text
fn angle(x) {
  // approximation: error under 0.011 radians for -1 <= x <= 1
  let y = abs(x)
  let r = ((-0.156583 * y) + (PI / 2)) * sqrt(1 - y)
  return x >= 0 ? r : PI - r
}
```

## bevy-079 — Give the caller whole column slices instead of single records

### Generic form
Before:
```text
fn integrate(table, dt, now) {
  for i in 0..table.len {
    let r = { p: table.pos[i], v: table.vel[i] }
    table.pos[i] = r.p + (r.v * dt)
    table.pos_changed[i] = now     // mixed with the arithmetic
  }
}
```
After:
```text
fn integrate(table, dt, now) {
  let pos = table.pos, vel = table.vel
  for i in 0..table.len { pos[i] += vel[i] * dt }
  for i in 0..table.len { table.pos_changed[i] = now }
}
```

## bevy-080 — Reset a column in bulk without per-element change tracking

### Generic form
Before:
```text
fn reset(column, now) {
  for i in 0..length(column.values) {
    column.values[i] = 0
    column.stamps[i] = now
  }
}
```
After:
```text
fn reset(column, now) {
  // differs by design: stamps stay, so readers of stamps must not depend on the reset
  column.values.fill(0)
}
```

## bevy-081 — Move a record straight from its old slot to its new one

### Generic form
Before:
```text
fn move_out(src, row, dst, dst_row, size) {
  // one scratch record is kept per column
  for i in 0..size { scratch[i] = src.bytes[row * size + i] }
  let last = src.len - 1
  for i in 0..size { src.bytes[row * size + i] = src.bytes[last * size + i] }
  src.len = last
  for i in 0..size { dst.bytes[dst_row * size + i] = scratch[i] }
}
```
After:
```text
fn move_out(src, row, dst, dst_row, size) {
  // src and dst are different buffers; row < src.len
  let last = src.len - 1
  for i in 0..size { dst.bytes[dst_row * size + i] = src.bytes[row * size + i] }
  if row != last {
    for i in 0..size { src.bytes[row * size + i] = src.bytes[last * size + i] }
  }
  src.len = last
}
```

## bevy-082 — Store length and capacity once for arrays that grow together

### Generic form
Before:
```text
fn add_row(table, row) {
  for c in 0..length(table.columns) {
    let col = table.columns[c]
    if col.len == col.cap { col.data = grow(col.data, col.cap); col.cap = max(4, 2 * col.cap) }
    col.data[col.len] = row[c]
    col.len += 1
  }
  table.rows += 1
}
```
After:
```text
fn add_row(table, row) {
  if table.rows == table.cap {  // one test for all columns
    for col in table.columns { col.data = grow(col.data, table.cap) }
    table.cap = max(4, 2 * table.cap)
  }
  for c in 0..length(table.columns) { table.columns[c].data[table.rows] = row[c] }
  table.rows += 1
}
```

## bevy-083 — Split metadata that is written alone from metadata that is seldom read

### Generic form
Before:
```text
fn touch_all(stamps, now) {
  // stamps[2 * i] = added, stamps[2 * i + 1] = changed
  for i in 0..(length(stamps) / 2) { stamps[(2 * i) + 1] = now }
}
fn changed_at(stamps, i) { return stamps[(2 * i) + 1] }
```
After:
```text
fn touch_all(stamps, now) {
  // added and changed are separate arrays
  let changed = stamps.changed
  for i in 0..length(changed) { changed[i] = now }
}
fn changed_at(stamps, i) { return stamps.changed[i] }
```

## bevy-084 — Keep the final address in the first table you must read anyway

### Generic form
Before:
```text
fn read(world, id) {
  let loc = world.locations[id]            // 1st load
  let group = world.groups[loc.group]      // 2nd load
  let row = group.rows[loc.index]          // 3rd load
  return world.tables[group.table][row]    // 4th load
}
```
After:
```text
fn read(world, id) {
  // table and row are written here whenever a record moves
  let loc = world.locations[id]            // 1st load
  return world.tables[loc.table][loc.row]  // 2nd load
}
```

## bevy-090 — Write results into one list per class of consumer

### Generic form
Before:
```text
fn consume(visible, kinds) {
  let out = []
  for k in 0..kinds {
    out.push(visible.filter(e => e.kind == k).map(e => e.id))    // every consumer reads everything
  }
  return out
}
```
After:
```text
fn consume(visible, kinds) {
  let out = array(kinds, 0).map(() => [])
  for e in visible { out[e.kind].push(e.id) }
  return out
}
```

## bevy-091 — Keep "was true last time" as a bit in the element

### Generic form
Before:
```text
fn round(state, visible) {
  let now = new_set(visible)
  let left = []
  for id in state.previous { if !now.has(id) { left.push(id) } }
  state.previous = now
  return left.sort((x, y) => x - y)
}
```
After:
```text
fn round(state, visible) {
  // bit 0: visible now, bit 1: visible in the last round
  let bits = state.bits
  for i in 0..length(bits) { bits[i] = (bits[i] & 1) << 1 }
  for id in visible { bits[id] |= 1 }
  let left = []
  for i in 0..length(bits) { if bits[i] == 2 { left.push(i) } }
  return left
}
```

## bevy-093 — Do not store parts of a matrix that are always the same

### Generic form
Before:
```text
fn store(m) {
  return m.flat()                         // 4 rows of 4 numbers
}
fn transform(s, p) {
  let row = r => s.slice(4 * r, (4 * r) + 4)
  return [0, 1, 2].map(row).map(v => (v[0] * p[0]) + (v[1] * p[1]) + (v[2] * p[2]) + v[3])
}
```
After:
```text
fn store(m) {
  // only for matrices whose last row is 0 0 0 1
  return [...m[0], ...m[1], ...m[2]]      // 12 numbers
}
fn transform(s, p) {
  let row = r => s.slice(4 * r, (4 * r) + 4)
  return [0, 1, 2].map(row).map(v => (v[0] * p[0]) + (v[1] * p[1]) + (v[2] * p[2]) + v[3])
}
```

## bevy-098 — Store unit vectors as two small numbers with the octahedral map

### Generic form
Before:
```text
fn encode(n) { return [n[0], n[1], n[2]] }        // 3 floats
fn decode(e) { return e }
```
After:
```text
fn encode(n) {
  // lossy; unit vector to two 16-bit numbers
  let s = abs(n[0]) + abs(n[1]) + abs(n[2]), x = n[0] / s, y = n[1] / s
  let sx = x >= 0 ? 1 : -1, sy = y >= 0 ? 1 : -1
  if n[2] < 0 { let t = (1 - abs(y)) * sx; y = (1 - abs(x)) * sy; x = t }    // fold the lower half
  return [floor((((x * 0.5) + 0.5) * 65535) + 0.5), floor((((y * 0.5) + 0.5) * 65535) + 0.5)]
}
fn decode(e) {
  let x = ((e[0] / 65535) * 2) - 1, y = ((e[1] / 65535) * 2) - 1
  let z = 1 - abs(x) - abs(y), t = max(-z, 0)
  return normalize([x + (x >= 0 ? -t : t), y + (y >= 0 ? -t : t), z])
}
```

## bevy-099 — Pack three non-negative values with a common exponent

### Generic form
Before:
```text
fn pack(c) { return [c[0], c[1], c[2]] }           // 3 floats
fn unpack(p) { return p }
```
After:
```text
fn pack(c) {
  // lossy; values from 0 to 65408
  let v = c.map(x => min(max(x, 0), 65408)), top = max(v[0], v[1], v[2])
  let e = max(-16, floor_log2(top)) + 16                       // floor_log2(0) = -Infinity
  if floor((top / pow2(e - 24)) + 0.5) == 512 { e += 1 }       // rounding overflowed
  let m = v.map(x => floor((x / pow2(e - 24)) + 0.5))
  return ((e << 27) | (m[2] << 18) | (m[1] << 9) | m[0]) >>> 0
}
fn unpack(p) {
  let s = pow2((p >>> 27) - 24)
  return [(p & 511) * s, ((p >>> 9) & 511) * s, ((p >>> 18) & 511) * s]
}
```

## bevy-100 — Merge equal records and refer to them by index

### Generic form
Before:
```text
fn build(records) {
  let index = records.map((r, i) => i)        // every record is stored
  return [records, index]
}
```
After:
```text
fn build(records) {
  let seen = new_map(), unique = [], index = []
  for r in records {
    let key = bytes_of(r)                     // compare all bytes, not only the hash
    if !seen.has(key) { seen.set(key, length(unique)); unique.push(r) }
    index.push(seen.get(key))
  }
  return [unique, index]
}
```

## bevy-102 — Keep messages for two rounds by swapping two buffers

### Generic form
Before:
```text
fn update(q) {
  let keep = []
  for m in q.items { if m.round >= q.round { keep.push(m) } }  // copies and allocates
  q.items = keep
  q.round += 1
}
fn send(q, value) { q.items.push({ value: value, round: q.round }) }
fn all(q) { return q.items.map(m => m.value) }
```
After:
```text
fn update(q) {
  let oldest = q.a
  q.a = q.b
  q.b = oldest
  q.b.length = 0                  // the capacity stays
}
fn send(q, value) { q.b.push(value) }
fn all(q) { return q.a.concat(q.b) }
```

## bevy-104 — Place many objects in a few large buffers

### Generic form
Before:
```text
fn draw(meshes) {
  let switches = 0, out = []
  for m in meshes {
    switches += 1                             // each mesh owns a buffer
    out.push(read(m.buffer, 0, m.size))
  }
  return [out, switches]
}
```
After:
```text
fn draw(meshes) {
  let switches = 0, out = [], bound = null
  for m in meshes {
    if m.slab != bound { switches += 1; bound = m.slab }
    out.push(read(bound, m.at, m.size))
  }
  return [out, switches]
}
```

## bevy-105 — Hand out offsets from the full range and grow only the storage

### Generic form
Before:
```text
fn insert(slab, data) {
  if slab.used + length(data) > length(slab.store) {
    let old = slab.objects
    slab.store = array((2 * length(slab.store)) + length(data), 0); slab.used = 0; slab.objects = []
    for o in old { insert(slab, o.data) }             // places everything again, offsets may move
  }
  slab.objects.push({ at: slab.used, data: data })
  for v in data { slab.store[slab.used] = v; slab.used += 1 }
}
```
After:
```text
fn insert(slab, data) {
  // slab.allocator covers the maximum size and prefers low offsets
  let at = slab.allocator.allocate(length(data))
  if at == null { return null }                        // the caller tries another slab
  if at + length(data) > length(slab.store) {
    let bigger = array(max(2 * length(slab.store), at + length(data)), 0)
    for i in 0..length(slab.store) { bigger[i] = slab.store[i] }
    slab.store = bigger
  }
  for i in 0..length(data) { slab.store[at + i] = data[i] }
  return at
}
```

## bevy-107 — Bind a tiny placeholder while a feature is unused

### Generic form
Before:
```text
fn shadow_map(lights, size) {
  return allocate(size, size, max(1, lights))
}
```
After:
```text
fn shadow_map(lights, size) {
  // differs by design: 1 x 1 without lights; the program must not sample it then
  let s = lights == 0 ? 1 : size
  return allocate(s, s, max(1, lights))
}
```

## bevy-110 — Share one list as a stack between all levels of a recursion

### Generic form
Before:
```text
fn visit(node, out) {
  out.push(node.id)
  let sorted = []
  for child in node.children { sorted.push(child) }
  sorted.sort((a, b) => a.z - b.z)
  for child in sorted { visit(child, out) }
}
```
After:
```text
fn visit(node, out, stack) {
  out.push(node.id)
  let start = length(stack)
  for child in node.children { stack.push(child) }
  let end = length(stack)
  sort_range(stack, start, end)               // stable, by z
  // read by index: deeper calls append and may move the storage
  for i in start..end { visit(stack[i], out, stack) }
  stack.length = start
}
```

## bevy-113 — Let nested constructors write into the memory of the outer object

### Generic form
Before:
```text
fn build(type, next) {
  let box = allocate(type.size)
  if type.fields == null { box[0] = next(); return box }
  for f in type.fields {
    let part = build(f.type, next)                      // own allocation
    for i in 0..f.type.size { box[f.offset + i] = part[i] }
  }
  return box
}
```
After:
```text
fn build(type, next) {
  let box = allocate(type.size)
  build_into(box, 0, type, next)
  return box
}
fn build_into(memory, at, type, next) {
  if type.fields == null { memory[at] = next(); return }
  for f in type.fields { build_into(memory, at + f.offset, f.type, next) }
}
```

## bevy-115 — Let the worker that finishes a job run the scheduler

### Generic form
Before:
```text
fn finish(s, job) {
  s.done.push(job)
  wake(s.coordinator)          // the next job waits for this thread
}
fn coordinator_loop(s) {
  while length(s.done) > 0 { start_ready_jobs(s, s.done.shift()) }
}
```
After:
```text
fn finish(s, job) {
  s.done.push(job)
  loop {
    if !try_lock(s) { return }  // the holder will look at the queue again
    while length(s.done) > 0 { start_ready_jobs(s, s.done.shift()) }
    unlock(s)
    if length(s.done) == 0 { return }  // must be checked after the unlock
  }
}
```

## bevy-120 — Share inner tree nodes through a queue and sweep the leaves flat

### Generic form
Before:
```text
fn propagate(tree) {
  parallel for r in tree.roots { visit(tree, r, 0) }      // one large tree keeps one worker busy
}
fn visit(tree, n, base) {
  tree.world[n] = base + tree.local[n]
  for k in tree.children[n] { visit(tree, k, tree.world[n]) }
}
```
After:
```text
fn propagate(tree) {
  let queue = tree.roots.slice()
  for r in tree.roots { tree.world[r] = tree.local[r] }
  while length(queue) > 0 {                               // run by several workers
    let n = queue.pop()
    for k in tree.children[n] {
      if length(tree.children[k]) > 0 { tree.world[k] = tree.world[n] + tree.local[k]; queue.push(k) }
    }
  }
  parallel for i in 0..length(tree.parent) {              // leaves, in storage order
    let p = tree.parent[i]
    if p >= 0 && length(tree.children[i]) == 0 { tree.world[i] = tree.world[p] + tree.local[i] }
  }
}
```

## bevy-124 — Read shared state once before the loop

### Generic form
Before:
```text
fn draw_all(world, items) {
  let out = []
  for x in items {
    check(world)
    let now = fetch_add(world.clock, 1)          // atomic, for each item
    out.push(draw(x, now))
  }
  return out
}
```
After:
```text
fn draw_all(world, items) {
  check(world)
  let now = load(world.clock)                    // once; nothing here needs distinct values
  let out = []
  for x in items { out.push(draw(x, now)) }
  return out
}
```

## bevy-127 — Work out job conflicts once and test one bit set at run time

### Generic form
Before:
```text
fn can_start(jobs, running, j) {
  for r in running {
    for w in jobs[j].writes { if jobs[r].reads.has(w) || jobs[r].writes.has(w) { return false } }
    for x in jobs[j].reads { if jobs[r].writes.has(x) { return false } }
  }
  return true
}
```
After:
```text
fn build(jobs) {
  let bits = array(length(jobs), 0)          // up to 32 jobs here
  for j in 0..length(jobs) {
    for r in 0..length(jobs) {
      let w = [...jobs[j].writes].some(x => jobs[r].reads.has(x) || jobs[r].writes.has(x))
      let x = [...jobs[j].reads].some(x => jobs[r].writes.has(x))
      if r != j && (w || x) { bits[j] |= 1 << r }
    }
  }
  return bits
}
fn can_start(bits, running_bits, j) { return (bits[j] & running_bits) == 0 }
```

## bevy-128 — Merge barriers that have the same depth in the job graph

### Generic form
Before:
```text
fn run(jobs) {
  let first = true
  for j in jobs {                  // one chain listed after another
    if !first { barrier() }        // nearly every neighbour depends on the one before
    dispatch(j); first = false
  }
}
```
After:
```text
fn run(jobs) {                     // jobs are in topological order
  let depth = array(length(jobs), 0), levels = []
  for j in jobs {
    for d in j.after {             // also write after read and write after write
      depth[j.id] = max(depth[j.id], depth[d] + (jobs[d].needs_barrier ? 1 : 0))
    }
    while length(levels) <= depth[j.id] { levels.push([]) }
    levels[depth[j.id]].push(j)    // keeps the order inside a level
  }
  for k in 0..length(levels) {
    if k > 0 { barrier() }         // one for all edges between two levels
    for j in levels[k] { dispatch(j) }
  }
}
// 256 jobs of 4 KB in 8 chains: 31 barriers instead of 255
```

## bevy-130 — Check for your own result before you help with other work

### Generic form
Before:
```text
fn wait(pool, group) {
  loop {
    let task = pool.queue.shift()     // may be long and unrelated
    if task { task() }
    if group.left == 0 { return }
  }
}
```
After:
```text
fn wait(pool, group) {
  loop {
    if group.left == 0 { return }
    let task = pool.queue.shift()
    if task { task() }
  }
}
```

## bevy-135 — Compile in the background and skip users until it is ready

### Generic form
Before:
```text
fn get(cache, key) {
  if !cache.has(key) { cache.set(key, compile(key)) }        // blocks the frame
  return cache.get(key)
}
```
After:
```text
fn get(cache, key) {
  // differs by design: null while the task runs, the caller skips this item
  if !cache.has(key) { cache.set(key, { task: spawn(() => compile(key)) }) }
  let e = cache.get(key)
  if e.value == undefined && e.task.done() { e.value = e.task.result() }
  return e.value ?? null
}
```

## bevy-139 — Carry a mode flag per item instead of switching state

### Generic form
Before:
```text
fn batches(quads) {
  let out = 0, bound = null, open = false
  for q in quads {
    let tex = q.texture ?? "white"
    if !open || tex != bound { out += 1; bound = tex; open = true }
  }
  return out
}
```
After:
```text
fn batches(quads) {
  let out = 0, bound = null, open = false
  for q in quads {
    q.textured = q.texture != null                // read by the shader
    if !open || (q.textured && bound != null && q.texture != bound) { out += 1; bound = null; open = true }
    if q.textured { bound = q.texture }
  }
  return out
}
```

## bevy-141 — Upload only changed elements and scatter them on the device

### Generic form
Before:
```text
fn sync(device, host, dirty) {
  device.data = host.slice()              // transfers everything
  return length(host)
}
```
After:
```text
fn sync(device, host, dirty) {
  let index = [], packed = []
  for i in dirty { index.push(i); packed.push(host[i]) }
  parallel for k in 0..length(index) { device.data[index[k]] = packed[k] }   // on the device
  return 2 * length(index)                // transferred numbers
}
```

## bevy-144 — Draw what was visible last time first, then test the rest against it

### Generic form
Before:
```text
fn frame(objects, state) {
  let depth = new_depth()
  let drawn = 0
  for o in objects { draw(depth, o); drawn += 1 }     // hidden ones as well
  return [depth, drawn]
}
```
After:
```text
fn frame(objects, state) {
  let depth = new_depth(), rest = [], drawn = 0
  for o in objects {
    if hidden(state.last, o) { rest.push(o) } else { draw(depth, o); drawn += 1 }
  }
  let early = pyramid(depth)                          // a snapshot of the first part
  for o in rest { if !hidden(early, o) { draw(depth, o); drawn += 1 } }
  state.last = pyramid(depth)
  return [depth, drawn]
}
```

## bevy-145 — Count the work groups while filling the queue

### Generic form
Before:
```text
fn fill(items) {
  let queue = []
  for x in items { queue.push(x) }
  return [queue, ceil(length(queue) / 64)]        // needs a step after the last push
}
```
After:
```text
fn fill(items) {
  let queue = array(length(items), null), count = { value: 0 }, groups = { value: 0 }
  parallel for x in items {
    let at = fetch_add(count, 1)
    queue[at] = x
    if at % 64 == 0 { fetch_add(groups, 1) }      // this one opens a new group
  }
  return [queue, groups.value]
}
```

## bevy-147 — Compute a prefix sum in blocks: local scan, block scan, fan out

### Generic form
Before:
```text
fn offsets(counts) {
  let out = array(length(counts), 0), sum = 0
  for i in 0..length(counts) { out[i] = sum; sum += counts[i] }
  return out
}
```
After:
```text
fn offsets(counts) {
  let n = length(counts), blocks = ceil(n / B), totals = array(blocks, 0), out = array(n, 0)
  parallel for b in 0..blocks {                          // only add up, write no output yet
    let sum = 0
    for i in (b * B)..min((b + 1) * B, n) { sum += counts[i] }
    totals[b] = sum
  }
  let before = scan(totals)                              // before[b] = sum of totals[0..b]
  parallel for b in 0..blocks {                          // each output is written once
    let sum = before[b]
    for i in (b * B)..min((b + 1) * B, n) { out[i] = sum; sum += counts[i] }
  }
  return out
}
```

## bevy-149 — Resolve depth and identity with a single atomic maximum

### Generic form
Before:
```text
fn plot(pixels, at, depth, id) {
  lock(at)
  let p = pixels[at]
  if depth > p.depth || (depth == p.depth && id > p.id) { pixels[at] = { depth: depth, id: id } }
  unlock(at)
}
```
After:
```text
fn plot(pixels, at, depth, id) {
  // larger depth is nearer; depth is a non-negative 32-bit integer or the bits of a float >= 0
  atomic_max(pixels, at, (BigInt(depth) << 32n) | BigInt(id))
}
```

## bevy-153 — Draw random samples once into tiles and let neighbours share a tile

### Generic form
Before:
```text
fn pick(block, pixel, lights, count) {
  let out = []
  for k in 0..count { out.push(load(lights, random(length(lights)))) }     // all over memory
  return out
}
```
After:
```text
fn prepare(lights, tiles, size) {
  // once per frame; records are copied, not referenced
  return array(tiles * size, 0).map(() => load(lights, random(length(lights))))
}
fn pick(block, pixel, store, tiles, size, count) {
  // differs by design: pixels of a block share candidates
  let tile = random_for(block, tiles), out = []
  for k in 0..count { out.push(store[(tile * size) + random(size)]) }
  return out
}
```

## bevy-158 — Read slow system statistics on a background task

### Generic form
Before:
```text
fn tick(m) {
  m.value = read_system()          // blocks for a long time
  return m.value
}
```
After:
```text
fn tick(m, now) {
  // differs by design: the value may be older
  if m.task && m.task.done { m.value = m.task.result; m.task = null }
  if !m.task && now >= m.next {
    m.task = spawn(read_system)
    m.next = now + INTERVAL
  }
  return m.value
}
```

## bevy-162 — Age the allocator before a benchmark

### Generic form
Before:
```text
fn setup(count) {
  return new_pool()                           // slots come as 0, 1, 2, ...
}
```
After:
```text
fn setup(count) {
  let pool = new_pool(), ids = []
  for i in 0..count { ids.push(pool.alloc()) }
  shuffle(ids, SEED)                          // fixed seed: runs stay comparable
  for id in ids { pool.free(id) }
  return pool                                 // empty again, but with a mixed free list
}
```

## bevy-163 — Measure at powers of ten instead of many close sizes

### Generic form
Before:
```text
fn sizes(limit) {
  let out = []
  for n in (limit / 10)..=limit step (limit / 10) { out.push(n) }      // ten sizes, close together
  return out
}
```
After:
```text
fn sizes(limit) {
  // a different set of sizes by design: limit / 100, limit / 10, limit
  let out = []
  let n = max(1, floor(limit / 100))
  while n <= limit { out.push(n); n *= 10 }
  return out
}
```
