# Before/after examples for tantivy cards (40 cards)

Each `## <card id>` section holds one or more examples. A "Generic form" example is language-neutral pseudocode of the technique; the others are real changes, cut down to the lines that show the technique and distilled from the cited commits, not verbatim. Fetch one card's examples with:
awk '/^## tantivy-NNN /{p=1;print;next} /^## /{p=0} p' tantivy.md

## tantivy-004 — Ask an iterator whether it contains a value instead of moving it to the next match

### Generic form
Before:
```text
for doc in rare_docs                    // ascending
    while next_match < doc              // next_match is -1 before the first call
        next_match += 1
        while next_match < num_docs and not predicate(next_match)
            next_match += 1             // scans to the following match on every miss
    if next_match == doc
        append(hits, doc)
```
After:
```text
for doc in rare_docs                    // ascending, below num_docs
    if predicate(doc)                   // one point lookup, no scan for a next match
        append(hits, doc)
```

## tantivy-006 — Combine dense sorted streams through small bitmap windows

### Generic form
Before:
```text
count = 0
for id in 0..num_ids
    if id in set_a and id in set_b      // a merge or a seek for each id
        count += 1
```
After:
```text
count = 0
for base in 0..num_ids step 1024        // num_ids: exclusive upper bound of all ids
    window_a = zeros(16)
    window_b = zeros(16)                // both on the stack, 16 words of 64 bits
    while pos_a < len(a) and a[pos_a] < base + 1024         // a and b are ascending
        window_a[(a[pos_a] - base) >> 6] |= 1 << (a[pos_a] & 63)
        pos_a += 1                      // both positions start at 0
    while pos_b < len(b) and b[pos_b] < base + 1024
        window_b[(b[pos_b] - base) >> 6] |= 1 << (b[pos_b] & 63)
        pos_b += 1
    for w in 0..16
        count += popcount(window_a[w] & window_b[w])
```

## tantivy-008 — Abandon a candidate when the remaining parts cannot save it

### Generic form
Before:
```text
for candidate in candidates
    score = 0
    for part in 0..num_parts
        score += fetch_part(part, candidate)        // a seek and a decode
    if score > threshold
        threshold = accept(candidate, score)
```
After:
```text
for back in 1..=num_parts                           // bound[num_parts] is 0
    part = num_parts - back                         // from the last part to the first
    bound[part] = bound[part + 1] + part_bound[part]    // most that part and later add
for candidate in candidates
    score = 0
    part = 0
    while part < num_parts and score + bound[part] > threshold
        score += fetch_part(part, candidate)        // never exceeds part_bound[part]
        part += 1
    if part == num_parts and score > threshold
        threshold = accept(candidate, score)
```

## tantivy-009 — Invert the loops: let each source mark a bitmap

### Generic form
Before:
```text
for row in 0..num_rows
    found = false
    for source in sources
        found = found or contains(source, row)      // a lookup for each pair
    if found
        append(hits, row)
```
After:
```text
words = zeros(((num_rows + 63) >> 6))
for source in sources
    for row in source                               // only the rows it has
        words[row >> 6] |= 1 << (row & 63)
for w in 0..len(words)
    word = words[w]
    while word != 0
        append(hits, (w * 64) + trailing_zeros(word))
        word = word & (word - 1)
```

## tantivy-010 — Keep the top K in a buffer of 2K and cut it at the median

### Generic form
Before:
```text
heap = []                                   // k is at least 1
for item in items                           // ids arrive in ascending order
    heap_push(heap, item)                   // worst item on top, log(k) swaps
    if len(heap) > k
        heap_pop_worst(heap)
result = sorted_best_first(heap)
```
After:
```text
buffer = []                                 // k is at least 1
threshold = NONE                            // nothing is rejected at first
for item in items                           // ids arrive in ascending order
    if threshold == NONE or item.score > threshold      // a tie loses: its id is larger
        append(buffer, item)
        if len(buffer) == 2 * k
            partition_best_first(buffer, k) // k best in front, k-th best at k - 1
            truncate(buffer, k)
            threshold = buffer[k - 1].score
result = slice(sorted_best_first(buffer), 0, k)
```

## tantivy-013 — Fuse a small nested grouping into one flat grid

