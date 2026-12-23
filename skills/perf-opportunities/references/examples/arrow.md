# Before/after examples for arrow cards (26 cards)

Each `## <card id>` section holds one or more examples. A "Generic form" example is language-neutral pseudocode of the technique; the others are real changes, cut down to the lines that show the technique and distilled from the cited commits, not verbatim. Fetch one card's examples with:
awk '/^## arrow-NNN /{p=1;print;next} /^## /{p=0} p' arrow.md

## arrow-001 — Take the count from the finished bitmap, not inside the loop that makes it

### Generic form
Before:
```text
fn mask_to_valid(mask, valid, n) {        // returns the number of nulls
  let nulls = 0
  for i in 0..n {
    if mask[i] != 0 { nulls += 1; set_bit(valid, i, 0) }
    else { set_bit(valid, i, 1) }
  }
  return nulls
}
```
After:
```text
fn mask_to_valid(mask, valid, n) {        // returns the number of nulls
  pack_bits(valid, n, i => mask[i] == 0)   // one job: make the bits, eight at a time
  return n - count_ones(valid, n)          // second pass reads 1/8 of a byte per slot
}
```

## arrow-002 — When looking for the n-th hit, scan in strides of the hits still missing

### Generic form
Before:
```text
fn find_end(starts, from, n, wanted) {      // starts[i]: 1 when a record begins at i
  let seen = 0, i = from
  while i < n {
    if starts[i] == 1 {
      seen += 1
      if seen == wanted { return i }
    }
    i += 1
  }
  return n                                   // fewer than wanted, wanted > 0
}
```
After:
```text
fn find_end(starts, from, n, wanted) {      // starts[i]: 1 when a record begins at i
  let seen = 0, i = from
  while i < n {
    let end = min(n, i + (wanted - seen))    // cannot find more than that in so many slots
    for k in i..end { seen += starts[k] }    // plain sum, no exit inside
    i = end
    if seen == wanted { return i - 1 }       // then the last slot was the wanted start
  }
  return n                                   // fewer than wanted, wanted > 0
}
```

## arrow-007 — Find good encoder settings on a sample, then try only the winners per block

### Generic form
Before:
```text
fn choose(blocks, settings, cost) {
  let picks = []
  for b in blocks { push(picks, best_of(settings, b, cost)) }      // tries every setting
  return picks
}
```
After:
```text
fn choose(blocks, settings, cost) {              // may pick a slightly worse one, by design
  let wins = array(length(settings), 0)
  for k in 0..length(blocks) step 8 {            // every eighth block, a few values of it
    wins[best_of(settings, thin(blocks[k]), cost)] += 1
  }
  let few = top_indexes(wins, 5).filter(s => wins[s] > 0)
  return blocks.map(b => best_of(few, b, cost))
}
fn best_of(list, block, cost) {                  // list: indexes of settings
  let best = list[0]
  for s in list { if cost(block, s) < cost(block, best) { best = s } }
  return best
}
```

## arrow-011 — Count distinct values by sorting a copy and measuring runs

### Generic form
Before:
```text
fn most_common(x) {                       // smallest value among equal counts
  let counts = new_map(), best = none
  for v in x { counts.set(v, (counts.get(v) ?? 0) + 1) }      // a probe per value
  for [v, c] in counts {
    if best == none || c > best.count || (c == best.count && v < best.value) {
      best = { value: v, count: c }
    }
  }
  return best
}
```
After:
```text
fn most_common(x) {                       // smallest value among equal counts
  let s = sorted_copy(x), best = none, i = 0
  while i < length(s) {
    let end = i + 1
    while end < length(s) && s[end] == s[i] { end += 1 }      // sequential scan
    if best == none || end - i > best.count { best = { value: s[i], count: end - i } }
    i = end
  }
  return best
}
```

## arrow-017 — Sort by the first key and visit the next key only inside ties

