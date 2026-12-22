# Before/after examples for croaring cards (53 cards)

Each `## <card id>` section holds one or more examples. A "Generic form" example is language-neutral pseudocode of the technique; the others are real changes, cut down to the lines that show the technique and distilled from the cited commits, not verbatim. Fetch one card's examples with:
awk '/^## croaring-NNN /{p=1;print;next} /^## /{p=0} p' croaring.md

## croaring-001 — Split a big set into chunks and give each chunk the cheapest representation

### Generic form
Before:
```text
// one form for the whole universe
bitmap = zeroed bits[UNIVERSE]
for v in values:
    bitmap.set(v)
```
After:
```text
for chunk in group values by (v >> CHUNK_BITS):
    list_cost   = 2 * chunk.count          // 16-bit values
    bitmap_cost = CHUNK_SIZE / 8
    runs_cost   = 2 + 4 * chunk.run_count  // start and length
    best = min(list_cost, bitmap_cost, runs_cost)
    if best == runs_cost:      store runs
    else if best == list_cost: store sorted list
    else:                      store bitmap
```

## croaring-002 — Compute the result size first, then build the output once in its final form

### Generic form
Before:
```text
tmp = new bitmap
count = 0
for i in 0..n:
    tmp[i] = a[i] & b[i]
    count += popcount(tmp[i])
if count > LIST_MAX: return tmp
list = decode_bits(tmp)
free(tmp)
return list
```
After:
```text
count = 0
for i in 0..n:
    count += popcount(a[i] & b[i])   // no store
if count > LIST_MAX:
    out = new bitmap
    for i in 0..n: out[i] = a[i] & b[i]
    return out
list = new list with capacity count
for i in 0..n:
    append positions of set bits of (a[i] & b[i]) to list
return list
```

## croaring-003 — Gallop through the longer sorted list when the lengths are very different

### Generic form
Before:
```text
pos = 0
for target in short:
    while pos < n and long[pos] < target:
        pos += 1
    if pos < n and long[pos] == target: emit(target)
```
After:
```text
pos = 0
for target in short:
    if pos < n and long[pos] < target:
        step = 1               // long[pos] < target holds from here
        while pos + step < n and long[pos + step] < target:
            pos += step;  step *= 2
        lo = pos + 1;  hi = min(pos + step, n)
        while lo < hi:
            mid = (lo + hi) / 2
            if long[mid] < target: lo = mid + 1 else: hi = mid
        pos = lo
    if pos < n and long[pos] == target: emit(target)
```

## croaring-004 — Set the switch-over ratio separately for each kernel, and gate on both sizes

### Generic form
Before:
```text
if small.count * RATIO < large.count:
    search_merge(small, large)
else:
    best_available_merge(small, large)
```
After:
```text
if vector_unit_available:
    skip = small.count * RATIO_VECTOR[op] < large.count
           or small.count < MIN_FOR_VECTOR[op]
else:
    skip = small.count * RATIO_SCALAR[op] < large.count
if skip: search_merge(small, large)
else:    best_available_merge(small, large)
// same output on every path; only the speed differs
```

## croaring-005 — Use what the value itself says about its position to shrink the search

### Generic form
Before:
```text
lo = 0;  hi = n
while lo < hi:
    mid = (lo + hi) / 2
    if data[mid] < x: lo = mid + 1 else: hi = mid
found = (lo < n) and (data[lo] == x)
```
After:
```text
// data is sorted, distinct and non-negative: data[i] >= i
lo = 0;  hi = min(n, x + 1)
while lo < hi:
    mid = (lo + hi) / 2
    if data[mid] < x: lo = mid + 1 else: hi = mid
found = (lo < n) and (data[lo] == x)
```

## croaring-007 — Count the complement when it is the shorter part of the range

### Generic form
Before:
```text
inside = 0
for i in first..last:
    inside += popcount(word[i])
return inside
```
After:
```text
// total == sum of popcount(word[0..n])
if last - first <= n / 2:
    return sum of popcount(word[i]) for i in first..last
outside = sum of popcount(word[i]) for i in 0..first
        + sum of popcount(word[i]) for i in last..n
return total - outside
```

