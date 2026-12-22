# Before/after examples for mold cards (45 cards)

Each `## <card id>` section holds one or more examples. A "Generic form" example is language-neutral pseudocode of the technique; the others are real changes, cut down to the lines that show the technique and distilled from the cited commits, not verbatim. Fetch one card's examples with:
awk '/^## mold-NNN /{p=1;print;next} /^## /{p=0} p' mold.md

## mold-001 — Estimate the number of distinct keys with a small sketch before sizing a table

### Generic form
Before:
```text
table = new_table(capacity = 2 * occurrences.length)  // mostly duplicates
for key in occurrences:
  table.insert(key)
```
After:
```text
registers = zeros(2048)
for h in hashes:                        // 64-bit, well mixed
  r = h & 2047
  rank = leading_zeros_64(h) + 1        // 65 when h == 0
  registers[r] = max(registers[r], rank)
distinct = hyperloglog_estimate(registers)
// never more distinct keys than occurrences; the slack is added last, so the table never fills up
n = max(1, min(occurrences.length, distinct))
capacity = n + n / 2 + 1
table = new_table(capacity)             // must grow or report if it fills
for key in occurrences:
  table.insert(key)
```

## mold-002 — Elect the representative of each group while counting the groups

### Generic form
Before:
```text
count = 0
for i in 0..n:
  if seen.insert(key[i]): count += 1
leader_of = new_map()                 // same keys hashed again
for i in 0..n:
  leader_of[key[i]] = min(leader_of.get(key[i], INFINITY), i)
for i in 0..n:
  leader[i] = leader_of[key[i]]
```
After:
```text
count = 0
for i in 0..n:                        // may run in parallel with atomics
  (slot, is_new) = table.find_or_insert(key[i], INFINITY)
  if is_new: count += 1
  slot.leader = min(slot.leader, i)   // slot is already in cache
for i in 0..n:
  leader[i] = table.find(key[i]).leader
```

## mold-003 — Hash the content once, then iterate only over fixed-size digests

### Generic form
Before:
```text
digest = [hash(content[v]) for v in nodes]
repeat rounds times:
  parallel for v in nodes:
    h = hash_start()
    h.add(content[v])                 // full content in every round
    for u in edges[v]: h.add(digest[u])
    next[v] = h.finish()
  swap(digest, next)
```
After:
```text
base = [hash(content[v]) for v in nodes]   // content is read once
digest = copy(base)
repeat rounds times:
  parallel for v in nodes:
    h = hash_start()
    h.add(base[v])                    // fixed size
    for u in edges[v]: h.add(digest[u])
    next[v] = h.finish()
  swap(digest, next)                  // same grouping, other hash values
```

## mold-005 — Partition large arrays stably with flags and a prefix sum

### Generic form
Before:
```text
front = []; back = []
for x in items:                        // predicate follows pointers
  if pred(x): front.push(x)
  else: back.push(x)
items = front + back
```
After:
```text
blocks = ceil(n / BLOCK)               // n = items.length
parallel for b in 0..blocks:
  for i in b * BLOCK..min((b + 1) * BLOCK, n):
    flag[i] = pred(items[i])
  hits[b] = number of set flags in block b
first = exclusive_prefix_sum(hits)     // matches before block b
total = sum(hits)
parallel for b in 0..blocks:
  t = first[b]
  f = total + b * BLOCK - first[b]     // non-matches before block b
  for i in b * BLOCK..min((b + 1) * BLOCK, n):
    if flag[i]: out[t] = items[i]; t += 1
    else:       out[f] = items[i]; f += 1
```

## mold-006 — Compute aligned offsets in groups when the running sum is not associative

### Generic form
Before:
```text
offset = 0
for i in 0..n:
  offset = align_up(offset, align[i])   // power of two
  start[i] = offset
  offset += size[i]
```
After:
```text
parallel for g in 0..groups:            // e.g. 10000 items each
  local = 0; biggest[g] = 1
  for i in items_of(g):
    local = align_up(local, align[i])
    start[i] = local
    local += size[i]
    biggest[g] = max(biggest[g], align[i])
  length[g] = local
base = 0
for g in 0..groups:                     // offsets may differ in padding
  base = align_up(base, biggest[g]); group_start[g] = base
  base += length[g]
parallel for g in 0..groups: for i in items_of(g): start[i] += group_start[g]
```

## mold-007 — Keep pieces in key order so their concatenation needs no sort