### Generic form
Before:
```text
fn sort_rows(rows, columns) {
  return stable_sort(rows, (p, q) => {
    for c in columns {                      // goes through the columns in each compare
      if c[p] != c[q] { return c[p] - c[q] }
    }
    return 0
  })
}
```
After:
```text
fn sort_rows(rows, columns) {               // sorts in place and returns rows
  sort_range(rows, 0, length(rows), columns, 0)
  return rows
}
fn sort_range(rows, from, to, columns, k) {
  if to - from < 2 || k == length(columns) { return }
  let c = columns[k], start = from
  stable_sort_part(rows, from, to, (p, q) => c[p] - c[q])       // one typed column
  for i in from + 1..to + 1 {
    if i == to || c[rows[i]] != c[rows[start]] {
      sort_range(rows, start, i, columns, k + 1)                // only equal values
      start = i
    }
  }
}
```

## arrow-018 — Compare nested columns by ranges and not element by element

### Generic form
Before:
```text
fn equal_lists(a, b, n) {                  // n lists, a.start holds n + 1 offsets
  for i in 0..n {
    let len = a.start[i + 1] - a.start[i]
    if len != b.start[i + 1] - b.start[i] { return false }
    if !equal_range(a.items, a.start[i], b.items, b.start[i], len) { return false }
  }
  return true
}
```
After:
```text
fn equal_lists(a, b, n) {                  // n lists without gaps between them
  if n == 0 { return true }
  let shift = b.start[0] - a.start[0]
  for i in 1..n + 1 {
    if b.start[i] - a.start[i] != shift { return false }      // same lengths, no items read
  }
  return equal_range(a.items, a.start[0], b.items, b.start[0], a.start[n] - a.start[0])
}
```

## arrow-024 — Reject a whole folder with one test

### Generic form
Before:
```text
fn select_files(files, may_match) {
  let out = []
  for f in files {
    if may_match(f.folders) { push(out, f.name) }      // whole condition, for each file
  }
  return out
}
```
After:
```text
fn select_files(nodes, may_match) {      // depth-first order, end: index after the subtree
  let out = [], i = 0
  while i < length(nodes) {
    let node = nodes[i]
    if node.is_file { push(out, node.name) }
    else if !may_match(node.folders) { i = node.end; continue }     // skips all of it
    i += 1
  }
  return out
}
```

## arrow-026 — Keep the lookup table of a growing union and add to it

### Generic form
Before:
```text
fn merge_all(dictionaries) {
  let merged = [], maps = []
  for d in dictionaries {
    let index = build_index(merged)            // hashes all earlier entries again
    push(maps, d.map(word => add(index, merged, word)))
  }
  return [merged, maps]
}
```
After:
```text
fn merge_all(dictionaries) {
  let merged = [], maps = []
  let index = build_index(merged)              // lives as long as the merge
  for d in dictionaries { push(maps, d.map(word => add(index, merged, word))) }
  return [merged, maps]
}
```

## arrow-032 — Find the end of a document by its structure only

### Generic form
Before:
```text
fn end_of_first(data, n) {
  let result = parse_document(data, 0, n)          // builds or checks each value
  return result.complete ? result.end : 0
}
```
After:
```text
fn end_of_first(data, n) {              // one object, no text around it
  let depth = 0, in_text = false, i = 0
  while i < n {
    let c = data[i]
    if in_text {
      if c == "\\" { i += 1 }             // the next byte is escaped
      else if c == "\"" { in_text = false }
    } else if c == "\"" { in_text = true }
    else if is_open(c) { depth += 1 }          // curly or square
    else if is_close(c) { depth -= 1; if depth == 0 { return i + 1 } }
    i += 1
  }
  return 0                              // syntax errors are found later, by the parser
}
```

## arrow-036 — Keep the list of links on the side that has to be cleaned up

### Generic form
Before:
```text
fn use(object, client) { object.clients.add(client) }
fn disconnect(client, objects) {
  for o in objects {                                     // every object in the store
    if o.clients.delete(client) && o.clients.size == 0 { unused(o) }
  }
}
```
After:
```text
fn use(object, client) {
  if !client.held.has(object) {
    client.held.add(object)
    object.count += 1                    // a number replaces the set in each object
  }
}
fn disconnect(client) {
  for o in client.held {                                 // only what this client held
    o.count -= 1
    if o.count == 0 { unused(o) }
  }
  client.held.clear()
}
```

