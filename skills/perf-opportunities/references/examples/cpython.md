# Before/after examples for cpython cards (27 cards)

Each `## <card id>` section holds one or more examples. A "Generic form" example is language-neutral pseudocode of the technique; the others are real changes, cut down to the lines that show the technique and distilled from the cited commits, not verbatim. Fetch one card's examples with:
awk '/^## cpython-NNN /{p=1;print;next} /^## /{p=0} p' cpython.md

## cpython-001 — Analyse up to 64 variables in one pass with a bit mask

### Generic form
Before:
```text
// ops of one block: { store, slot }; returns for each op whether the slot was stored before
fn known_before(ops, slots) {
  let known = ops.map(op => false)
  for v in 0..slots {                    // the whole code once per variable
    let set = false
    for i in 0..ops.length {
      visit()
      if ops[i].slot == v { known[i] = set; set = set or ops[i].store }
    }
  }
  return known
}
```
After:
```text
// WORD is the number of bits in the mask; the rest is kept as "last stored in block number"
fn known_before(ops, slots, block, last_block) {
  let mask = 0
  return ops.map(op => {
    visit()
    let set = op.slot < WORD ? ((mask >> op.slot) & 1) == 1 : last_block[op.slot] == block
    if op.store and op.slot < WORD { mask |= 1 << op.slot }
    if op.store and op.slot >= WORD { last_block[op.slot] = block }
    return set
  })
}
```

## cpython-003 — Keep a list sorted by small counts with one remembered position per count

### Generic form
Before:
```text
// list is sorted by .n, ascending; returns nothing, keeps the order
fn raise(list, at) {
  list[at].n += 1
  while at + 1 < list.length and list[at + 1].n < list[at].n {
    walk()
    let t = list[at]
    list[at] = list[at + 1]
    list[at + 1] = t
    at += 1
  }
}
```
After:
```text
// last[n] is the index of the last element with that n, or -1; e.at is the element's own index
fn raise(list, last, e) {
  walk()
  let end = last[e.n]
  let other = list[end]                 // swap with the last equal element
  list[end] = e
  list[e.at] = other
  other.at = e.at
  e.at = end
  last[e.n] = end > 0 and list[end - 1].n == e.n ? end - 1 : -1
  e.n += 1
  if last[e.n] == -1 { last[e.n] = end }        // else elements with the new n follow already
}
```

## cpython-004 — Take objects out of the scan as soon as they cannot matter

### Generic form
Before:
```text
fn pass(tracked) {
  for o in tracked {
    for x in o.items { visit() }          // plain records are walked again in every pass
  }
  return tracked
}
```
After:
```text
// items is a list; o.fixed means that it can never change again
fn pass(tracked) {
  return tracked.filter(o => {
    let may_cycle = not o.fixed
    for x in o.items {
      visit()
      if x.items != undefined and x.tracked != false { may_cycle = true }
    }
    o.tracked = may_cycle
    return may_cycle
  })
}
```

## cpython-005 — Start from the obvious survivors and examine only the rest closely

### Generic form
Before:
```text
// o = { count: all references, out: [objects] }; returns objects only held by each other
fn garbage(objects) {
  for o in objects { o.outside = o.count; o.live = false }
  for o in objects { for x in o.out { visit(); x.outside -= 1 } }
  let stack = objects.filter(o => o.outside > 0)       // referenced from outside the set
  for o in stack { o.live = true }
  while stack.length > 0 {
    for x in stack.pop().out { visit(); if not x.live { x.live = true; stack.push(x) } }
  }
  return objects.filter(o => not o.live)
}
```
After:
```text
fn collect(objects, roots, garbage) {
  for o in objects { o.seen = false }
  let stack = [...roots]
  for r in roots { r.seen = true }
  while stack.length > 0 {
    for x in stack.pop().out { visit(); if not x.seen { x.seen = true; stack.push(x) } }
  }
  let rest = objects.filter(o => not o.seen)
  return garbage(rest)              // references from seen objects to the rest cannot exist
}
```

## cpython-006 — Use the upper bits of the hash already at the first retry

### Generic form
Before:
```text
fn insert(t, hash, key) {
  let mask = t.length - 1, i = hash & mask, rest = hash
  while t[i] != nil {
    probe()
    i = ((i * 5) + 1 + rest) & mask         // first retry: the same low bits as before
    rest = rest >>> 5
  }
  t[i] = { hash: hash, key: key }
}
```
After:
```text
fn insert(t, hash, key) {
  let mask = t.length - 1, i = hash & mask, rest = hash
  while t[i] != nil {
    probe()
    rest = rest >>> 5                       // first bring new bits in
    i = ((i * 5) + 1 + rest) & mask
  }
  t[i] = { hash: hash, key: key }
}
```

