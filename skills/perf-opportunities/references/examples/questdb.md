# Before/after examples for questdb cards (23 cards)

Each `## <card id>` section holds one or more examples. A "Generic form" example is language-neutral pseudocode of the technique; the others are real changes, cut down to the lines that show the technique and distilled from the cited commits, not verbatim. Fetch one card's examples with:
awk '/^## questdb-NNN /{p=1;print;next} /^## /{p=0} p' questdb.md

## questdb-001 — Run only the radix passes that the range of the values needs

### Generic form
Before:
```text
fn sort_keys(keys) {
  let src = keys.slice(), dst = new_keys(keys.length)
  for pass in 0..4 { // all bytes of a 32-bit key
    byte_pass(src, dst, pass * 8, 0)
    let t = src
    src = dst
    dst = t
  }
  return src
}
```
After:
```text
// byte_pass(src, dst, shift, lo): stable pass by bits shift..shift+8 of key - lo
fn sort_keys(keys) {
  if keys.length < 2 { return keys.slice() }
  let lo = min_of(keys), range = max_of(keys) - lo // no overflow here
  let src = keys.slice(), dst = new_keys(keys.length), shift = 0
  while shift < 32 && range >= power_of_2(shift) {
    byte_pass(src, dst, shift, lo)
    let t = src
    src = dst
    dst = t
    shift += 8
  }
  return src
}
```

## questdb-005 — Partition by the top byte in place, and skip bytes that are all equal

### Generic form
Before:
```text
fn sort(list, byte) { // list[i]: array of KEY_BYTES bytes
  if list.length < 2 || byte == KEY_BYTES { return list }
  let buckets = new_lists(256), out = []
  for e in list { buckets[e[byte]].push(e) } // a copy of all entries
  for b in buckets { append(out, sort(b, byte + 1)) }
  return out
}
```
After:
```text
fn sort_range(list, lo, hi, byte) {
  let ends = null
  loop { // skip bytes with only one value
    if hi - lo < SMALL || byte == KEY_BYTES { return sort_small(list, lo, hi) }
    ends = bucket_ends(list, lo, hi, byte)     // ends[b]: end of bucket b
    let b = list[lo][byte]
    if bucket_begin(ends, b, lo) > lo || ends[b] < hi { break }
    byte += 1
  }
  permute_in_place(list, lo, ends, byte)       // swap cycles, each entry moves once
  for b in 0..256 {
    sort_range(list, bucket_begin(ends, b, lo), ends[b], byte + 1)
  }
}
```

## questdb-007 — Look for sorted runs with a few probes before you sort

### Generic form
Before:
```text
fn sort(list) {
  return full_sort(list) // the same work for sorted input
}
```
After:
```text
fn sort(list) {
  let n = list.length
  if n < SMALL { return full_sort(list) }
  let step = max(1, floor(n / floor(log2(n)))), i = 0, runs = []
  while i < n {
    let probe = min(i + step, n - 1), lo = probe, hi = probe + 1
    while lo > i && list[lo - 1] <= list[lo] { lo -= 1 }
    while hi < n && list[hi - 1] <= list[hi] { hi += 1 }
    if hi - lo < step && !(lo == i && hi == n) { return full_sort(list) }
    if lo > i { runs.push(full_sort(list.slice(i, lo))) }
    runs.push(list.slice(lo, hi))
    i = hi
  }
  return merge_runs(runs) }
```

## questdb-010 — Aggregate ordered keys as a stream, without a hash table

### Generic form
Before:
```text
fn sum_by_bucket(rows, width) {
  let sums = new Map()
  for row in rows {
    let bucket = floor(row.time / width) * width
    sums.set(bucket, (sums.get(bucket) || 0) + row.value)
  }
  return entries(sums)
}
```
After:
```text
fn sum_by_bucket(rows, width) { // rows ascending by time
  let out = [], bucket = 0, end = -INFINITY, sum = 0
  for row in rows {
    if row.time >= end {
      if end > -INFINITY { out.push([bucket, sum]) }
      bucket = floor(row.time / width) * width
      end = bucket + width
      sum = 0
    }
    sum += row.value
  }
  if end > -INFINITY { out.push([bucket, sum]) }
  return out
}
```

## questdb-012 — Search forward in leaps sized by the expected distance

### Generic form
Before:
```text
fn find_all(list, keys) { // first index with list[i] >= key, for each key
  let out = []
  for key in keys { out.push(lower_bound(list, key, 0, list.length)) }
  return out
}
```
After:
```text
fn find_all(list, keys) { // keys ascending
  let out = [], from = 0, n = list.length
  let leap = max(MIN_LEAP, floor(n / max(1, keys.length)))
  for key in keys {
    let hi = from
    while hi < n && list[hi] < key { // leaps until the key is passed
      from = hi + 1
      hi += leap
    }
    from = lower_bound(list, key, from, min(hi, n))
    out.push(from)
  }
  return out
}
```