## arrow-041 — Take a side result out of a shared scan if most callers do not use it

### Generic form
Before:
```text
fn next_records(levels, at, wanted) {
  let records = 0, values = 0, i = at
  while i < length(levels.rep) {
    if levels.rep[i] == 0 { if records == wanted { break } records += 1 }
    values += (levels.def[i] == levels.max)     // most callers count these again later
    i += 1
  }
  return { end: i, values: values }
}
```
After:
```text
fn next_records(levels, at, wanted) {
  let records = 0, i = at
  while i < length(levels.rep) {                // reads one array only
    if levels.rep[i] == 0 { if records == wanted { break } records += 1 }
    i += 1
  }
  return i
}
fn count_values(levels, from, to) {             // called by the one caller that needs it
  let values = 0
  for i in from..to { values += (levels.def[i] == levels.max) }
  return values
}
```

## arrow-044 — Write rows in storage format only for keys that are new

### Generic form
Before:
```text
fn group_ids(columns, n) {
  let rows = encode_rows(columns, all(n), n)       // every row is copied to one buffer
  let ids = []
  for i in 0..n { ids[i] = find_or_add(rows[i]) }
  return ids
}
```
After:
```text
fn group_ids(columns, n) {
  let ids = [], fresh = []
  for i in 0..n {
    ids[i] = find(columns, i)                      // compares cells with stored rows
    if ids[i] < 0 { push(fresh, i) }
  }
  let rows = encode_rows(columns, fresh, length(fresh))
  for k in 0..length(fresh) { ids[fresh[k]] = find_or_add(rows[k]) }    // may repeat
  return ids
}
```

## arrow-053 — Gather values at full width, then choose the storage width per group

### Generic form
Before:
```text
fn append(b, x) {                         // unsigned values, stored as 1, 2 or 4 bytes each
  let width = width_of(x)
  if width > b.width { widen(b, width) }                 // tested for each value
  store(b, x)
}
```
After:
```text
fn append(b, x) {
  b.waiting[b.count] = x                 // small fixed array of full-width values
  b.count += 1
  if b.count == length(b.waiting) { flush(b) }
}
fn flush(b) {                            // call it before anyone reads b
  let all = 0
  for i in 0..b.count { all = all | b.waiting[i] }       // highest bit of all values
  let width = width_of(all)
  if width > b.width { widen(b, width) }
  for i in 0..b.count { store(b, b.waiting[i]) }         // one loop for one width
  b.count = 0
}
```

## arrow-072 — In a binary search for the first match, do not test the neighbour

### Generic form
Before:
```text
fn first_match(v, n, key) {              // v is sorted
  let low = 0, high = n - 1
  while low <= high {
    let mid = low + ((high - low) >> 1)
    if v[mid] < key { low = mid + 1 }
    else if v[mid] > key { high = mid - 1 }
    else if mid == 0 || v[mid - 1] != key { return mid } // extra tests at each match
    else { high = mid - 1 }
  }
  return NONE
}
```
After:
```text
fn first_match(v, n, key) {              // v is sorted
  let low = 0, high = n - 1, found = NONE
  while low <= high {
    let mid = low + ((high - low) >> 1)
    if v[mid] < key { low = mid + 1 }
    else {
      if v[mid] == key { found = mid }   // may still get smaller
      high = mid - 1
    }
  }
  return found
}
```

## arrow-077 — Replace a running sum by a formula when all steps are equal

### Generic form
Before:
```text
fn decode_block(out, n, last, min_delta, width, packed) {
  let deltas = unpack(packed, width, n)
  for i in 0..n {
    last = u32(last + min_delta + deltas[i])     // value i needs value i - 1
    out[i] = last
  }
  return last
}
```
After:
```text
fn decode_block(out, n, last, min_delta, width, packed) {
  if width == 0 {                                // every stored delta is 0: a straight line
    for i in 0..n { out[i] = u32(last + (i + 1) * min_delta) }
    return u32(last + n * min_delta)
  }
  let deltas = unpack(packed, width, n)
  for i in 0..n {
    last = u32(last + min_delta + deltas[i])
    out[i] = last
  }
  return last
}
```