## cpython-011 — Find sorted runs and merge them in nearly the best order

### Generic form
Before:
```text
fn sort(xs) {
  let end = xs.length == 0 ? 0 : run_end(xs, 0)
  while end < xs.length {
    let next = run_end(xs, end)
    merge(xs, 0, end, next)                   // always into one growing run
    end = next
  }
}
```
After:
```text
fn sort(xs) {
  let n = xs.length, stack = [], a = 0           // stack of { start, d }
  let b = n == 0 ? 0 : run_end(xs, 0)
  while b < n {
    let c = run_end(xs, b), d = depth(a, b, c, n)
    while stack.length > 0 and stack.at(-1).d > d {
      let left = stack.pop().start
      merge(xs, left, a, b)
      a = left
    }
    stack.push({ start: a, d: d })
    a = b; b = c
  }
  while stack.length > 0 { let left = stack.pop().start; merge(xs, left, a, n); a = left }
}
```

## cpython-015 — Read the exponent in groups of bits with a small table of powers

### Generic form
Before:
```text
fn power(a, e, m) {                       // e >= 0, m > 0
  let z = one(m)
  let i = bits(e)
  while i > 0 {
    i -= 1
    z = mulmod(z, z, m)
    if bit(e, i) == 1 { z = mulmod(z, a, m) }
  }
  return z
}
```
After:
```text
fn power(a, e, m) {                       // e >= 0, m > 0
  if bits(e) <= 240 { return power_simple(a, e, m) }      // bit by bit
  let a2 = mulmod(a, a, m), odd = [a % m]                 // odd[j] is a to the power 2 * j + 1
  for j in 1..16 { odd.push(mulmod(odd[j - 1], a2, m)) }
  let z = one(m), i = bits(e) - 1
  while i >= 0 {
    if bit(e, i) == 0 { z = mulmod(z, z, m); i -= 1; continue }
    let low = max(0, i - 4)
    while bit(e, low) == 0 { low += 1 }                   // the group ends with a set bit
    for k in low..(i + 1) { z = mulmod(z, z, m) }
    z = mulmod(z, odd[group(e, low, i) >> 1], m)          // group: the bits from low to i, i included
    i = low - 1
  }
  return z
}
```

## cpython-022 — Handle errors in runs and the usual reactions in place

### Generic form
Before:
```text
fn encode(codes, mode) {                     // 7-bit output
  let out = []
  for c in codes {
    if c < 128 { out.push(c) } else { out.push(...handler(mode, [c])) }
  }
  return out
}
```
After:
```text
fn encode(codes, mode) {
  let out = [], i = 0, n = codes.length
  while i < n {
    if codes[i] < 128 { out.push(codes[i]); i += 1; continue }
    let end = i + 1
    while end < n and codes[end] >= 128 { end += 1 }
    if mode == "replace" {
      for k in i..end { out.push(63) }       // a fill operation
    } else if mode != "ignore" {
      out.push(...handler(mode, codes.slice(i, end)))
    }
    i = end
  }
  return out
}
```

## cpython-024 — Repeat a single element with a counting loop

### Generic form
Before:
```text
// matches: set member repeated, followed by the text tail; returns the end or -1
fn match_repeat(s, i, member, tail) {
  let states = [i]
  while i < s.length and member(s[i]) {
    i += 1
    save()                                 // one stored state per round
    states.push(i)
  }
  while states.length > 0 {
    let p = states.pop()
    if s.startsWith(tail, p) { return p + tail.length }
  }
  return -1
}
```
After:
```text
fn match_repeat(s, i, member, tail) {
  let n = 0
  while i + n < s.length and member(s[i + n]) { n += 1 }
  while n >= 0 {
    if s.startsWith(tail, i + n) { return i + n + tail.length }
    n -= 1                                 // go back by one element
  }
  return -1
}
```

## cpython-033 — Approach a position in large steps that cannot go too far

### Generic form
Before:
```text
fn byte_of(bytes, n) {                     // 0 <= n <= number of characters
  let i = 0, k = 0
  while k < n {
    k += count(bytes, i, i + 1)            // decoder call: characters completed by these bytes
    i += 1
  }
  return i
}
```
After:
```text
fn byte_of(bytes, n) {                     // 0 <= n <= number of characters
  let i = 0, k = 0
  while k < n {
    let missing = n - k                    // each of them has at least one byte
    k += count(bytes, i, i + missing)      // one call; it can never go too far
    i += missing
  }
  return i
}
```