## questdb-013 — Walk a chain of ascending blocks from its tail and look only at the first value

### Generic form
Before:
```text
fn last_at_most(tail, limit) { // blocks: { values, prev }, ascending
  let block = tail
  while block != null {
    for k in 1..=block.values.length { // each value from the end
      let v = block.values[block.values.length - k]
      if v <= limit { return v }
    }
    block = block.prev
  }
  return -1
}
```
After:
```text
fn last_at_most(tail, limit) { // no block is empty
  let block = tail
  while block != null && block.values[0] > limit { block = block.prev }
  if block == null { return -1 }
  return search_last_at_most(block.values, limit)
}
```

## questdb-014 — Remember every key that a backward scan passes

### Generic form
Before:
```text
fn join(left, right) { // both ascending by time; newest right row with same key
  return left.map(l => {
    for k in 1..=right.length {
      let i = right.length - k
      if right[i].time <= l.time && right[i].key == l.key { return i }
    }
    return -1
  })
}
```
After:
```text
fn join(left, right) {
  let newer = new Map(), older = new Map(), hi = 0, lo = 0, out = []
  for l in left {
    if out.length == 0 { hi = count_until(right, l.time); lo = hi } // no row read
    while hi < right.length && right[hi].time <= l.time {
      newer.set(right[hi].key, hi); hi += 1
    }
    while !newer.has(l.key) && !older.has(l.key) && lo > 0 {
      lo -= 1 // rows go backward, so the first one seen is the newest
      if !older.has(right[lo].key) { older.set(right[lo].key, lo) }
    }
    out.push(newer.get(l.key) ?? older.get(l.key) ?? -1)
  }
  return out
}
```

## questdb-015 — Store a search result with the range for which it holds

### Generic form
Before:
```text
fn latest(keys, key, from) { // newest i <= from with keys[i] == key, or -1
  let i = from
  while i >= 0 && keys[i] != key { i -= 1 }
  return i
}
```
After:
```text
fn latest(keys, key, from) { // for each key, from never goes down
  let known = memo.get(key) // { found, upto }: true for found..=upto
  let stop = known ? known.upto : -1
  let i = from
  while i > stop && keys[i] != key { i -= 1 }
  if known && i <= stop { i = known.found }
  memo.set(key, { found: i, upto: from })
  return i
}
```

## questdb-018 — Split quoted text for parallel parsing by counting quotes

### Generic form
Before:
```text
fn record_starts(text, chunks) { // first record start in each chunk; one long scan
  let quotes = 0, out = []
  for c in chunks {
    let found = -1
    for i in c.lo..c.hi {
      if text[i] == '"' { quotes += 1 }
      if text[i] == '\n' && quotes % 2 == 0 && found < 0 { found = i + 1 }
    }
    out.push(found)
  }
  return out
}
```
After:
```text
fn scan(text, c) { // runs in parallel, needs nothing from other chunks
  let quotes = 0, first = [-1, -1] // by parity of the quotes in this chunk
  for i in c.lo..c.hi {
    if text[i] == '"' { quotes += 1 }
    if text[i] == '\n' && first[quotes % 2] < 0 { first[quotes % 2] = i + 1 }
  }
  return { quotes, first }
}
fn record_starts(text, chunks) {
  let before = 0
  return in_parallel(chunks, c => scan(text, c)).map(s => {
    let start = s.first[before % 2] // the sum of both parities must be even
    before += s.quotes
    return start })
}
```

## questdb-022 — Carry a filter over to the other side of a join

### Generic form
Before:
```text
fn join(left, right, id) {
  let table = group_by_id(right) // holds rows that can never match
  let out = []
  for l in left {
    if l.id != id { continue }
    for r in table.get(l.id) || [] { out.push([l, r]) }
  }
  return out
}
```
After:
```text
fn join(left, right, id) { // l.id == r.id and l.id == id, so r.id == id
  let table = group_by_id(right.filter(r => r.id == id)) // can use an index
  let out = []
  for l in left {
    if l.id != id { continue }
    for r in table.get(l.id) || [] { out.push([l, r]) }
  }
  return out
}
```

## questdb-026 — Read minimum, maximum, first and last of a sorted column from its ends