### Generic form
Before:
```text
all = []
parallel for section in sections:
  part = offsets_of(section)           // ascending
  lock(mutex); all.append_all(part); unlock(mutex)
sort(all)
```
After:
```text
order = sections sorted by address     // disjoint address ranges
parts = one slot per section
parallel for i in 0..order.length:
  parts[i] = offsets_of(order[i])      // ascending within the section
all = concatenate(parts)               // ascending as a whole
```

## mold-008 — Get a deterministic order by sorting only the runs of occupied slots

### Generic form
Before:
```text
entries = []
for i in 0..size:
  if slot[i] is used: entries.push(&slot[i])
sort(entries) by key                   // global sort of all entries
```
After:
```text
entries = []
end = size
while end > 0 and slot[end - 1] is used:  // run that may wrap around
  end -= 1; entries.push(&slot[end])
i = 0; first = 0
while i < end:
  while i < end and slot[i] is used:
    entries.push(&slot[i]); i += 1
  sort(entries[first..entries.length]) by key
  first = entries.length
  while i < end and slot[i] is unused: i += 1
sort(entries[first..entries.length]) by key   // only if nothing followed
// a different order from the global sort, but equally reproducible
```

## mold-013 — Use an unstable sort when the keys are unique

### Generic form
Before:
```text
stable_sort(symbols) by name           // allocates a merge buffer
```
After:
```text
// names are unique, so no two elements compare equal
unstable_sort(symbols) by name         // in place, same result
```

## mold-015 — Remove duplicates before sorting, not after

### Generic form
Before:
```text
all = []
for file in files:
  for option in file.options:
    all.push(clone(option))
sort(all)
remove_adjacent_duplicates(all)
```
After:
```text
distinct = new_hash_set()              // holds references
for file in files:
  for option in file.options:
    distinct.insert(ref(option))
all = [clone(o) for o in distinct]     // few items; any order
sort(all)
```

## mold-017 — Build a trie from a sorted list by splitting it, not by inserting

### Generic form
Before:
```text
root = new_node()
for name in names:                     // any order
  insert(root, name)                   // walk, compare, split edges
```
After:
```text
function build(slice, depth):          // sorted, unique names
  node = new_node()
  if slice.length > 0 and slice[0].length == depth:
    node.terminal = slice[0]; slice = slice[1..slice.length]
  while slice.length > 0:
    byte = slice[0][depth]
    k = number of leading names in slice with name[depth] == byte
    last = slice[k - 1]
    p = common_prefix_length(slice[0], last)    // p > depth
    child = build(slice[0..k], p)      // siblings may run in parallel
    node.children.push(slice[0][depth..p], child)
    slice = slice[k..slice.length]
  return node
```

## mold-018 — Compute subtree sizes first, then flatten a tree in parallel

### Generic form
Before:
```text
function flatten(node, out):
  node.index = out.length              // depends on everything before
  out.push(node)
  for child in node.children:
    flatten(child, out)
```
After:
```text
function count(node):
  node.size = 1 + sum over children of count(child)   // parallel
  return node.size
function place(node, at, out):
  node.index = at
  out[at] = node
  next = at + 1
  for child in node.children:
    spawn place(child, next, out)      // disjoint ranges
    next += child.size
out = new_array(count(root)); place(root, 0, out); wait_all()
```

## mold-019 — Reuse an object you already have as the identity of a second one

### Generic form
Before:
```text
for group in groups:                   // signature is a string
  g = group_map.find_or_insert(group.signature)
  g.owner = min(g.owner, group.file_priority)    // starts at NONE
for group in groups:
  g = group_map.find(group.signature)            // hashed again
  group.is_owner = (g.owner == group.file_priority)
```
After:
```text
for s in symbols: s.scratch = NONE     // unused in this phase; NONE is max
for group in groups:
  s = group.signature_symbol           // already resolved to a symbol
  s.scratch = min(s.scratch, group.file_priority)
for group in groups:
  group.is_owner = (group.signature_symbol.scratch == group.file_priority)
for s in symbols: s.scratch = DEFAULT  // restore before normal use
```

## mold-020 — Hash large data as a tree of blocks

### Generic form
Before:
```text
digest = strong_hash(data[0..size])
```
After:
```text
BLOCK = 1 MiB
n = ceil(size / BLOCK)
parallel for i in 0..n:
  begin = i * BLOCK
  end = min(begin + BLOCK, size)
  digests[i] = strong_hash(data[begin..end])
digest = strong_hash(concatenate(digests[0..n]))
// another value than hashing data in one go, by design
```