### Generic form
Before:
```text
for row in 0..len(outer)
    append(rows_of[outer[row]], row)        // one row list for each outer group
for a in 0..num_outer
    totals[a] = len(rows_of[a])
    for row in rows_of[a]                   // second column read out of order
        grid[(a * num_inner) + inner[row]] += 1
```
After:
```text
for row in 0..len(outer)
    grid[(outer[row] * num_inner) + inner[row]] += 1    // grid is small, starts at 0
for a in 0..num_outer
    totals[a] = sum(slice(grid, a * num_inner, (a + 1) * num_inner))
```

## tantivy-015 — Search a prefix-compressed list without rebuilding the keys

### Generic form
Before:
```text
key = []
index = 0
for entry in entries                        // ascending distinct keys
    truncate(key, entry.keep)
    extend(key, entry.suffix)               // rebuilds each key
    if compare(key, target) >= 0
        break
    index += 1
```
After:
```text
matched = 0                                 // target bytes equal to the last key's start
index = 0                                   // becomes the first key >= target
while index < len(entries) and entries[index].keep >= matched   // less: key is larger
    if entries[index].keep == matched       // more: same relation as the last key
        suffix = entries[index].suffix
        i = 0
        while i < len(suffix) and matched < len(target) and suffix[i] == target[matched]
            i += 1
            matched += 1
        if matched == len(target) or (i < len(suffix) and suffix[i] > target[matched])
            break                           // equal or larger
    index += 1
```

## tantivy-016 — Test whether a pattern can match anything between two block keys

### Generic form
Before:
```text
for block in blocks
    ordinal = block.first_ordinal
    for key in decode(block)                    // each block is read
        if matches(key)
            append(hits, ordinal)
        ordinal += 1
```
After:
```text
previous = NONE                                 // no lower limit for the first block
for block in blocks
    if can_match_between(previous, block.last_key)  // may say true for no reason
        ordinal = block.first_ordinal           // from the index, never a running count
        for key in decode(block)
            if matches(key)
                append(hits, ordinal)
            ordinal += 1
    previous = block.last_key
```

## tantivy-018 — Search a large index through layers of every eighth entry

### Generic form
Before:
```text
position = 0
while position < len(ends) and ends[position] < target
    position += 1                           // walks over the full index
```
After:
```text
// layers[0] is the top with at most 8 entries, the last layer equals ends
// entry i of a layer is the largest of entries i * 8 to i * 8 + 7 in the next one
position = 0
if len(ends) == 0 or last(ends) < target
    position = len(ends)
else
    for layer in layers
        position = position * 8             // first entry of the chosen group
        while layer[position] < target      // at most 7 steps
            position += 1
```

## tantivy-021 — Parse a common prefix once and then look ahead

### Generic form
Before:
```text
fn expression(p)
    left = operand(p)
    if left != NONE and text[left.next] == "+"
        right = expression(left.next + 1)
        if right != NONE
            return {next: right.next, value: left.value + right.value}
    return operand(p)                       // parses the same nested operand again
```
After:
```text
fn expression(p)
    left = operand(p)                       // parsed once
    if left != NONE and text[left.next] == "+"
        right = expression(left.next + 1)
        if right != NONE
            return {next: right.next, value: left.value + right.value}
    return left
// operand(p) reads "1" or "(" expression ")"; a sentinel ends the text
```

## tantivy-025 — Thread the current candidate through construction

### Generic form
Before:
```text
iterators = []
for source in sources
    append(iterators, open_at(source, 0))       // finds a first match from the start
start = 0
for iterator in iterators
    start = max(start, iterator)                // NO_MORE is the largest position
```
After:
```text
start = 0
for source in sources
    if start < NO_MORE                          // otherwise the result is empty
        start = max(start, open_at(source, start))
// start is a lower bound of the first common position
```

## tantivy-027 — Rank by a cheap internal key and convert only the winners

### Generic form
Before:
```text
rows = []
for id in 0..len(codes)
    append(rows, {id: id, key: to_value(codes[id])})    // conversion for every row
sort_by(rows, key_of)                                   // stable, ascending
result = slice(rows, 0, k)
```
After:
```text
rows = []
for id in 0..len(codes)
    append(rows, {id: id, key: codes[id]})      // to_value is strictly increasing
sort_by(rows, key_of)                           // stable, ascending
result = slice(rows, 0, k)
for row in result
    row.key = to_value(row.key)                 // only k conversions
```

