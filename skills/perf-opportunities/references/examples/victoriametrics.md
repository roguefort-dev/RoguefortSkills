# Before/after examples for victoriametrics cards (18 cards)

Each `## <card id>` section holds one or more examples. A "Generic form" example is language-neutral pseudocode of the technique; the others are real changes, cut down to the lines that show the technique and distilled from the cited commits, not verbatim. Fetch one card's examples with:
awk '/^## victoriametrics-NNN /{p=1;print;next} /^## /{p=0} p' victoriametrics.md

## victoriametrics-001 — Leave out the prefix that all keys of a block share when sorting and searching

### Generic form
Before:
```text
fn lower_bound(items, key) { // first index with items[i] >= key
  let lo = 0, hi = items.length
  while lo < hi {
    let mid = (lo + hi) >> 1
    if compare(items[mid], key) < 0 { lo = mid + 1 } else { hi = mid }
  }
  return lo
}
```
After:
```text
fn lower_bound(items, key, p) { // all items start with items[0].slice(0, p)
  if items.length == 0 { return 0 }
  let c = compare(items[0].slice(0, p), key.slice(0, p))
  if c != 0 { return c > 0 ? 0 : items.length } // decides for every item
  let lo = 0, hi = items.length
  while lo < hi {
    let mid = (lo + hi) >> 1
    if compare_from(items[mid], key, p) < 0 { lo = mid + 1 } else { hi = mid }
  }
  return lo
}
```

## victoriametrics-005 — Predict the next window edge from the size of the previous step

### Generic form
Before:
```text
fn first_after(times, from, t) { // first index >= from with times[i] > t
  return bisect_after(times, from, times.length, t)
}
```
After:
```text
fn first_after(times, from, t, step) { // step: how far this edge moved last time
  let n = times.length, lo = from, hi = n
  let a = min(max(from + step - 2, from), n), b = min(from + step + 2, n)
  if a < n && times[a] <= t { lo = a }  // the guess is not too far right
  if b < n && times[b] > t { hi = b }   // and not too far left
  if hi - lo >= 16 { return bisect_after(times, lo, hi, t) }
  while lo < hi && times[lo] <= t { lo += 1 }
  return lo
}
```

## victoriametrics-011 — Store the key reversed as well to answer suffix searches by prefix

### Generic form
Before:
```text
fn ends_with(keys, tail) { // keys: sorted list of [text, id]
  let out = []
  for k in keys {
    if k[0].endsWith(tail) { out.push(k[1]) }
  }
  return out
}
```
After:
```text
fn ends_with(rkeys, tail) { // rkeys: sorted list of [reversed text, id]
  let p = reverse(tail), out = []
  let i = first_at_least(rkeys, p)
  while i < rkeys.length && rkeys[i][0].startsWith(p) {
    out.push(rkeys[i][1])
    i += 1
  }
  return out // in another order than a scan of keys gives
}
```

## victoriametrics-019 — Reduce a list by local merges without sorting it again

### Generic form
Before:
```text
fn reduce(cum, limit) { // cum: cumulative counts by ascending bound
  let c = cum.slice()
  while c.length > limit {
    let w = weights(c), k = 0 // counted again from all data in each round
    for i in 1..w.length - 1 { if w[i] < w[k] { k = i } }
    c.splice(k, 1) // its weight falls into the next bucket
  }
  return c
}
```
After:
```text
fn reduce(cum, limit) { // limit >= 1, so the last bucket always stays
  let c = cum.slice()
  if c.length <= limit { return c }
  let w = weights(c) // once
  while c.length > limit {
    let k = 0
    for i in 1..w.length - 1 { if w[i] < w[k] { k = i } }
    w[k + 1] += w[k] // the only weight that changes
    c.splice(k, 1)
    w.splice(k, 1)
  }
  return c
}
```

## victoriametrics-020 — Pick the group of files whose merge rewrites the least per gained row

### Generic form
Before:
```text
fn pick(sizes, max_parts, max_out) { // always the largest group that fits
  let s = sorted(sizes), run = [], sum = 0
  for i in 0..min(s.length, max_parts) {
    let x = s[s.length - 1 - i] // starts with the largest file
    if sum + x <= max_out { run.push(x); sum += x }
  }
  return run.length > 1 ? run : []
}
```
After:
```text
fn pick(sizes, max_parts, max_out) {
  let s = sorted(sizes.filter(x => x <= max_out / 2)), best = [], best_ratio = 0
  for n in 2..min(s.length, max_parts) + 1 {
    for from in 0..s.length - n + 1 {
      let run = s.slice(from, from + n), ratio = total(run) / run[n - 1]
      if total(run) <= max_out && ratio >= best_ratio { best = run; best_ratio = ratio }
    }
  }
  return best_ratio >= max(max_parts / 2, 2) ? best : [] // else wait for more files
}
```

