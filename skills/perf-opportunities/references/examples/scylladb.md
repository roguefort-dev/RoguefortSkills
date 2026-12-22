# Before/after examples for scylladb cards (26 cards)

Each `## <card id>` section holds one or more examples. A "Generic form" example is language-neutral pseudocode of the technique; the others are real changes, cut down to the lines that show the technique and distilled from the cited commits, not verbatim. Fetch one card's examples with:
awk '/^## scylladb-NNN /{p=1;print;next} /^## /{p=0} p' scylladb.md

## scylladb-002 — Let the search tell whether it met an equal key

### Generic form
Before:
```text
fn find(keys, key) {
  let i = first_not_less(keys, key)
  if i < keys.length && compare(keys[i], key) == 0 { return i } // once more
  return -1
}
fn first_not_less(keys, key) {
  let low = 0, high = keys.length
  while low < high {
    let middle = (low + high) >> 1
    if compare(keys[middle], key) < 0 { low = middle + 1 } else { high = middle }
  }
  return low
}
```
After:
```text
fn find(keys, key) {
  let low = 0, high = keys.length, match = false
  while low < high {
    let middle = (low + high) >> 1
    let order = compare(keys[middle], key) // three results: < 0, 0, > 0
    if order < 0 { low = middle + 1 }
    else {
      high = middle
      if order == 0 { match = true } // some key is equal, so the first
    }                                // key not less than it is equal too
  }
  return match ? low : -1
}
```

## scylladb-007 — Put a table of offsets after entries of variable length

### Generic form
Before:
```text
// index = entries of different length, one after the other
fn find(index, count, key) {
  let p = 0, last = null
  for i in 0..count {
    let e = parse_entry(index, p)      // all entries up to the right one
    if e.first_key > key { return last }
    last = e
    p += e.size
  }
  return last
}
```
After:
```text
// index = entries, then the start of each entry in four bytes
fn find(index, count, key) {
  let low = 0, high = count            // the last entry with first_key <= key
  while low < high {
    let middle = (low + high) >> 1
    let start = read_u32(index, index.length - 4 * (count - middle))
    if parse_entry(index, start).first_key <= key { low = middle + 1 }
    else { high = middle }
  }
  if low == 0 { return null }
  return parse_entry(index, read_u32(index, index.length - 4 * (count - low + 1)))
}
```

## scylladb-010 — Build a filter again if its size estimate was wrong

### Generic form
Before:
```text
fn finish_file(writer) {
  // sized from an estimate made before the first row; when it was ten
  // times too small nearly every bit is set, and each lookup reads the file
  writer.save_filter(writer.filter)
}
```
After:
```text
fn finish_file(writer) {
  let best = bits_for(writer.key_count, WANTED_ERROR)
  let size = writer.filter.bit_count
  if size < best / 2 || size > best * 2 {
    let filter = new_filter(best)
    // the index of the new file has all keys, or their hashes
    for hash in writer.key_hashes() { filter.add_hash(hash) }
    writer.filter = filter
  }
  writer.save_filter(writer.filter)
}
```

## scylladb-012 — Put the result of a large merge at the level that fits its size

### Generic form
Before:
```text
fn merge_everything(files) {
  let level = 0
  for f in files { level = max(level, f.level) }
  return write_run(files, level) // may be too small or too large for it,
}                                // and is then moved again, file by file
```
After:
```text
// Level n holds up to FAN_OUT^n files of FILE_SIZE bytes.
fn merge_everything(files) {
  let left = ceil(total_bytes(files) / FILE_SIZE), level = 1
  while left > FAN_OUT { left = ceil(left / FAN_OUT); level += 1 }
  return write_run(files, level)
}
```

## scylladb-014 — After a few wins in a row, compare the winner with the runner-up only

### Generic form
Before:
```text
fn next(merge) {
  let best = merge.heap.pop()      // sinks and rises through the heap
  let row = best.next()
  if !best.at_end() { merge.heap.push(best) }
  return row
}
```
After:
```text
fn next(merge) { // merge.favourite: taken out of the heap, or null
  let heap = merge.heap, best = merge.favourite
  if best == null || (!heap.is_empty() && heap.top().key() < best.key()) {
    if best != null { heap.push(best) }  // it has lost
    best = heap.pop()
    merge.wins = best == merge.last ? merge.wins + 1 : 1
    merge.last = best
    merge.favourite = merge.wins >= 3 ? best : null // three in a row
  }
  let row = best.next()                  // a favourite costs one compare
  if best.at_end() { merge.favourite = null }
  else if best != merge.favourite { heap.push(best) }
  return row
}
```

