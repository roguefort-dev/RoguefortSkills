# Before/after examples for git cards (18 cards)

Each `## <card id>` section holds one or more examples. A "Generic form" example is language-neutral pseudocode of the technique; the others are real changes, cut down to the lines that show the technique and distilled from the cited commits, not verbatim. Fetch one card's examples with:
awk '/^## git-NNN /{p=1;print;next} /^## /{p=0} p' git.md

## git-001 — Keep chains of differences short

### Generic form
Before:
```text
fn store(versions) {
  let out = []
  for i in 0..versions.length {
    if i == 0 { out.push({ full: versions[0], depth: 0 }) }
    else { out.push({ diff: versions[i] - versions[i - 1], base: i - 1, depth: i }) }
  }
  return out                                  // a late version needs the whole chain
}
```
After:
```text
fn store(versions, max_depth) {               // max_depth >= 1
  let out = []
  for i in 0..versions.length {
    if i == 0 or out[i - 1].depth == max_depth {
      out.push({ full: versions[i], depth: 0 })      // some more space, bounded reads
    } else {
      let d = out[i - 1].depth + 1
      out.push({ diff: versions[i] - versions[i - 1], base: i - 1, depth: d })
    }
  }
  return out
}
```

## git-002 — Make a choice pay for the depth it uses up

### Generic form
Before:
```text
// c.size: size of the difference against candidate c, c.depth: depth of c
fn choose(candidates, full_size, max_depth) {
  let best = null
  let best_size = full_size / 2
  for c in candidates {
    if c.depth >= max_depth { continue }
    if c.size < best_size {                        // size only
      best = c
      best_size = c.size
    }
  }
  return best
}
```
After:
```text
fn choose(candidates, full_size, max_depth) {
  let best = null
  let best_size = full_size / 2
  let best_used = 0                                // depth of the best base so far
  for c in candidates {
    if c.depth >= max_depth { continue }
    let limit = best_size * (max_depth - c.depth) / (max_depth - best_used)
    if c.size < limit {                            // a deeper base must be smaller
      best = c
      best_size = c.size
      best_used = c.depth
    }
  }
  return best                                      // may differ from size alone
}
```

## git-004 — Extend a match to its real end before splitting it into records

### Generic form
Before:
```text
// max: longest copy that one record can hold
fn copy_ops(src, dst, find, max) {
  let out = []
  let at = 0
  while at < dst.length {
    let from = find(dst, at)                          // a lookup per record
    let n = 0
    if from >= 0 {
      while n < max and same_at(src, from + n, dst, at + n) { n += 1 }   // false at an end
    }
    if n == 0 { out.push([-1, dst[at]]); at += 1 }
    else { out.push([from, n]); at += n }
  }
  return out
}
```
After:
```text
fn copy_ops(src, dst, find, max) {
  let out = []
  let at = 0
  while at < dst.length {
    let from = find(dst, at)
    let n = 0
    if from >= 0 {
      while same_at(src, from + n, dst, at + n) { n += 1 }      // to the real end
    }
    if n == 0 { out.push([-1, dst[at]]); at += 1 }
    for k in 0..n step max { out.push([from + k, min(max, n - k)]) }
    at += n
  }
  return out
}
```

## git-005 — Put likely partners next to each other, then search a small window

### Generic form
Before:
```text
fn best_partner(items, cost) {
  let out = []
  for i in 0..items.length {
    let best = -1
    for j in 0..items.length {                 // all pairs
      if j == i { continue }
      if best < 0 or cost(items[i], items[j]) < cost(items[i], items[best]) { best = j }
    }
    out.push(best)
  }
  return out
}
```
After:
```text
fn best_partner(items, cost, window) {
  let order = sort_by(items.keys_list(), i => items[i].name_key * 65536 - items[i].size)
  let out = array(items.length, -1)
  for p in 0..order.length {                   // size < 65536; larger items come first
    let i = order[p]
    for q in max(0, p - window)..p {
      let j = order[q]
      let best = out[i]
      if best < 0 or cost(items[i], items[j]) < cost(items[i], items[best]) { out[i] = j }
    }
  }
  return out                                   // good partners, not always the best
}
```

