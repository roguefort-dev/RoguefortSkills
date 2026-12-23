# Before/after examples for snappy cards (22 cards)

Each `## <card id>` section holds one or more examples. A "Generic form" example is language-neutral pseudocode of the technique; the others are real changes, cut down to the lines that show the technique and distilled from the cited commits, not verbatim. Fetch one card's examples with:
awk '/^## snappy-NNN /{p=1;print;next} /^## /{p=0} p' snappy.md

## snappy-006 — Extend a match backwards into bytes that were skipped

### Generic form
Before:
```text
fn settle(input, pos, candidate, length, unwritten) { // candidate < pos, input matches there
  return [pos, candidate, length]
}
```
After:
```text
fn settle(input, pos, candidate, length, unwritten) { // a longer match, same coverage
  while pos > unwritten && candidate > 0 && input[pos - 1] == input[candidate - 1] {
    pos -= 1
    candidate -= 1
    length += 1
  }
  return [pos, candidate, length] // unwritten: first byte not yet in the output
}
```

## snappy-007 — Split a long run so that the remainder keeps the cheap form

### Generic form
Before:
```text
fn pieces(len) { // a piece holds 1..=64, but under 4 only a costly form exists
  let out = []
  while len > 64 { out.push(64); len -= 64 }
  out.push(len) // may be 1, 2 or 3
  return out
}
```
After:
```text
fn pieces(len) { // len >= 4; other cuts with the same sum, every piece >= 4
  let out = []
  while len >= 68 { out.push(64); len -= 64 }
  if len > 64 { out.push(60); len -= 60 } // 65..68 leaves 5..8
  out.push(len)
  return out
}
```

## snappy-009 — Copy from a larger multiple of the period

### Generic form
Before:
```text
fn extend(out, at, period, blocks) { // 1 <= period < 16
  for i in 0..16 * blocks { out[at + i] = out[at + i - period] }
}
```
After:
```text
fn extend(out, at, period, blocks) { // blocks >= 1
  for i in 0..16 { out[at + i] = out[at + i - period] } // the first block by bytes
  let distance = (floor(16 / period) + 1) * period // 17..=30, from a table
  for i in 1..blocks {
    copy(out, at + 16 * i, out, at + 16 * i - distance, 16) // no overlap
  }
}
```

## snappy-011 — Validate data by decoding into an output that only counts

### Generic form
Before:
```text
fn valid(items, expected) { // [is_copy, count, distance]
  let out = []
  for [is_copy, count, distance] in items {
    if is_copy && (distance == 0 || distance > out.length) { return false }
    if out.length + count > expected { return false }
    for i in 0..count { out.push(is_copy ? out[out.length - distance] : 0) }
  }
  return out.length == expected
}
```
After:
```text
fn valid(items, expected) {
  let produced = 0 // the whole output state
  for [is_copy, count, distance] in items {
    if is_copy && (distance == 0 || distance > produced) { return false }
    if produced + count > expected { return false }
    produced += count
  }
  return produced == expected
}
```

## snappy-012 — Prefetch both streams once a run has proved to be long

### Generic form
Before:
```text
fn common_length(data, a, b, end) { // a < b <= end
  let n = 0
  while b + n < end && data[a + n] == data[b + n] { n += 1 }
  return n
}
```
After:
```text
fn common_length(data, a, b, end) {
  let n = 0
  while n < 8 && b + n < end && data[a + n] == data[b + n] { n += 1 }
  if n < 8 { return n } // most runs end here
  prefetch(data, a + 64) // a hint only: never faults, changes no result
  prefetch(data, b + 64)
  while b + n < end && data[a + n] == data[b + n] { n += 1 }
  return n
}
```

## snappy-014 — Take the simple case out of the lookup table