## scylladb-015 — Limit the rate of each key with a small table and a random test

### Generic form
Before:
```text
fn accept(key, now) {       // an entry for each key ever seen, and a list of
  let times = seen.get_or_create(key)   // times in each
  while times.length > 0 && times[0] <= now - 1 { times.shift() }
  if times.length >= LIMIT { return false }
  times.push(now)
  return true
}
```
After:
```text
// entry.count: requests of this key, halved every second. At a steady rate r
// it levels off between r and 2r, about r / ln 2 on average.
fn accept(key, random) {                     // random in 0 ..< 1
  let entry = table.find_or_replace(key)     // fixed size, a few probes
  if entry == null { return true }           // no room: let it through
  entry.count += 1
  if entry.count <= 2 * LIMIT { return true }
  return entry.count * LN_2 * random < LIMIT // LIMIT of r on average
}
fn every_second() { table.halve_all_counts() }
fn every(n) { // called after n requests: rare keys leave the table, so that
  table.subtract_one_from_all() // only keys with more than 1/n of the
}                               // requests stay for long
```

## scylladb-024 — Reuse a recent result and return the time for which it holds

### Generic form
Before:
```text
fn on_flush_request() {   // from every machine, for every task
  await flush_all()
  return true
}
```
After:
```text
// The answer is the time up to which everything is flushed. The caller must
// use that time, not the time of its own request.
fn on_flush_request() {
  if now() - flushed_at > REUSE_TIME {
    let start = now()     // what comes in during the flush is not covered
    await flush_all()
    flushed_at = max(flushed_at, start)
  }
  return flushed_at
}
```

## scylladb-027 — Apply decay to a counter when it is used

### Generic form
Before:
```text
fn on_timer() {              // stops everything for the whole table
  for entry in table { entry.count = entry.count >> 1 }
}
fn add(entry) { entry.count += 1; return entry.count }
```
After:
```text
// entry.window: number of the window it was last brought up to date in,
// in WINDOW_BITS bits
fn on_timer() {
  window = (window + 1) & WINDOW_MASK
  // a few entries per tick, so that no window number is seen again before
  // the entry was visited: table.length / PER_TICK < 2^WINDOW_BITS
  for i in 0..PER_TICK { refresh(table[(hand + i) % table.length]) }
  hand = (hand + PER_TICK) % table.length
}
fn refresh(entry) {
  let age = (window - entry.window) & WINDOW_MASK
  entry.count = age < 32 ? entry.count >> age : 0
  entry.window = window
}
fn add(entry) { refresh(entry); entry.count += 1; return entry.count }
```

## scylladb-030 — Keep the hash of a value and hash the hashes

### Generic form
Before:
```text
fn digest_of_row(row, state) {
  for cell in row.cells {
    state = mix_bytes(state, cell.bytes)  // all bytes, on every read
  }
  return state
}
```
After:
```text
// The digest differs from one made over the plain bytes, so every machine
// that compares digests must use the same way.
fn digest_of_row(row, state) {
  for cell in row.cells {
    if cell.hash == null { cell.hash = hash_of(cell.bytes) } // first read
    state = mix_number(state, cell.hash)
  }
  return state
}
fn replace(row, i, bytes) {
  row.cells[i] = { bytes: bytes, hash: null } // a new value has no hash yet
}
```

## scylladb-031 — Cache single rows and mark where rows may be missing

### Generic form
Before:
```text
fn read_row(cache, group, row) { // a group is cached whole or not at all
  if !cache.has(group) { cache.set(group, load_whole_group(group)) }
  return cache.get(group).find(row)
}
```
After:
```text
// entries: ascending by row, the last one is the marker END (greater than
// all rows). entry.no_gap: every row between the previous entry and this
// one that exists on disk is present here.
fn read_row(entries, row) {
  let i = first_not_less(entries, row)
  if entries[i].row == row { return entries[i].value }
  if entries[i].no_gap { return null }     // known not to exist
  return load_one_row(entries, i, row)     // and insert it, no_gap = false
}
fn evict(entries, i) {                     // one row, never the marker END
  entries[i + 1].no_gap = false            // a row may be missing here now
  entries.remove(i)
}
```