## croaring-008 — Derive union, difference and similarity counts from one intersection count

### Generic form
Before:
```text
u = union(a, b)               // allocates and fills
x = intersection(a, b)
similarity = u.count == 0 ? UNDEFINED : x.count / u.count
```
After:
```text
common = intersection_count(a, b)     // no output
union_count = a.count + b.count - common
similarity = union_count == 0 ? UNDEFINED
                              : common / union_count
```

## croaring-009 — Insert a few keys into a large array with one backward block move

### Generic form
Before:
```text
for key in small:                    // sorted, distinct
    i = lower_bound(big, key)
    if i == len(big) or big[i] != key:
        insert key at big[i]         // moves the tail every time
```
After:
```text
added = number of keys in small that are missing in big
end = len(big);  dst = end + added   // big[end..] is in place
grow big by added
for key in small, last to first:
    if dst == end: break             // nothing left to insert
    i = lower_bound(big[0..end], key)
    if i < end and big[i] == key: continue
    block = end - i
    move big[i..end] to big[dst - block..dst]
    dst = dst - block - 1
    big[dst] = key
    end = i
```

## croaring-012 — Group many sorted inputs by key with one heap of cursors

### Generic form
Before:
```text
out = empty sorted map
for m in maps:
    for (key, value) in m:
        out[key] = (key in out) ? combine(out[key], value) : value
```
After:
```text
heap = cursors of all non-empty maps, ordered by key
out = empty sorted map
while heap not empty:
    key = heap.top().key;  group = []
    while heap not empty and heap.top().key == key:
        c = heap.pop()
        append c.value to group
        if c.advance(): push c to heap
    append (key, combine_many(group)) to out     // key is the largest so far
```

## croaring-013 — Move an accumulator to its dense form before it strictly needs it

### Generic form
Before:
```text
acc = sorted list
for s in sources:
    acc = merge_sorted(acc, s)        // new list each time
return acc
```
After:
```text
acc = sorted list
for s in sources:
    if acc is a list and acc.count + s.count > EARLY_LIMIT:
        acc = to_bitmap(acc)
    if acc is a bitmap: set bit v of acc for each v in s
    else: acc = merge_sorted(acc, s)
if acc is a bitmap: acc = to_sorted_list(acc)
return acc
```

## croaring-015 — Build regular data straight in its final form instead of adding elements

### Generic form
Before:
```text
set = empty
for v from begin to end - 1 step k:
    set.add(v)
```
After:
```text
// begin <= end, k >= 1
count = (end - begin + k - 1) / k
if count == 0: set = empty
else if k == 1: set = one run [begin, end)
else if count <= LIST_MAX:
    list = new list with capacity count
    for i in 0..count: list[i] = begin + (i * k)
    set = list
else: set = bitmap filled from (begin, end, k)
```

## croaring-016 — Check a run against a sorted list by its two ends only

### Generic form
Before:
```text
pos = 0
for r in runs:                       // values start ..= start + extra
    for v in r.start ..= r.start + r.extra:
        if pos >= n or list[pos] != v: return false
        pos += 1
return pos == n
```
After:
```text
if total_count(runs) != n: return false
pos = 0
for r in runs:                       // list is sorted and distinct
    if list[pos] != r.start: return false
    if list[pos + r.extra] != r.start + r.extra: return false
    pos += r.extra + 1
return true
```

## croaring-017 — Track free slots with a min-heap and a high-water mark

### Generic form
Before:
```text
take():
    i = first_free
    first_free = next i' > i with slot[i'] empty, else capacity
    return i
release(i):
    slot[i] = EMPTY
    first_free = min(first_free, i)
```
After:
```text
take():                          // caller grows the array if needed
    if holes not empty: return holes.pop_min()
    end += 1
    return end - 1
release(i):
    slot[i] = EMPTY
    if i + 1 == end: end = i     // holes below stay valid
    else: holes.push(i)
```

## croaring-018 — Compact an array in linear time with a map from old to new index

