# Before/after examples for brotli cards (30 cards)

Each `## <card id>` section holds one or more examples. A "Generic form" example is language-neutral pseudocode of the technique; the others are real changes, cut down to the lines that show the technique and distilled from the cited commits, not verbatim. Fetch one card's examples with:
awk '/^## brotli-NNN /{p=1;print;next} /^## /{p=0} p' brotli.md

## brotli-002 — Thread items into per-key lists as they arrive instead of sorting them later

### Generic form
Before:
```text
// stable order by key in 1..=16; key 0 means "absent"
start = new_array(18, 0)
for s in 0..len(key):
    start[key[s] + 1] += 1
start[1] = 0                          // absent items are not counted
for k in 2..18:
    start[k] += start[k - 1]
order = new_array(start[17], 0)
for s in 0..len(key):
    if key[s] != 0:
        order[start[key[s]]] = s
        start[key[s]] += 1
return order
```
After:
```text
n = len(key)
next = new_array(n + 17, -1)          // slots n..n+17 are the list heads
last = new_array(17, 0)
for k in 0..17:
    last[k] = n + k
for s in 0..n:                        // can run inside the loop that reads keys
    next[last[key[s]]] = s
    last[key[s]] = s
order = []
for k in 1..17:
    s = next[n + k]
    while s >= 0:
        order.append(s)
        s = next[s]
return order
```

## brotli-006 — Start a follow-up search with the smallest result that could still win

### Generic form
Before:
```text
// score = 135 * length - penalty(distance), penalty >= 0
best = score_to_beat
length = 0
for c in candidates:
    n = common_length(data, c, pos, limit)
    score = 135 * n - penalty(pos - c)
    if score > best:
        best = score
        length = n
return [best, length]
```
After:
```text
best = score_to_beat                      // >= 0
length = 0
useless = best / 135                      // rounded down: this length cannot win
for c in candidates:
    if useless >= limit or data[c + useless] != data[pos + useless]:
        continue                          // match would be too short
    n = common_length(data, c, pos, limit)
    score = 135 * n - penalty(pos - c)
    if score > best:
        best = score
        length = n
return [best, length]
```

## brotli-011 — Index base forms only and derive the variants from how far the match reaches

### Generic form
Before:
```text
// id = word + words * dropped, for the word with 0..=9 last letters removed
for dropped in 0..=min(9, len(word) - 4):
    n = len(word) - dropped
    if common_length(word, text, n) == n:      // compared again for each form
        found.append([n, id + (dropped * words)])
return found
```
After:
```text
n = common_length(word, text, len(word))       // one comparison
dropped = len(word) - n
while dropped <= min(9, len(word) - 4):        // every shorter form fits as well
    found.append([len(word) - dropped, id + (dropped * words)])
    dropped += 1
return found
```

## brotli-012 — Decide from a sparse sample of the data

### Generic form
Before:
```text
for x in data:
    counts[x] += 1
return is_compressible(counts, len(data))
```
After:
```text
// approximate by design; stride 1 gives the exact answer
STRIDE = 13                            // prime, to avoid beating with record sizes
samples = 0
for i in 0..len(data) step STRIDE:
    counts[data[i]] += 1
    samples += 1
return is_compressible(counts, samples)
```

## brotli-013 — Merge pairwise within small batches first, and only then across the survivors

### Generic form
Before:
```text
return merge_until_no_gain(items)          // tries all n * (n - 1) / 2 pairs
```
After:
```text
// greedy result may differ by design; the total weight is preserved
survivors = []
for start in 0..len(items) step 64:
    batch = items.slice(start, min(start + 64, len(items)))
    for item in merge_until_no_gain(batch):
        survivors.append(item)
return merge_until_no_gain(survivors)
```

## brotli-014 — Segment a stream greedily by comparing each new block with the last two kinds