## scylladb-036 — Do not fill the cache with expired data

### Generic form
Before:
```text
fn fill_cache(cache, rows) {
  for row in rows { cache.insert(row.key, row) } // expired rows push out
}                                               // rows that are asked for
```
After:
```text
fn fill_cache(cache, rows, now) {
  for row in rows {
    if row.expires > now { cache.insert(row.key, row) }
    // else: the reader skips it now, and the cache keeps "nothing between
    // the neighbours" only if that is true for older versions as well
    else { cache.mark_unknown_before(row.key) }
  }
}
```

## scylladb-038 — Keep the reader open between two pages of a result

### Generic form
Before:
```text
fn read_page(query, position) {
  let reader = open_reader(query, position) // finds files, reads the index
  let page = await reader.take(PAGE_SIZE)
  reader.close()
  return page
}
```
After:
```text
fn read_page(query, position) {
  // removed when taken, so two requests cannot use the same reader
  let reader = parked.remove(query.id)
  if reader != null && !reader.matches(query, position) {
    reader.close(); reader = null
  }
  if reader == null { reader = open_reader(query, position) }
  let page = await reader.take(PAGE_SIZE)
  if reader.at_end() { reader.close() } else { parked.add(query.id, reader, PARK_TIME) }
  return page
}
fn on_memory_needed() { // a parked reader is only a shortcut
  let reader = parked.remove_oldest()
  if reader != null { reader.close() }
}
```

## scylladb-047 — Write into a scratch buffer to learn the length

### Generic form
Before:
```text
fn write_record(out, record) {
  out.write_u32(size_of(record)) // walks all fields to add up the sizes
  write_fields(out, record)      // and walks them again
}
```
After:
```text
// One scratch buffer for each writer; it keeps its memory between records.
fn write_record(out, record) {
  scratch.clear()
  write_fields(scratch, record)
  out.write_u32(scratch.length)
  out.write_bytes(scratch)
}
```

## scylladb-049 — Compare the rough sizes of two numbers before you bring them to one scale

### Generic form
Before:
```text
fn compare(a, b) { // value = digits / 10^scale, digits is a big integer
  let scale = max(a.scale, b.scale)
  let x = a.digits * power_of_ten(scale - a.scale)
  let y = b.digits * power_of_ten(scale - b.scale)
  return x < y ? -1 : (x > y ? 1 : 0)
}
```
After:
```text
fn compare(a, b) {
  let s = sign_of(a.digits), t = sign_of(b.digits)
  if s != t || s == 0 { return sign(s - t) }
  // top_bit(d) is e with 2^e <= |d| < 2^(e + 1), so log10 |value|
  // lies between low and low + LOG10_OF_2
  let low_a = top_bit(a.digits) * LOG10_OF_2 - a.scale
  let low_b = top_bit(b.digits) * LOG10_OF_2 - b.scale
  // MARGIN covers the rounding of the two sums
  if low_a > low_b + LOG10_OF_2 + MARGIN { return s }
  if low_b > low_a + LOG10_OF_2 + MARGIN { return -s }
  return compare_scaled(a, b) // the exact way, for values of like size
}
```

## scylladb-051 — Compare identifiers as two whole numbers after reordering the bytes

### Generic form
Before:
```text
fn compare(a, b) { // time in bytes 6 7 4 5 0 1 2 3, then signed bytes 8..16
  for i in [6, 7, 4, 5, 0, 1, 2, 3] {
    let x = i == 6 ? (a[i] & 15) : a[i], y = i == 6 ? (b[i] & 15) : b[i]
    if x != y { return x < y ? -1 : 1 }
  }
  for i in 8..16 {
    let x = as_signed_byte(a[i]), y = as_signed_byte(b[i])
    if x != y { return x < y ? -1 : 1 }
  }
  return 0
}
```
After:
```text
fn time_of(id) { // the word is loaded with the first byte highest
  let w = load_u64(id, 0)
  return ((w & 0xfff) << 48) | (((w >> 16) & 0xffff) << 32) | (w >> 32)
}
fn compare(a, b) {
  let x = time_of(a), y = time_of(b)
  if x == y {
    // flipping the top bit of each byte turns signed byte order
    // into the order of unsigned words
    x = load_u64(a, 8) ^ 0x8080808080808080
    y = load_u64(b, 8) ^ 0x8080808080808080
  }
  return x < y ? -1 : (x > y ? 1 : 0)
}
```