### Generic form
Before:
```text
for hole in free slots, lowest first:
    i = last live slot
    if i < hole: break
    for node in live: replace reference i by hole in node
    slot[hole] = slot[i];  mark slot[i] free
size = live count
```
After:
```text
rank = 0
for i in 0..capacity:
    if live(i): new_index[i] = rank;  rank += 1
for i in 0..capacity:
    if live(i):
        for each reference ref in slot[i]: ref = new_index[ref]
for i in 0..capacity:            // ascending: target <= i
    if live(i): slot[new_index[i]] = slot[i]
size = rank
// keeps the order; the slow version may permute the elements
```

## croaring-022 — Stop counting as soon as the decision is settled

### Generic form
Before:
```text
runs = 0
for i in 0..block_count:
    runs += count_runs(block[i])
convert = (runs <= LIMIT)
```
After:
```text
runs = 0
for i in 0..block_count:
    runs += count_runs(block[i])
    if runs > LIMIT: break     // answer is settled
convert = (runs <= LIMIT)
// above LIMIT, runs is only a lower bound
```

## croaring-025 — Recognise the absorbing value and stop working on that part

### Generic form
Before:
```text
for s in sources:
    for part in 0..parts:
        acc[part] = union(acc[part], s[part])
```
After:
```text
for s in sources:
    for part in 0..parts:
        if is_full(acc[part]): continue    // cannot change any more
        acc[part] = union(acc[part], s[part])
        if acc[part].count == PART_SIZE:
            acc[part] = FULL_RUN           // tiny, tested in O(1)
```

## croaring-026 — Ask "is it empty" with a cheaper test than counting

### Generic form
Before:
```text
remove(block, value)
size = 0
for r in block.runs: size += r.length
if size == 0: drop(block)
```
After:
```text
remove(block, value)
if block.run_count == 0: drop(block)
// a stored run always has length >= 1
```

## croaring-028 — Drop shared blocks directly instead of making them private first

### Generic form
Before:
```text
combine_into(slot, other):
    if slot.block.refs > 1:
        fresh = clone(slot.block)
        release(slot.block);  slot.block = fresh
    update_in_place(slot.block, other)
```
After:
```text
combine_into(slot, other):
    if slot.block.refs > 1:
        result = combine_to_new(slot.block, other)   // one pass
        release(slot.block);  slot.block = result
    else:
        update_in_place(slot.block, other)
```

## croaring-029 — Switch from in-place inserts to one merge pass when the structure must change

### Generic form
Before:
```text
i = 0
for key in b:
    while i < len(a) and a[i] < key: i += 1
    if i == len(a) or a[i] != key:
        insert key at a[i]            // shifts the tail
```
After:
```text
i = 0;  j = 0
while j < len(b):
    while i < len(a) and a[i] < b[j]: i += 1
    if i < len(a) and a[i] == b[j]: j += 1
    else: break                       // first structural change
if j < len(b):
    out = new array, capacity (len(a) + len(b) - j)
    append a[0..i] to out
    append merge_distinct(a[i..], b[j..]) to out
    a = out
```

## croaring-030 — Answer sorted queries in one pass that carries the running prefix

### Generic form
Before:
```text
for q in queries:                    // positions, inclusive
    total = 0
    for i in 0..(q / 64):
        total += popcount(word[i])
    out(total + popcount(word[q / 64] & low_mask(q % 64)))
```
After:
```text
i = 0;  total = 0
for q in queries:                    // ascending positions
    while i < q / 64:
        total += popcount(word[i])
        i += 1
    out(total + popcount(word[i] & low_mask(q % 64)))
// low_mask(b) has bits 0..=b set
```

## croaring-031 — Keep the unread rest of the current word in the iterator

### Generic form
Before:
```text
next(it):                        // position after it.pos, or NONE
    p = it.pos + 1
    i = p / 64
    if i >= n: return NONE
    w = word[i] & (ALL_ONES << (p % 64))
    while w == 0:
        i += 1
        if i >= n: return NONE
        w = word[i]
    it.pos = (64 * i) + trailing_zeros(w)
    return it.pos
```
After:
```text
next(it):                        // it.rest holds the unread bits
    while it.rest == 0:
        if it.index + 1 >= n: return NONE
        it.index += 1
        it.rest = word[it.index]
    it.pos = (64 * it.index) + trailing_zeros(it.rest)
    it.rest = it.rest & (it.rest - 1)
    return it.pos
// other moves must rebuild it.rest and it.index from it.pos
```

