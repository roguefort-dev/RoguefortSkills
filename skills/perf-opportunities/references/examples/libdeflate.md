# Before/after examples for libdeflate cards (42 cards)

Each `## <card id>` section holds one or more examples. A "Generic form" example is language-neutral pseudocode of the technique; the others are real changes, cut down to the lines that show the technique and distilled from the cited commits, not verbatim. Fetch one card's examples with:
awk '/^## libdeflate-NNN /{p=1;print;next} /^## /{p=0} p' libdeflate.md

## libdeflate-001 — Start each block from the previous solution, weighted by similarity

### Generic form
Before:
```text
model = default_model
result = refine(model, passes)
```
After:
```text
# by design this gives a different, usually better, starting point
change = difference(statistics, previous_statistics)
if first_block or change > large:
    model = default_model
else if change > medium:
    model = (3 * default_model + previous_model) / 4
else:
    model = (default_model + 3 * previous_model) / 4
result = refine(model, passes)
```

## libdeflate-004 — Counting-sort the small keys and compare-sort only the large ones

### Generic form
Before:
```text
for s in 0..n:
    sorted[s] = (key[s] << 10) | s
comparison_sort(sorted, 0, n)
```
After:
```text
# buckets >= 2; the last one collects every key >= buckets - 1
start = zeros(buckets + 1)
for s in 0..n:
    start[min(key[s], buckets - 1) + 1] += 1
for b in 0..buckets:
    start[b + 1] += start[b]
large = start[buckets - 1]
for s in 0..n:
    b = min(key[s], buckets - 1)
    sorted[start[b]] = (key[s] << 10) | s
    start[b] += 1
comparison_sort(sorted, large, n)
```

## libdeflate-005 — Compute tree depths with one reverse array scan and limit them on the way

### Generic form
Before:
```text
for node from root - 1 down to 0:
    depth[node] = depth[parent[node]] + 1
for leaf in 0..num_leaves:
    leaves_at[depth[leaf_parent[leaf]] + 1] += 1
# then repair every depth above max_depth in further passes
```
After:
```text
# leaf links are not needed; same counts whenever no depth hits the limit
leaves_at[1] = 2                       # the root alone has two leaves
for node from root - 1 down to 0:
    depth[node] = depth[parent[node]] + 1
    d = min(depth[node], max_depth - 1)
    while leaves_at[d] == 0: d -= 1    # by design approximate at the limit
    leaves_at[d] -= 1                  # this leaf becomes an inner node
    leaves_at[d + 1] += 2
```

## libdeflate-007 — Skip the prefix already known to match during an ordered search

### Generic form
Before:
```text
while lo < hi:
    mid = (lo + hi) / 2
    k = 0
    while k < width and rows[mid][k] == key[k]: k += 1
    if k < width and rows[mid][k] < key[k]: lo = mid + 1
    else: hi = mid
```
After:
```text
common_lo = 0
common_hi = 0
while lo < hi:
    mid = (lo + hi) / 2
    k = min(common_lo, common_hi)      # known to match
    while k < width and rows[mid][k] == key[k]: k += 1
    if k < width and rows[mid][k] < key[k]:
        lo = mid + 1
        common_lo = k
    else:
        hi = mid
        common_hi = k
```

## libdeflate-009 — Sample the first few kilobytes to choose parameters

### Generic form
Before:
```text
min_match = 3                      # one setting for all data
```
After:
```text
# by design the parameter now depends on the data
used = 256 zeros
for i in 0..min(n, 4096): used[data[i]] = 1
distinct = sum of used
min_match = table_by_distinct[distinct]
# later, every so often: recompute from the counts of the current block
```

## libdeflate-010 — Map effort levels to different algorithms, not only different limits

### Generic form
Before:
```text
# one algorithm, scaled by a depth parameter
compress(input, depth = depth_for[level])
```
After:
```text
if level == 0: store(input)
else if level == 1: small_bucket_search(input)
else if level <= 4: greedy(input, limits[level])
else if level <= 7: lazy_one_step(input, limits[level])
else if level <= 9: lazy_two_steps(input, limits[level])
else: iterative_optimum(input, limits[level])
```

## libdeflate-012 — Offer a whole-buffer interface with a size bound instead of a stream

### Generic form
Before:
```text
stream = open_stream()
while has_input:
    feed(stream, next_piece)             # copies into an internal window
    collect(stream, output_piece)
close(stream)
```
After:
```text
output = allocate(size_bound(input_size))
actual = process(input, input_size, output, capacity(output))
```

## libdeflate-013 — End an iterative refinement when its input repeats