### Generic form
Before:
```text
kinds = initial_guess(data)
for round in 0..10:                      // each round visits all data again
    models = build_models(data, kinds)
    kinds = assign_best(data, models)
return kinds
```
After:
```text
// approximate by design
target = MIN_BLOCK
while pos < len(data):
    n = min(target, len(data) - pos)
    choice = cheapest_of(data, pos, n)   // extend last, reuse second last, or new
    if choice == EXTEND_LAST:
        merges += 1
        if merges > 1:
            target += MIN_BLOCK          // uniform region: decide less often
    else:
        merges = 0
        target = MIN_BLOCK
    record(choice, n)
    pos += n
```

## brotli-016 — Use a tiny inlined sort for small arrays: insertion below about a dozen, fixed-gap Shell above

### Generic form
Before:
```text
library_sort(items, compare_callback)       // indirect call per comparison
return items
```
After:
```text
gaps = [57, 23, 10, 4, 1]                   // the last gap must be 1
if len(items) < 13:
    gaps = [1]                              // plain insertion sort
for gap in gaps:
    for i in gap..len(items):
        moving = items[i]
        j = i
        while j >= gap and moving < items[j - gap]:
            items[j] = items[j - gap]
            j -= gap
        items[j] = moving
return items
```

## brotli-017 — Turn repeated range sums into one subtraction with prefix sums

### Generic form
Before:
```text
for r in ranges:                    // r = [first, end], first <= end
    sum = 0
    for i in r[0]..r[1]:
        sum += cost[i]
    out.append(sum)
return out
```
After:
```text
total = new_array(len(cost) + 1, 0) // total[i] = sum of cost[0..i], so total[0] = 0
for i in 0..len(cost):
    total[i + 1] = total[i] + cost[i]
for r in ranges:
    out.append(total[r[1]] - total[r[0]])
return out
```

## brotli-018 — In a shortest-path search, extend only the few best start points and skip lengths that cannot win

### Generic form
Before:
```text
for i in 0..n:
    for start in 0..=i:                      // all earlier nodes
        for length in edges(start, i):
            relax(start, i, length)
```
After:
```text
// near-optimal by design: only 8 starts are kept
queue = sorted ring of at most 8 starts, ordered by cost difference
for i in 0..n:
    insert(queue, i)
    shortest = minimum_useful_length(queue.best, i)
    for start in queue:
        for length in edges(start, i):
            if length >= shortest:
                relax(start, i, length)
```

## brotli-021 — Begin each search with the answer of the previous item

### Generic form
Before:
```text
for item in items:
    best = 0
    for c in 1..candidates:
        if cost(item, c) < cost(item, best):    // full cost each time
            best = c
    out.append(cost(item, best))
return out
```
After:
```text
best = 0
for item in items:
    bound = cost(item, best)                    // previous winner first
    for c in 0..candidates:
        value = cost_limited(item, c, bound)    // stops once it reaches bound
        if value < bound:
            bound = value
            best = c
    out.append(bound)                           // on ties, best may differ
return out
```

## brotli-022 — Check once whether a selector map is constant, then use a loop that never evaluates the selector

### Generic form
Before:
```text
// class of the previous output picks one of several tables
previous = 0
for i in 0..len(src):
    table = tables[map[previous & 63]]
    previous = table[src[i]]
    out.append(previous)
return out
```
After:
```text
differs = 0
for k in 1..64:
    differs |= map[k] ^ map[0]        // no early exit, so no branch per entry
if differs != 0:
    return general_loop(src, map, tables, out)   // the loop from 'before'
table = tables[map[0]]
for i in 0..len(src):
    out.append(table[src[i]])
return out
```

## brotli-023 — Branch around an operation whose operand is almost always zero

### Generic form
Before:
```text
for item in items:                     // item = [base, extra_bits]
    out.append(item[0] + read_bits(item[1]))
return out
```
After:
```text
for item in items:
    value = item[0]
    if item[1] != 0:                   // marked unlikely
        value += read_bits(item[1])
    out.append(value)
return out
```

## brotli-025 — Detect regions that cannot benefit and route them around the expensive stage