## croaring-034 — Decode bitmaps a byte at a time with a table of positions

### Generic form
Before:
```text
for i in 0..byte_count:
    b = bits[i]
    while b != 0:
        out[k] = (8 * i) + trailing_zeros(b);  k += 1
        b = b & (b - 1)
```
After:
```text
// positions[v] = set bit positions of v, padded to 8 lanes
// length[v]    = popcount(v)
i = 0
while i < byte_count and k + 8 <= capacity(out):
    b = bits[i]
    out[k..k + 8] = positions[b] + (8 * i)     // 8 lanes, some junk
    k += length[b]
    i += 1
decode bits[i..byte_count] with the bit loop
```

## croaring-035 — Narrow a search to one small block, then compare the whole block at once

### Generic form
Before:
```text
lo = 0;  hi = n
while lo < hi:
    mid = (lo + hi) / 2
    if data[mid] < target: lo = mid + 1
    else: hi = mid
return lo
```
After:
```text
base = 0;  count = n / BLOCK          // whole blocks
last(b) = data[(b + 1) * BLOCK - 1]
while count > 3:
    q = count / 4
    below = (last(base + q) < target) + (last(base + 2*q) < target)
          + (last(base + 3*q) < target)
    base += below * q;  count -= 3 * q
while count > 1:
    half = count / 2
    if last(base + half) < target: base += half    // conditional move
    count -= half
if n >= BLOCK and last(base) < target: base += 1
end = min((base + 1) * BLOCK, n)
return base * BLOCK + number of data[base * BLOCK .. end] below target
```

## croaring-037 — Advance both merge cursors with comparison results

### Generic form
Before:
```text
while i < n and j < m:
    if a[i] < b[j]:      out[k] = a[i];  i += 1
    else if a[i] > b[j]: out[k] = b[j];  j += 1
    else:                out[k] = a[i];  i += 1;  j += 1
    k += 1
append a[i..n] and b[j..m] to out
```
After:
```text
while i < n and j < m:
    x = a[i];  y = b[j]
    out[k] = min(x, y)
    i += (x <= y) ? 1 : 0        // no jump
    j += (y <= x) ? 1 : 0
    k += 1
append a[i..n] and b[j..m] to out
```

## croaring-038 — Compare whole blocks before merging element by element

### Generic form
Before:
```text
while i < n and j < m:
    step(i, j)                       // one value per round
append the rest
```
After:
```text
while i + 4 <= n and j + 4 <= m:
    if a[i + 3] < b[j]:
        copy a[i..i + 4] to out;  i += 4;  k += 4
    else if b[j + 3] < a[i]:
        copy b[j..j + 4] to out;  j += 4;  k += 4
    else if a[i..i + 4] == b[j..j + 4]:
        copy a[i..i + 4] to out;  i += 4;  j += 4;  k += 4
    else:
        repeat 4 times: step(i, j)   // each uses at most one per side
while i < n and j < m: step(i, j)
append the rest
```

## croaring-042 — Duplicate a loop body so the branch history tells the cases apart

### Generic form
Before:
```text
loop:
    process(block_a, block_b)
    if last(block_a) <= last(block_b):
        advance a, or exit
    if last(block_b) <= last(block_a):
        advance b, or exit
```
After:
```text
after_a:                       // a was advanced last
    process(block_a, block_b)
    if last(block_a) <= last(block_b):
        also advance b if equal;  advance a, or exit
        goto after_a
    advance b, or exit
    // fall through: b was advanced last
after_b:
    process(block_a, block_b)
    if last(block_b) <= last(block_a):
        also advance a if equal;  advance b, or exit
        goto after_b
    advance a, or exit
    goto after_a
```

## croaring-044 — Run several binary searches in lockstep so their cache misses overlap