### Generic form
Before:
```text
for pass in 0..max_passes:
    result = solve(model)
    model = derive_model(result)
```
After:
```text
for pass in 0..max_passes:
    result = solve(model)
    next_model = derive_model(result)
    if next_model == model: break      # another pass would repeat this one
    model = next_model
```

## libdeflate-014 — Stop optimising when a pass gains less than it is worth

### Generic form
Before:
```text
for pass in 0..4:
    result = solve(model)
    model = derive_model(result)
```
After:
```text
# by design the result can differ from a fixed number of passes
for pass in 0..max_passes:             # may now be higher, such as 10
    result = solve(model)
    cost = exact_cost(result)
    if cost + min_gain > best_cost: break
    best_cost = cost
    best_model = model
    model = derive_model(result)
if cost >= best_cost + min_loss:
    result = solve(best_model)         # last pass was clearly worse
```

## libdeflate-016 — Skip rebuilding derived tables that are already loaded

### Generic form
Before:
```text
for i in 0..num_blocks:
    if is_fixed[i]:
        build_fixed_tables()
    else:
        build_custom_tables(i)
    decode_block(i)
```
After:
```text
fixed_loaded = false
for i in 0..num_blocks:
    if is_fixed[i]:
        if not fixed_loaded: build_fixed_tables()
        fixed_loaded = true
    else:
        fixed_loaded = false      # shared storage is overwritten
        build_custom_tables(i)
    decode_block(i)
```

## libdeflate-018 — Reorder steps so one computed statistic serves them all

### Generic form
Before:
```text
count_bytes(data, histogram)
estimate_a(histogram)
build_other_statistics(histogram)      # overwrites it
count_bytes(data, histogram)           # the same work again
estimate_b(histogram)
```
After:
```text
count_bytes(data, histogram)
estimate_a(histogram)
estimate_b(histogram)                  # moved up, reuses the counts
build_other_statistics(histogram)
```

## libdeflate-021 — Resolve two short symbols with one table lookup

### Generic form
Before:
```text
while out < n:
    e = single[bits & 15]
    output[out] = e.first
    out += 1
    bits = bits >> e.length
```
After:
```text
# pairs[i] holds two symbols if both codes fit in 4 bits, else one
while n - out >= 2:
    e = pairs[bits & 15]
    output[out] = e.first
    output[out + 1] = e.second   # overwritten later when count is 1
    out += e.count
    bits = bits >> e.length
if out < n:                      # at most one symbol left
    output[out] = single[bits & 15].first
    bits = bits >> single[bits & 15].length
    out += 1
```

## libdeflate-022 — Build a replicated lookup table by doubling it

### Generic form
Before:
```text
for c in 0..num_codes:
    i = reversed_code[c]
    while i < (1 << table_bits):
        table[i] = value[c]
        i += 1 << code_len[c]
```
After:
```text
# precondition: codes sorted by length and together fill the code space
size = 1
for c in 0..num_codes:
    while size < (1 << code_len[c]):
        copy(table, size, table, 0, size)   # second half = first half
        size = 2 * size
    table[reversed_code[c]] = value[c]
while size < (1 << table_bits):
    copy(table, size, table, 0, size)
    size = 2 * size
```

## libdeflate-025 — Fold a two-range lookup into one table with a computed shift

### Generic form
Before:
```text
if offset <= 256:
    slot = small_slot[offset - 1]
else:
    slot = small_slot[(offset - 1) >> 7] + 14
```
After:
```text
# precondition: 1 <= offset <= 32768
shift = u32(256 - offset) >> 29        # 0 if offset <= 256, else 7
slot = small_slot[(offset - 1) >> shift] + (2 * shift)
```

## libdeflate-028 — Test the common case first and guard all rare cases with one shared flag

### Generic form
Before:
```text
if entry & END: kind = 3
else if entry & SUBTABLE: kind = 2
else if entry & LITERAL: kind = 0
else: kind = 1
```
After:
```text
# the builder sets EXCEPTIONAL on every END and every SUBTABLE entry
if entry & LITERAL: kind = 0
else if not (entry & EXCEPTIONAL): kind = 1
else if entry & END: kind = 3
else: kind = 2
```

## libdeflate-030 — Split the loop where a safety check becomes always true

### Generic form
Before:
```text
for i in 0..n:
    if distance[i] > pos: return error
    output[pos] = output[pos - distance[i]]
    pos += 1
```
After:
```text
# precondition: 1 <= distance[i] <= MAX_DISTANCE for any input
i = 0
while i < n and pos < MAX_DISTANCE:
    if distance[i] > pos: return error
    output[pos] = output[pos - distance[i]]
    pos += 1
    i += 1
while i < n:                       # the check can no longer fail
    output[pos] = output[pos - distance[i]]
    pos += 1
    i += 1
```