## git-018 — Stop a two-sided walk when one side has run dry

### Generic form
Before:
```text
fn meetings(a, b, parents) {              // a parent has a smaller number than its child
  let mark = new_map(); mark.set(a, 1); mark.set(b, (mark.get(b) or 0) | 2)
  let queue = [a]
  if b != a { queue.push(b) }
  let found = []
  while queue.length > 0 {
    let x = take_largest(queue)
    let m = mark.get(x)
    if m == 3 { found.push(x); m = 7 }                // 4: older than a meeting point
    for p in parents[x] {
      if not mark.has(p) { queue.push(p) }
      mark.set(p, (mark.get(p) or 0) | m)
    }
  }
  return found                                        // visited all ancestors
}
```
After:
```text
fn meetings(a, b, parents) {              // a parent has a smaller number than its child
  let mark = new_map(); mark.set(a, 1); mark.set(b, (mark.get(b) or 0) | 2)
  let queue = [a]
  if b != a { queue.push(b) }
  let found = []
  loop {
    let left = kinds(queue, mark)                     // real code keeps running counts
    if left[3] == 0 and (left[1] == 0 or left[2] == 0) { return found }
    let x = take_largest(queue)
    let m = mark.get(x)
    if m == 3 { found.push(x); m = 7 }
    for p in parents[x] {
      if not mark.has(p) { queue.push(p) }
      mark.set(p, (mark.get(p) or 0) | m)
    }
  }
}
```

## git-020 — Store level numbers and use them to cut a search

### Generic form
Before:
```text
fn reaches(from, target, parents) {
  let seen = new_set()
  let stack = [from]
  while stack.length > 0 {
    let x = stack.pop()
    if x == target { return true }
    if seen.has(x) { continue }
    seen.add(x)
    stack.push(...parents[x])                       // down to the root
  }
  return false
}
```
After:
```text
// level[x] = 1 + largest level of the parents, or 1 without parents
fn reaches(from, target, parents, level) {
  let seen = new_set()
  let stack = [from]
  while stack.length > 0 {
    let x = stack.pop()
    if x == target { return true }
    if seen.has(x) or level[x] <= level[target] { continue }     // cannot reach it
    seen.add(x)
    stack.push(...parents[x])
  }
  return false
}
```

## git-024 — Raise the cutoff as targets are found

### Generic form
Before:
```text
fn find_all(from, targets, parents, level) {
  let low = lowest(targets, level)              // fixed for the whole search
  let open = new_set(targets)
  let seen = new_set(); let stack = [from]
  while stack.length > 0 and open.size > 0 {
    let x = stack.pop()
    if seen.has(x) or level[x] < low { continue }
    seen.add(x); open.delete(x)
    stack.push(...parents[x])
  }
  return open.size == 0
}
```
After:
```text
fn find_all(from, targets, parents, level) {
  let order = sort_by(targets, t => level[t])   // lowest first
  let i = 0
  let open = new_set(targets)
  let seen = new_set(); let stack = [from]
  while stack.length > 0 and open.size > 0 {
    while not open.has(order[i]) { i += 1 }     // the lowest one that is missing
    let x = stack.pop()
    if seen.has(x) or level[x] < level[order[i]] { continue }
    seen.add(x); open.delete(x)
    stack.push(...parents[x])
  }
  return open.size == 0
}
```

## git-028 — Derive the count along a chain from the previous node

### Generic form
Before:
```text
fn weights(parents) {                       // parents[i]: numbers smaller than i
  let w = []
  for i in 0..parents.length {
    w.push(count_ancestors(i, parents))     // a walk for each node
  }
  return w
}
```
After:
```text
fn weights(parents) {
  let w = []
  for i in 0..parents.length {
    if parents[i].length == 0 { w.push(1) }
    else if parents[i].length == 1 { w.push(w[parents[i][0]] + 1) }
    else { w.push(count_ancestors(i, parents)) }          // paths may overlap
  }
  return w
}
```