### Generic form
Before:
```text
for t in 0..4:
    lo = 0;  hi = n
    while lo < hi:
        mid = (lo + hi) / 2
        if data[mid] < target[t]: lo = mid + 1
        else: hi = mid
    index[t] = lo              // first position with data >= target
```
After:
```text
base[0..4] = 0;  len = n
while len > 1:
    half = len / 2
    for t in 0..4:             // independent loads
        go = data[base[t] + half - 1] < target[t]
        base[t] = go ? base[t] + half : base[t]
    len -= half
for t in 0..4:                 // len is 1, or 0 when n == 0
    miss = (n > 0) and (data[base[t]] < target[t])
    index[t] = base[t] + (miss ? 1 : 0)
```

## croaring-045 — Collect a batch of pointers first, then load the targets

### Generic form
Before:
```text
total = 0
while cursor valid:
    block = cursor.value
    total += size_of(block)        // miss
    cursor.next()                  // waits behind it
```
After:
```text
total = 0
while cursor valid:
    k = 0
    while cursor valid and k < BATCH:
        batch[k] = cursor.value;  k += 1
        cursor.next()
    for i in 0..k:
        total += size_of(batch[i])  // misses overlap
```

## croaring-049 — Find the k-th set bit by halving the word with population counts

### Generic form
Before:
```text
// rank < popcount(word)
for i in 0..rank:
    word = word & (word - 1)      // drop lowest set bit
return count_trailing_zeros(word)
```
After:
```text
// rank < popcount(word)
pos = 0
for width in [32, 16, 8, 4, 2, 1]:
    low = popcount(word & ((1 << width) - 1))
    if rank >= low:               // conditional move
        rank -= low
        word = word >> width
        pos += width
return pos
```

## croaring-050 — Count or find runs of set bits with one shift and a mask

### Generic form
Before:
```text
runs = 0;  previous = 0
for i in 0..n:
    for b in 0..64:
        bit = (word[i] >> b) & 1
        if (bit == 1) and (previous == 0): runs += 1
        previous = bit
```
After:
```text
runs = 0;  carry = 0
for i in 0..n:                     // 64-bit words
    w = word[i]
    starts = w & ~((w << 1) | carry)
    runs += popcount(starts)
    carry = w >> 63                // last bit of this word
```

## croaring-051 — Extract runs of ones by filling and clearing with add and subtract

### Generic form
Before:
```text
start = NONE
for v in 0..(64 * n):
    bit = (word[v / 64] >> (v % 64)) & 1
    if (bit == 1) and (start == NONE): start = v
    if (bit == 0) and (start != NONE): emit(start, v); start = NONE
if start != NONE: emit(start, 64 * n)
```
After:
```text
i = 0;  w = (n > 0) ? word[0] : 0        // emit [start, end)
loop:
    while w == 0:
        i += 1
        if i >= n: return
        w = word[i]
    start = (64 * i) + trailing_zeros(w)
    w = w | (w - 1)                      // fill below the run
    while w == ALL_ONES:
        i += 1
        if i == n: emit(start, 64 * n); return
        w = word[i]
    emit(start, (64 * i) + trailing_zeros(~w))
    w = w & (w + 1)                      // drop the finished run
```

## croaring-052 — Precompute one word of a periodic pattern and stamp it

### Generic form
Before:
```text
// bits is all zero; begin <= end
for v from begin to end - 1 step period:
    bits[v / 64] |= 1 << (v % 64)
```
After:
```text
// bits is all zero; period divides 64
if begin >= end: return
pattern = 0
for b from (begin % period) to 63 step period:
    pattern |= 1 << b
first = begin / 64;  last = (end - 1) / 64
for i in first..=last: bits[i] = pattern
bits[first] &= ALL_ONES << (begin % 64)
bits[last]  &= ALL_ONES >> (63 - ((end - 1) % 64))
```

## croaring-053 — Update a counter from the difference between old and new state

### Generic form
Before:
```text
add(p):
    if (word[p / 64] >> (p % 64)) & 1 == 0:
        word[p / 64] |= 1 << (p % 64)
        count += 1
        return true
    return false
```
After:
```text
add(p):
    old = word[p / 64]
    new = old | (1 << (p % 64))
    changed = (old ^ new) >> (p % 64)     // 0 or 1, logical shift
    word[p / 64] = new
    count += changed
    return changed == 1
```

## croaring-054 — Compare short variable-length keys as one masked word