## libdeflate-031 — Fill unused table slots with valid entries so the loop needs no error test

### Generic form
Before:
```text
entry = table[index]
if entry == INVALID: return error
emit(entry)
```
After:
```text
# in the builder, once
for i in 0..table_size:
    if table[i] == INVALID: table[i] = some_valid_entry

# in the hot loop
emit(table[index])
# by design, corrupt input now yields harmless output instead of an error here
```

## libdeflate-032 — Track a running minimum with conditional selects

### Generic form
Before:
```text
for j in 0..n:
    cost = base[j] + tail[j]
    if cost < best:
        best = cost
        best_item = j          # conditional store
```
After:
```text
for j in 0..n:
    cost = base[j] + tail[j]
    better = cost < best
    best = select(better, cost, best)
    best_item = select(better, j, best_item)
```

## libdeflate-033 — Test for the minimum useful run with one word compare

### Generic form
Before:
```text
while i < n:
    end = i + 1
    while end < n and data[end] == data[i]: end += 1
    if end - i >= 4:
        emit_run(data[i], end - i)
        i = end
    else:
        emit_one(data[i])
        i += 1
```
After:
```text
while i < n:
    v = data[i]
    if n - i < 4 or load4(data, i) != v * 0x01010101:
        emit_one(v)
        i += 1
    else:
        end = i + 4
        while n - end >= 8 and load8(data, end) == v * 0x0101010101010101:
            end += 8
        while end < n and data[end] == v: end += 1
        emit_run(v, end - i)
        i = end
```

## libdeflate-035 — Write separate loops for finding the first hit and for improving it

### Generic form
Before:
```text
for i in 0..num_candidates:
    c = candidate[i]
    if best > 0 and (best == max_len or data[c + best] != data[pos + best]):
        continue
    length = match_length(c)
    if length >= 4 and length > best:
        best = length
```
After:
```text
# precondition: max_len >= 4
i = 0
while i < num_candidates and load4(data, candidate[i]) != load4(data, pos):
    i += 1                                 # phase 1: any match of 4
if i < num_candidates:
    best = match_length(candidate[i])
    i += 1
while i < num_candidates and best < max_len:   # phase 2: beat it
    c = candidate[i]
    if data[c + best] == data[pos + best]:
        best = max(best, match_length(c))
    i += 1
```

## libdeflate-036 — Skip alignment and set-up work for short input

### Generic form
Before:
```text
align pointer with a partial block     # always
main loop with aligned loads
handle the tail
```
After:
```text
if length > LARGE and pointer is not aligned:
    align pointer with a partial block
main loop with loads that allow any address
handle the tail
```

## libdeflate-039 — Repeat a short pattern by storing one loaded word at the pattern stride

### Generic form
Before:
```text
for k in 0..length:
    output[dst + k] = output[dst - distance + k]
dst += length
```
After:
```text
# precondition: 1 <= distance < 8, and at least
# max(8, length + 7) accessible bytes at dst
end = dst + length
pattern = load8(output, dst - distance)  # first 'distance' bytes are valid
while dst < end:
    store8(output, dst, pattern)         # invalid tail is overwritten next
    dst += distance
dst = end
```

## libdeflate-040 — Let the common record imply its own step size

### Generic form
Before:
```text
while i < n:
    item = items[i]                # (payload << 9) | step
    emit(item >> 9)
    i += item & 511                # next address depends on this load
```
After:
```text
while i < n:
    item = compact[i]              # literal: the value itself, below 256
    if item < 256:
        emit(item)
        i += 1                     # constant step, no dependency
    else:                          # (step << 23) | payload
        emit(item & 0xFFFF)
        i += item >> 23
```

## libdeflate-044 — Split a serial computation into chunks, run them interleaved, then combine

### Generic form
Before:
```text
for i in 0..3 * len:
    state = step(state, x[i])          # latency-bound chain
```
After:
```text
# step is linear; skip(s, len) advances s past len zero items
a = state
b = 0
c = 0
for i in 0..len:                       # three chains overlap
    a = step(a, x[i])
    b = step(b, x[len + i])
    c = step(c, x[(2 * len) + i])
state = skip(a, len) ^ b
state = skip(state, len) ^ c
```

## libdeflate-045 — Let unused high bits hold garbage and mask only where the value is read