### Generic form
Before:
```text
fn field(table, tag) { // table[tag]: the length for every kind of tag
  let length = table[tag] // needed in both cases
  return (tag & 3) == 0 ? [0, length] : [1, length]
}
```
After:
```text
fn field(table, tag) {
  if (tag & 3) == 0 { return [0, (tag >> 2) + 1] } // plain arithmetic
  return [1, table[tag]]
}
```

## snappy-019 — Return what the exit path already knows

### Generic form
Before:
```text
fn encode(data, a, b, end, write_short, write_long) { // the first 4 bytes are known to agree
  let n = 4 + common_length(data, a + 4, b + 4, end)
  return n < 12 ? write_short(n) : write_long(n) // tests the length again
}
```
After:
```text
fn encode(data, a, b, end, write_short, write_long) {
  // the pair is [n, n < 8]; the flag is a constant at each exit of an inlined function
  let [n, under_8] = b + 12 <= end ? first_word(data, a + 4, b + 4, end) : by_bytes(data, a + 4, b + 4, end)
  return under_8 ? write_short(n + 4) : write_long(n + 4)
}
fn first_word(data, a, b, end) {
  for i in 0..8 { if data[a + i] != data[b + i] { return [i, true] } } // one XOR in practice
  return [8 + common_length(data, a + 8, b + 8, end), false]
}
fn by_bytes(data, a, b, end) {
  let n = common_length(data, a, b, end)
  return [n, n < 8]
}
```

## snappy-020 — Build both short encodings from one word and select the difference

### Generic form
Before:
```text
fn put_pair(out, at, len, offset) { // 4 <= len < 12, offset < 65536
  if offset < 2048 { // short form: 2 bytes
    out[at] = 1 + ((len - 4) << 2) + ((offset >> 8) << 5)
    out[at + 1] = offset & 0xFF
    return at + 2
  }
  out[at] = 2 + ((len - 1) << 2) // long form: 3 bytes
  store_u16(out, at + 1, offset)
  return at + 3
}
```
After:
```text
fn put_pair(out, at, len, offset) { // 4 writable bytes at position at
  let near = offset < 2048
  let word = (len << 2) + (offset << 8) // shared by both forms
  let short_part = 1 - (4 << 2) + ((offset >> 3) & 0xE0)
  let long_part = 2 - (1 << 2)
  word += near ? short_part : long_part // conditional move
  store_u32(out, at, word) // bytes behind the item are overwritten later
  return at + (near ? 2 : 3)
}
```

## snappy-027 — Skip the fast path where the context already rules it out

### Generic form
Before:
```text
fn send(size, room) { // returns [path, tests done]
  if room < size { // must be split, so it is large or the room is small
    let small = size <= 16 && room >= 16 // cannot be true here
    return [small ? "fast" : "general", 3]
  }
  return [size <= 16 && room >= 16 ? "fast" : "general", 3]
}
```
After:
```text
fn send(size, room) {
  if room < size { return ["general", 1] } // no attempt
  return [size <= 16 && room >= 16 ? "fast" : "general", 3]
}
```

## snappy-028 — Run two rounds for each check of the limits

### Generic form
Before:
```text
fn consume(sizes, pos, end) { // each size is at most 64
  let i = 0
  while i < sizes.length && end - pos >= 64 {
    pos += sizes[i]
    i += 1
  }
  return [i, pos]
}
```
After:
```text
fn consume(sizes, pos, end) {
  let i = 0
  while i + 1 < sizes.length && end - pos >= 2 * 64 { // room for both
    pos += sizes[i]
    pos += sizes[i + 1]
    i += 2
  }
  while i < sizes.length && end - pos >= 64 { pos += sizes[i]; i += 1 } // the rest
  return [i, pos]
}
```

## snappy-030 — Write a loop with few possible rounds as separate conditions