## scylladb-053 — Take the part number from the top bits of a uniform key

### Generic form
Before:
```text
fn owner_of(token) { // LAST[i] = last token of part i, ascending
  let low = 0, high = LAST.length - 1
  while low < high {
    let middle = (low + high) >> 1
    if token <= LAST[middle] { high = middle } else { low = middle + 1 }
  }
  return low
}
```
After:
```text
// 2^PART_BITS equal parts; token is a signed 64-bit number
fn owner_of(token) {
  if PART_BITS == 0 { return 0 } // a shift by 64 is undefined
  let unsigned_token = token + 0x8000000000000000
  return unsigned_token >> (64 - PART_BITS)
}
```

## scylladb-057 — OR all bytes together and test the result once

### Generic form
Before:
```text
fn is_ascii(data) {
  for byte in data {
    if byte >= 0x80 { return false }
  }
  return true
}
```
After:
```text
// WORD = bytes in a machine word; TOP_BITS = 0x80 in each of its bytes
fn is_ascii(data) {
  let n = data.length, i = 0
  let x = 0, y = 0, rest = 0 // two chains that do not wait for each other
  while i + 2 * WORD <= n {
    x = x | load_word(data, i)
    y = y | load_word(data, i + WORD)
    i += 2 * WORD
  }
  for j in i..n { rest = rest | data[j] }
  return ((x | y) & TOP_BITS) == 0 && rest < 0x80
}
```

## scylladb-067 — Store only what can differ, and rebuild the rest

### Generic form
Before:
```text
struct key_place { kind: u64, value: i64 } // kind: FIRST, KEY or LAST
struct entry { place: key_place, name: address, position: u64 }
fn new_entry(place, name, position) {
  return { place: place, name: name, position: position }
}
fn place_of(entry) { return entry.place }
```
After:
```text
struct entry { value: i64, name: address, position: u64 } // 8 bytes less
fn new_entry(place, name, position) {
  assert(place.kind == KEY)   // the entries of this table are real keys
  return { value: place.value, name: name, position: position }
}
fn place_of(entry) { return { kind: KEY, value: entry.value } }
```

## scylladb-071 — Drop old entries before you move data out of full blocks

### Generic form
Before:
```text
fn free_one_block(memory) { // always by moving what is still alive
  let block = memory.emptiest_block()
  memory.move_objects_out(block)
  memory.release(block)
}
```
After:
```text
// Moving frees 1 block for each 1 / (1 - fill) blocks that are emptied.
// While all blocks are nearly full, dropping old cache entries is cheaper.
fn free_one_block(memory) {
  let block = memory.emptiest_block()
  while block.used > MAX_FILL * BLOCK_SIZE && memory.can_evict() {
    memory.evict_oldest_entry() // makes a hole somewhere
    block = memory.emptiest_block()
  }
  memory.move_objects_out(block)
  memory.release(block)
}
```

## scylladb-072 — Fill a reserve first, then run with clean-up switched off

### Generic form
Before:
```text
fn update(memory, change) {
  // each allocation may clean up and move objects, so every address
  // must be looked up again after every allocation
  return change(memory, LOOK_UP_AGAIN)
}
```
After:
```text
// change must leave everything as it was when it ends with OUT_OF_RESERVE
fn update(memory, change) {
  loop {
    memory.fill_reserve(reserve)   // clean up now, before addresses are taken
    memory.cleaning_allowed = false
    let result = change(memory, KEEP_ADDRESSES)
    memory.cleaning_allowed = true
    if result != OUT_OF_RESERVE { return result }
    reserve = 2 * reserve          // the next runs start with enough
  }
}
```

## scylladb-090 — Start another reader only when all present ones wait

### Generic form
Before:
```text
fn may_start(state) { // a fixed number of reads at a time
  return state.running < MAX_READS && state.memory >= READ_COST
}
```
After:
```text
// A read is on the processor or waits for the disk. Another one helps only
// while no admitted read could use the processor right now.
fn may_start(state) {
  if state.running == 0 { return true }      // always let one go on
  let ready = state.running - state.waiting_for_disk
  return ready == 0 && state.memory >= READ_COST
}
// asked again when a read ends, starts to wait or gives memory back
```

## scylladb-098 — Split large files in runs and free inputs during the merge