## mold-024 — Assume the worst for unknown positions to avoid iterating to a fixed point

### Generic form
Before:
```text
helpers = []
repeat:
  place_all(items, helpers)
  missing = references that cannot reach their target or a helper
  helpers.append_all(missing)          // moves everything behind it
until missing is empty
```
After:
```text
for batch in consecutive_batches(items):     // shorter than the reach
  place(batch)                         // after everything placed so far
  need = new_set()
  for ref in references_of(batch):     // can run in parallel
    if not is_placed(ref.target) or not reaches(ref, ref.target):
      need.insert(ref.target)          // unplaced counts as too far
  place_helpers(need)                  // right behind the batch
// positions are final up to shrinking
for helper in all_helpers:
  if every user reaches its target directly: remove(helper)
// may keep other helpers than the loop; both layouts are valid
```

## mold-026 — Do the expensive work ahead in parallel, and keep the serial loop for its semantics

### Generic form
Before:
```text
for name in requested:                 // order fixes numbering
  lib = parse(find_file(name))         // slow part
  register(lib)
  requested.append_new(lib.dependencies)
```
After:
```text
wave = requested
while wave is not empty:               // any depth
  results = parallel_map(wave, name => parse_cached(find_file(name)))
  wave = dependencies of results not seen before
for name in requested:                 // same loop and same order
  lib = parse_cached(find_file(name))  // now a cache hit
  register(lib)
  requested.append_new(lib.dependencies)
```

## mold-027 — Test the group header instead of every member

### Generic form
Before:
```text
for item in all_items:                 // 1.5 million
  if groups[item.group].name == wanted:
    use(item)
```
After:
```text
for g in 0..groups.length:             // a few thousand headers
  if groups[g].name != wanted: continue
  for i in groups[g].first..groups[g].end:   // items stored by group
    use(all_items[i])
```

## mold-028 — Decode compact data while using it, without storing the expanded form

### Generic form
Before:
```text
expanded = []
for item in decode(encoded):           // e.g. 230 MiB to 2.1 GiB
  expanded.push(item)
for item in expanded:
  apply(item)
```
After:
```text
for item in decode(encoded):           // one element at a time
  apply(item)                          // encoded bytes stay available
```

## mold-030 — Decide which items survive before building their objects

### Generic form
Before:
```text
parallel for file in files:
  for group in file.groups:
    group.objects = build_objects(group)       // most are thrown away
choose_winners(files)
for group in all groups:
  if not group.is_winner: destroy(group.objects)
```
After:
```text
choose_winners(files)                          // needs only names and ranks
parallel for file in files:
  for group in file.groups:
    if group.is_winner:
      group.objects = build_objects(group)
```

## mold-031 — Collect only what the size calculation needs and compute the rest on output

### Generic form
Before:
```text
records = []
for x in inputs:
  if needs_record(x):
    records.push(make_record(x))       // 24 bytes, final values unknown
size = 24 * records.length
sort(records) by offset
...
write(records after filling in addresses)
```
After:
```text
offsets = []
for x in inputs:
  if needs_record(x):
    offsets.push(offset_of(x))         // 8 bytes, all that layout needs
size = 24 * offsets.length
sort(offsets)
...
parallel for i in 0..offsets.length:   // output phase
  write_record(i, make_record_at(offsets[i]))
```

## mold-035 — Share one helper between all users in a window

### Generic form
Before:
```text
for ref in refs:                       // positions ascend
  if too_far(ref):
    ref.helper = new_helper(ref.target)       // one per reference
```
After:
```text
for window in consecutive_windows(refs):
  for ref in window:
    if too_far(ref) and ref.target.helper_window != window.id:
      ref.target.helper_window = window.id
      ref.target.helpers.push(new_helper(ref.target))
// a user picks the helper of its window from ref.target.helpers
```

## mold-037 — Recompute only what a late change affects

### Generic form
Before:
```text
resolve(all_symbols, excluded = [])
bad = symbols_with_invalid_choice()
if bad is not empty:
  resolve(all_symbols, excluded = bad) // everything again
```
After:
```text
resolve(all_symbols, excluded = [])
work = symbols_with_invalid_choice()
for s in work: s.exclude_choice()
while work is not empty:
  changed = resolve(work)              // items are independent
  work = newly_reached_symbols(changed)    // usually empty
```

## mold-046 — Order output records by how the consumer will look them up

### Generic form
Before:
```text
emit(entries)                          // in order of discovery
```
After:
```text
stable_sort(entries) by (kind != SIMPLE, symbol_id, address)
emit(entries)
// same set of records; the consumer must not depend on their order
```