## cpython-034 — Move information for rare questions out of the running code into a table

### Generic form
Before:
```text
// ops: "enter" and "leave" mark a guarded region, "fail" raises, others do nothing
fn run(ops) {
  let handlers = []
  for i in 0..ops.length {
    cost()
    if ops[i] == "enter" { handlers.push(i) }       // paid on every pass
    if ops[i] == "leave" { handlers.pop() }
    if ops[i] == "fail" { return handlers.length > 0 ? handlers.pop() : -1 }
  }
  return -2
}
```
After:
```text
// regions are { from, to, handler }: positions from..to of ops without markers, inner ones first
fn run(ops, regions) {
  for i in 0..ops.length {
    cost()
    if ops[i] == "fail" { return find_handler(regions, i) }
  }
  return -2
}
fn find_handler(regions, at) {
  for r in regions {
    if at >= r.from and at < r.to { return r.handler }
  }
  return -1
}
```

## cpython-035 — Expand a compressed table when the first frequent reader appears

### Generic form
Before:
```text
// deltas holds pairs (count of steps, line difference); all steps are covered
fn line_at(info, step) {
  let line = info.first
  let end = 0
  for d in info.deltas {
    cost(1)
    line += d[1]
    end += d[0]
    if step < end { return line }
  }
  return -1
}
```
After:
```text
fn line_at(info, step) {
  if info.lines == nil {              // first question: decode everything once
    info.lines = []
    let line = info.first
    for d in info.deltas {
      line += d[1]
      for i in 0..d[0] { info.lines.push(line); cost(1) }
    }
  }
  return step < info.lines.length ? info.lines[step] : -1
}
```

## cpython-044 — Give a decoder of unknown demand growing portions

### Generic form
Before:
```text
fn decode_all(data) {                    // complete parts only
  let out = []
  while data.length > 0 {
    let d = decoder()
    d.feed(data)                         // the whole rest
    out.push(...d.out)
    data = d.unused                      // copied each time
  }
  return out
}
```
After:
```text
fn decode_all(data) {
  let out = [], pos = 0, portion = data.length       // usually there is one part only
  while pos < data.length {
    let d = decoder()
    while not d.eof {
      d.feed(data.slice(pos, pos + portion))
      pos = min(pos + portion, data.length)
      portion = portion * 2
    }
    out.push(...d.out)
    pos -= d.unused.length               // step back over what was not used
    portion = 32
  }
  return out
}
```

## cpython-064 — Handle the long tail of type pairs with a table of guard and action

### Generic form
Before:
```text
fn run_op(site, op, x, y) {
  if op == "+" and both_int(x, y) { return add(x, y) }
  // real with int, int with real, ...: always the slow path
  return generic(op, x, y)
}
```
After:
```text
// TAIL lists { op, fits, act }; act must give the same result as generic for what fits accepts
fn run_op(site, op, x, y) {
  if op == "+" and both_int(x, y) { return add(x, y) }
  if site.entry != nil and site.entry.fits(x, y) { return site.entry.act(x, y) }
  site.entry = nil
  for e in TAIL {
    if e.op == op and e.fits(x, y) { site.entry = e }
  }
  return generic(op, x, y)
}
```

## cpython-080 — Let a hot operation rewrite itself into a variant for the types it really sees

### Generic form
Before:
```text
fn run_add(site, x, y) {
  // the search for the right adder is done on every run
  let adder = find_adder(x, y)
  return adder(x, y)
}
```
After:
```text
// site starts as { kind: "generic", runs: 0 }; add_int is what find_adder gives for two ints
fn run_add(site, x, y) {
  if site.kind == "int_int" {
    if is_int(x) and is_int(y) { return x + y }
    site.kind = "generic"      // guard failed: go back
    site.runs = 0
  }
  site.runs += 1
  if site.runs == WARM and is_int(x) and is_int(y) { site.kind = "int_int" }
  let adder = find_adder(x, y)
  return adder(x, y)
}
```

## cpython-082 — Enter a nested call by switching the record, not by recursion

### Generic form
Before:
```text
// funcs[f] is a list of steps: ["add", k], ["call", g]; every list ends by returning acc
fn run(funcs, f, acc, level) {
  depth(level)
  for step in funcs[f] {
    if step[0] == "add" { acc += step[1] }
    if step[0] == "call" { acc = run(funcs, step[1], acc * 2, level + 1) }
  }
  return acc
}
```
After:
```text
fn run(funcs, f, acc, level) {
  depth(level)
  let saved = []                       // records of the callers
  let [code, pc] = [funcs[f], 0]
  loop {
    while pc == code.length {          // return: continue in the caller
      if saved.length == 0 { return acc }
      [code, pc] = saved.pop()
    }
    let step = code[pc]
    pc += 1
    if step[0] == "add" { acc += step[1] }
    if step[0] == "call" { saved.push([code, pc]); code = funcs[step[1]]; pc = 0; acc *= 2 }
  }
}
```