## git-034 — Keep one bitmap per kind to list all items of a kind

### Generic form
Before:
```text
fn list_kind(items, kind) {
  let out = []
  for i in 0..items.length {
    if read_header(items[i]) == kind { out.push(i) }       // reads each header
  }
  return out
}
```
After:
```text
fn list_kind(words, count) {                   // the bitmap of this kind, 32 bits per word
  let out = []
  for w in 0..words.length {
    let bits = words[w]
    while bits != 0 {
      let i = w * 32 + lowest_bit(bits)        // number of trailing zeros
      if i >= count { break }
      out.push(i)
      bits = bits & (bits - 1)                 // clears the lowest set bit
    }
  }
  return out
}
```

## git-036 — Ask the filter for every implied fact

### Generic form
Before:
```text
fn maybe_changed(filter, path) {
  return filter.has(path)                     // one key: false alarms remain
}
```
After:
```text
fn maybe_changed(filter, path) {              // a change below d also marks d
  let end = path.length
  while end > 0 {
    if not filter.has(path.slice(0, end)) { return false }      // deepest first
    end = path.lastIndexOf("/", end - 1)      // -1 when there is no folder left
  }
  return true
}
```

## git-045 — Cut off common ends before an expensive comparison

### Generic form
Before:
```text
fn changed_lines(a, b, diff) {
  return diff(a, b, 0)                      // all lines are hashed and compared
}
```
After:
```text
fn changed_lines(a, b, diff) {
  let n = min(a.length, b.length)
  let head = 0
  while head < n and a[head] == b[head] { head += 1 }
  let tail = 0                              // must not overlap the head
  while tail < n - head and a[a.length - 1 - tail] == b[b.length - 1 - tail] { tail += 1 }
  return diff(a.slice(head, a.length - tail), b.slice(head, b.length - tail), head)
}
```

## git-050 — Sort linked lists with a stack of runs

### Generic form
Before:
```text
fn sort_list(list, less) {                        // merges neighbours in rounds
  let size = 1
  while size < length(list) {                     // walks over the list
    let rest = list; let out = null
    while rest != null {
      let a = take_first(rest, size)              // walks to cut off a run
      let b = take_first(a.rest, size)
      out = append(out, merge(a.run, b.run, less))
      rest = b.rest
    }
    list = out; size = size * 2
  }
  return list
}
```
After:
```text
fn sort_list(list, less) {
  let runs = array(32, null)                      // runs[k]: 2^k sorted items or null
  while list != null {
    let run = list
    list = list.next
    run.next = null
    let k = 0
    while runs[k] != null { run = merge(runs[k], run, less); runs[k] = null; k += 1 }
    runs[k] = run
  }
  let all = null
  for r in runs { if r != null { all = all == null ? r : merge(r, all, less) } }
  return all                                      // stable: the older run is always first
}
```

## git-051 — Start from the smallest set that proves the point

### Generic form
Before:
```text
fn connected(tips, names, parents) {
  let border = new_set(names.map(n => load_node(n).id))      // hundreds of thousands
  return reaches_only(tips, border, parents)
}
```
After:
```text
fn connected(tips, names, parents) {
  let shown = names.filter(n => not n.internal)              // what the sender could see
  let border = new_set(shown.map(n => load_node(n).id))
  return reaches_only(tips, border, parents)     // same answer; walks further if missed
}
```

## git-057 — Walk several sorted trees together