### Generic form
Before:
```text
fn range_of(times, keep) {
  let lo = null, hi = null
  for i in 0..times.length {
    if !keep(i) { continue }
    if lo == null || times[i] < lo { lo = times[i] }
    if hi == null || times[i] > hi { hi = times[i] }
  }
  return [lo, hi]
}
```
After:
```text
fn range_of(times, keep) { // times ascending
  let i = 0, j = times.length - 1
  while i <= j && !keep(i) { i += 1 }
  if i > j { return [null, null] }
  while !keep(j) { j -= 1 }
  return [times[i], times[j]]
}
```

## questdb-027 — Scan backward when only the last rows are wanted

### Generic form
Before:
```text
fn last_n(rows, n, matches) {
  let all = rows.filter(matches)
  return all.slice(max(0, all.length - n))
}
```
After:
```text
fn last_n(rows, n, matches) {
  let out = [], i = rows.length
  while i > 0 && out.length < n {
    i -= 1
    if matches(rows[i]) { out.push(rows[i]) }
  }
  return out.reverse()
}
```

## questdb-032 — Hold the newest rows back in a sorted side area

### Generic form
Before:
```text
fn add_batch(store, rows) { // store.main: ascending
  store.main = merge(store.main, sorted(rows)) // rewrites main
}
fn all(store) { return store.main }
```
After:
```text
fn add_batch(store, rows) { // main and lag ascending, all of main <= all of lag
  let cut = store.main.length
  let lag = merge(store.lag, sorted(rows))
  if lag.length > 0 && cut > 0 && lag[0] < store.main[cut - 1] { // very late rows
    lag = merge(store.main, lag)
    store.main = []
  }
  let ready = max(0, lag.length - KEEP)
  append(store.main, lag.slice(0, ready)) // only appends in the usual case
  store.lag = lag.slice(ready)
}
fn all(store) { return store.main.concat(store.lag) }
```

## questdb-033 — Split a large sorted file before the changed part

### Generic form
Before:
```text
fn insert(parts, rows) { // parts: sorted lists in time order
  let i = part_of(parts, rows[0])
  parts[i] = write_file(merge(parts[i], rows)) // rewrites all rows of the part
}
```
After:
```text
fn insert(parts, rows) { // rows ascending, all belong into part i
  let i = part_of(parts, rows[0]), part = parts[i]
  let cut = count_less(part, rows[0])
  if cut >= MIN_PREFIX && cut > part.length - cut {
    let tail = write_file(merge(part.slice(cut), rows))
    parts.splice(i, 1, shorten(part, cut), tail) // the prefix keeps its file
  } else {
    parts[i] = write_file(merge(part, rows))
  }
  if parts.length > MAX_PARTS { join_small_parts(parts) } // later, in one go
}
```

## questdb-041 — Join dictionary columns by translating the codes, not by comparing text

### Generic form
Before:
```text
fn matches(left, right) { // { codes, words }; pairs of rows with equal text
  let out = []
  for i in 0..left.codes.length {
    for j in 0..right.codes.length {
      let text = left.words[left.codes[i]]
      if text == right.words[right.codes[j]] { out.push([i, j]) }
    }
  }
  return out
}
```
After:
```text
fn matches(left, right) {
  let to = new_array(left.words.length, UNKNOWN), out = []
  for i in 0..left.codes.length {
    let code = left.codes[i]
    if to[code] == UNKNOWN { to[code] = right.words.indexOf(left.words[code]) }
    if to[code] < 0 { continue } // absent on the other side, also stored
    for j in 0..right.codes.length {
      if to[code] == right.codes[j] { out.push([i, j]) }
    }
  }
  return out
}
```

## questdb-042 — Keep the bounds of the last time bucket and test them first

### Generic form
Before:
```text
fn buckets(times) {
  return times.map(t => bucket_of(t).start) // full calendar work for each row
}
```
After:
```text
fn buckets(times) {
  let start = 0, end = 0 // empty range: the first row always misses
  return times.map(t => {
    if t < start || t >= end {
      let b = bucket_of(t)
      start = b.start
      end = b.end // each time in start..end has this same bucket
    }
    return start
  })
}
```

## questdb-047 — Put the source of a merged row in the top bit of its index

### Generic form
Before:
```text
fn merge_column(plan, old_rows, new_rows) { // plan: { from_new, row }
  let out = []
  for p in plan {
    if p.from_new { out.push(new_rows[p.row]) }
    else { out.push(old_rows[p.row]) }
  }
  return out
}
```
After:
```text
fn pack(from_new, row) { // row < 2^31; the same works with 64 bits
  return ((from_new ? 0x80000000 : 0) | row) >>> 0
}
fn merge_column(plan, old_rows, new_rows) { // plan: packed words
  let sources = [old_rows, new_rows], out = []
  for w in plan {
    out.push(sources[w >>> 31][w & 0x7fffffff])
  }
  return out
}
```

