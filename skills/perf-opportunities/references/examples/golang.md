# Before/after examples for golang cards (28 cards)

Each `## <card id>` section holds one or more examples. A "Generic form" example is language-neutral pseudocode of the technique; the others are real changes, cut down to the lines that show the technique and distilled from the cited commits, not verbatim. Fetch one card's examples with:
awk '/^## golang-NNN /{p=1;print;next} /^## /{p=0} p' golang.md

## golang-001 — Summarise each part of a bitmap by its first, longest and last free run

### Generic form
Before:
```text
fn has_run(bits, n) {                 // bits: 0 = free; is there a run of n free units?
  let run = 0
  for b in bits {                     // looks at each unit
    run = b == 0 ? run + 1 : 0
    if run >= n { return true }
  }
  return n == 0
}
```
After:
```text
fn merge(l, r) {                      // each: size, start, longest, end
  return {
    size: l.size + r.size,
    start: l.start == l.size ? l.size + r.start : l.start,
    longest: max(max(l.longest, r.longest), l.end + r.start),
    end: r.end == r.size ? r.size + l.end : r.end }
}
fn has_run(summaries, n) {            // one summary per chunk, kept up to date
  let all = summaries[0]              // there is at least one
  for i in 1..summaries.length { all = merge(all, summaries[i]) }
  return all.longest >= n
}
```

## golang-002 — Find the longest run of set bits in a word by shifting it onto itself

### Generic form
Before:
```text
fn longest_run(words) {
  let best = 0
  let run = 0
  for w in words {
    for i in 0..32 {                          // a decision per bit
      run = ((w >> i) & 1) == 1 ? run + 1 : 0
      best = max(best, run)
    }
  }
  return best
}
```
After:
```text
fn longest_run(words) {
  let best = 0
  let run = 0                                 // set bits at the top of the previous words
  for w in words {
    if w == -1 { run += 32; best = max(best, run); continue }          // all bits set
    best = max(best, run + lowest_bit(~w))    // run that started earlier ends here
    run = leading_ones(w)
    let x = w                                 // now runs inside this word
    let left = best
    while x != 0 and left > 0 { let s = min(left, 31); x = drop(x, s); left -= s }
    while x != 0 { best += 1; x = x & (x >> 1) }
  }
  return max(best, run)
}
fn drop(x, n) { while n > 0 and x != 0 { x = x & (x >> 1); n -= 1 } return x }
```

## golang-005 — Queue waiters under one entry per object they wait for

### Generic form
Before:
```text
fn add(list, key, who) { list.push({ key: key, who: who }) }
fn wake_one(list, key) {
  for i in 0..list.length {                 // passes the waiters of all other keys
    if list[i].key == key { return list.splice(i, 1)[0].who }
  }
  return null
}
```
After:
```text
fn add(list, key, who) {
  for e in list { if e.key == key { e.waiters.push(who); return } }
  list.push({ key: key, waiters: [who] })            // one entry per key
}
fn wake_one(list, key) {
  for i in 0..list.length {
    if list[i].key == key {
      let who = list[i].waiters.shift()              // linked list: constant time
      if list[i].waiters.length == 0 { list.splice(i, 1) }
      return who
    }
  }
  return null
}
```

## golang-018 — Multiply large numbers by three products of half the size

### Generic form
Before:
```text
fn mul(x, y, n) {                    // n digits in base B, lowest first; result 2 * n
  let z = array(2 * n)
  for i in 0..n {
    for k in 0..n { z[i + k] += x[i] * y[k] }          // n * n products
  }
  return z                           // carries are resolved by the caller
}
```
After:
```text
fn mul(x, y, n) {
  if n < 4 { return mul_simple(x, y, n) }              // limit from measurements
  let h = (n + 1) >> 1
  let lo = mul(x.slice(0, h), y.slice(0, h), h)
  let hi = mul(x.slice(h), y.slice(h), n - h)
  let mid = mul(add_halves(x, h, n), add_halves(y, h, n), h)      // (x0 + x1) * (y0 + y1)
  let z = array(2 * n)
  for i in 0..2 * h { z[i] += lo[i]; z[i + h] += mid[i] - lo[i] }
  for i in 0..2 * (n - h) { z[i + 2 * h] += hi[i]; z[i + h] -= hi[i] }
  return z
}
```

## golang-019 — Convert long numbers by splitting them in the middle