## victoriametrics-039 — Rotate two caches instead of tracking the age of each entry

### Generic form
Before:
```text
fn get(c, key) { // one map with a time stamp per entry
  let e = c.map.get(key)
  if e == undefined { return NONE }
  e.used = now()
  return e.v
}
fn set(c, key, v) { c.map.set(key, { v: v, used: now() }) }
fn expire(c) { // walks all entries
  for p in c.map { if p[1].used < now() - PERIOD { c.map.delete(p[0]) } }
}
```
After:
```text
fn get(c, key) {
  let v = c.curr.get(key)
  if v != undefined { return v }
  v = c.prev.get(key)
  if v == undefined { return NONE }
  c.curr.set(key, v) // still in use: carry it over
  return v
}
fn set(c, key, v) { c.curr.set(key, v) }
fn expire(c) { // called once per PERIOD
  c.prev = c.curr
  c.curr = new_map()
}
```

## victoriametrics-044 — Keep old points of a time series result and compute only the new ones

### Generic form
Before:
```text
fn query(expr, start, end, step) {
  return evaluate(expr, start, end, step) // all points, on each refresh
}
```
After:
```text
fn query(expr, start, end, step, now) { // start is a multiple of step
  let c = cache.get(expr + "/" + step), pts = [], from = start
  if c != undefined && c.start <= start && c.end >= start {
    let last = min(end, c.end)
    pts = c.pts.slice((start - c.start) / step, floor((last - c.start) / step) + 1)
    from = start + pts.length * step
  }
  pts = pts.concat(evaluate(expr, from, end, step))
  let keep = min(pts.length, floor((now - SETTLE - start) / step) + 1)
  if keep > 0 {
    let e = { start: start, end: start + (keep - 1) * step, pts: pts.slice(0, keep) }
    cache.set(expr + "/" + step, e)
  }
  return pts
}
```

## victoriametrics-058 — Copy short pieces into one buffer and hash them in a single call

### Generic form
Before:
```text
fn hash_labels(labels) {
  let h = hash_start()
  for l in labels {
    hash_add(h, l.name) // buffers a partial block each time
    hash_add(h, l.value)
  }
  return hash_finish(h)
}
```
After:
```text
fn hash_labels(labels, buf) { // buf is reused between the calls
  buf.length = 0
  for l in labels {
    append(buf, l.name)
    append(buf, l.value)
  }
  return hash_all(buf)
}
```

## victoriametrics-063 — Shard by a block of ids so that dense buckets stay dense

### Generic form
Before:
```text
fn shard_of(id) { // neighbours land in different shards
  return hash(id) % SHARDS
}
```
After:
```text
fn shard_of(id) { // 65536 = number of ids in one bitmap bucket
  return floor(id / 65536) % SHARDS
}
```

## victoriametrics-065 — Hold state between two rare uses in its smallest form

### Generic form
Before:
```text
fn on_scrape(state, body) { // one state for each of thousands of targets
  let now_set = parse(body)
  let gone = missing_from(now_set, state.last) // objects kept for a minute
  state.last = now_set
  return gone
}
```
After:
```text
fn on_scrape(state, body) {
  let now_set = parse(body)
  let last = state.packed == null ? [] : parse(decompress(state.packed))
  let gone = missing_from(now_set, last)
  state.packed = compress(body, FASTEST) // one small block without pointers
  return gone
}
```

## victoriametrics-066 — Store a column of text by the type that its values have in this block

### Generic form
Before:
```text
fn store(values) {
  return { type: TEXT, data: values } // every value as text
}
fn load(c) { return c.data }
```
After:
```text
fn store(values) {
  let n = values.length
  if n > 0 && values.every(v => v == values[0]) {
    return { type: CONST, data: [values[0]], n: n }
  }
  let nums = values.map(v => to_uint(v)) // NONE if not a whole number
  if n > 0 && nums.every((x, i) => x != NONE && text(x) == values[i]) {
    return { type: UINT, data: nums, min: min(...nums), max: max(...nums) }
  }
  return { type: TEXT, data: values }
}
fn load(c) {
  if c.type == CONST { return repeat(c.data[0], c.n) }
  return c.type == UINT ? c.data.map(x => text(x)) : c.data
}
```

## victoriametrics-076 — Read a frozen set without a lock and collect additions beside it