### Generic form
Before:
```text
for i in 0..len(text):
    costly_search(i)                    // also inside embedded opaque data
return searched
```
After:
```text
// regions are left unsearched by design; output stays valid but may differ
pos = 0
while pos < len(text):
    region = next_opaque_region(text, pos)    // [start, end], fast marker scan
    for i in pos..region[0]:                  // [len, len] if there is none
        costly_search(i)
    pos = region[1]
return searched
```

## brotli-028 — Append bookkeeping events to small logs and reconcile them in batches

### Generic form
Before:
```text
for e in events:                       // e = [is_release, id], ids unique while live
    if e[0] == 0:
        live.append(e[1])
    else:
        remove_by_search(live, e[1])   // scans the list each time
return sorted(live)
```
After:
```text
for e in events:
    if e[0] == 0:
        fresh.append(e[1])
    else:
        released.append(e[1])
    if max(len(fresh), len(released)) == 64:
        reconcile(live, fresh, released)   // sort, cancel equal pairs, merge
reconcile(live, fresh, released)           // needed before 'live' is read
return sorted(live)
```

## brotli-032 — Use the previous block's model for the next block instead of building one first

### Generic form
Before:
```text
for block in blocks:
    counts = count_symbols(block)          // first pass
    model = build_model(counts)
    models_used.append(model)
    encode(block, model)                   // second pass over the same data
return coded
```
After:
```text
// output size differs by design; the model is sent along, so decoding is exact
model = DEFAULT_MODEL
for block in blocks:
    models_used.append(model)
    counts = encode_and_count(block, model)   // one pass does both
    if len(block) > 0:
        model = build_model(counts)           // used from the next block on
return coded
```

## brotli-033 — Cache the result of accessors that return a fresh copy on each call

### Generic form
Before:
```text
for code in codes:
    out.append(all_kinds()[code])     // clones the whole array per call
return out
```
After:
```text
KINDS = all_kinds()                   // once; private and never modified
for code in codes:
    out.append(KINDS[code])
return out
```

## brotli-035 — Count upward normally and reverse the bits at the end, rather than incrementing a reversed number

### Generic form
Before:
```text
// visit 0 .. 2^bits - 1 in bit-reversed order, 1 <= bits <= 8
key = 0
for i in 0..(1 << bits):
    out.append(key)
    step = 1 << (bits - 1)
    while (key & step) != 0:       // carry moves toward the low bits
        step >>= 1
        key &= (step * 2) - 1
    key = (key & (max(step, 1) - 1)) + step
return out
```
After:
```text
// REVERSE8[b] = b with its 8 bits mirrored
key = 0
step = 1 << (8 - bits)
for i in 0..(1 << bits):
    out.append(REVERSE8[key])
    key += step
return out
```

## brotli-036 — Replace a table over two keys by two small tables whose entries are OR-ed

### Generic form
Before:
```text
// full[a * 256 + b] : 65536 entries per mode
total = 0
for i in 2..len(data):
    total += full[data[i - 1] * 256 + data[i - 2]]
return total
```
After:
```text
// valid only if full[a * 256 + b] == from_last[a] | from_second[b] for all a, b
total = 0
for i in 2..len(data):
    total += from_last[data[i - 1]] | from_second[data[i - 2]]
return total
```

## brotli-043 — Test once whether a ring copy wraps, and run a loop without masks when it does not

### Generic form
Before:
```text
// size = mask + 1; distance >= 1
for i in 0..n:
    ring[pos & mask] = ring[(pos - distance) & mask]
    pos += 1
return pos & mask
```
After:
```text
from = (pos - distance) & mask
if max(from, pos) + n <= mask + 1:       // 0 <= pos <= mask on entry
    for i in 0..n:                       // still byte by byte: ranges may overlap
        ring[pos + i] = ring[from + i]
    return (pos + n) & mask
for i in 0..n:
    ring[(pos + i) & mask] = ring[(from + i) & mask]
return (pos + n) & mask
```