## tantivy-031 — Offer an iteration mode that does not build unused fields

### Generic form
Before:
```text
for entry in entries
    truncate(key, entry.keep)
    extend(key, entry.suffix)           // key is never read by this caller
    append(values, entry.value)
```
After:
```text
for entry in entries                    // iterator type without a key accessor
    append(values, entry.value)
```

## tantivy-039 — Fetch adjacent offsets with one shared lookup

### Generic form
Before:
```text
start = get(row)                // each call finds the block and reads its header
end = get(row + 1)
```
After:
```text
block = floor(row / BLOCK)      // BLOCK is the number of offsets per block
inside = row % BLOCK
if inside + 1 < BLOCK
    header = headers[block]
    start = header.base + small[(block * BLOCK) + inside]
    end = header.base + small[(block * BLOCK) + inside + 1]
else
    start = get(row)            // the pair crosses into the next block
    end = get(row + 1)
```

## tantivy-041 — Keep the automaton states of the shared prefix

### Generic form
Before:
```text
for entry in entries                    // ascending keys in delta form
    truncate(key, entry.keep)           // key starts empty
    extend(key, entry.suffix)
    state = START
    for byte in key                     // from the first byte each time
        state = step(state, byte)
    append(out, is_match(state))
```
After:
```text
states = [START]                        // states[d] = state after d bytes
for entry in entries                    // ascending keys in delta form
    truncate(states, entry.keep + 1)
    for byte in entry.suffix            // only the new bytes
        append(states, step(last(states), byte))
    append(out, is_match(last(states)))
```

## tantivy-048 — Look up the length class of a byte in a 16-entry table

### Generic form
Before:
```text
position = 0
while position < len(bytes)             // valid UTF-8
    append(starts, position)
    lead = bytes[position]
    if lead < 128
        position += 1
    else if lead < 224
        position += 2
    else if lead < 240
        position += 3
    else
        position += 4
```
After:
```text
// entry = sequence length for the high 4 bits of the first byte
width = [1, 1, 1, 1, 1, 1, 1, 1, 2, 2, 2, 2, 2, 2, 3, 4]
position = 0
while position < len(bytes)             // valid UTF-8
    append(starts, position)
    position += width[bytes[position] >> 4]
```

## tantivy-049 — Search a small fixed block by counting comparisons

### Generic form
Before:
```text
first = 0                               // block holds 128 ascending values
last = 128
while first < last
    middle = floor((first + last) / 2)
    if block[middle] < target           // unpredictable branch
        first = middle + 1
    else
        last = middle
position = first
```
After:
```text
position = 0                            // block holds 128 ascending values
for step in [16, 2]                     // 128 = 8 * 16 and 16 = 8 * 2
    smaller = 0
    for i in 1..8                       // fixed 7 comparisons, independent of each other
        smaller += int(block[position + (i * step) - 1] < target)
    position += smaller * step
smaller = 0
for i in 0..2
    smaller += int(block[position + i] < target)
position += smaller                     // 128 when every value is smaller
```

## tantivy-052 — Find a bucket by counting the boundaries that are not larger

### Generic form
Before:
```text
for raw in raws
    value = base + (scale * raw)            // value is at least origin
    append(out, floor((value - origin) / width))
```
After:
```text
// boundary[b] = smallest raw value that belongs to bucket b + 1, for b in 0..3
// unused entries hold a number larger than every raw value
for raw in raws
    bucket = int(raw >= boundary[0]) + int(raw >= boundary[1]) + int(raw >= boundary[2])
    append(out, bucket)
```

## tantivy-053 — Assign all ids up front when the table is small

### Generic form
Before:
```text
for key in keys
    if id_of[key] == NONE                   // tested for each row
        id_of[key] = next_id
        next_id += 1                        // starts at 0
    total[id_of[key]] += 1
```
After:
```text
for key in 0..num_keys                      // num_keys is small, at most a few thousand
    id_of[key] = key
for key in keys
    total[id_of[key]] += 1                  // no test
```

## tantivy-060 — Override bulk operations in adapters and wrappers

### Generic form
Before:
```text
for i in 0..column.size         // the wrapper only implements get(i)
    append(out, transform(column.get(i)))
```
After:
```text
for value in column.iterate()   // the wrapper forwards to the sequential decoder
    append(out, transform(value))
```