## questdb-050 — Group by the base column and compute the derived keys afterwards

### Generic form
Before:
```text
fn group(xs) {
  let table = new Map()
  for x in xs {
    let key = [x, x - 1, x - 2].join() // computed and hashed for each row
    let g = table.get(key)
    if !g { g = [x, x - 1, x - 2, 0]; table.set(key, g) }
    g[3] += 1
  }
  return [...table.values()]
}
```
After:
```text
fn group(xs) { // the derived keys depend on x only and x itself is a key
  let table = new Map()
  for x in xs { table.set(x, (table.get(x) || 0) + 1) }
  return [...table].map(e => [e[0], e[0] - 1, e[0] - 2, e[1]])
}
```

## questdb-051 — Take the shortest digits of a floating-point number as an integer, not as text

### Generic form
Before:
```text
fn to_decimal(v) { // finite v; result: digits * 10^exponent, no zeros at the end
  let text = to_shortest_text(v)
  return parse_decimal(text)
}
```
After:
```text
fn to_decimal(v) {
  if v == truncate(v) && abs(v) < 2 ** 53 { // whole number: exact, no search
    return strip_zeros(v + 0, 0) // v + 0 turns -0 into 0
  }
  let r = shortest_digits(v) // the integer core of the print routine
  return { digits: r.digits, exponent: r.exponent }
}
fn strip_zeros(digits, exponent) {
  while digits != 0 && digits % 10 == 0 { digits = digits / 10; exponent += 1 }
  return { digits, exponent }
}
```

## questdb-065 — Test a set of prefixes as pairs of mask and value

### Generic form
Before:
```text
fn inside(code, areas) { // codes of BITS bits; area: { bits, length }
  for a in areas {
    let same = true
    for k in 0..a.length { // compares the prefix bit by bit
      let x = (code >>> (BITS - 1 - k)) & 1
      if x != ((a.bits >>> (a.length - 1 - k)) & 1) { same = false; break }
    }
    if same { return true }
  }
  return false
}
```
After:
```text
fn prepare(areas) { // once; length is 1..=BITS, BITS < 32
  return areas.map(a => {
    let rest = BITS - a.length
    return { value: a.bits << rest, mask: ((1 << a.length) - 1) << rest }
  })
}
fn inside(code, pairs) {
  let hit = false
  for p in pairs { hit = hit || (code & p.mask) == p.value }
  return hit
}
```

## questdb-068 — Use a table made for the exact key width, with zero as the empty mark

### Generic form
Before:
```text
fn add(map, key, n) { // general map: keys as byte lists in a heap
  let bytes = to_bytes(key)
  let i = hash_bytes(bytes) & map.mask
  while map.slots[i] != null && !equal_bytes(map.slots[i].bytes, bytes) {
    i = (i + 1) & map.mask
  }
  if map.slots[i] == null { map.slots[i] = { bytes, sum: 0 } }
  map.slots[i].sum += n
}
```
After:
```text
fn add(map, key, n) { // map.cells: [key, sum] for each slot, all zero at first
  if key == 0 {
    map.has_zero = true
    map.zero_sum += n
    return
  }
  let i = hash(key) & map.mask
  while map.cells[2 * i] != 0 && map.cells[2 * i] != key { i = (i + 1) & map.mask }
  map.cells[2 * i] = key
  map.cells[2 * i + 1] += n
}
```

## questdb-087 — Let the requesting thread wait briefly before it takes tasks back

### Generic form
Before:
```text
fn collect(job) { // the owner always takes a task if there is one
  while job.finished < job.count {
    if !run_one(job) { pause(job) }
  }
}
```
After:
```text
fn collect(job) {
  while job.finished < job.count {
    if others_are_working(job) || !run_one(job) { pause(job) }
  }
}
fn others_are_working(job) {
  for i in 0..PATIENCE {
    if job.started - job.finished >= ENOUGH { return true }
    pause(job) // gives other workers time to begin
  }
  return false
}
```

## questdb-089 — Give the queue slot back before you run the task

### Generic form
Before:
```text
fn run_next(q) {
  let at = claim(q) // -1 if nothing waits
  if at < 0 { return false }
  work(q.slots[at % q.size].part) // the slot stays taken for all this time
  release(q, at)
  finished()
  return true
}
```
After:
```text
fn run_next(q) {
  let at = claim(q)
  if at < 0 { return false }
  let part = q.slots[at % q.size].part // copy what the task needs
  release(q, at) // from here on the slot may hold another task
  work(part)
  finished() // counts down a latch of the query, in any order
  return true
}
```
