# Before/after examples for spirv cards (9 cards)

Each `## <card id>` section holds one or more examples. A "Generic form" example is language-neutral pseudocode of the technique; the others are real changes, cut down to the lines that show the technique and distilled from the cited commits, not verbatim. Fetch one card's examples with:
awk '/^## spirv-NNN /{p=1;print;next} /^## /{p=0} p' spirv.md

## spirv-008 — Store counts down the tree and pick the n-th item without a list

### Generic form
Before:
```text
fn pick(tree, node, n) {
  let all = [], path = [], at = node
  while at >= 0 { push(path, at); at = tree[at].parent }
  while len(path) > 0 {
    for x in tree[pop(path)].own { push(all, x) }       // complete list for one pick
  }
  return all[n]
}
```
After:
```text
fn count_down(tree) {                      // a parent has a smaller index than its children
  for t in tree {
    t.above = 0
    if t.parent >= 0 { t.above = total(tree[t.parent]) }
  }
}
fn total(t) { return t.above + len(t.own) }
fn pick(tree, node, n) {                   // 0 <= n < total(tree[node])
  let at = node
  while n < tree[at].above { at = tree[at].parent }
  return tree[at].own[n - tree[at].above]
}
```

## spirv-020 — Shrink a failing input by trying large removals first

### Generic form
Before:
```text
fn shrink(items, fails) {
  let at = 0
  while at < len(items) {
    let trial = items.slice(0, at).concat(items.slice(at + 1))     // one element at a time
    if fails(trial) { items = trial } else { at = at + 1 }
  }
  return items
}
```
After:
```text
// fails(items) is true at the start
fn shrink(items, fails) {
  let size = len(items)
  while size > 0 {
    let end = len(items)                                           // from the end: later elements often use earlier ones
    while end > 0 {
      let from = max(end - size, 0)
      let trial = items.slice(0, from).concat(items.slice(end))
      if fails(trial) { items = trial }
      end = from
    }
    size = floor(size / 2)
  }
  return items
}
```

## spirv-021 — Look for the last write only when a read asks for it

### Generic form
Before:
```text
fn values_at_end(blocks, variables) {
  let table = []                                // one entry per block and variable
  for b in blocks {
    let row = map()
    for v in variables {
      if has(b.writes, v) { set(row, v, get(b.writes, v)) }
      else if b.before >= 0 { set(row, v, get(table[b.before], v)) }
    }
    push(table, row)
  }
  return (b, v) => get(table[b], v)                // nil if no write reaches it
}
```
After:
```text
// b.before is the only block that leads to b, or -1
fn values_at_end(blocks) {
  return (b, v) => {
    let at = b
    while at >= 0 {
      if has(blocks[at].writes, v) { return get(blocks[at].writes, v) }
      at = blocks[at].before
    }
    return nil
  }
}
```

## spirv-026 — Build derived data when first asked, and let each step say what it keeps valid

### Generic form
Before:
```text
fn run_all(steps, doc) {
  for s in steps {
    let users = build_users(doc)              // whole document, for every step
    let blocks = build_blocks(doc)
    s.run(doc, users, blocks)
  }
}
```
After:
```text
// s.keeps lists what s updates itself; s.run returns true if it changed doc
fn run_all(steps, doc) {
  let cache = map()
  let users = () => { if not has(cache, "users") { set(cache, "users", build_users(doc)) }
                      return get(cache, "users") }
  let blocks = () => { if not has(cache, "blocks") { set(cache, "blocks", build_blocks(doc)) }
                       return get(cache, "blocks") }
  for s in steps {
    if s.run_lazy(doc, users, blocks) {
      for k in keys(cache) { if not s.keeps.includes(k) { remove(cache, k) } }
    }
  }
}
```

## spirv-047 — Carry facts only along the paths that can run

### Generic form
Before:
```text
fn reachable(blocks) {
  let seen = new_set(), work = [0]
  while len(work) > 0 {
    let b = pop(work)
    if has(seen, b) { continue }
    add(seen, b)
    for t in blocks[b].next { push(work, t) }      // follows both sides of a decided branch
  }
  return seen
}
```
After:
```text
// next is [when_true, when_false] for a branch; cond is true, false, or nil when unknown
fn reachable(blocks) {
  let seen = new_set(), work = [0]
  while len(work) > 0 {
    let b = pop(work), k = blocks[b]
    if has(seen, b) { continue }
    add(seen, b)
    if len(k.next) == 2 and k.cond != nil {
      push(work, select(k.cond, k.next[0], k.next[1]))
    } else {
      for t in k.next { push(work, t) }
    }
  }
  return seen }
```

## spirv-049 — Give a function one exit so that it can be written in place

### Generic form
Before:
```text
fn grade(x) {
  if x < 0 { return 0 }              // leaves from the middle
  if x > 1 { return 1 }
  return x * x
}
fn total(xs) {
  let sum = 0
  for x in xs { sum = sum + grade(x) }
  return sum
}
```
After:
```text
fn total(xs) {
  let sum = 0
  for x in xs {
    let r = x * x                    // one result variable, one way out
    if x < 0 { r = 0 } else if x > 1 { r = 1 }
    sum = sum + r
  }
  return sum
}
```

## spirv-050 — Prove with a divisor test that two accesses never meet

### Generic form
Before:
```text
fn may_meet(a, b, c, d, n) {
  for i in 0..n {
    for j in 0..n {
      if (a * i) + b == (c * j) + d { return true }
    }
  }
  return false
}
```
After:
```text
// false: they never meet, for any loop count; true: they may meet
fn may_meet(a, b, c, d) {
  let x = abs(a), y = abs(c)
  while y != 0 { let r = x % y; x = y; y = r }
  if x == 0 { return b == d }             // both indices are constant
  return (abs(d - b) % x) == 0
}
```

## spirv-072 — Move a computation that both sides of a branch share in front of it

### Generic form
Before:
```text
fn shade(metal, n_dot_l, albedo) {
  if metal {
    return falloff(n_dot_l) * albedo
  } else {
    return falloff(n_dot_l) * 0.04       // same call on both sides
  }
}
```
After:
```text
fn shade(metal, n_dot_l, albedo) {
  let f = falloff(n_dot_l)               // once for all lanes
  return f * select(metal, albedo, 0.04)
}
```

## spirv-084 — Derive numbers from content so that related files compress together

### Generic form
Before:
```text
fn assign(entries) {
  let ids = map(), next = 1
  for e in entries { set(ids, e, next); next = next + 1 }    // shifts after an insertion
  return ids
}
```
After:
```text
// entries are different from each other and fewer than RANGE
fn assign(entries) {
  let ids = map(), used = map()
  for e in entries {
    let n = hash(e) % RANGE
    while has(used, n) { n = (n + 1) % RANGE }
    set(used, n, true)
    set(ids, e, n + 1)
  }
  return ids
}
```