### Generic form
Before:
```text
fn to_digits(x) {                          // big integer >= 0
  let out = ""
  while x >= 1000n {
    out = pad(x % 1000n, 3) + out          // each step passes over the whole number
    x = x / 1000n
  }
  return String(x) + out
}
```
After:
```text
fn to_digits(x) {
  let powers = [1000n]                     // 10^3, 10^6, 10^12, ...
  while powers[powers.length - 1] <= x { powers.push(powers[powers.length - 1] ** 2n) }
  return strip(split(x, powers, powers.length - 1))      // without leading zeros
}
fn split(x, powers, k) {                   // exactly 3 * 2^k digits; x < 10^(3 * 2^k)
  if k == 0 { return pad(x, 3) }
  let p = powers[k - 1]
  return split(x / p, powers, k - 1) + split(x % p, powers, k - 1)
}
```

## golang-020 — Run several steps on the leading digits and apply them together

### Generic form
Before:
```text
fn gcd(a, b) {                              // big integers
  while b != 0n { let r = a % b; a = b; b = r }          // a long division each time
  return a
}
```
After:
```text
fn gcd(a, b) {
  if a < b { let t = a; a = b; b = t }
  while b >= LIMIT {                        // 2^24
    let m = simulate(a, b)                  // on the top 24 bits: [u0, u1, v0, v1] or null
    if m == null { let r = a % b; a = b; b = r }
    else { let t = m[0] * a + m[1] * b; b = m[2] * a + m[3] * b; a = t }
    if a < b { let t = a; a = b; b = t }
  }
  while b != 0n { let r = a % b; a = b; b = r }          // short numbers now
  return a
}
```

## golang-023 — Merge sorted runs in place by rotating blocks

### Generic form
Before:
```text
fn merge(a, lo, mid, hi) {
  let left = a.slice(lo, mid)                 // extra memory: half of the data
  let i = 0; let j = mid
  for k in lo..hi {
    if i < left.length and (j >= hi or left[i] <= a[j]) { a[k] = left[i]; i += 1 }
    else { a[k] = a[j]; j += 1 }
  }
}
```
After:
```text
fn merge(a, lo, mid, hi) {
  if lo >= mid or mid >= hi { return }
  if hi - lo == 2 { if a[mid] < a[lo] { swap(a, lo, mid) }; return }
  let i = 0; let j = 0
  if mid - lo > hi - mid { i = lo + ((mid - lo) >> 1); j = first_not_less(a, mid, hi, a[i]) }
  else { j = mid + ((hi - mid) >> 1); i = first_greater(a, lo, mid, a[j]) }
  rotate(a, i, mid, j)                        // [i, mid) and [mid, j) change places
  let m = i + (j - mid)
  if mid - lo > hi - mid { merge(a, lo, i, m); merge(a, m + 1, j, hi) }     // a[m] is final
  else { merge(a, lo, i, m); merge(a, m, j, hi) }
}
```

## golang-024 — Split groups by sorting on a key instead of comparing with one member

### Generic form
Before:
```text
fn split(group, key) {
  let out = []
  while group.length > 0 {                       // one class per pass
    let first = group[0]
    out.push(group.filter(x => key(x) == key(first)))
    group = group.filter(x => key(x) != key(first))
  }
  return out
}
```
After:
```text
fn split(group, key) {
  let s = group.map(x => ({ k: key(x), x: x }))  // each key is read once
  s = sort_by(s, e => e.k)                       // compares keys that lie side by side
  let out = []
  for i in 0..s.length {
    if i == 0 or s[i].k != s[i - 1].k { out.push([]) }
    out[out.length - 1].push(s[i].x)
  }
  return out                                     // classes in order of the key
}
```

## golang-037 — Select the hot places by their cumulative share of the total

### Generic form
Before:
```text
fn hot(weights) {                           // at least 10% each
  let total = 0
  for w in weights { total += w }
  return weights.filter(w => w * 10 >= total)
}
```
After:
```text
fn hot(weights) {                           // together at least 95%
  let total = 0
  for w in weights { total += w }
  let out = []
  let covered = 0
  for w in sort_by(weights, w => -w) {
    if covered * 100 >= total * 95 { break }
    out.push(w)
    covered += w
  }
  return out
}
```

## golang-038 — Exclude most candidates with coarse bounds before computing exactly

