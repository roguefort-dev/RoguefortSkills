# Before/after examples for velox cards (16 cards)

Each `## <card id>` section holds one or more examples. A "Generic form" example is language-neutral pseudocode of the technique; the others are real changes, cut down to the lines that show the technique and distilled from the cited commits, not verbatim. Fetch one card's examples with:
awk '/^## velox-NNN /{p=1;print;next} /^## /{p=0} p' velox.md

## velox-002 — Fill an open-addressing table less when many lookups miss

### Generic form
Before:
```text
fn needs_growth(used, capacity) {
  return used * 8 > capacity * 7 // 87.5 % full: long walks for keys that are missing
}
```
After:
```text
fn needs_growth(used, capacity) {
  return used * 10 > capacity * 7 // 70 % full
}
```

## velox-003 — Choose array, packed key or general hashing from the key ranges seen so far

### Generic form
Before:
```text
fn group_of(row, table) {
  let h = 0
  for c in 0..length(row) { h = mix(h, row[c]) }
  return table.find(h, row) // compares all columns on each candidate
}
```
After:
```text
fn group_of(row, table, low, span) { // span[c] = highest - lowest + 1 of column c
  let id = 0, scale = 1
  for c in 0..length(row) {
    let d = row[c] - low[c]
    if d < 0 || d >= span[c] { return table.widen(row) } // new range: new layout
    id += d * scale
    scale *= span[c]
  }
  if scale <= table.arrayLimit { return table.slots[id] }
  return table.find_number(id) // needs scale to fit the integer type
}
```

## velox-004 — Read short strings as integers so that number code can handle them

### Generic form
Before:
```text
fn id_of(s, ids) { // ids maps text to a small number
  return ids.get(text(s)) // hash and compare the bytes
}
```
After:
```text
fn as_number(s) { // s holds bytes, length <= 7
  let v = 0, first = 0
  for i in 0..length(s) {
    v = v * 256 + s[i]
    first = first * 256 + 1 // 1, 257, ...: how many strings are shorter
  }
  return first + v // a different range for each length
}
```

## velox-009 — Combine values in pairs so that an interpreted function sees large batches

### Generic form
Before:
```text
fn fold(values, combine) { // combine works on two lists; here always lists of one
  let sum = [values[0]]
  for i in 1..length(values) { sum = combine(sum, [values[i]]) }
  return sum[0]
}
```
After:
```text
fn fold(values, combine) { // values is not empty, combine is associative
  let v = values
  while length(v) > 1 {
    let left = v.filter((x, i) => i % 2 == 0 && i + 1 < length(v))
    let right = v.filter((x, i) => i % 2 == 1)
    let next = combine(left, right) // one call for all pairs
    if length(v) % 2 == 1 { next.push(v[length(v) - 1]) }
    v = next
  }
  return v[0]
}
```

## velox-026 — Find bits that never change with one OR and one AND over the data

### Generic form
Before:
```text
fn columns_to_search(values, width) { return width } // all bit positions
```
After:
```text
fn active_bits(values) { // 32-bit values, at least one
  let any = 0, all = -1
  for v in values { any |= v; all &= v }
  let varying = any & ~all // bits that differ somewhere
  if varying == 0 { return { low: 0, high: 0, fixed: values[0] } }
  return { low: lowest_bit(varying), high: highest_bit(varying) + 1, fixed: all & ~varying }
}
fn columns_to_search(values, width) {
  let r = active_bits(values)
  return r.high - r.low
}
```

## velox-031 — Cut a range out of encoded data without decoding it

### Generic form
Before:
```text
fn slice(runs, from, count) { // runs: [value, length]
  let rows = runs.flatMap(([v, n]) => array(n, v)) // unpacked
  return { runs: encode_runs(rows.slice(from, from + count)), skip: 0, rows: count }
}
```
After:
```text
fn slice(runs, from, count) { // count is at least 1
  let first = 0, start = 0
  while start + runs[first][1] <= from { start += runs[first][1]; first += 1 }
  let last = first, end = start
  while end < from + count { end += runs[last][1]; last += 1 }
  return { runs: runs.slice(first, last), skip: from - start, rows: count }
}
```