### Generic form
Before:
```text
fn has(s, id) {
  lock(s.mu)
  let r = s.all.has(id)
  unlock(s.mu)
  return r
}
fn add(s, id) { lock(s.mu); s.all.add(id); unlock(s.mu) }
```
After:
```text
fn has(s, id) {
  let snap = load(s.snap) // immutable
  if snap.has(id) { return true }
  lock(s.mu)
  let r = s.pending.has(id) || load(s.snap).has(id) // it may have moved over
  if r { s.slow += 1 }
  if s.slow > (load(s.snap).size + s.pending.size) / 2 {
    store(s.snap, union(load(s.snap), s.pending))
    s.pending = new_set()
    s.slow = 0
  }
  unlock(s.mu)
  return r
}
fn add(s, id) { lock(s.mu); s.pending.add(id); unlock(s.mu) }
```

## victoriametrics-079 — Publish a high estimate before measuring, so that others do not repeat the test

### Generic form
Before:
```text
fn plan_cost(key) { // 0 = run it first to measure it
  let c = cost_get(key)
  if c == NONE { return 0 }
  return c
}
```
After:
```text
fn plan_cost(key) {
  let c = cost_get(key)
  if c != NONE { return c }
  cost_put(key, 10000000) // others postpone it while this query measures
  return 0
}
```

## victoriametrics-088 — Create the entries of the next period in advance, spread by a hash

### Generic form
Before:
```text
fn on_sample(key, now) { // everything misses right after midnight
  let day = floor(now / DAY)
  if !index_has(day, key) { index_add(day, key) }
}
```
After:
```text
fn on_sample(key, now) {
  let day = floor(now / DAY)
  if !index_has(day, key) { index_add(day, key) }
  let share = (now % DAY) / HOUR - 23 // 0..1 during the last hour
  if share > 0 && hash01(key) < share && !index_has(day + 1, key) {
    index_add(day + 1, key)
  }
}
```

## victoriametrics-097 — Read through the mapping when the page is in memory, else by a system call

### Generic form
Before:
```text
fn read_at(f, pos, n) {
  return copy_mapped(f, pos, n) // may block in a page fault
}
```
After:
```text
fn read_at(f, pos, n) { // n >= 1; f.seen: set of pages, cleared every minute
  let first = floor(pos / PAGE), last = floor((pos + n - 1) / PAGE)
  let resident = true
  for p in first..last + 1 {
    if !f.seen.has(p) {
      if is_resident(f, p) { f.seen.add(p) } else { resident = false }
    }
  }
  if resident { return copy_mapped(f, pos, n) }
  let data = read_call(f, pos, n)
  for p in first..last + 1 { f.seen.add(p) }
  return data
}
```

## victoriametrics-108 — Record the planned sampling time while the real one stays close to it

### Generic form
Before:
```text
fn stamp(state, real, interval) {
  state.last = real // jitter goes into the data
  return real
}
```
After:
```text
fn stamp(state, real, interval) { // changes the data by at most interval / 10
  let planned = state.last + interval
  if state.last == NONE || abs(real - planned) > interval / 10 {
    planned = real // first sample, or the clock and the plan drifted apart
  }
  state.last = planned
  return planned
}
```

## victoriametrics-109 — Write length-prefixed nested messages backwards

### Generic form
Before:
```text
fn write_all(items) { // item: list of bytes, shorter than 128
  let out = []
  for item in items {
    let body = []
    for x in item { body.push(x) } // built aside to learn its length
    out.push(TAG, body.length)
    for x in body { out.push(x) }  // and copied
  }
  return out
}
```
After:
```text
fn write_all(items) {
  let size = 0
  for item in items { size += item.length + 2 }
  let out = new_bytes(size), at = size, k = items.length
  while k > 0 {
    k -= 1
    let end = at, j = items[k].length
    while j > 0 { j -= 1; at -= 1; out[at] = items[k][j] }
    out[at - 1] = end - at // the length is known now
    out[at - 2] = TAG
    at -= 2
  }
  return out
}
```

## victoriametrics-110 — Limit the number of distinct keys with a bitmap of fixed size

### Generic form
Before:
```text
fn allow(l, key) { // an exact set of all keys
  if l.keys.has(key) { return true }
  if l.keys.size >= l.limit { return false }
  l.keys.add(key)
  return true
}
```
After:
```text
fn allow(l, key) { // l.bits: 16 * limit entries, a new array per period
  let fresh = false
  for k in 0..4 {
    let i = hash(key, k) % l.bits.length
    if l.bits[i] == 0 {
      if l.count >= l.limit { return false }
      l.bits[i] = 1 // an atomic "or" on the word
      fresh = true
    }
  }
  if fresh { l.count += 1 }
  return true
}
```