### Generic form
Before:
```text
fn append(out, at, input, pos, count) { // 1..=64, both with 63 spare bytes
  let done = 0
  loop {
    copy(out, at + done, input, pos + done, 16)
    done += 16
    if done >= count { return at + count }
  }
}
```
After:
```text
fn append(out, at, input, pos, count) {
  copy(out, at, input, pos, 16) // always
  if count > 16 { copy(out, at + 16, input, pos + 16, 16) }
  if count > 32 { copy(out, at + 32, input, pos + 32, 16) }
  if count > 48 { copy(out, at + 48, input, pos + 48, 16) }
  return at + count
}
```

## snappy-033 — Give the first tries of an adaptive loop their own plain loop

### Generic form
Before:
```text
fn find_next(pos, end, matches) {
  let effort = 32
  while pos < end {
    if matches(pos) { return pos }
    let step = effort >> 5
    effort += step
    pos += step
  }
  return end
}
```
After:
```text
fn find_next(pos, end, matches) {
  let effort = 32
  if end - pos >= 16 {
    for i in 0..16 { // the step is 1 for the first 32 probes anyway
      if matches(pos + i) { return pos + i }
    }
    pos += 16; effort += 16 // the state the adaptive loop would have reached
  }
  while pos < end {
    if matches(pos) { return pos }
    let step = effort >> 5
    effort += step; pos += step
  }
  return end
}
```

## snappy-035 — Take the next bytes from words that are already loaded

### Generic form
Before:
```text
fn next_word(data, pos, other) { // the 8 bytes at pos and other differ
  let diff = load_u64(data, pos) ^ load_u64(data, other)
  let equal = floor(low_zeros(diff) / 8) // 0..=7
  return load_u32(data, pos + equal) // waits for all of this
}
```
After:
```text
fn next_word(data, pos, other) { // 12 readable bytes at pos, little endian
  let low = load_u64(data, pos), high = load_u64(data, pos + 4) // both known early
  let diff = low ^ load_u64(data, other)
  // when the lower half agrees, the first difference is in bytes 4..8
  let word = u32(diff) == 0 ? high : low // conditional move
  let shift = 8 * (floor(low_zeros(diff) / 8) % 4)
  return u32(word >> shift)
}
```

## snappy-039 — Shift the next tag out of the word that was just loaded

### Generic form
Before:
```text
fn total(data, pos, end) { // low 2 bits of a tag: payload bytes, 0..=3
  let sum = 0
  while pos < end {
    let size = data[pos] & 3 // a load that depends on the previous item
    sum += load_u32(data, pos + 1) & ((1 << (8 * size)) - 1)
    pos += 1 + size
  }
  return sum
}
```
After:
```text
fn total(data, pos, end) { // 4 readable bytes behind the last tag
  let sum = 0, tag = data[pos]
  while pos < end {
    let size = tag & 3
    let word = load_u32(data, pos + 1) // payload and the next tag
    sum += word & ((1 << (8 * size)) - 1)
    tag = (word >> (8 * size)) & 0xFF // no load in the chain
    pos += 1 + size
  }
  return sum
}
```

## snappy-040 — Branch off the rare format so that the usual step is trivial

### Generic form
Before:
```text
fn count_items(data, pos, end) { // kinds 0..4 carry 0, 1, 2 and 4 bytes
  let count = 0
  while pos < end {
    pos += 1 + [0, 1, 2, 4][data[pos] & 3] // a second load in the chain
    count += 1
  }
  return count
}
```
After:
```text
fn count_items(data, pos, end) {
  let count = 0
  while pos < end {
    let kind = data[pos] & 3
    if kind == 3 { pos += 1 } // rare and well predicted
    pos += 1 + kind // the kind is the size
    count += 1
  }
  return count
}
```

## snappy-041 — Do each copy one item later, when its address is ready

### Generic form
Before:
```text
fn replay(out, items) { // [source, start, count <= 16]; 16 spare bytes everywhere
  let at = 0
  for [source, start, count] in items {
    copy_block(out, at, source, start, 16) // waits for start
    at += count
  }
  return at
}
```
After:
```text
fn replay(out, items) {
  let at = 0, source = out, start = 0, count = 0 // a harmless empty copy
  for [next_source, next_start, next_count] in items {
    copy_block(out, at, source, start, 16) // the previous item
    at += count
    source = next_source; start = next_start; count = next_count
  }
  copy_block(out, at, source, start, count) // the last one, exact size
  return at + count
}
```