## mold-047 — Unroll a multiply-and-add hash with precomputed powers

### Generic form
Before:
```text
h = 5381                               // 32-bit wrapping arithmetic
for i in 0..n:
  h = h * 33 + p[i]
```
After:
```text
h = 5381                               // 32-bit wrapping arithmetic
i = 0
while n - i >= 4:
  a = p[i] * 33 + p[i + 1]
  b = p[i + 2] * 33 + p[i + 3]
  h = h * 1185921 + a * 1089 + b       // 33^4 and 33^2
  i += 4
while i < n:                           // up to three bytes left
  h = h * 33 + p[i]
  i += 1
```

## mold-048 — Choose a checksum in advance and append bytes that make it true

### Generic form
Before:
```text
write(file_b, data)
wanted = crc32(data)                   // A has to wait for this
write(file_a, wanted)
```
After:
```text
wanted = any fixed 32-bit value
write(file_a, wanted)                  // does not wait for B
state = crc32(data) ^ 0xffffffff       // register after the data
x = wanted ^ 0xffffffff
repeat 32 times:                       // run the CRC backwards
  if (x & 0x80000000) != 0: x = ((x << 1) & 0xffffffff) ^ 0xdb710641
  else: x = x << 1
suffix = little_endian_bytes(x ^ state)     // 4 bytes
write(file_b, data + suffix)           // crc32(file_b) == wanted
// B is 4 bytes longer than before; its format must allow that
```

## mold-053 — Store the parts of a hash slot together, padded to a power of two

### Generic form
Before:
```text
struct Table:
  keys[size]            // three arrays: up to three misses
  lengths[size]
  values[size]
function matches(i, key):
  return lengths[i] == key.length and bytes_equal(keys[i], key)
```
After:
```text
struct Slot:            // aligned to 32 bytes, size 32 bytes
  key
  length
  value
struct Table:
  slots[size]           // base address aligned to 32 as well
function matches(i, key):
  return slots[i].length == key.length and bytes_equal(slots[i].key, key)
```

## mold-058 — Keep a mostly empty table as 4-byte handles into dense pools

### Generic form
Before:
```text
sections  = array of num_slots pointers   // 8 bytes each, mostly null
mergeable = array of num_slots pointers   // another 8 bytes each
for s in 0..num_slots:
  if sections[s] is not null: use(sections[s])
```
After:
```text
handle = array of num_slots u32           // 0 means empty
MERGEABLE = 1 << 31
function get(s):
  h = handle[s]
  if h == 0: return none
  index = (h & (MERGEABLE - 1)) - 1
  return mergeable_pool[index] if (h & MERGEABLE) != 0 else section_pool[index]
for x in section_pool:                    // no empty slots
  use(x)
```

## mold-059 — Cache string lengths in one byte, with a logarithmic lower bound for long ones

### Generic form
Before:
```text
struct Name:
  data: pointer                        // 8 bytes
  length: u64                          // 8 bytes
```
After:
```text
LONG = 224                             // codes 224..=255: long names
function encode(length):
  if length < LONG: return length
  return min(LONG + floor_log2(length - LONG + 1), 255)
function get_length(data, code):       // data is zero-terminated
  if code < LONG: return code
  bound = LONG + (1 << (code - LONG)) - 1   // bound <= length
  return bound + scan_for_zero(data + bound)
```

## mold-060 — Store the rare exceptions, not a slot per element

### Generic form
Before:
```text
// delta[i] = bytes removed before element i
delta = array of (n + 1) u32           // one slot per element
for i in 0..n:
  output(position[i] - delta[i])
```
After:
```text
// removals: (position, total removed up to and including it), sorted
k = 0
for i in 0..n:                         // position[] ascends
  while k < removals.length and removals[k].position < position[i]:
    k += 1
  removed = removals[k - 1].total if k > 0 else 0
  output(position[i] - removed)
```

## mold-062 — Copy the attributes a serial loop needs into a dense array first

### Generic form
Before:
```text
offset = 0
for id in members:                     // each lookup misses the cache
  item = files[id.file].items[id.index]
  offset = align_up(offset, item.align)
  item.offset = offset
  offset += item.size
```
After:
```text
parallel for i in 0..n:                // n = members.length
  item = files[members[i].file].items[members[i].index]
  info[i] = (item.size, item.align)
offset = 0
for i in 0..n:                         // dense and sequential
  offset = align_up(offset, info[i].align)
  place[i] = offset
  offset += info[i].size
parallel for i in 0..n:                // members are distinct
  files[members[i].file].items[members[i].index].offset = place[i]
```