## tantivy-066 — Index only the entries that have data

### Generic form
Before:
```text
start = offsets[row]            // one offset for each row, plus one at the end
end = offsets[row + 1]
found = slice(values, start, end)
```
After:
```text
found = []
slot = rank_if_present(row)     // compact presence index; NONE for an empty row
if slot != NONE
    start = short_offsets[slot] // one offset for each non-empty row, plus one
    end = short_offsets[slot + 1]
    found = slice(values, start, end)
```

## tantivy-068 — Hold short lists fully decoded instead of giving each a block cursor

### Generic form
Before:
```text
for list in matching_lists                  // may be thousands, most of them very short
    append(cursors, open_block_cursor(list))    // fixed decode buffers for each
```
After:
```text
for list in matching_lists
    if len(list) < 100              // the full contents are smaller than the buffers
        append(cursors, {ids: decode_all(list), position: 0})
    else
        append(cursors, open_block_cursor(list))
```

## tantivy-069 — Choose the counting structure from the known key range

### Generic form
Before:
```text
counts = new_hash_map()
for key in keys
    counts.add(key, 1)                      // hash, probe and compare for each key
```
After:
```text
if max_key < 100                            // max_key comes from column statistics
    counts = new_counter_lanes(max_key + 1)
else if max_key < 20000
    counts = new_flat_array(max_key + 1)
else if max_key < 8000000
    counts = new_paged_array(max_key + 1)
else
    counts = new_hash_map()
for key in keys
    counts.add(key, 1)                      // each type gets its own compiled loop
```

## tantivy-070 — Allocate a direct-index table page by page

### Generic form
Before:
```text
for key in ids
    if key not in table                     // hashing and probing
        table[key] = 0
    table[key] += 1
for key in sorted(keys(table))              // sorted afterwards
    append(out, [key, table[key]])
```
After:
```text
for key in ids
    page = pages[key >> 8]                  // the directory starts with NONE entries
    if page == NONE
        page = {present: 0, counts: zeros(256)}
        pages[key >> 8] = page
    page.present |= 1 << (key & 255)        // a 256-bit bitmap
    page.counts[key & 255] += 1
for p in 0..len(pages)
    if pages[p] != NONE
        for slot in 0..256
            if ((pages[p].present >> slot) & 1) == 1
                append(out, [(p * 256) + slot, pages[p].counts[slot]])
```

## tantivy-071 — Use one collector with group numbers instead of an object per group

### Generic form
Before:
```text
for row in 0..len(group_of)
    group = group_of[row]
    if objects[group] == NONE
        objects[group] = {settings: copy(settings), count: 0, total: 0}     // allocation
    objects[group].count += 1
    objects[group].total += values[row]
```
After:
```text
for row in 0..len(group_of)                 // settings are kept once, outside
    group = group_of[row]                   // dense numbers starting at 0
    while len(totals) <= group
        append(counts, 0)                   // plain arrays, no object per group
        append(totals, 0)
    counts[group] += 1
    totals[group] += values[row]
```

## tantivy-072 — Buffer pairs by partition before touching per-group state

### Generic form
Before:
```text
for row in 0..len(group_of)
    group = group_of[row]
    update(group, row)                  // random access into large state
```
After:
```text
for row in 0..len(group_of)
    group = group_of[row]
    append(partitions[group % 16], {group: group, row: row})    // 16 empty lists
    if row % 2048 == 2047 or row == len(group_of) - 1
        for part in partitions
            for pair in part
                update(pair.group, pair.row)    // close groups, rows ascending
            clear(part)
```

## tantivy-073 — Start with a hash set and switch to a bitmap once it is dense

### Generic form
Before:
```text
for value in values
    set_insert(members, value)              // hashing and growth for all inserts
count = len(members)
```
After:
```text
for value in values                         // 0 <= value <= max_value
    if bitmap == NONE
        set_insert(members, value)
        if len(members) * 32 > max_value
            bitmap = zeros((max_value >> 6) + 1)
            for member in members
                bitmap[member >> 6] |= 1 << (member & 63)
    else
        bitmap[value >> 6] |= 1 << (value & 63)
count = len(members)
if bitmap != NONE
    count = sum(bitmap.map(popcount))
```

## tantivy-077 — Append to many lists through linked blocks of doubling size