### Generic form
Before:
```text
fn lowest_window(x, width) {                // smallest sum of width neighbours, x >= 0
  let best = inf
  for i in 0..x.length - width + 1 { best = min(best, window_sum(x, i, width)) }
  return best
}
```
After:
```text
fn lowest_window(x, width) {                // LOW[b]: minimum of x[64 * b .. + 64]
  let last = x.length - width               // last start
  let bands = []
  for b in 0..(last >> 6) + 1 {
    let low = min(LOW[b], LOW[min(b + 1, LOW.length - 1)])
    bands.push({ b: b, bound: low * width })              // valid for width <= 64
  }
  let best = inf
  for s in sort_by(bands, s => s.bound) {   // or a heap
    if s.bound >= best { break }            // no later section can be better
    let end = min(last, 64 * s.b + 63)
    for i in 64 * s.b..end + 1 { best = min(best, window_sum(x, i, width)) }
  }
  return best
}
```

## golang-054 — Save the state after a common prefix and continue from there

### Generic form
Before:
```text
fn authenticate(key_block, messages) {
  let out = []
  for m in messages {
    let h = absorb(INITIAL, key_block)              // same work for each message
    out.push(absorb(h, m))
  }
  return out
}
```
After:
```text
fn authenticate(key_block, messages) {
  let start = absorb(INITIAL, key_block)
  let out = []
  for m in messages {
    out.push(absorb(copy(start), m))                // continue from the saved state
  }
  return out
}
```

## golang-062 — Trim a cache when it has grown and remove entries that were never reused

### Generic form
Before:
```text
fn maybe_trim(c, now) {                     // once per day, by age only
  if now - c.last_trim < 1440 { return }    // times in minutes
  c.last_trim = now
  c.entries = c.entries.filter(e => now - e.used < 7200)
}
```
After:
```text
fn maybe_trim(c, now) {                     // e.used is set on each use
  let size = 0
  for e in c.entries { size += e.size }     // in practice a running estimate
  if size < c.target { return }
  c.entries = c.entries.filter(e => {
    let reused = e.used - e.made >= 30      // used again after the first minutes
    if reused { return now - e.used < 7200 }
    return now - e.made < 90 or now - e.used < 60
  })
  size = 0
  for e in c.entries { size += e.size }
  c.target = max(MIN_TARGET, 1.5 * size)
}
```

## golang-064 — Give each place in the code its own small cache for type decisions

### Generic form
Before:
```text
fn choose(site, type) {                     // site.cases: list of interfaces
  for i in 0..site.cases.length {
    if fits(type, site.cases[i]) { return i }       // slow search
  }
  return site.cases.length
}
```
After:
```text
fn choose(site, type) {
  let cache = site.cache                    // load with acquire order
  let known = cache.get(type)
  if known != null { return known }
  let r = site.cases.findIndex(c => fits(type, c))
  if r < 0 { r = site.cases.length }
  if random(1024) == 0 and random(cache.size + 1) == 0 {  // only a sample
    let bigger = new_map()
    for [k, v] in cache { bigger.set(k, v) }
    bigger.set(type, r)
    site.cas_cache(cache, bigger)           // release; losing the race does no harm
  }
  return r
}
```

## golang-072 — Find the range that contains an address through a table of buckets

### Generic form
Before:
```text
fn find(starts, x) {                        // starts[0] <= x < end mark at the end
  let lo = 0; let hi = starts.length - 1
  while hi - lo > 1 {
    let mid = (lo + hi) >> 1
    if starts[mid] <= x { lo = mid } else { hi = mid }
  }
  return lo
}
```
After:
```text
// FIRST[b]: index of the range that contains starts[0] + 256 * b
fn find(starts, x) {
  let i = FIRST[(x - starts[0]) >> 8]
  while starts[i + 1] <= x { i += 1 }       // short if ranges are not tiny
  return i
}
```

## golang-080 — Stop a carry loop as soon as nothing is carried

### Generic form
Before:
```text
fn add_small(z, x, c) {                  // z = x + c; returns the last carry
  for i in 0..x.length {                 // always over the full length
    let s = x[i] + c
    z[i] = s & 0xffff
    c = s >> 16
  }
  return c
}
```
After:
```text
fn add_small(z, x, c) {
  let i = 0
  while i < x.length and c != 0 {
    let s = x[i] + c
    z[i] = s & 0xffff
    c = s >> 16
    i += 1
  }
  if z != x { copy_words(z, x, i) }      // the rest is unchanged
  return c
}
```

## golang-108 — Keep residues in a scaled form so that reductions need no division