## arrow-081 — Compute variance of integers from exact sums in a single pass

### Generic form
Before:
```text
fn sum_of_squares(x, n) {                 // sum((x - mean)^2), n > 0
  let sum = 0.0, m2 = 0.0
  for i in 0..n { sum += x[i] }
  let mean = sum / n
  for i in 0..n { m2 += (x[i] - mean) * (x[i] - mean) }      // second pass over the data
  return m2
}
```
After:
```text
fn sum_of_squares(x, n) {                 // x: 32-bit integers, n > 0
  let sum = int64(0), squares = int128(0)
  for i in 0..n { sum += int64(x[i]); squares += int128(x[i]) * int128(x[i]) }
  let product = int128(sum) * int128(sum), count = int128(n)
  let whole = squares - product / count                // exact integers up to here
  return float(whole) - float(product % count) / n     // one rounding at the very end
}
```

## arrow-092 — Store "equal to the one before" in a spare bit of the sorted index

### Generic form
Before:
```text
fn dense_rank(order, x, out) {             // order: row numbers sorted by x
  let rank = 0
  for k in 0..length(order) {
    if k == 0 || x[order[k]] != x[order[k - 1]] { rank += 1 }
    out[order[k]] = rank
  }
}                                          // one copy per value type and per rank rule
```
After:
```text
let TIE = 1 << 31                          // row numbers stay under 2^31
fn mark_ties(order, x) {                   // the only part that knows the type of x
  let last = none
  for k in 0..length(order) {
    let v = x[order[k]]
    if k > 0 && v == last { order[k] = order[k] | TIE }
    last = v
  }
}
fn dense_rank(order, out) {                // reads no values, one copy for all types
  let rank = 0
  for o in order { rank += (o & TIE) == 0; out[o & ~TIE] = rank }
}
```

## arrow-097 — Check the index before the read and not the value after it

### Generic form
Before:
```text
fn get_part(data, offsets, i) {
  let from = offsets[i], to = offsets[i + 1]             // may read past the end
  if from == none || to == none { return none }          // mixed types: number or none
  return part(data, from, to)
}
```
After:
```text
fn get_part(data, offsets, i) {          // i >= 0
  if i + 1 >= length(offsets) { return none }
  let from = offsets[i], to = offsets[i + 1]             // always small integers
  return part(data, from, to)
}
```

## arrow-098 — Compute a small group of flags first, then pack them into bits

### Generic form
Before:
```text
fn greater(a, b, out, n) {
  for i in 0..n step 8 {
    let byte = 0
    for k in 0..min(8, n - i) {
      if a[i + k] > b[i + k] { byte = byte | (1 << k) }     // compare and pack mixed
    }
    out[i / 8] = byte
  }
}
```
After:
```text
fn greater(a, b, out, n) {
  let flags = array(8, 0), whole = n - n % 8
  for i in 0..whole step 8 {
    for k in 0..8 { flags[k] = a[i + k] > b[i + k] }        // only compares: easy to vectorize
    out[i / 8] = flags[0] | (flags[1] << 1) | (flags[2] << 2) | (flags[3] << 3) |
      (flags[4] << 4) | (flags[5] << 5) | (flags[6] << 6) | (flags[7] << 7)
  }
  if whole < n {
    let byte = 0
    for k in 0..n - whole { byte = byte | ((a[whole + k] > b[whole + k]) << k) }
    out[whole / 8] = byte
  }
}
```

## arrow-100 — Validate a whole batch through its minimum and maximum

### Generic form
Before:
```text
fn to_flags(levels, n, top, flags) {
  for i in 0..n {
    if levels[i] < 0 || levels[i] > top { fail("level out of range") }
    flags[i] = levels[i] == top
  }
}
```
After:
```text
fn to_flags(levels, n, top, flags) {
  let low = 0, high = 0                       // 0 is always allowed, so n == 0 passes too
  for i in 0..n { low = min(low, levels[i]); high = max(high, levels[i]) }
  if low < 0 || high > top { fail("level out of range") }
  for i in 0..n { flags[i] = levels[i] == top }     // no exit: both loops vectorize
}
```

