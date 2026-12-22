# Before/after examples for hashbrown cards (30 cards)

Each `## <card id>` section holds one or more examples. A "Generic form" example is language-neutral pseudocode of the technique; the others are real changes, cut down to the lines that show the technique and distilled from the cited commits, not verbatim. Fetch one card's examples with:
awk '/^## hashbrown-NNN /{p=1;print;next} /^## /{p=0} p' hashbrown.md

## hashbrown-004 — Step between groups by growing strides that still visit every group once

### Generic form
Before:
```text
pos = hash & mask
loop:
    if visit(group at pos): break
    pos = (pos + WIDTH) & mask
```
After:
```text
pos = hash & mask
stride = 0
loop:
    if visit(group at pos): break
    stride = stride + WIDTH
    pos = (pos + stride) & mask
```

## hashbrown-006 — Copy a hash table by copying its layout, not by inserting again

### Generic form
Before:
```text
copy = new table
for each entry e in source:
    copy.insert(hash(e.key), clone(e))
```
After:
```text
copy = allocate same number of slots
copy.tags = block copy of source.tags
if elements are plain data:
    copy.slots = block copy of source.slots
else:
    for i in full slots of source:
        copy.slots[i] = clone(source.slots[i])
copy.items = source.items; copy.budget = source.budget
```

## hashbrown-010 — Take an entry out, transform it, and put it back in the same slot

### Generic form
Before:
```text
old = map.remove(key)
new = f(old)
if new exists: map.insert(key, new)
```
After:
```text
i = map.find(key)
saved_tag = tags[i]; saved_budget = budget
old = take(i)                  // table is valid without it
new = f(old)
if new exists:
    slots[i] = (key, new)
    tags[i] = saved_tag
    budget = saved_budget
    items = items + 1
```

## hashbrown-011 — Correct a running scan by one bit instead of starting it again

### Generic form
Before:
```text
for entry in map:
    if must_go(entry): pending.append(entry.key)
for key in pending:
    map.remove(key)              // hash and probe again
```
After:
```text
// it.base = first slot of the loaded block, it.m = lanes not visited yet
on_removed(it, i):
    if i < it.base: return                     // already passed
    if i >= (it.base + WIDTH):
        it.left = it.left - 1                  // not loaded yet
        return
    bit = 1 << (i - it.base)
    if (it.m & bit) != 0:
        it.m = it.m & (not bit)
        it.left = it.left - 1
```

## hashbrown-017 — When a rebuild is needed near the limit, grow a full step instead of refitting

### Generic form
Before:
```text
needed = items + additional
if needed < (capacity / 2):
    clean_in_place()
else:
    rebuild(needed)               // may pick the same size again
```
After:
```text
needed = items + additional
if needed <= (capacity / 2):
    clean_in_place()              // frees at least half the capacity
else:
    rebuild(max(needed, capacity + 1))   // always the next size up
```

## hashbrown-018 — Find the slot first, and grow only if that slot would use up a free one

### Generic form
Before:
```text
if budget == 0:
    grow()
i = find_free(hash)
if tags[i] == EMPTY: budget = budget - 1
write entry at i
```
After:
```text
i = find_free(hash)
if (budget == 0) and (tags[i] == EMPTY):
    grow()
    i = find_free(hash)
if tags[i] == EMPTY: budget = budget - 1
write entry at i
```

## hashbrown-019 — Reserve half the expected count when many keys may already exist

### Generic form
Before:
```text
for (k, v) in source:
    map.insert(k, v)           // grows step by step
```
After:
```text
expected = lower bound of source length
if map is empty: map.reserve(expected)
else:            map.reserve((expected + 1) / 2)
for (k, v) in source:
    map.insert(k, v)
```

## hashbrown-020 — Move entries to a new table with a reduced insert, and set the counters once

### Generic form
Before:
```text
for e in old:
    new.insert(e)      // tests room, looks for duplicates, counts
```
After:
```text
// new table: enough room, no DELETED tags, keys distinct
for i in full slots of old:
    h = hash(old.slots[i])
    j = first EMPTY slot on the probe path of h in new
    new.tags[j] = tag_of(h)
    move bytes of old.slots[i] to new.slots[j]
new.items  = old.items
new.budget = new.budget - old.items
```

## hashbrown-022 — Let padding lanes match, and repair the result in the rare small case

### Generic form
Before:
```text
valid = mask of real lanes for this table size and pos
loop:
    free = free_lanes(load group at pos) & valid
    if free != 0:
        return (pos + lowest(free)) & mask
    advance pos
```
After:
```text
loop:
    free = free_lanes(load group at pos)
    if free != 0:
        i = (pos + lowest(free)) & mask
        if tags[i] is full:            // only if n < WIDTH
            i = lowest(free_lanes(load group at 0))
        return i     // may be another free slot than before; both are valid
    advance pos
```