## mold-064 — Give each thread a private block of a shared arena

### Generic form
Before:
```text
function allocate(size):               // size is a multiple of 8
  return arena.base + arena.top.fetch_add(size, relaxed)   // contended
```
After:
```text
BLOCK = 65536
thread_local position = 0, end = 0
function allocate(size):               // size is a multiple of 8
  if size > BLOCK / 4:
    return arena.base + arena.top.fetch_add(size, relaxed)
  if size > end - position:            // rest of the old block is lost
    position = arena.top.fetch_add(BLOCK, relaxed)
    end = position + BLOCK
  at = position
  position += size
  return arena.base + at
```

## mold-075 — Resolve races with an atomic minimum over a total rank

### Generic form
Before:
```text
owner = [NONE] * num_symbols
for file in files_in_priority_order:     // order forces one thread
  for s in file.definitions:
    if owner[s] == NONE:
      owner[s] = file.priority
```
After:
```text
owner = [NONE] * num_symbols             // NONE is the largest value
parallel for file in files:              // any order; priorities are unique
  for s in file.definitions:
    current = owner[s].load(relaxed)
    while file.priority < current:
      // on failure, current is reloaded with the stored value
      if owner[s].compare_exchange(current, file.priority, relaxed):
        break
```

## mold-078 — Confine probing to one shard so later passes can split the table freely

### Generic form
Before:
```text
// a cluster may run past any boundary
function next_slot(i):
  return (i + 1) & (size - 1)
```
After:
```text
// size and SHARDS are powers of two and SHARDS <= size
shard_mask = size / SHARDS - 1
function next_slot(i):
  return (i & ~shard_mask) | ((i + 1) & shard_mask)
// each region can now be handled by one task
parallel for s in 0..SHARDS:
  process(slots[s * (shard_mask + 1)..(s + 1) * (shard_mask + 1)])
```

## mold-082 — Traverse graphs with work stealing, and recurse a few levels before creating a task

### Generic form
Before:
```text
frontier = roots                       // roots are already marked
while frontier is not empty:
  parallel for v in frontier:
    for u in edges[v]:
      if mark(u): next.push(u)         // mark is true once per node
  frontier = next; next = []           // barrier after every level
```
After:
```text
function visit(v, depth, tasks):
  for u in edges[v]:
    if not mark(u): continue           // mark is true once per node
    if depth < 3:
      visit(u, depth + 1, tasks)       // no task, warm caches
    else:
      tasks.add(u)                     // idle workers can steal it
run_until_empty(tasks = roots, body = (v, tasks) => visit(v, 0, tasks))
```

## mold-084 — Loop over unique entities, not over every reference to them

### Generic form
Before:
```text
parallel for file in files:            // task size = file size
  for symbol in file.symbols:          // many references per symbol
    if symbol.owner != file: continue
    symbol.version = match(symbol.name)
```
After:
```text
parallel for shard in symbol_table.shards:
  for symbol in shard:                 // each symbol exactly once
    if symbol.owner is none: continue
    symbol.version = match(symbol.name)
```

## mold-088 — Serialise memory-hungry processes with a system-wide lock

### Generic form
Before:
```text
main():
  run_job()                            // N copies may run at once
```
After:
```text
main():
  if environment("TOOL_JOBS") == "1":
    fd = open_or_create(lock_path_of_user)
    if fd is valid: lock_exclusive(fd)  // blocks until free
  run_job()
  // the lock is released when fd is closed or the process exits
```

## mold-089 — Move everything order-independent out of the serial loop

### Generic form
Before:
```text
for i in 0..n:                         // chains need a fixed order
  b = hash(name[i]) % num_buckets      // most of the time goes here
  next[i] = head[b]
  head[b] = i
```
After:
```text
parallel for i in 0..n:
  bucket[i] = hash(name[i]) % num_buckets   // pure
for i in 0..n:                         // only the dependent step
  b = bucket[i]
  next[i] = head[b]
  head[b] = i
```

## mold-090 — Overwrite the existing output file instead of creating a new one

### Generic form
Before:
```text
fd = create_new(temp_path)
truncate(fd, size)
write_all(fd)
rename(temp_path, final_path)
```
After:
```text
if is_regular_file(final_path) and rename(final_path, temp_path) succeeds:
  fd = open_read_write(temp_path)      // fails if it is being executed
if fd is not valid:
  remove(temp_path)
  fd = create_new(temp_path)
truncate(fd, size)                     // shorten or extend
write_all(fd)                          // every byte, also padding
rename(temp_path, final_path)
```