### Generic form
Before:
```text
fn changed_in_all(now, olds) {               // maps from name to hash
  let sets = olds.map(o => diff_names(o, now))         // each can be huge
  let out = sets[0]
  for s in sets { out = out.filter(n => s.includes(n)) }
  return out
}
```
After:
```text
fn changed_in_all(now, olds) {               // olds is not empty; lists sorted by name
  let at = olds.map(o => 0)
  let out = []
  for e in now {
    let same = false
    for k in 0..olds.length {
      while at[k] < olds[k].length and olds[k][at[k]].name < e.name { at[k] += 1 }
      let o = olds[k][at[k]]
      if o != null and o.name == e.name and o.hash == e.hash { same = true }
    }
    if not same { out.push(e.name) }         // the only thing that is stored
  }
  return out
}
```

## git-068 — Produce a topological order step by step

### Generic form
Before:
```text
fn first_in_order(tip, parents, level, count) {
  let kids = count_children(tip, parents)          // walks the entire graph
  let ready = [tip]
  let out = []
  while ready.length > 0 and out.length < count {
    let x = ready.pop()
    out.push(x)
    for p in parents[x] {
      kids.set(p, kids.get(p) - 1)
      if kids.get(p) == 0 { ready.push(p) }
    }
  }
  return out
}
```
After:
```text
fn first_in_order(tip, parents, level, count) {
  let kids = new_map(); kids.set(tip, 0)
  let explore = [tip]                              // nodes whose parents are not counted
  let ready = [tip]
  let out = []
  while ready.length > 0 and out.length < count {
    let x = ready.pop()
    out.push(x)
    for p in parents[x] {
      count_down_to(level[p], explore, kids, parents, level)      // no child is missing
      kids.set(p, kids.get(p) - 1)
      if kids.get(p) == 0 { ready.push(p) }
    }
  }
  return out
}
```

## git-103 — Store the set of reachable items for chosen nodes as a bitmap

### Generic form
Before:
```text
fn missing(want, have, links) {
  let a = walk_all(want, links)              // visits each item, returns a set
  let b = walk_all(have, links)
  let out = []
  for x in sorted_list(a) { if not b.has(x) { out.push(x) } }
  return out
}
```
After:
```text
// maps.get(x): words with 32 bits, bit i is set if item i can be reached from x
fn reach_words(x, links, maps, n) {
  let bits = array((n + 31) >>> 5, 0)
  let stack = [x]
  while stack.length > 0 {
    let y = stack.pop()
    if ((bits[y >>> 5] >>> (y & 31)) & 1) == 1 { continue }
    if maps.has(y) { or_into(bits, maps.get(y)); continue }      // no need to go deeper
    bits[y >>> 5] = bits[y >>> 5] | (1 << (y & 31))
    stack.push(...links[y])
  }
  return bits
}
fn missing(want, have, links, maps) {
  let a = reach_words(want, links, maps, links.length)
  let b = reach_words(have, links, maps, links.length)
  return positions(a.map((w, i) => w & ~b[i]))
}
```

## git-165 — Skip ahead in growing steps when searching for common ground

### Generic form
Before:
```text
fn questions(newest) {                       // versions 0..=newest in one line
  let out = []
  let at = newest
  while at >= 0 { out.push(at); at -= 1 }    // each version
  return out                                 // ends early once the server knows one
}
```
After:
```text
fn questions(newest) {
  let out = []
  let at = newest
  let gap = 1
  while at > 0 {
    out.push(at)
    at -= gap
    gap = floor(gap * 3 / 2) + 1             // about half as large again
  }
  if newest >= 0 { out.push(0) }             // the oldest one is always asked
  return out
}
```

## git-168 — Let a watcher name what changed

### Generic form
Before:
```text
fn changed_files(entries, stamp_of) {
  return entries.filter(e => stamp_of(e.name) != e.stamp).map(e => e.name)      // all
}
```
After:
```text
fn changed_files(entries, stamp_of, watcher, state) {
  let r = watcher.since(state.token)
  let some = new_set(r.names)
  let out = []
  for e in entries {
    if r.all or some.has(e.name) { e.valid = false }     // r.all: events were lost
    if e.valid { continue }                              // no question to the system
    if stamp_of(e.name) != e.stamp { out.push(e.name) } else { e.valid = true }
  }
  state.token = r.token
  return out
}
```