### Generic form
Before:
```text
for i in 0..length:
    if node.prefix[i] != key[depth + i]: return NO_MATCH
```
After:
```text
// length <= 5 here; key_word holds the 6 key bytes, little-endian
// depth + length <= 6;  8 bytes at node are readable
stored = load 8 bytes at node           // byte 0 is the length
mask = (1 << (8 * length)) - 1
diff = (stored >> 8) ^ (key_word >> (8 * depth))
if (diff & mask) != 0: return NO_MATCH
```

## croaring-057 — Expose only the hot fields so accessors can be inlined

### Generic form
Before:
```text
// header: type is opaque
declare has_value(it), value(it)        // calls into the library
while has_value(it):
    use(value(it))
    advance(it)
```
After:
```text
// header
struct PublicPart { value; has_value }
inline has_value(it): return (it as PublicPart).has_value
inline value(it):     return (it as PublicPart).value
// library, private
struct Iterator { PublicPart pub;  ...private fields... }
static_assert(offset of pub == 0)
```

## croaring-059 — Copy a small input aside so the fast out-of-place kernel can run

### Generic form
Before:
```text
// in place, one element at a time
shift a.data up by b.count
scalar_merge(a.data[b.count..], b.data, into a.data)
```
After:
```text
local uninitialised scratch[MAX_LIST]     // a.count <= MAX_LIST
copy a.data[0..a.count] to scratch
a.count = vector_merge(scratch[0..a.count], b.data[0..b.count],
                       into a.data)       // no overlap now
// both give the sorted union; a.capacity must cover it
```

## croaring-060 — Intersect sorted lists by comparing whole blocks all-to-all

### Generic form
Before:
```text
while i < n and j < m:
    if a[i] < b[j]:      i += 1
    else if b[j] < a[i]: j += 1
    else: emit(a[i]);  i += 1;  j += 1
```
After:
```text
while i + 8 <= n and j + 8 <= m:
    mask = lanes of a[i..i + 8] equal to any lane of b[j..j + 8]
    store pack_left(a[i..i + 8], mask) at out[k]   // writes 8 lanes
    k += popcount(mask)
    last_a = a[i + 7];  last_b = b[j + 7]
    if last_a <= last_b: i += 8
    if last_b <= last_a: j += 8
finish a[i..n] and b[j..m] with the scalar loop
// out needs 8 lanes of slack past the result
```

## croaring-061 — Shift the data so that a reserved value can only occur in a harmless place

### Generic form
Before:
```text
// find_any() stops at a lane equal to 0
if a[0] == 0 or b[0] == 0:
    use slow_compare_with_lengths until zeros are passed
while blocks remain:
    if find_any(block_a, block_b): return true
    advance the block with the smaller maximum
```
After:
```text
// lists are sorted and distinct: MAX_VALUE is last, if present
while blocks remain:
    if find_any(block_a + 1, block_b + 1): return true
    // only MAX_VALUE wraps to 0, and nothing follows it
    if max_a == max_b: return true       // covers MAX_VALUE in both
    advance the block with the smaller maximum
```

## croaring-062 — Merge sorted vectors with a reversed input and log-depth min/max stages

### Generic form
Before:
```text
while i < n and j < m:
    if a[i] <= b[j]: out[k] = a[i];  i += 1
    else:            out[k] = b[j];  j += 1
    k += 1
append the rest
```
After:
```text
if n < W or m < W: return scalar_merge(a, b)
(low, carry) = network(a[0..W], reverse(b[0..W]))
out[0..W] = low;  k = W;  i = W;  j = W
while i + W <= n and j + W <= m:
    if a[i] <= b[j]: next = a[i..i + W];  i += W
    else:            next = b[j..j + W];  j += W
    (low, carry) = network(carry, reverse(next))
    out[k..k + W] = low;  k += W
scalar-merge carry, a[i..n] and b[j..m] into out from k
// network(): log2(2W) min/max stages, both halves sorted
```

## croaring-063 — Remove duplicates by comparing a sorted vector with itself shifted by one