## mold-091 — Move the deletion of a large old file off the critical path

### Generic form
Before:
```text
unlink(path)                           // blocks while space is freed
create_new(path)
```
After:
```text
old = open_read_only(path)             // may fail; then just unlink
unlink(path)                           // only removes the name
create_new(path)
...
start_background(() => close(old))     // space is released here
```

## mold-094 — Compare one final parallel write with writing ranges in the background

### Generic form
Before:
```text
parallel for range in ranges:
  compute(buffer, range)
  queue_background_write(file, buffer, range)
wait_for_writers()
```
After:
```text
parallel for range in ranges:
  compute(buffer, range)               // all cores compute
write(file, buffer, offset = 0, size)  // then one write phase
// keep whichever variant wins on your largest inputs
```

## mold-096 — Recognise the same file by device and inode before parsing it

### Generic form
Before:
```text
seen = new_hash_set()
for path in paths:
  real = canonical_path(path)          // several system calls
  if seen.insert(real):
    parse(path)
```
After:
```text
seen = new_hash_set()
for path in paths:
  fd = open(path)
  info = file_status(fd)               // needed for the size anyway
  if seen.insert((info.device, info.inode)):
    parse(fd, info.size)
  close(fd)
// two hard links count as one file here, unlike with paths
```

## mold-097 — Encode clustered positions as a base plus bitmaps

### Generic form
Before:
```text
out = []
for p in positions:                    // sorted, unique, multiples of 8
  out.push(p)                          // one word per position
```
After:
```text
out = []; i = 0                        // same input
while i < n:                           // n = positions.length
  out.push(positions[i])               // even: a full address
  base = positions[i] + 8
  i += 1
  loop:
    bits = 0
    while i < n and positions[i] - base < 63 * 8:
      bits |= 1 << ((positions[i] - base) / 8)       // 64-bit
      i += 1
    if bits == 0: break
    out.push((bits << 1) | 1)          // odd: a bitmap of 63 slots
    base += 63 * 8
```

## mold-098 — Give the shortest codes to the most frequent entries

### Generic form
Before:
```text
code = new_map()
for item in items:                     // numbered by first use
  if item.kind not in code: code[item.kind] = code.size + 1
  write_varint(out, code[item.kind])
```
After:
```text
count = new_map()                      // kinds in order of first use
for item in items: count[item.kind] = count.get(item.kind, 0) + 1
kinds = stable_sort(count.keys) by falling count
code = { kinds[i]: i + 1 for i in 0..kinds.length }
for item in items:
  write_varint(out, code[item.kind])   // 1..=127 take one byte
// a table of kinds in code order is stored next to the items
```

## mold-101 — Finish the work in a child process and let the parent exit at once

### Generic form
Before:
```text
main():
  code = run()                         // maps gigabytes
  exit(code)                           // the caller waits for teardown
```
After:
```text
main():
  (reader, writer) = pipe()
  child = fork()                       // before starting any thread;
                                       // if it fails, run in this process
  if child != 0:                       // parent
    close(writer)
    if read(reader, 1 byte) == 1: exit(0)     // output is complete
    exit(exit_code_of(wait_for(child)))       // child ended without it
  close(reader)
  code = run()
  flush_all_output()
  if code == 0: write(writer, 1 byte)
  exit(code)
```

## mold-102 — Give input pages back in parallel before the process ends

### Generic form
Before:
```text
write_output()
exit(0)        // the kernel drops all pages on one thread
```
After:
```text
write_output()
parallel for file in mapped_inputs:    // read-only file mappings
  advise_dont_need(file.data, file.size)
exit(0)        // little is left to tear down
```

## mold-104 — Compare variants in rotating order and reject disturbed samples

### Generic form
Before:
```text
for v in variants:                     // drift hits the later ones
  times = [run(v) for r in 0..10]
  report(v, mean(times))
```
After:
```text
for v in variants: run(v)              // warm-up, not recorded
k = variants.length
for r in 0..rounds:
  for j in 0..k:
    v = variants[(r + j) % k]          // rotating start
    (time, foreign_load) = run_and_observe(v)
    if foreign_load <= LIMIT: times[v].push(time)
for v in variants:                     // needs enough accepted samples
  report(v, median(times[v]), times[v].length)
```