## velox-049 — Look into a compressed row set per batch and do not expand it first

### Generic form
Before:
```text
fn mark(set, from, count) { // set.runs: [start, length], sorted
  let all = set.runs.flatMap(([s, n]) => array(n, 0).map((x, k) => s + k)) // every row
  let bits = array(count, 0)
  for r in all { if r >= from && r < from + count { bits[r - from] = 1 } }
  return bits
}
```
After:
```text
fn mark(set, from, count) {
  let bits = array(count, 0), runs = set.runs
  let i = first_run_ending_after(runs, from) // binary search
  while i < length(runs) && runs[i][0] < from + count {
    let a = max(runs[i][0], from), b = min(runs[i][0] + runs[i][1], from + count)
    bits.fill(1, a - from, b - from)
    i += 1
  }
  return bits
}
```

## velox-070 — Manage a disk cache in large regions with counts that fade

### Generic form
Before:
```text
fn victim(entries) { // one record per small entry, holes of all sizes
  let old = entries[0]
  for e in entries { if e.lastUse < old.lastUse { old = e } }
  return old
}
```
After:
```text
fn touch(regions, i, state) {
  regions[i].score += 1
  state.reads += 1
  if state.reads % state.fadeEvery == 0 {
    for r in regions { r.score = floor(r.score * 15 / 16) }
  }
}
fn victim(regions) {
  let low = -1
  for i in 0..length(regions) {
    if regions[i].pins > 0 { continue } // somebody reads it
    if low < 0 || regions[i].score < regions[low].score { low = i }
  }
  return low // the whole region is cleared, -1 if all are in use
}
```

## velox-080 — Copy a fixed number of bytes and mask off what is too much

### Generic form
Before:
```text
fn read_short(data, lengths, at, size) { // size: inline capacity, 12
  return lengths.map(n => {
    let v = array(size, 0)
    for k in 0..n { v[k] = data[at + k] } // the length differs each time
    at += n
    return v
  })
}
```
After:
```text
fn read_short(data, lengths, at, size) { // data has "size" readable bytes after the end
  let out = []
  for n in lengths {
    let v = load_bytes(data, at, size) // fixed size
    out.push(keep_first(v, n))         // AND with a mask from a table
    at += n
  }
  return out
}
```

## velox-092 — Visit one source column at a time, even if the output is ordered by row

### Generic form
Before:
```text
fn to_rows(columns, n) { // bit r of columns[c].present is set if row r has key c
  let start = [0], keys = [], values = []
  for r in 0..n {
    for c in 0..length(columns) { // a jump to another column for each value
      let word = columns[c].present[r >> 5]
      if ((word >>> (r & 31)) & 1) == 1 { keys.push(c); values.push(columns[c].value[r]) }
    }
    start.push(length(keys))
  }
  return [start, keys, values]
}
```
After:
```text
fn to_rows(columns, n) {
  let start = array(n + 1, 0)
  for col in columns { for r in set_rows(col.present) { start[r + 1] += 1 } }
  for r in 0..n { start[r + 1] += start[r] }
  let at = start.slice(), keys = array(start[n], 0), values = array(start[n], 0)
  for c in 0..length(columns) { for r in set_rows(columns[c].present) {
    keys[at[r]] = c; values[at[r]] = columns[c].value[r]; at[r] += 1
  } }
  return [start, keys, values]
}
fn set_rows(present) { // shown as a list; in practice the loops run directly over the bits
  let rows = []
  for w in 0..length(present) {
    let bits = present[w]
    while bits != 0 { rows.push((w * 32) + lowest_bit(bits)); bits = bits & (bits - 1) }
  }
  return rows
}
```

## velox-094 — Turn day numbers into dates with a fixed row of multiplications