### Generic form
Before:
```text
if len(list) == capacity                // capacity is at least 1
    capacity = capacity * 2
    bigger = zeros(capacity)
    for i in 0..len(list)
        bigger[i] = list[i]             // copies all, old space is lost in the arena
append(list, value)
```
After:
```text
if remaining == 0                       // 0 for a new list, so the first append allocates
    size_log = min(size_log + 1, 15)    // 2 for a new list: blocks of 8, 16, 32, ...
    remaining = 1 << size_log
    append(blocks, [])                  // in the arena: link the new block to the tail
append(last(blocks), value)
remaining -= 1
```

## tantivy-078 — Replace a repeated long key part by a small id

### Generic form
Before:
```text
for record in records
    append(list, [record.path, record.value])       // the path is copied each time
sort_pairs(list)
```
After:
```text
for record in records
    if record.path not in ids                       // ids and paths are empty at first
        ids[record.path] = len(paths)
        append(paths, record.path)
    append(list, [ids[record.path], record.value])  // short key
rank = rank_of_each(paths)                          // position in sorted order, by id
for item in list
    item[0] = rank[item[0]]
sort_pairs(list)                                    // same order as with full paths
```

## tantivy-082 — Open only the inputs of the group being merged

### Generic form
Before:
```text
opened = {}
for source in sources                   // each: sorted list of distinct names
    for name in source.names
        if name not in opened
            opened[name] = []
        append(opened[name], open_part(source, name))   // all in memory at once
for name in sorted(keys(opened))
    append(out, [name, merge_parts(opened[name])])
```
After:
```text
cursors = zeros(len(sources))
loop
    name = smallest_name(sources, cursors)              // NONE when all are finished
    if name == NONE
        break
    parts = []                          // the previous group is released here
    for s in 0..len(sources)
        if cursors[s] < len(sources[s].names) and sources[s].names[cursors[s]] == name
            append(parts, open_part(sources[s], name))
            cursors[s] += 1
    append(out, [name, merge_parts(parts)])
```

## tantivy-083 — Grow an arena by pages so that nothing ever moves

### Generic form
Before:
```text
if used + num_bytes > len(memory)
    memory = concat(memory, zeros(len(memory) + num_bytes))     // copies everything
address = used
used += num_bytes
```
After:
```text
// num_bytes <= PAGE_SIZE, which is a power of two; used is 0 and one page exists at first
if used + num_bytes > PAGE_SIZE
    append(pages, zeros(PAGE_SIZE))             // old pages stay where they are
    used = 0
address = ((len(pages) - 1) * PAGE_SIZE) + used
used += num_bytes
// access: pages[address >> PAGE_BITS][address & (PAGE_SIZE - 1)]
```

## tantivy-092 — Load asynchronously, then decode on a separate CPU pool in bounded batches

### Generic form
Before:
```text
async fn scan(blocks)
    data = await fetch_all(blocks)              // everything is held at once
    for block in data
        emit(filter(decompress(block)))         // blocks the event loop
```
After:
```text
async fn scan(blocks)
    for batch in split_by_bytes(blocks, batch_bytes)
        data = await fetch_all(batch)           // only waits
        await cpu_pool.run(decode_and_emit, data)   // the event loop stays free
        // the buffers of this batch are released here
```

## tantivy-093 — Warm caches for a new version before anyone can see it

### Generic form
Before:
```text
fn reload()
    snapshot = open_latest()
    publish(snapshot)                   // the first queries fill the caches
```
After:
```text
fn reload()
    snapshot = open_latest()
    for warmer in warmers
        warmer.warm(snapshot)           // loads what queries will need
    publish(snapshot)                   // atomic pointer swap
    for warmer in warmers
        warmer.release_unused(live_snapshots())
```

## tantivy-098 — Put the index of a block after its content

### Generic form
Before:
```text
body = []
positions = []
for item in items
    append(positions, len(body))
    extend(body, item)
block = [len(positions)]
extend(block, positions)
extend(block, body)                     // copies all content once more
```
After:
```text
block = []
positions = []
for item in items
    append(positions, len(block))
    extend(block, item)                 // written in place
extend(block, positions)
append(block, len(positions))           // a reader starts from the last entry
```

## tantivy-103 — Extract several packed values from each word load