## cpython-085 — Keep the top entries of an operand stack in registers

### Generic form
Before:
```text
fn run(ops) {
  let sp = 0
  for op in ops {
    if op == "+" {
      let y = ld(sp - 1)
      let x = ld(sp - 2)
      st(sp - 2, x + y)
      sp -= 1
    } else { st(sp, op); sp += 1 }
  }
  return ld(sp - 1)
}
```
After:
```text
// top holds the newest value while held is true; sp counts only values in memory
fn run(ops) {
  let [sp, top, held] = [0, 0, false]
  for op in ops {
    if op == "+" {
      sp -= 1
      top = ld(sp) + top             // only the older operand comes from memory
    } else {
      if held { st(sp, top); sp += 1 }        // make room: spill the old top
      top = op
      held = true
    }
  }
  return top
}
```

## cpython-088 — Build a heap so that parents follow soon after their children

### Generic form
Before:
```text
fn build(h) {                                // h.length > 0
  let i = h.length >> 1
  while i > 0 {                              // level by level from the bottom
    i -= 1
    sift(h, i)
  }
}
```
After:
```text
fn build(h) {
  let m = h.length >> 1                      // first node without children
  let first = 1
  while first * 2 <= m + 1 { first = first * 2 }
  first -= 1                                 // leftmost node in the row of m
  for part in [[first - 1, m >> 1], [m - 1, first]] {
    let i = part[0]
    while i >= part[1] {
      let j = i
      sift(h, j)
      while (j & 1) == 1 { j = j >> 1; sift(h, j) }      // left child done: the parent follows
      i -= 1
    }
  }
}
```

## cpython-091 — Reduce the operands before the expensive steps

### Generic form
Before:
```text
fn power(a, e, m) {                        // e > 0, small exponent
  let z = rem(a, m)
  for i in 1..e { z = rem(mul(z, a), m) }  // a may be much longer than m
  return z
}
```
After:
```text
fn power(a, e, m) {                        // e > 0
  if longer(a, m) { a = rem(a, m) }        // one division, only if it helps
  let z = rem(a, m)
  for i in 1..e { z = rem(mul(z, a), m) }
  return z
}
```

## cpython-095 — Divide out common factors before the products are formed

### Generic form
Before:
```text
fn add(na, da, nb, db) {                    // fractions in lowest terms, da > 0, db > 0
  let n = na * db + nb * da, d = da * db
  let g = gcd(n, d)                         // of two long numbers
  return [n / g, d / g]
}
```
After:
```text
fn add(na, da, nb, db) {
  let g = gcd(da, db)
  if isone(g) { return [na * db + nb * da, da * db] }       // cannot be reduced
  let s = da / g
  let t = na * (db / g) + nb * s
  let g2 = gcd(t, g)                        // only factors of g can be common
  return [t / g2, s * (db / g2)]
}
```

## cpython-096 — Add in a machine number and change to the general way when needed

### Generic form
Before:
```text
fn sum(items) {
  let s = obj(0)
  for x in items { s = add(s, x) }        // a new object per element
  return s
}
```
After:
```text
fn sum(items) {
  let i = 0, r = 0
  while i < items.length and is_small(items[i]) {
    let n = r + small(items[i])           // cannot be wrong within 53 bits
    if n < -2147483648 or n > 2147483647 { break }
    r = n
    i += 1
  }
  let s = obj(r)
  while i < items.length { s = add(s, items[i]); i += 1 }
  return s
}
```

## cpython-098 — Generate machine code by copying prepared pieces and filling in the holes

### Generic form
Before:
```text
fn run(ops) {
  let r = 0
  for [op, k] in ops {
    dispatch()                       // decode and jump for every operation, on every run
    if op == LOADK { r = k }
    if op == ADDK { r = (r + k) % 65521 }
    if op == MULK { r = (r * k) % 65521 }
  }
  return r
}
```
After:
```text
// PIECES[op] = { code: [cells], hole: position }, produced when the program was built
fn compile(ops) {
  let out = []
  for [op, k] in ops {
    let at = out.length
    for cell in PIECES[op].code { out.push(cell) }       // block copy
    out[at + PIECES[op].hole] = k                        // patch the constant
  }
  return out
}
fn run_compiled(code) { return cpu(code) }               // jump into the finished code
```