## brotli-051 — Move the logarithm of the total out of the sum and take the others from a table

### Generic form
Before:
```text
bits = 0.0
for c in counts:
    if c > 0:
        bits -= c * log2(c / total)
return bits
```
After:
```text
// LOG2[n] for n < 256, with LOG2[0] = 0 so that empty counts need no test
bits = 0.0
total = 0
for c in counts:
    total += c
    bits -= c * fast_log2(c)       // table if c < 256, library call otherwise
if total > 0:
    bits += total * fast_log2(total)
return bits                        // equal up to floating-point rounding
```

## brotli-052 — Express heuristic scores as scaled integers

### Generic form
Before:
```text
best = -1
best_score = 0.0
for i in 0..len(lengths):
    score = 5.4 * lengths[i] - 1.2 * log2_floor(distances[i])
    if score > best_score:
        best_score = score
        best = i
return best
```
After:
```text
// weights times 100; on exact ties the float version may pick another item
best = -1
best_score = 0
for i in 0..len(lengths):
    score = 540 * lengths[i] - 120 * log2_floor(distances[i])
    if score > best_score:
        best_score = score
        best = i
return best
```

## brotli-054 — Fold key masking into the hash multiplier and fix the shift at compile time

### Generic form
Before:
```text
// 15-bit hash of the low 5 bytes of a 64-bit load; u64 keeps the low 64 bits
for i in 0..n:
    word = load8(data, i)
    word = u64(word << 24)               // drop the upper 3 bytes
    out.append(u64(word * MUL) >> 49)
return out
```
After:
```text
MUL_FOR_5 = u64(MUL << 24)               // once, 24 = 64 - 5 * 8
for i in 0..n:                           // needs 7 readable bytes behind the last key
    out.append(u64(load8(data, i) * MUL_FOR_5) >> 49)
return out
```

## brotli-056 — Compute derivable tables at start-up or on first use instead of shipping them

### Generic form
Before:
```text
constant POWER[256] = { 1, 3, 9, 27, ... }     // stored in the file
return POWER[i & 255]
```
After:
```text
POWER[256]                           // zero-initialised, takes no space in the file
fn ensure_table():                   // run once: at load, or guarded on first use
    value = 1
    for k in 0..256:
        POWER[k] = value
        value = (value * 3) % 65537
ensure_table()
return POWER[i & 255]
```

## brotli-067 — Split analysis from output with a compact buffer of packed decisions

### Generic form
Before:
```text
for i in 0..len(values):
    code = classify(values[i])              // search work
    extra = values[i] - BASE[code]
    counts[code] += 1
    records.append([code, extra])           // one small object per decision
for r in records:
    size += cost(counts[r[0]]) + r[1]
return size
```
After:
```text
// packed = code in the low 8 bits, extra in the 24 bits above
for i in 0..len(values):
    code = classify(values[i])
    packed[i] = code | ((values[i] - BASE[code]) << 8)
for i in 0..len(values):
    counts[packed[i] & 255] += 1
for i in 0..len(values):
    size += cost(counts[packed[i] & 255]) + (packed[i] >> 8)
return size
```

## brotli-068 — Lay out a cost table so that the inner loop walks along memory

### Generic form
Before:
```text
// cost[m][symbol] : one array per model
for symbol in data:
    for m in 0..models:
        total[m] += cost[m][symbol]        // a different cache line each time
return total
```
After:
```text
// by_symbol[(symbol * models) + m] == cost[m][symbol]
for symbol in data:
    row = symbol * models
    for m in 0..models:
        total[m] += by_symbol[row + m]     // consecutive, vectorisable
return total
```

## brotli-069 — Keep only what the backward pass of a dynamic program needs