### Generic form
Before:
```text
k = 0
for i in 0..n:                 // data is sorted
    if i == 0 or data[i] != data[i - 1]:
        out[k] = data[i];  k += 1
```
After:
```text
if n == 0: return 0
out[0] = data[0];  k = 1;  i = 1
while i + W <= n:              // data is sorted
    current  = data[i..i + W]
    previous = data[i - 1..i - 1 + W]    // shifted by one lane
    keep = lanes where current != previous
    store pack_left(current, keep) at out[k]
    k += popcount(keep);  i += W
while i < n:
    if data[i] != data[i - 1]: out[k] = data[i];  k += 1
    i += 1
return k
```

## croaring-064 — Count bits of long arrays through a carry-save adder tree

### Generic form
Before:
```text
total = 0
for i in 0..n:
    total += popcount(vec[i])
return total
```
After:
```text
// add3(a, b, c): sum = a ^ b ^ c
//                carry = (a & b) | (c & (a ^ b))
ones = 0;  twos = 0;  total = 0;  i = 0
while i + 4 <= n:
    (ones, t1) = add3(ones, vec[i], vec[i + 1])
    (ones, t2) = add3(ones, vec[i + 2], vec[i + 3])
    (twos, fours) = add3(twos, t1, t2)
    total += 4 * popcount(fours)        // 1 count per 4 vectors
    i += 4
total += 2 * popcount(twos) + popcount(ones)
while i < n: total += popcount(vec[i]);  i += 1
return total
```

## croaring-066 — Decode bits to indices with a compress and a store of exactly the valid lanes

### Generic form
Before:
```text
for i in 0..n:
    w = word[i]
    while w != 0:
        out[k] = (64 * i) + trailing_zeros(w);  k += 1
        w = w & (w - 1)
```
After:
```text
base = 0
for i in 0..n:
    count = popcount(word[i])
    packed = compress(numbers 0..64, mask = word[i])
    for b in 0..ceil(count / LANES):              // often 1
        part = widen(packed[b * LANES .. (b + 1) * LANES]) + base
        valid = min(count - (b * LANES), LANES)
        masked_store(out[k + (b * LANES)], part, first valid lanes)
    k += count
    base += 64
```

## croaring-067 — Get neighbour values with an overlapping load instead of a carry

### Generic form
Before:
```text
carry = 0
for i in 0..n:
    prev = carry
    carry = word[i] >> 63               // loop-carried
    count += popcount(word[i] & ~((word[i] << 1) | prev))
```
After:
```text
if n > 0: count += popcount(word[0] & ~(word[0] << 1))
i = 1
while i + W <= n:
    current  = load word[i..i + W]
    previous = load word[i - 1..i - 1 + W]   // one element back
    count += popcount(current & ~((current << 1) | (previous >> 63)))
    i += W
while i < n:
    count += popcount(word[i] & ~((word[i] << 1) | (word[i - 1] >> 63)))
    i += 1
```

## croaring-070 — Decode with the fast narrow kernel into scratch, then widen

### Generic form
Before:
```text
for each block:
    for each value v in block:             // one at a time
        out[k] = block.high_bits | v;  k += 1
```
After:
```text
for each block:
    if fast_decoder_available(block):
        count = fast_decode_32(block, scratch)
        for i in 0..count:                 // vectorised
            out[k + i] = block.high_bits | scratch[i]
        k += count
    else:
        for each value v in block:
            out[k] = block.high_bits | v;  k += 1
```

## croaring-073 — Keep flat side arrays for whole-collection passes over a tree

### Generic form
Before:
```text
total = 0
cursor = tree.first()
while cursor valid:                   // pointer chasing
    leaf = cursor.value
    total += size_of(object[leaf.slot], leaf.type)
    cursor = tree.next(cursor)
```
After:
```text
total = 0
for i in 0..used_end:                 // sequential
    if object[i] != NULL:
        total += size_of(object[i], type[i])
```

## croaring-075 — Use indices for links so that a copy is a block copy

### Generic form
Before:
```text
copy(source):
    result = new Tree
    for (key, value) in source in order:
        result.insert(key, value)      // search and grow each time
    return result
```
After:
```text
copy(source):
    if source.live_nodes < source.capacity / 2:
        return rebuild_compact(source)
    result.nodes = allocate(source.capacity * NODE_SIZE)
    copy(result.nodes, source.nodes, source.capacity * NODE_SIZE)
    result.root = source.root          // an index, still valid
    result.first_free = source.first_free
    result.capacity = source.capacity
    return result
```