## hashbrown-027 — Express branch likelihood with an empty cold function

### Generic form
Before:
```text
if group has an EMPTY lane:
    return none
advance
```
After:
```text
[cold, always inline] rare(): do nothing

likely(c):
    if not c: rare()
    return c

if likely(group has an EMPTY lane):
    return none
advance
```

## hashbrown-028 — Tell the compiler that a scanned word is not zero

### Generic form
Before:
```text
if m != 0:
    lane = trailing_zeros(m)
    // compiles to: if m == 0 then WIDTH_OF_WORD else scan(m)
```
After:
```text
if m != 0:
    lane = trailing_zeros_nonzero(m)
    // compiles to: scan(m)
```

## hashbrown-031 — Turn a flag bit per byte into full byte patterns with one shift and one add

### Generic form
Before:
```text
for lane in 0..8:
    if (b[lane] & 0x80) != 0: b[lane] = 0xFF
    else:                     b[lane] = 0x80
```
After:
```text
flags = (not word) & 0x8080808080808080   // 0x80 where top bit is clear
word  = (not flags) + (flags >> 7)
// clear: 0x7F + 1 = 0x80     set: 0xFF + 0 = 0xFF
```

## hashbrown-032 — Count down one budget instead of recomputing the load

### Generic form
Before:
```text
// n = slots, a power of two, n >= 8
if ((items + dead + 1) * 8) > (n * 7):
    grow()
...
if old_tag == EMPTY: items = items + 1
else: items = items + 1; dead = dead - 1
```
After:
```text
// set once when the table is sized
budget = (n / 8) * 7 - items
...
if budget == 0:
    grow()
...
budget = budget - (old_tag & 1)    // EMPTY ends in 1, DELETED in 0
items  = items + 1
```

## hashbrown-033 — Compute the table size from the wanted capacity in closed form

### Generic form
Before:
```text
n = 4
while capacity_of(n) < wanted:
    n = n * 2
index = hash % n
```
After:
```text
// capacity_of(n) = n - 1 for n <= 8, else (n / 8) * 7;  wanted >= 1
if wanted < 4:      n = 4
else if wanted < 8: n = 8
else:               n = next_power_of_two((wanted * 8) / 7)
index = hash & (n - 1)
```

## hashbrown-034 — Give containers a loop of their own instead of only a next() step

### Generic form
Before:
```text
it = container.iterator()
while (item = it.next()) exists:   // resumes a state machine
    body(item)
```
After:
```text
container.for_each(body):
    left = items
    while left != 0:
        m = full_lanes(load next group); advance
        while m != 0:
            body(slot at lowest(m))
            m = m & (m - 1)
            left = left - 1
```

## hashbrown-036 — Keep element size a compile-time constant in small hot loops

### Generic form
Before:
```text
next_core(it, elem_size):        // shared by all types
    lane = lowest(it.mask)
    return it.base - (lane * elem_size)
```
After:
```text
next<T>(it):                     // one copy per type
    lane = lowest(it.mask)
    return it.base - (lane * SIZE_OF_T)   // constant, folded
```

## hashbrown-037 — Build callbacks in one shared function so that generic code is compiled once

### Generic form
Before:
```text
reserve(n):  core.grow(n, lambda x: hash(seed, x.key))
insert(kv):  core.grow(1, lambda x: hash(seed, x.key))
// two lambda types, so two compiled copies of core.grow
```
After:
```text
make_hasher(seed): return lambda x: hash(seed, x.key)

reserve(n):  core.grow(n, make_hasher(seed))
insert(kv):  core.grow(1, make_hasher(seed))
// one lambda type, one compiled copy of core.grow
```

## hashbrown-038 — Write thin wrappers in hot libraries as plain branches

### Generic form
Before:
```text
get(key):
    return get_entry(key).map(lambda e: e.value)
get_entry(key):
    return lookup(key).map(lambda slot: slot.entry)
```
After:
```text
get(key):
    if items == 0: return none
    slot = lookup(hash(key), key)
    if slot exists: return slot.entry.value
    else:           return none
```

## hashbrown-039 — Choose inlining by measurement, and let users pick speed or build time

### Generic form
Before:
```text
every function in the library: [always suggest inline]
```
After:
```text
tiny leaf helpers (bit tricks, pointer steps, guards):
    [suggest inline]                       // unconditional
everything else:
    [suggest inline if option INLINE_MORE]
slow paths:
    [never inline]
```

## hashbrown-040 — Turn facts about the element type into named compile-time constants

### Generic form
Before:
```text
offset(i):
    if size_of(T) == 0: ...            // call in every function
shift = min(size_of(word), 8) * 8 - 7   // computed in every call
```
After:
```text
const IS_ZERO_SIZED = (size_of(T) == 0)
const TAG_SHIFT = (min(size_of(word), 8) * 8) - 7

offset(i):
    if IS_ZERO_SIZED: ...              // resolved by the compiler
```