### Generic form
Before:
```text
amount = entry & 0xFF
bits = bits >> amount
count = count - amount
need_refill = count < limit
```
After:
```text
# precondition: low byte of entry <= 63 and <= low byte of count
bits = bits >> (entry & 63)            # the shift hardware does this mask
count = u32(count - entry)             # upper bytes are now garbage
need_refill = (count & 0xFF) < limit   # masked only here
```

## libdeflate-047 — Compare running totals relative to a moving base so they fit narrow lanes

### Generic form
Before:
```text
for i in window..n:                 # totals need wide integers
    best = total[i - 1] + cost[1]
    for k in 2..=window:
        best = min(best, total[i - k] + cost[k])
    total[i] = best
```
After:
```text
# low[i] = total[i] mod 2^16. Precondition: totals in one window differ
# from their newest value by less than 1024, and costs are below 2^15.
for i in window..n:
    base = low[i - 1] - 1024
    best = 0xFFFF
    for k in 1..=window:
        best = min(best, u16(low[i - k] - base) + cost[k])
    low[i] = u16(base + best)
```

## libdeflate-049 — Approximate a logarithmic cost with a bit scan

### Generic form
Before:
```text
if later_length > length: use later
```
After:
```text
# by design: also weighs the distance, whose cost grows with its logarithm
# precondition: both distances >= 1
gain = 4 * (later_length - length)
gain += floor_log2(distance) - floor_log2(later_distance)
if later_length >= length and gain > 2: use later
```

## libdeflate-050 — Replace the final division by two multiplications with precomputed constants

### Generic form
Before:
```text
# x has at most 64 bits; G has degree 32
for bit from 63 down to 32:
    if (x >> bit) & 1:
        x = x ^ (G << (bit - 32))
remainder = x
```
After:
```text
# RECIPROCAL = x^64 divided by G (carryless), computed ahead of time
quotient = clmul(x >> 32, RECIPROCAL) >> 32
remainder = (x ^ clmul(quotient, G)) & 0xFFFFFFFF
```

## libdeflate-052 — Move the hot loop into its own function that is never inlined

### Generic form
Before:
```text
function decode(state):
    parse_header(state)         # many live variables
    build_tables(state)
    while more_symbols(state):  # hot loop shares registers with the rest
        decode_symbol(state)
    check_trailer(state)
```
After:
```text
never inline function hot_loop(tables, context):
    copy position, bit buffer and limits from context into locals
    while more symbols: decode one symbol using locals only
    store the locals back into context

function decode(state):
    parse_header(state)
    build_tables(state)
    hot_loop(state.tables, state.context)
    check_trailer(state)
```

## libdeflate-057 — Switch off size-saving compiler passes for hot files

### Generic form
Before:
```text
compile(all_files, "-O2")                  # newer default outlines code
```
After:
```text
compile(hot_files, "-O2 -mno-outline")     # only if the compiler accepts it
compile(other_files, "-O2")
# size-optimised builds keep the default
```

## libdeflate-058 — Make sure small fixed-size copies compile to single instructions

### Generic form
Before:
```text
# built for size, or freestanding: every load is a function call
function load_word(p):
    copy_memory(local, p, 8)
    return local
```
After:
```text
enable built-in memory copy for this file
function load_word(p):
    copy_memory_builtin(local, p, 8)     # becomes one load
    return local
```

## libdeflate-059 — Call a helper with constants so the compiler computes the result

### Generic form
Before:
```text
if level < 2: hint = 0
else if level < 6: hint = 1
else: hint = 2
header = 0x7800 | (hint << 6)
header = header | (31 - (header % 31))       # runs every call
```
After:
```text
function make_header(hint):                  # inlined, constant argument
    h = 0x7800 | (hint << 6)
    return h | (31 - (h % 31))

if level < 2: header = make_header(0)
else if level < 6: header = make_header(1)
else: header = make_header(2)                # three literals
```

## libdeflate-065 — Sum in narrow per-position counters and multiply once per chunk

### Generic form
Before:
```text
for r in 0..rows:
    for k in 0..16:
        total += weight[k] * data[(16 * r) + k]
```
After:
```text
# precondition: rows <= 257, because 257 * 255 = 65535 fits in 16 bits
sums = zeros(16)                       # 16-bit counters
for r in 0..rows:
    for k in 0..16:
        sums[k] = u16(sums[k] + data[(16 * r) + k])
for k in 0..16:
    total += weight[k] * sums[k]
```

## libdeflate-068 — Store the next few nodes in each linked-list link