## croaring-076 — Move the input to the end of its own buffer and merge toward the front

### Generic form
Before:
```text
out = allocate(a.count + b.count)
n = merge_distinct(a.data[0..a.count], b.data, out)
free(a.data)
a.data = out;  a.count = n
```
After:
```text
// a.capacity >= a.count + b.count
move a.data[0..a.count] to a.data[b.count..b.count + a.count]
i = b.count;  end_a = b.count + a.count;  j = 0;  n = 0
while i < end_a and j < b.count:
    x = a.data[i];  y = b.data[j]
    a.data[n] = min(x, y);  n += 1
    if x <= y: i += 1
    if y <= x: j += 1
while i < end_a:   a.data[n] = a.data[i];  n += 1;  i += 1
while j < b.count: a.data[n] = b.data[j];  n += 1;  j += 1
a.count = n
```

## croaring-077 — Give tree nodes a layout that fits their number of children

### Generic form
Before:
```text
struct Node: child[256]
find(node, byte): return node.child[byte]
```
After:
```text
find(node, byte):
    switch node.kind:
        SMALL:                          // up to 16 children
            for i in 0..node.count:
                if node.key[i] == byte: return node.child[i]
            return NONE
        MEDIUM:                         // up to 48 children
            slot = node.slot_of[byte]
            return (slot == EMPTY) ? NONE : node.child[slot]
        FULL:
            return node.child[byte]
```

## croaring-083 — Make the iterator a plain value that caches its current block

### Generic form
Before:
```text
it = allocate(sizeof(Iterator))
next(it):
    block = it.parent.blocks[it.i]
    type  = it.parent.types[it.i]
    high  = it.parent.keys[it.i] << 16
    return step(block, type, high, it)
```
After:
```text
local it                         // on the caller's stack
init(it, parent)
on block change:                 // rare
    it.block = parent.blocks[it.i]
    it.type  = parent.types[it.i]
    it.high  = parent.keys[it.i] << 16
next(it):
    return step(it.block, it.type, it.high, it)
```

## croaring-086 — Combine many inputs smallest first with a heap

### Generic form
Before:
```text
result = copy(input[0])
for i in 1..n:               // n >= 1
    result = union(result, input[i])
return result
```
After:
```text
heap = min-heap of all inputs, ordered by size   // n >= 1
while heap.count > 1:
    a = heap.pop();  b = heap.pop()
    if a is temporary: merged = union_into(a, b)
    else if b is temporary: merged = union_into(b, a)
    else: merged = union(a, b)
    mark merged temporary
    heap.push(merged)
return heap.pop()            // copy it if it is still an input
```

## croaring-091 — Re-measure size cutoffs whenever a kernel changes

### Generic form
Before:
```text
convert(bitmap):
    if bitmap.count >= MEASURED_LAST_YEAR:
        return vector_decode(bitmap)
    return scalar_decode(bitmap)
```
After:
```text
convert(bitmap):
    return vector_decode(bitmap)      // wins at every size now
// benchmark kept beside it, for each size and layout:
//   time(convert), time(scalar_decode), time(vector_decode)
```

## croaring-092 — Benchmark varied inputs, skewed shapes and each path by force

### Generic form
Before:
```text
input = make_input(SIZE)
repeat MANY times:
    time(kernel(input))
```
After:
```text
for layout in [uniform, clustered, runs]:
    for (n, m) in [equal, skewed, tiny]:
        inputs = many different inputs of this shape
        for path in [scalar, vector, dispatcher]:
            for x in cycle(inputs):
                time(path(x, same_output_buffer))
compare against a second build of the unchanged code
```

## croaring-094 — Offer cheap statistics about the internal representation

### Generic form
Before:
```text
print(set.count)
print(process_memory())
```
After:
```text
stats = zeroed Stats
for block in set.blocks:
    stats.blocks[block.kind]   += 1
    stats.elements[block.kind] += block.count      // stored
    stats.bytes[block.kind]    += block.byte_size  // from header
print(stats)
```