## hashbrown-041 — Depend on the smallest package that has the interface you need

### Generic form
Before:
```text
dependencies:
    serialisation = "1"         // interfaces + macro support
```
After:
```text
dependencies:
    serialisation-core = "1"    // interfaces only
```

## hashbrown-044 — Use the wide compare result as the mask instead of packing it

### Generic form
Before:
```text
c = compare_equal(group, tag)       // 0xFF or 0x00 per lane
packed = 0
for lane in 0..8:
    packed = packed | ((c[lane] & 1) << lane)
while packed != 0:
    use(trailing_zeros(packed))
    packed = packed & (packed - 1)
```
After:
```text
c = compare_equal(group, tag)       // 0xFF or 0x00 per lane
m = 64-bit integer view of c, lane 0 in the low byte
m = m & 0x8080808080808080          // one bit per lane
while m != 0:
    use(trailing_zeros(m) / 8)
    m = m & (m - 1)
```

## hashbrown-047 — Put two arrays in one block and grow them in opposite directions from one pointer

### Generic form
Before:
```text
table = { tags_ptr, slots_ptr, mask, items, budget }
tag   = tags_ptr[i]
entry = address slots_ptr + (i * size)
```
After:
```text
// block: [padding][slot n-1 ... slot 1, slot 0][tag 0, tag 1, ...]
table = { tags_ptr, mask, items, budget }   // tags_ptr = the border
tag   = tags_ptr[i]
entry = address tags_ptr - ((i + 1) * size)
```

## hashbrown-048 — Keep in a handle only what later steps cannot get back cheaply

### Generic form
Before:
```text
vacant   = { table, index, hash }
occupied = { table, index, hash }

insert(vacant, value):
    table.tags[index] = tag_of(hash)
    table.slots[index] = value
```
After:
```text
vacant   = { table, index, tag }
occupied = { table, index }        // tag can be read back

insert(vacant, value):
    table.tags[index] = tag
    table.slots[index] = value
remove(occupied):
    return { table, index, table.tags[index] }, value
```

## hashbrown-050 — Raise the smallest size until the elements fill the alignment padding

### Generic form
Before:
```text
n = slots_for(wanted)          // at least 4
bytes = round_up(n * size, WIDTH) + n + WIDTH
```
After:
```text
n = slots_for(wanted)
while (n < WIDTH) and ((n * size) < WIDTH):
    n = n * 2                  // padding would be wasted otherwise
bytes = round_up(n * size, WIDTH) + n + WIDTH
```

## hashbrown-052 — Refill an existing copy instead of building a new one

### Generic form
Before:
```text
dest = clone(source)       // allocate new, then free old
```
After:
```text
assign(dest, source):
    destroy elements of dest
    if dest.slot_count != source.slot_count:
        free dest storage
        dest.storage = allocate(source.slot_count)
    copy source layout and elements into dest
```

## hashbrown-056 — Hand out several mutable entries at once after one overlap check

### Generic form
Before:
```text
a = copy of map.get(k1)
b = copy of map.get(k2)
transfer(a, b)
map.put(k1, a)                 // second lookup of each key
map.put(k2, b)
```
After:
```text
p1 = map.find(k1)
p2 = map.find(k2)
if (p1 is none) or (p2 is none) or (p1 == p2): return failure
transfer(entry at p1, entry at p2)
```

## hashbrown-057 — Choose the word size by what the machine computes natively, not by pointer width

### Generic form
Before:
```text
WORD = 64 bits if pointers are 64 bits else 32 bits
```
After:
```text
if pointers are 64 bits:                  WORD = 64 bits
else if target has 64-bit integer registers: WORD = 64 bits
    // e.g. 32-bit pointer modes of 64-bit CPUs, WebAssembly
else:                                     WORD = 32 bits
```

## hashbrown-058 — Convert byte order at the last step where it matters

### Generic form
Before:
```text
word = byte_swap_if_big_endian(load(p))      // on every load
m = word & HIGH
lane = trailing_zeros(m) / 8
```
After:
```text
word = load(p)                               // native order
m = word & HIGH                              // order does not matter
lane = trailing_zeros(byte_swap_if_big_endian(m)) / 8
// little-endian core without a trailing-zero instruction:
lane = leading_zeros(byte_swap(m)) / 8       // m != 0, flags at bit 7
```

## hashbrown-059 — Benchmark at sizes just below the thresholds, with constant-size churn

### Generic form
Before:
```text
n = 1000
insert n keys
measure: look up all n keys
```
After:
```text
for n in [just above a resize, midway, just below the next]:
    insert n keys
    measure: look up present keys
    measure: look up absent keys
    measure: repeat { insert a new key; remove the oldest }
    // for keys varying in low bits, in high bits, and random
```