### Generic form
Before:
```text
fn pow_mod(x, e, m) {                      // e >= 0, x < m
  let r = 1n % m
  while e > 0n {
    if e % 2n == 1n { r = r * x % m }      // a division after each product
    x = x * x % m
    e = e / 2n
  }
  return r
}
```
After:
```text
fn redc(t, c) {                            // t * R^-1 mod m, for t < m * R, R = 2^c.bits
  let k = (t & c.mask) * c.neg_inv & c.mask       // so that t + k * m ends in zeros
  let u = shift_right(t + k * c.m, c.bits)
  return u >= c.m ? u - c.m : u
}
fn pow_mod(x, e, c) {                      // c holds m (odd), -1/m mod R and powers of R
  let r = c.one                            // R mod m
  let y = redc(x * c.r2, c)                // R^2 mod m brings x into the form
  while e > 0n {
    if e % 2n == 1n { r = redc(r * y, c) }
    y = redc(y * y, c)
    e = e / 2n
  }
  return redc(r, c)
}
```

## golang-109 — Divide a long number once by the product of several small divisors

### Generic form
Before:
```text
fn has_small_factor(words, primes) {
  for p in primes {
    if mod_words(words, p) == 0 { return true }       // a pass per prime
  }
  return false
}
```
After:
```text
fn has_small_factor(words, primes) {       // length is a multiple of 3, products fit a word
  for i in 0..primes.length step 3 {
    let p = primes[i]; let q = primes[i + 1]; let s = primes[i + 2]
    let r = mod_words(words, p * q * s)               // a pass for three primes
    if r % p == 0 or r % q == 0 or r % s == 0 { return true }
  }
  return false
}
```

## golang-113 — Note pending clean-up steps in a bit mask instead of a list

### Generic form
Before:
```text
fn process(input, log) {
  let cleanup = []                              // list of closures
  if input.a { cleanup.push(() => log("close a")) }
  if input.b { cleanup.push(() => log("close b")) }
  log("work")
  while cleanup.length > 0 { let f = cleanup.pop(); f() }
}
```
After:
```text
fn process(input, log) {
  let pending = 0                               // bit i: step i was registered
  if input.a { pending = pending | 1 }
  if input.b { pending = pending | 2 }
  log("work")
  if (pending & 2) != 0 { log("close b") }      // reverse order, direct calls
  if (pending & 1) != 0 { log("close a") }
}
```

## golang-127 — Keep objects without references in blocks of their own

### Generic form
Before:
```text
fn mark(blocks, visit) {
  for b in blocks {
    for obj in b.objects {
      if obj.kind.has_pointers { visit(obj) }    // loads the description of each object
    }
  }
}
```
After:
```text
fn mark(blocks, visit) {                         // allocator sorted objects by has_pointers
  for b in blocks {
    if not b.has_pointers { continue }           // one test for the whole block
    for obj in b.objects { visit(obj) }
  }
}
```

## golang-139 — Let a text point into the end of a longer text that contains it

### Generic form
Before:
```text
fn store_pair(pool, name) {                 // stores "*T" and "T" separately
  let a = pool.text.length
  pool.text = pool.text + "*" + name
  let b = pool.text.length
  pool.text = pool.text + name
  return { pointer: [a, name.length + 1], plain: [b, name.length] }
}
```
After:
```text
fn store_pair(pool, name) {
  let a = pool.text.length
  pool.text = pool.text + "*" + name
  return { pointer: [a, name.length + 1], plain: [a + 1, name.length] }
}
```

## golang-162 — Keep two local buffers so that the border is not crossed again and again

### Generic form
Before:
```text
fn push(w, x, shared) {                    // a is never null
  if w.a.length == 4 { shared.push(w.a); w.a = [] }
  w.a.push(x)
}
fn pop(w, shared) {
  if w.a.length == 0 and shared.length > 0 { w.a = shared.pop() }
  return w.a.length > 0 ? w.a.pop() : null
}
```
After:
```text
fn swap(w) { let t = w.a; w.a = w.b; w.b = t }
fn push(w, x, shared) {                    // w.a active, w.b full or empty
  if w.a.length == 4 {
    swap(w)
    if w.a.length == 4 { shared.push(w.a); w.a = [] }
  }
  w.a.push(x)
}
fn pop(w, shared) {
  if w.a.length == 0 {
    swap(w)
    if w.a.length == 0 and shared.length > 0 { w.a = shared.pop() }
  }
  return w.a.length > 0 ? w.a.pop() : null
}
```

## golang-171 — Use a tree over the hash bits for maps that many threads read