### Generic form
Before:
```text
// choose a state for each step; cost[i][s], a switch costs SWITCH
for i in 0..steps:
    cheapest = index_of_min(run)
    limit = run[cheapest] + SWITCH
    for s in 0..states:
        from[(i * states) + s] = s
        if run[s] > limit:
            run[s] = limit
            from[(i * states) + s] = cheapest    // one word per cell
        run[s] += cost[i][s]
return walk_back_words(from, index_of_min(run))
```
After:
```text
for i in 0..steps:
    best[i] = index_of_min(run)              // one word per step
    limit = run[best[i]] + SWITCH
    for s in 0..states:
        if run[s] > limit:
            run[s] = limit
            switched[i] |= 1 << s            // one bit per cell
        run[s] += cost[i][s]
// walk back: a set bit means "came from best[i]", otherwise the state stays
return walk_back_bits(best, switched, index_of_min(run))
```

## brotli-072 — Collect output of unknown size in a list of growing blocks and join once

### Generic form
Before:
```text
buf = new_array(4, 0)
for x in items:
    if n == len(buf):
        bigger = new_array(2 * len(buf), 0)
        copy(bigger, 0, buf, 0, n)          // earlier data moves again and again
        buf = bigger
    buf[n] = x
    n += 1
return buf.slice(0, n)
```
After:
```text
size = 4
blocks = [[]]
for x in items:
    if len(blocks[len(blocks) - 1]) == size:
        blocks.append([])                   // earlier data stays in place
        size = min(2 * size, MAX_BLOCK)
    blocks[len(blocks) - 1].append(x)
if len(blocks) == 1:
    return blocks[0]                        // no copy at all
return join(blocks)                         // one exact allocation, one copy
```

## brotli-079 — Parse optimistically and restore a small checkpoint when the input runs out

### Generic form
Before:
```text
// record = length byte + that many bytes; state kept for every field
for b in chunk:
    if state[0] == 0:
        state[1] = b                       // bytes still to come
        state[2] = 0                       // partial sum
        state[0] = 1
    else:
        state[2] += b
        state[1] -= 1
    if state[0] == 1 and state[1] == 0:
        out.append(state[2])
        state[0] = 0
return out
```
After:
```text
// 'data' = unread rest of the last call followed by the new chunk
pos = 0
while pos < len(data):
    checkpoint = pos
    n = data[pos]
    pos += 1
    if len(data) - pos < n:
        pos = checkpoint                   // incomplete: forget the attempt
        break
    out.append(sum_of(data, pos, n))
    pos += n
return out                                 // the caller keeps data from pos on
```

## brotli-081 — Keep the next unread bit at bit zero of the accumulator

### Generic form
Before:
```text
// bytes are inserted at the top; 'offset' walks upward through acc
acc = load8(src, 0)
pos = 8
offset = 0
for n in widths:                       // each width <= 16
    if offset >= 32:
        acc = (acc >> 32) | (load4(src, pos) << 32)
        pos += 4
        offset -= 32
    out.append((acc >> offset) & ((1 << n) - 1))
    offset += n
return out
```
After:
```text
// 'valid' unread bits sit at the bottom of acc
acc = load8(src, 0)
pos = 8
valid = 64
for n in widths:                       // each width <= 16
    if valid <= 32:
        acc |= load4(src, pos) << valid
        pos += 4
        valid += 32
    out.append(acc & ((1 << n) - 1))   // no shift before the mask
    acc >>= n
    valid -= n
return out
```

## brotli-082 — Append bit fields with one shifted word store at the current byte

### Generic form
Before:
```text
// lowest bits first; out[] is zero from the current byte's free bits onward
for f in fields:                         // f = [width, value], value < 2^width
    for k in 0..f[0]:
        bit = (f[1] >> k) & 1
        out[pos >> 3] |= bit << (pos & 7)
        pos += 1
return pos
```
After:
```text
// width <= 56; out needs 8 writable bytes from the last byte written
for f in fields:
    word = out[pos >> 3] | (f[1] << (pos & 7))   // at most 7 + 56 bits
    store8(out, pos >> 3, word)                  // little-endian, clears what follows
    pos += f[0]
return pos
```