### Generic form
Before:
```text
node = first                       # 0 means end of list
while node != 0 and depth > 0:
    visit(node)
    node = next[node]
    depth -= 1
```
After:
```text
# insert: hops[new] = u64((hops[first] << 16) | first), then first = new
# hops[0] is 0; node numbers fit in 16 bits
node = first
link = hops[node]
while node != 0 and depth > 0:
    ahead = hops[link >> 48]       # starts loading four steps early
    for k in 0..4:
        if node == 0 or depth == 0: break
        visit(node)
        node = link & 0xFFFF
        link = link >> 16
        depth -= 1
    link = ahead
```

## libdeflate-070 — Use small inline buckets instead of chains when you check few candidates

### Generic form
Before:
```text
c = head[slot]
next[pos] = c                      # second array to maintain
head[slot] = pos
try(c)
try(next[c])                       # dependent load
```
After:
```text
# by design only the two newest entries per slot are kept
c0 = bucket[slot][0]
c1 = bucket[slot][1]               # same cache line
bucket[slot][0] = pos
bucket[slot][1] = c0
try(c0)
try(c1)
```

## libdeflate-071 — Use the start of a large table instead of a separate small one

### Generic form
Before:
```text
table_small = 256 entries           # for short inputs
table_large = 8 * 256 entries       # its first 256 entries are identical
```
After:
```text
table_large = 8 * 256 entries
table_small = view of table_large, entries 0..256
```

## libdeflate-072 — Compute the exact worst-case size offline and allocate it once

### Generic form
Before:
```text
table = allocate(1 << index_bits)
for each second-level table needed:
    if used + size > capacity(table): table = grow(table)
    fill(table, used, size)
    used += size
```
After:
```text
# worst case over every valid code, found by an offline search:
# 288 symbols, 12 index bits, codes up to 15 bits long
MAX_ENTRIES = 4382
table = fixed array of MAX_ENTRIES inside the context
for each second-level table needed:
    fill(table, used, size)        # cannot overflow
    used += size
```

## libdeflate-074 — Give look-ahead work a fraction of the normal effort

### Generic form
Before:
```text
current = search(pos, depth)
later = search(pos + 1, depth)
if much_better(later, current): use later
```
After:
```text
# by design the look-ahead may miss some improvements
current = search(pos, depth)
later = search(pos + 1, depth / 2)
if not much_better(later, current):
    later = search(pos + 2, depth / 4)
if much_better(later, current): use later
```

## libdeflate-077 — Read virtual zeros past the end and check for overread once

### Generic form
Before:
```text
for i in 0..n:
    while count < width[i]:       # must not look ahead
        if pos == in_len: return error
        bits = bits | (input[pos] << count)
        pos += 1
        count += 8
    output[i] = bits & ((1 << width[i]) - 1)
    bits = bits >> width[i]
    count -= width[i]
```
After:
```text
for i in 0..n:
    while count < 16:             # fixed lookahead; widths are at most 16
        if pos < in_len: bits = bits | (input[pos] << count)
        else: overread += 1       # the missing byte counts as zero
        pos += 1
        count += 8
    if overread > 3: return error # more than the buffer can hold
    output[i] = bits & ((1 << width[i]) - 1)
    bits = bits >> width[i]
    count -= width[i]
if overread > count / 8: return error   # a virtual byte was consumed
```

## libdeflate-079 — Compute the exact output size first, then write without checks

### Generic form
Before:
```text
for i in 0..n:
    if used + width[data[i]] > capacity: return error
    used += width[data[i]]
    put_bits(code[data[i]], width[data[i]])
```
After:
```text
# precondition: used <= capacity
needed = 0
for s in 0..num_symbols:
    needed += count_of[s] * width[s]   # exact, from the histogram
if used + needed > capacity: return error
for i in 0..n:                         # cannot overflow
    put_bits(code[data[i]], width[data[i]])
used += needed
```

## libdeflate-080 — Limit the largest item so more items fit in one batch

### Generic form
Before:
```text
for i in 0..n:
    bits = bits | (code[data[i]] << count)
    count += width[data[i]]
    flush()                        # leaves at most 7 bits
```
After:
```text
# precondition: every width <= 14, so 7 + (4 * 14) = 63 bits fit in 64
i = 0
while n - i >= 4:
    for k in 0..4:                 # unrolled
        bits = bits | (code[data[i + k]] << count)
        count += width[data[i + k]]
    flush()
    i += 4
while i < n:
    bits = bits | (code[data[i]] << count)
    count += width[data[i]]
    flush()
    i += 1
```

## libdeflate-086 — Let tests switch CPU features off to reach every variant

### Generic form
Before:
```text
features = detect_cpu()
use best variant for features              # others never run here
```
After:
```text
features = detect_cpu()
if test build:
    features = features minus list from environment
use best variant for features
```