### Generic form
Before:
```text
fn date_of(day) { // days since 1970-01-01, day >= 0
  let y = 1970
  while day >= days_in_year(y) { day -= days_in_year(y); y += 1 }
  let m = 1
  while day >= days_in_month(y, m) { day -= days_in_month(y, m); m += 1 }
  return [y, m, day + 1]
}
```
After:
```text
fn date_of(day) { // valid from 0000-03-01 on; needs 64-bit products
  let n1 = 4 * (day + 719468) + 3 // days since 0000-03-01
  let century = floor(n1 / 146097)
  let n2 = 4 * floor((n1 % 146097) / 4) + 3
  let p = 2939745 * n2 // divides by 1461 through the high half
  let year = floor(p / 4294967296)
  let inYear = floor(floor((p % 4294967296) / 2939745) / 4)
  let n3 = 2141 * inYear + 197913
  let month = floor(n3 / 65536), dom = floor((n3 % 65536) / 2141)
  let late = inYear >= 306 ? 1 : 0 // January and February
  return [100 * century + year + late, month - 12 * late, dom + 1]
}
```

## velox-097 — Skip difference-coded values by adding up the differences

### Generic form
Before:
```text
fn skip(state, count) {
  for i in 0..count { next_value(state) } // each value depends on the last
}
```
After:
```text
fn skip(state, count) { // blocks: { low, width, deltas }
  while count > 0 {
    let b = state.blocks[state.block], n = min(count, state.blockSize - state.at)
    let sum = b.low * n // all of it if width is 0
    if b.width > 0 { for i in state.at..state.at + n { sum += b.deltas[i] } }
    state.last += sum
    state.at += n; count -= n
    if state.at == state.blockSize { state.block += 1; state.at = 0 }
  }
}
```

## velox-107 — Process packed 4-bit values as two vectors, the even and the odd ones

### Generic form
Before:
```text
fn merge_max(a, b) { // two 4-bit counters per byte
  for i in 0..2 * length(a) {
    let s = i & 1 ? 0 : 4
    let x = (a[i >> 1] >> s) & 15, y = (b[i >> 1] >> s) & 15
    if y > x { a[i >> 1] = (a[i >> 1] & ~(15 << s)) | (y << s) }
  }
}
```
After:
```text
fn merge_max(a, b) {
  for i in 0..length(a) { // one vector step per 32 bytes
    let high = max((a[i] >> 4) & 15, (b[i] >> 4) & 15)
    let low = max(a[i] & 15, b[i] & 15)
    a[i] = (high << 4) | low
  }
}
```

## velox-108 — Compute whole vectors and ignore the lanes that were not selected

### Generic form
Before:
```text
fn to_ids(values, selected, low, high, scale, out) {
  for i in 0..length(values) {
    if !selected[i] { continue } // row by row
    if values[i] < low || values[i] > high { return false }
    out[i] += (values[i] - low) * scale
  }
  return true
}
```
After:
```text
fn to_ids(values, selected, low, high, scale, out) { // out of other rows is undefined after
  for from in 0..length(values) step 4 { // four lanes
    let any = false, bad = false
    for k in from..min(from + 4, length(values)) {
      any = any || selected[k]
      bad = bad || (selected[k] && (values[k] < low || values[k] > high))
    }
    if !any { continue }
    if bad { return false }
    for k in from..min(from + 4, length(values)) { out[k] += (values[k] - low) * scale }
  }
  return true
}
```

## velox-154 — Read small files completely with the first request

### Generic form
Before:
```text
fn load(file, parts) { // tail, then the parts it points to
  let index = file.read(file.size - 16, 16)
  let out = [index]
  for [at, n] in parts(index) { out.push(file.read(at, n)) }
  return out
}
```
After:
```text
fn load(file, parts, limit) {
  let source = file
  if file.size <= limit { source = in_memory(file.read(0, file.size)) } // one trip
  let index = source.read(source.size - 16, 16)
  let out = [index]
  for [at, n] in parts(index) { out.push(source.read(at, n)) }
  return out
}
```

## velox-156 — Join only those reads that are about equally likely to be used

### Generic form
Before:
```text
fn requests(columns) { return [columns] } // everything ahead, in one group
```
After:
```text
fn requests(columns) { // columns: { name, asked, used }
  let groups = [[], [], []] // often, sometimes, rarely
  for c in columns {
    let share = c.asked == 0 ? 1 : c.used / c.asked
    groups[share >= 0.8 ? 0 : share >= 0.2 ? 1 : 2].push(c)
  }
  return groups.filter(g => length(g) > 0) // only the first may be fetched ahead
}
```