### Generic form
Before:
```text
fn merge_large(inputs, storage) {
  let out = merge_to_one_file(inputs)   // needs room for a second copy
  for f in inputs { storage.delete(f) }
  return [out]
}
```
After:
```text
// Each input is a run: parts in key order that do not overlap. The output
// is written as such a run too.
fn merge_large(inputs, storage) {
  let out = [], merge = merge_rows(inputs)
  while !merge.at_end() {
    let part = write_part(merge, PART_SIZE)
    out.push(part)
    await storage.make_durable(part)
    for p in inputs.flat() { // all of p is in the output now
      if !p.deleted && p.last_key <= part.last_key { storage.delete(p) }
    }
  }
  return out
}
```

## scylladb-100 — Send fewer reads to machines with a cold cache

### Generic form
Before:
```text
fn pick(replicas, k) { // equal shares: the cold one reads its disk most
  return random_choice(replicas, k)
}
```
After:
```text
// Weight 1 / (1 - hit rate) gives every machine the same number of misses.
// The hit rate is held below 1 so that the weight stays finite.
fn shares(hit_rates, k) {
  let w = hit_rates.map((h) => 1 / (1 - min(h, 0.95)))
  let p = w.map((x) => x / sum(w))
  return limit_each(p, 1 / k)     // nobody can be picked twice
}
fn pick(p, k) {                   // k different ones from one random number
  let x = random() / k, out = [], i = 0, end = p[0]
  for j in 0..k {
    while x + j / k >= end && i < p.length - 1 { i += 1; end += p[i] }
    out.push(i)
  }
  return out                      // i is picked with probability k * p[i]
}
```

## scylladb-105 — Compare hashes of small ranges and send only missing rows

### Generic form
Before:
```text
fn synchronise(a, b, first, last) {
  if hash_of(a.rows(first, last)) != hash_of(b.rows(first, last)) {
    send_all(a, b, first, last)   // one wrong row moves the whole range
    send_all(b, a, first, last)   // and all of it is read again
  }
}
```
After:
```text
fn synchronise(a, b, first, last) {
  let x = a.load(first, last), y = b.load(first, last) // read once, a few MB
  // xor of the row hashes: one number, the same for any order
  if xor_of(x.hashes()) == xor_of(y.hashes()) { return }
  let in_a = new_set(x.hashes()), in_b = new_set(y.hashes())
  b.store(x.rows.filter((r) => !in_b.has(r.hash)))     // only what is missing
  a.store(y.rows.filter((r) => !in_a.has(r.hash)))
}
```

## scylladb-107 — Read a variable-length number with one wide load

### Generic form
Before:
```text
// The count of leading one bits in the first byte is the count of
// further bytes; the value is stored with its highest byte first.
fn read_number(data, p) {
  let more = leading_ones(data[p])
  let value = data[p] & (0xff >> more)
  for i in 1..=more { value = (value << 8) | data[p + i] }
  return value
}
```
After:
```text
fn read_number(data, p) {
  let more = leading_ones(data[p])
  let head = data[p] & (0xff >> more)
  if more == 0 { return head } // also avoids a shift by 64
  // the wide load needs 8 readable bytes after the first
  if p + 9 > data.length { return read_number_bytewise(data, p) }
  let tail = load_u64_high_byte_first(data, p + 1) >> (64 - 8 * more)
  return more == 8 ? tail : (head << (8 * more)) | tail
}
```

## scylladb-108 — Write the usual short number and its padding with one store

### Generic form
Before:
```text
// Fills a gap that can be crossed from either end: six bits of the value
// per byte, 0x40 marks the first byte, 0x80 the last one.
fn write_gap(out, p, gap, value) {
  for i in 0..gap {
    let byte = value & 0x3f
    if i == 0 { byte = byte | 0x40 }
    if i == gap - 1 { byte = byte | 0x80 }
    out[p + i] = byte
    value = value >> 6
  }
}
```
After:
```text
fn write_gap(out, p, gap, value) { // gap >= 1, the value fits in the gap
  if value < 4096 && gap >= 8 {
    let word = ((value & 0xfc0) << 2) | (value & 0x3f) | 0x40
    store_u64_low_byte_first(out, p, word)  // six zero bytes included
    for i in 8..gap { out[p + i] = 0 }
    out[p + gap - 1] = out[p + gap - 1] | 0x80
    return
  }
  write_gap_bytewise(out, p, gap, value)
}
```