### Generic form
Before:
```text
fn find(map, key) {
  map.lock.lock()                                // one lock for readers and writers
  let v = map.table.get(key)
  map.lock.unlock()
  return v
}
```
After:
```text
fn find(map, key) {
  let h = hash(key)
  let node = map.root
  while node != null and node.children != null {
    node = node.children[h & 15]                 // atomic load, acquire order
    h = h >> 4
  }
  while node != null {                           // entries whose complete hash is equal
    if node.key == key { return node.value }
    node = node.next
  }
  return undefined
}
```

## golang-181 — Run the task that was just woken next, within the same time slice

### Generic form
Before:
```text
fn wake(p, task) { p.queue.push(task) }
fn next_task(p) {
  p.slice += 1                                        // new time slice
  return p.queue.length > 0 ? p.queue.shift() : null  // partner waits behind all others
}
```
After:
```text
fn wake(p, task) {
  if p.next != null { p.queue.push(p.next) }          // earlier one goes to the queue
  p.next = task
}
fn next_task(p) {
  if p.next != null {
    let t = p.next
    p.next = null
    return t                                          // same slice: no fresh time
  }
  p.slice += 1
  return p.queue.length > 0 ? p.queue.shift() : null
}
```

## golang-182 — Do not steal a task that its owner is about to run

### Generic form
Before:
```text
fn try_steal(victim, rest) {
  if victim.queue.length > 0 { return victim.queue.shift() }
  if victim.next == null { return null }
  rest(100)                              // long, and also when the victim sleeps
  let t = victim.next
  victim.next = null
  return t
}
```
After:
```text
fn try_steal(victim, rest) {
  if victim.queue.length > 0 { return victim.queue.shift() }
  if victim.next == null { return null }
  if victim.running { rest(3) }          // give the owner time to start it
  let t = victim.next                    // may be gone now; a real one needs compare-and-swap
  victim.next = null
  return t
}
```

## golang-184 — Hand the processor over when a release makes somebody else the owner

### Generic form
Before:
```text
fn last_reader_leaves(rw, sched) {
  if rw.waiting_writer != null {
    rw.owner = rw.waiting_writer            // lock belongs to the writer now
    sched.make_ready(rw.waiting_writer)     // runs when some processor gets to it
    rw.waiting_writer = null
  }
}
```
After:
```text
fn last_reader_leaves(rw, sched) {
  let w = rw.waiting_writer
  if w != null {
    rw.owner = w
    rw.waiting_writer = null
    sched.switch_to(w)                      // this thread continues later
  }
}
```

## golang-185 — Register with the parent instead of starting a task that only waits

### Generic form
Before:
```text
fn derive(parent, spawn) {
  let child = { cancelled: false, children: [] }
  spawn(parent, () => { cancel(child) })               // a task per child, mostly asleep
  return child
}
fn cancel(c) { c.cancelled = true }
```
After:
```text
fn derive(parent, spawn) {
  let child = { cancelled: false, children: [] }
  let p = parent
  while p.inner != null { p = p.inner }                // wrappers that change nothing here
  if p.children == null { spawn(parent, () => { cancel(child) }); return child }
  if p.cancelled { child.cancelled = true } else { p.children.push(child) }
  return child
}
fn cancel(c) {
  if c.cancelled { return }
  c.cancelled = true
  for k in c.children { cancel(k) }
}
```

## golang-210 — Give each sampled event the weight of the events that it stands for

### Generic form
Before:
```text
fn record(stats, duration, rate) {
  if duration < rate and random(rate) >= duration { return }
  stats.count += 1                          // short events are counted too rarely
  stats.time += duration
}
```
After:
```text
fn record(stats, duration, rate) {          // duration > 0
  if duration >= rate {
    stats.count += 1
    stats.time += duration
    return
  }
  if random(rate) >= duration { return }    // recorded with chance duration / rate
  stats.count += rate / duration
  stats.time += rate                        // duration * (rate / duration)
}
```

## golang-211 — Choose the distance to the next sample at random and without memory

### Generic form
Before:
```text
fn on_allocate(s, size, period) {
  s.left -= size
  if s.left > 0 { return false }
  s.left = period                           // regular: can follow a pattern
  return true
}
```
After:
```text
fn on_allocate(s, size, period) {           // s.left starts with next_distance
  s.left -= size
  if s.left > 0 { return false }
  s.left = next_distance(period)
  return true                               // chance: 1 - exp(-size / period)
}
fn next_distance(period) {
  let u = random_unit()                     // 0 < u <= 1
  return -ln(u) * period
}
```
