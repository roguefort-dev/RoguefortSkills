# Before/after examples for flac cards (8 cards)

Each `## <card id>` section holds one or more examples. A "Generic form" example is language-neutral pseudocode of the technique; the others are real changes, cut down to the lines that show the technique and distilled from the cited commits, not verbatim. Fetch one card's examples with:
awk '/^## flac-NNN /{p=1;print;next} /^## /{p=0} p' flac.md

## flac-006 — Find a position by interpolating between two known points

### Generic form
Before:
```text
// probe(p) reads the first complete block at or after byte p: { start, end, first, after }
// it holds the items first to after - 1; probe returns null behind the last block
fn find_block(target, size, total) {
  let b = probe(0)
  while target >= b.after { b = probe(b.end) }    // reads every block on the way
  return b.start
}
```
After:
```text
fn find_block(target, size, total) {             // 0 <= target < total, size in bytes
  let lo = 0, lo_item = 0, hi = size, hi_item = total, back = 0, jumps = 0
  let mean = floor(size * BLOCK / total)         // bytes of a usual block, which has BLOCK items
  while true {
    jumps += 1
    let halve = jumps > 5 and jumps % 2 == 0     // guard for data whose rate jumps
    let share = (target - lo_item) / (hi_item - lo_item)
    let p = lo + floor((hi - lo) / 2)
    // aim early: the probe finds the next block start behind p
    if not halve { p = max(lo, lo + floor(share * (hi - lo)) - back - floor(mean * 3 / 4)) }
    let b = probe(p)
    if b != null and target >= b.first and target < b.after { return b.start }
    if b != null and target >= b.after { lo = b.end; lo_item = b.after; back = 0 }
    else {
      if b != null { hi = b.start; hi_item = b.first }
      if halve { hi = min(hi, p) }
      else { back = 2 * back + floor(mean / 2) + 1 }     // landed behind it: step back further
    }
  }
}
```

## flac-007 — Detect a special case from numbers that are already computed

### Generic form
Before:
```text
// change_sum(x) is needed by the normal path anyway
fn encode(x) {
  let constant = true
  for i in 1..x.length {                      // extra scan on every block
    constant = constant and x[i] == x[0]
  }
  let changes = change_sum(x)
  return constant ? store_one(x) : store_all(x, changes)
}
```
After:
```text
// change_sum = sum of |x[i] - x[i - 1]| over the whole block, without overflow
fn encode(x) {
  let changes = change_sum(x)
  return changes == 0 ? store_one(x) : store_all(x, changes)
}
```

## flac-024 — Find low bits that are zero in every item with one OR and an early stop

### Generic form
Before:
```text
fn unused_low_bits(x) {
  let bits = 0
  while bits < 31 and x.some(v => v != 0) and x.every(v => ((v >> bits) & 1) == 0) {
    bits += 1                                   // the whole block again for each bit
  }
  return bits
}
```
After:
```text
// ctz(v) = number of trailing zero bits, needs v != 0
fn unused_low_bits(x) {
  let seen = 0, i = 0
  while i < x.length and (seen & 1) == 0 {      // stops soon after the first odd value
    let end = min(i + 64, x.length)
    while i < end { seen |= x[i]; i += 1 }      // no test inside, so it can run in lanes
  }
  return seen == 0 ? 0 : ctz(seen)
}
```

## flac-042 — Turn a step that must stay serial into a job that one worker at a time takes over

### Generic form
Before:
```text
// called by the feeding thread for each block, which it then gives to the workers
fn feed(s, block) {
  update_hash(s.hash, block)                      // delays the supply of all workers
}
```
After:
```text
fn feed(s, block) {                               // the feeding thread
  lock(s); s.pending.push(block); unlock(s)
}
fn try_hash(s) {                                  // workers call this between tasks
  lock(s)
  if not s.busy and s.pending.length > 0 {
    s.busy = true
    while s.pending.length > 0 {
      let part = s.pending.shift()
      unlock(s); update_hash(s.hash, part); lock(s)
    }
    s.busy = false
  }
  unlock(s)
}
```