### Generic form
Before:
```text
for i in 0..count               // width is 1 to 14 bits
    first_bit = (start + i) * width
    word = load_u64(bytes, first_bit >> 3)
    out[i] = (word >> (first_bit & 7)) & mask
```
After:
```text
first_bit = start * width       // width is 1 to 14: 4 values and 7 waste bits fit in 64;
                                // bytes has 8 spare bytes behind the last value
whole = count - (count % 4)
for i in 0..whole step 4
    word = load_u64(bytes, first_bit >> 3) >> (first_bit & 7)
    out[i] = word & mask
    out[i + 1] = (word >> width) & mask
    out[i + 2] = (word >> (2 * width)) & mask
    out[i + 3] = (word >> (3 * width)) & mask
    first_bit += 4 * width
for i in whole..count
    word = load_u64(bytes, first_bit >> 3)
    out[i] = (word >> (first_bit & 7)) & mask
    first_bit += width
```

## tantivy-104 — Store distances from a fitted line instead of the values

### Generic form
Before:
```text
for i in 0..n                   // n is at least 2; values are non-decreasing
    stored[i] = values[i]       // needs bit_length(values[n - 1]) bits each
answer = stored[query]
```
After:
```text
slope = ((values[n - 1] - values[0]) << 32) / (n - 1)   // fixed point; range below 2^32
lowest = values[0]
for i in 0..n
    lowest = min(lowest, values[i] - ((i * slope) >> 32))
for i in 0..n
    stored[i] = values[i] - ((i * slope) >> 32) - lowest   // small, never negative
answer = lowest + ((query * slope) >> 32) + stored[query]
```

## tantivy-105 — Remove the minimum and the common divisor before packing

### Generic form
Before:
```text
width = bit_length(max(...values))      // values is not empty
for i in 0..len(values)
    codes[i] = values[i]
answer = codes[query]
```
After:
```text
lowest = min(...values)                 // values is not empty
divisor = 0
for value in values
    divisor = gcd(divisor, value - lowest)
divisor = max(divisor, 1)               // all values equal gives 0: use 1
width = bit_length((max(...values) - lowest) / divisor)
for i in 0..len(values)
    codes[i] = (values[i] - lowest) / divisor
answer = lowest + (divisor * codes[query])
```

## tantivy-106 — Cut the large empty ranges out of a sparse value domain

### Generic form
Before:
```text
for i in 0..len(values)             // full-width values
    if low <= values[i] and values[i] <= high
        append(hits, i)
```
After:
```text
// kept: sorted disjoint ranges {first, last, code} covering all values; code of first
fn to_code(value)                   // smallest code whose value is >= value
    for range in kept               // short table; use a binary search if it is long
        if value <= range.last
            return range.code + (max(value, range.first) - range.first)
    return number_of_codes          // above every kept range
code_low = to_code(low)
code_end = to_code(high + 1)        // first code above the query
for i in 0..len(codes)              // codes[i] was stored as to_code(values[i])
    if code_low <= codes[i] and codes[i] < code_end
        append(hits, i)
```

## tantivy-107 — Subtract one from quantities that are never zero

### Generic form
Before:
```text
previous = first - 1                // ids: ascending and distinct, first = ids[0]
for i in 0..len(ids)
    gaps[i] = ids[i] - previous     // at least 1, so at least 1 bit each
    previous = ids[i]
```
After:
```text
previous = first - 1                // ids: ascending and distinct, first = ids[0]
for i in 0..len(ids)
    gaps[i] = ids[i] - previous - 1 // 0 for consecutive ids: a width of 0 bits
    previous = ids[i]
// decode: id = previous + gap + 1
```

## tantivy-108 — Build a variable-length integer in a register and write it once

### Generic form
Before:
```text
rest = value                                // 0 <= value < 2^21
while rest >= 128
    append(out, rest & 127)
    rest = rest >> 7
append(out, rest | 128)                     // the high bit marks the last byte
```
After:
```text
if value < (1 << 7)                         // 0 <= value < 2^21, three classes shown
    word = value | 128
    count = 1
else if value < (1 << 14)
    word = (value & 127) | ((value & (127 << 7)) << 1) | (128 << 8)
    count = 2
else
    word = (value & 127) | ((value & (127 << 7)) << 1)
    word = word | ((value & (127 << 14)) << 2) | (128 << 16)
    count = 3
append_low_bytes(out, word, count)          // one store of the word
```