## arrow-114 — Choose the width of stored ids from the capacity of the table

### Generic form
Before:
```text
fn make_ids(slots) { return new Uint32Array(slots) }     // 4 bytes for ids below 200 too
fn grow_ids(ids, slots) {
  let bigger = make_ids(slots)
  for i in 0..length(ids) { bigger[i] = ids[i] }
  return bigger
}
```
After:
```text
fn make_ids(slots) {              // ids count entries, so they are always below slots
  if slots <= 256 { return new Uint8Array(slots) }
  if slots <= 65536 { return new Uint16Array(slots) }
  return new Uint32Array(slots)
}
fn grow_ids(ids, slots) {         // the width changes only here, never per insert
  let bigger = make_ids(slots)
  for i in 0..length(ids) { bigger[i] = ids[i] }
  return bigger
}
```

## arrow-115 — Allow a higher load in large hash tables than in small ones

### Generic form
Before:
```text
fn grow_at(slots) {
  return slots >> 1                     // half empty at any size
}
```
After:
```text
fn grow_at(slots) {                     // another limit, the same table contents
  if slots <= SMALL { return slots >> 1 }     // fits the cache: buy short probes
  return slots - (slots >> 2)                 // a cache miss costs more than a probe
}
```

## arrow-116 — Put the accessors into one shared type and only the index into each row

### Generic form
Before:
```text
fn make_row(table, r) {
  let row = {}
  for [c, name] in table.names.entries() {               // defines accessors per row
    define_getter(row, name, () => table.columns[c][r])
  }
  return row
}
```
After:
```text
fn make_row_type(table) {                // once per table
  let shape = {}
  for [c, name] in table.names.entries() {
    define_getter(shape, name, row => table.columns[c][row.index])
  }
  return shape
}
fn make_row(shape, r) {
  let row = object_with_prototype(shape)
  row.index = r                          // the only data of a row
  return row
}
```

## arrow-155 — Run the decoder once without input to learn what it reads

### Generic form
Before:
```text
fn load(file, wanted) {
  let body = file.read(0, file.size)                      // every column, wanted or not
  return decode((at, n) => slice(body, at, n), wanted)
}
```
After:
```text
fn note(ranges, at, n) {
  let last = ranges[length(ranges) - 1]
  if last != none && last.at + last.size == at { last.size += n }        // neighbours
  else { push(ranges, { at: at, size: n }) }
  return none
}
fn load(file, wanted) {                 // which bytes are read must not depend on the bytes
  let ranges = []
  decode((at, n) => note(ranges, at, n), wanted)           // dry run, no input
  let parts = file.read_many(ranges)
  return decode((at, n) => find_part(parts, at, n), wanted)
}
```

## arrow-161 — List a whole tree by prefix and not folder by folder

### Generic form
Before:
```text
fn list_all(folder, out) {
  for entry in list_folder(folder) {                     // at least one request per folder
    if entry.is_folder { list_all(entry.path, out) }
    else { push(out, entry.path) }
  }
  return out
}
```
After:
```text
fn list_all(folder, out) {               // same files, the order can differ
  let mark = none
  loop {
    let page = list_prefix(folder, mark)                 // up to 1000 keys of any depth
    for path in page.keys { push(out, path) }
    if page.next == none { return out }
    mark = page.next
  }
}
```

## arrow-169 — Decode run-length flags straight into the bitmap

### Generic form
Before:
```text
fn read_valid(runs, n, valid) {
  let levels = array(n, 0), pos = 0
  for run in runs {                          // each flag becomes a 16-bit number
    for k in 0..run.length { levels[pos + k] = run.repeated ? run.value : get_bit(run.bits, k) }
    pos += run.length
  }
  for i in 0..n { set_bit(valid, i, levels[i] == 1) }     // and then a bit again
}
```
After:
```text
fn read_valid(runs, n, valid) {              // the run lengths add up to n
  let pos = 0
  for run in runs {
    if run.repeated { fill_bits(valid, pos, run.length, run.value) }
    else { copy_bits(run.bits, 0, valid, pos, run.length) }
    pos += run.length
  }
}
```