## cpython-123 — Pass arguments as a pointer and a count

### Generic form
Before:
```text
fn sum_args(args) {
  let s = 0
  for x in args { s += x }
  return s
}
fn call_from_stack(stack, count) {
  let args = pack(stack, stack.length - count, count)     // new container for each call
  let result = sum_args(args)
  stack.length -= count
  return result
}
```
After:
```text
// the callee may only read cells from..from + count and must not keep the reference
fn sum_args(cells, from, count) {
  let s = 0
  for i in from..from + count { s += cells[i] }
  return s
}
fn call_from_stack(stack, count) {
  let result = sum_args(stack, stack.length - count, count)
  stack.length -= count
  return result
}
```

## cpython-130 — Reserve space for a carry only if one can happen

### Generic form
Before:
```text
fn add(a, b) {                              // lowest digit first, a not shorter than b
  let z = alloc(a.length + 1), carry = 0
  for i in 0..a.length {
    carry += a[i] + (i < b.length ? b[i] : 0)
    z[i] = carry % 1000
    carry = carry > MAX ? 1 : 0
  }
  z[a.length] = carry
  return trim(z)                            // the allocation keeps its size
}
```
After:
```text
fn add(a, b) {                              // a.length >= b.length >= 1
  let n = a.length
  let top = a[n - 1] + (b.length == n ? b[n - 1] : 0)
  let more = top >= MAX ? 1 : 0             // below that, no carry can leave the top digit
  let z = alloc(n + more), carry = 0
  for i in 0..n {
    carry += a[i] + (i < b.length ? b[i] : 0)
    z[i] = carry % 1000
    carry = carry > MAX ? 1 : 0
  }
  if more == 0 { return z }                 // top digit is not zero: already in normal form
  z[n] = carry
  return trim(z)
}
```

## cpython-138 — Count references of the owning thread without atomic operations

### Generic form
Before:
```text
fn inc(o, me) { fetch_add(o.shared, 1) }                       // relaxed
fn dec(o, me) {
  if fetch_add(o.shared, -1) == 1 { free(o) }                  // acquire and release
}
```
After:
```text
fn inc(o, me) { if o.owner == me { o.local += 1 } else { fetch_add(o.shared, 1) } }
fn dec(o, me) {
  if o.owner == me {
    o.local -= 1; if o.local > 0 { return }        // plain arithmetic
    o.owner = NOBODY
    if fetch_add(o.shared, MERGED) == 0 { free(o) }              // acquire and release
    return
  }
  loop {
    let s = load(o.shared)
    // 0: this reference is part of o.local, so the owner must drop it: dec(o, owner)
    if s == 0 { queue_to_owner(o); return }
    if cas(o.shared, s, s - 1) { return s == MERGED + 1 ? free(o) : nil }
  }
}
```

## cpython-155 — Let each finished task report itself through a queue

### Generic form
Before:
```text
// run_until(ready) lets the event loop work until ready() is true
fn results(tasks, run_until) {
  let todo = new Set(tasks), out = []
  while todo.size > 0 {
    let first = nil
    let hit = fn(t) { first = first ?? t }
    for t in todo { reg(t, hit) }                 // all remaining ones, each time
    run_until(() => first != nil)
    for t in todo { unreg(t, hit) }
    todo.delete(first)
    out.push(first.v)
  }
  return out
}
```
After:
```text
fn results(tasks, run_until) {
  let done = [], out = []
  for t in tasks { reg(t, x => done.push(x)) }    // once per task
  while out.length < tasks.length {
    run_until(() => done.length > 0)
    out.push(done.shift().v)
  }
  return out
}
```

## cpython-167 — Give every instruction the same size

### Generic form
Before:
```text
fn checksum(bytes) {
  let pc = 0
  let sum = 0
  while pc < bytes.length {
    let op = bytes[pc]
    pc += 1
    let arg = 0
    if op >= HAS_ARG {           // size depends on the operation
      arg = bytes[pc] | (bytes[pc + 1] << 8)
      pc += 2
    }
    sum = (sum * 31 + op * 7 + arg) % 1000003
  }
  return sum
}
```
After:
```text
// each 16-bit unit is op | (arg << 8); every argument is less than 256
fn checksum(units) {
  let sum = 0
  for pc in 0..units.length {
    let unit = units[pc]         // one load gives both
    let op = unit & 255
    let arg = unit >> 8
    sum = (sum * 31 + op * 7 + arg) % 1000003
  }
  return sum
}
```