## snappy-047 — Combine disjoint bit fields with addition

### Generic form
Before:
```text
fn tag(kind, len) { // kind < 4, 1 <= len <= 64
  return kind | ((len - 1) << 2)
}
```
After:
```text
fn tag(kind, len) { // fields must not overlap
  return kind + ((len - 1) << 2) // becomes (len * 4) + (kind - 4)
}
```

## snappy-055 — Load a whole block before storing any of it

### Generic form
Before:
```text
fn move8(data, to, from) { // may overlap: choose a direction
  if to < from { for i in 0..8 { data[to + i] = data[from + i] } }
  else {
    for i in 0..8 { data[to + 7 - i] = data[from + 7 - i] }
  }
}
```
After:
```text
fn move8(data, to, from) {
  let block = load_u64(data, from) // all bytes are read first
  store_u64(data, to, block)
}
```

## snappy-059 — Decide the usual case first and give its loop a single exit test

### Generic form
Before:
```text
fn copy_blocks(out, at, input, end, room_end) { // whole blocks of 4, then single items
  while at < end {
    if at + 4 <= room_end { copy(out, at, input, at, 4); at += 4 } // two conditions
    else { out[at] = input[at]; at += 1 }
  }
}
```
After:
```text
fn copy_blocks(out, at, input, end, room_end) { // same items up to end
  if end + 3 <= room_end { // nearly always
    while at < end { copy(out, at, input, at, 4); at += 4 }
    return
  }
  while at + 4 <= room_end && at < end { copy(out, at, input, at, 4); at += 4 } // near the end
  while at < end { out[at] = input[at]; at += 1 }
}
```

## snappy-066 — Cut the input into blocks so that positions fit in 16 bits

### Generic form
Before:
```text
fn last_positions(input, slot_count, hash) {
  let table = array(slot_count, 0) // full-width positions, 8 bytes a slot
  for pos in 0..input.length { table[hash(input[pos])] = pos }
  return table
}
```
After:
```text
fn last_positions(block, slot_count, hash) { // block.length <= 65536
  let table = u16_array(slot_count) // zero filled, 2 bytes a slot
  for pos in 0..block.length { table[hash(block[pos])] = pos } // relative to the block
  return table
}
```

## snappy-069 — Allocate output block by block when the size is only claimed

### Generic form
Before:
```text
fn build(claimed, input) {
  let out = array(claimed, 0) // trusts the header
  for i in 0..input.length { out[i] = input[i] }
  return (pos) => out[pos]
}
```
After:
```text
fn build(claimed, input) { // input.length <= claimed; blocks of 2^BLOCK_LOG
  let blocks = []
  for i in 0..input.length {
    let inner = i & ((1 << BLOCK_LOG) - 1)
    if inner == 0 { blocks.push(array(min(1 << BLOCK_LOG, claimed - i), 0)) }
    blocks[i >> BLOCK_LOG][inner] = input[i]
  }
  return (pos) => blocks[pos >> BLOCK_LOG][pos & ((1 << BLOCK_LOG) - 1)]
}
```

## snappy-081 — Write the critical step once in the idiom of each processor

### Generic form
Before:
```text
fn advance(pos, tag) { // one form for all processors
  let is_run = (tag & 3) == 0
  let run_end = pos + 2 + (tag >> 2), other_end = pos + 1 + (tag & 3)
  return is_run ? run_end : other_end // two sums, then a conditional move
}
```
After:
```text
fn advance(pos, tag) { // form for processors with "select and add one"
  let kind = tag & 3
  let step = kind == 0 ? (tag >> 2) + 1 : kind // select with increment
  return pos + step + 1
}
```