## flac-044 — Put surplus threads to sleep when they keep finding no work

### Generic form
Before:
```text
// all fields are protected by the lock of the work queue
fn before_taking_work(s) {
  return "go"                                     // every thread stays in the race
}
```
After:
```text
// may differ only in the number of active threads, not in the output
fn before_taking_work(s) {
  if s.ready == 0 { s.score += 1 }                // came for nothing
  else if s.ready > s.running { s.score -= 1 }    // more tasks than threads
  if s.score < -20 { s.score = 0; wake_one(s) }
  else if s.score > 20 and s.running > 2 {
    s.score = 0
    return "park"                                 // sleep until wake_one or the end
  }
  return "go"
}
```

## flac-048 — Leave spare space in front of the bulk data so that edits stay in place

### Generic form
Before:
```text
// file = header area of old_size bytes followed by large data
fn save(file, old_size, header) {
  return header.concat(file.slice(old_size))      // copies all the data
}
```
After:
```text
// may differ: spare bytes stay in the file; a filler needs at least 4 bytes for its own header
fn save(file, old_size, header) {
  let spare = old_size - header.length
  if spare == 0 or spare >= 4 {
    write_at(file, 0, header)
    if spare >= 4 { write_at(file, header.length, filler(spare)) }
    return file                                   // the data did not move
  }
  return header.concat(filler(NEW_SPARE), file.slice(old_size))
}
```

## flac-053 — Checksum the consumed bytes as one block instead of during each read

### Generic form
Before:
```text
fn parse(r, sizes) {
  let out = []
  for n in sizes {                                  // field sizes in bytes
    let v = 0
    for k in 0..n {
      let b = r.data[r.pos]
      r.crc = crc_step(r.crc, b)                    // in the innermost loop
      v = (v << 8) | b
      r.pos += 1
    }
    out.push(v)
  }
  return out
}
```
After:
```text
fn parse(r, sizes) {
  let out = [], start = r.pos
  for n in sizes {
    let v = 0
    for k in 0..n {
      v = (v << 8) | r.data[r.pos]
      r.pos += 1
    }
    out.push(v)
  }
  // crc_block takes several bytes per step (eight tables, carry-less products); also needed before a refill
  r.crc = crc_block(r.crc, r.data, start, r.pos)
  return out
}
```

## flac-057 — Keep the intermediate results of a recursion that grows the model step by step

### Generic form
Before:
```text
// r = autocorrelation, r[0] > 0; solve(r, n) runs the recursion from size 1 up to n
fn all_models(r, max_order) {
  let models = []
  for n in 1..=max_order {
    models.push(solve(r, n))                 // repeats sizes 1 to n - 1
  }
  return models
}
```
After:
```text
// the model of size i + 1 is all[i * max_order ..] with i + 1 coefficients, its error is errs[i]
// stops being valid if err reaches 0, which means a perfect prediction
fn all_models(r, max_order) {
  let all = zeros(max_order * max_order), errs = zeros(max_order)     // made once
  let a = zeros(max_order), err = r[0]
  for i in 0..max_order {
    let sum = r[i + 1]
    for j in 0..i { sum -= a[j] * r[i - j] }
    let k = sum / err
    for j in 0..(i >> 1) {                      // both ends at once, in place
      let u = a[j], w = a[i - 1 - j]
      a[j] = u - k * w; a[i - 1 - j] = w - k * u
    }
    if (i & 1) == 1 { a[i >> 1] -= k * a[i >> 1] }
    a[i] = k
    err = err * (1 - k * k)
    for j in 0..=i { all[i * max_order + j] = a[j] }                  // keep this size
    errs[i] = err
  }
  return { all: all, errs: errs }
}
```
