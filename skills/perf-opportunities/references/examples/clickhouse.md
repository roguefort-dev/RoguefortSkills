# Before/after examples for clickhouse cards (56 cards)

Each `## <card id>` section holds one or more examples. A "Generic form" example is language-neutral pseudocode of the technique; the others are real changes, cut down to the lines that show the technique and distilled from the cited commits, not verbatim. Fetch one card's examples with:
awk '/^## clickhouse-NNN /{p=1;print;next} /^## /{p=0} p' clickhouse.md

## clickhouse-002 — Presize before inserting one hash table into another in slot order

### Generic form
Before:
```text
for k in slots_in_order(b) {
    insert(a, k)                      // a grows when it must
}
```
After:
```text
let seen = 0, fresh = 0
if a.size + b.size > capacity(a) {
    for k in slots_in_order(b) {
        if seen < 256 {
            seen += 1
            fresh += a.has(k) ? 0 : 1
        }
    }
    let expect = a.size + (seen > 0 ? floor(b.size * fresh / seen) : 0)
    reserve(a, expect)
}
for k in slots_in_order(b) {
    insert(a, k)
}
```

## clickhouse-003 — Merge partial counts only until no unseen group can reach the top k

### Generic form
Before:
```text
let total = new Map()
for t in tables {
    for e in t {                              // e = [key, count]
        total.set(e[0], (total.get(e[0]) || 0) + e[1])
    }
}
let out = [...total.values()].sort((x, y) => y - x).slice(0, k)
```
After:
```text
// lists[t]: entries of table t, largest count first; best: k largest totals, descending
let done = new Set(), best = [], depth = 0, bound = Infinity
while bound > 0 && (len(best) < k || best[k - 1] < bound) {
    for list in lists {
        if depth < len(list) && !done.has(list[depth][0]) {
            done.add(list[depth][0])
            best = insert_sorted(best, total_of(list[depth][0]), k)
        }
    }
    bound = 0                                 // what an unseen group can reach
    for list in lists {
        bound += depth < len(list) ? list[depth][1] : 0
    }
    depth += 1
}
let out = best
```

## clickhouse-004 — Use the join's own direct-index table as the filter on the other input

### Generic form
Before:
```text
let filter = make_bloom()
for k in build_keys {
    table[k - base] = 1
    filter.add(k)                       // second structure, inexact
}
let pass = probe.filter(k => filter.may_have(k))
let joined = pass.filter(k => k >= base && k < base + SIZE && table[k - base] != 0)
```
After:
```text
for k in build_keys {
    table[k - base] = 1
}
let pass = []
for k in probe {
    let at = k - base                   // in range and present: one test
    if at >= 0 && at < SIZE && table[at] != 0 {
        push(pass, k)
    }
}
let joined = pass
```

## clickhouse-006 — Filter by row numbers when few survive and by mask when many do

### Generic form
Before:
```text
let out = []
for i in 0..len(mask) {
    if mask[i] {
        push(out, col[i])
    }
}
```
After:
```text
// rows: positions of the kept rows, ascending, known from the filter step
let out = []
if len(rows) * 8 < len(mask) {
    for r in rows {
        push(out, col[r])              // touches only kept rows
    }
} else {
    for i in 0..len(mask) {
        if mask[i] {
            push(out, col[i])
        }
    }
}
```

## clickhouse-009 — Keep merge inputs in a sorted array when comparing is expensive

### Generic form
Before:
```text
// heap[0] was advanced: sift it down
let i = 0
loop {
    let c = 2 * i + 1
    if c >= len(heap) {
        break
    }
    c += c + 1 < len(heap) && less(heap[c + 1], heap[c]) ? 1 : 0
    if !less(heap[c], heap[i]) {
        break
    }
    swap(heap, i, c)
    i = c
}
```
After:
```text
// heap is kept fully sorted; heap[0] was advanced
if len(heap) > 1 && less(heap[1], heap[0]) {
    let lo = 2, hi = len(heap)              // heap[1] is known to be smaller
    while lo < hi {
        let mid = floor((lo + hi) / 2)
        if less(heap[mid], heap[0]) {
            lo = mid + 1
        } else {
            hi = mid
        }
    }
    heap.splice(lo - 1, 0, heap.shift())    // one memmove of pointers
}
```

## clickhouse-010 — Take as many rows as stay ahead of the runner-up

### Generic form
Before:
```text
while pos[a] < len(src[a]) && src[a][pos[a]] <= limit {
    push(out, src[a][pos[a]])              // queue update after each row
    pos[a] += 1
}
```
After:
```text
// limit: current value of the runner-up; the caller made sure that
// src[a][pos[a]] <= limit whenever a is in front
let end = pos[a]
if end < len(src[a]) && src[a][len(src[a]) - 1] <= limit {
    end = len(src[a])                      // everything left, one comparison
} else {
    while end < len(src[a]) && src[a][end] <= limit {
        end += 1
    }
}
append(out, src[a].slice(pos[a], end))     // one range copy
pos[a] = end
```

## clickhouse-011 — Remember where each key prefix's run ends

### Generic form
Before:
```text
let ends = []
let at = 0
while at < n {
    let end = n
    for c in 0..cols {                     // from the first column every time
        end = run_end(col[c], at, end)
    }
    push(ends, end)
    at = end
}
```
After:
```text
let cached = new_array(cols, 0)            // reset when the block changes
let ends = []
let at = 0
while at < n {
    let end = n
    for c in 0..cols {
        if at >= cached[c] {               // left the remembered run
            cached[c] = run_end(col[c], at, end)
        }
        end = cached[c]
    }
    push(ends, end)
    at = end
}
```

## clickhouse-013 — Let the last radix pass write the final form

### Generic form
Before:
```text
for p in 0..PASSES {
    scatter(cur, tmp, p, e => e)
    let t = cur
    cur = tmp
    tmp = t
}
let order = cur.map(e => e[1])                  // extra pass over all records
```
After:
```text
for p in 0..PASSES - 1 {
    scatter(cur, tmp, p, e => e)
    let t = cur
    cur = tmp
    tmp = t
}
let order = new_array(len(cur), 0)
scatter(cur, order, PASSES - 1, e => e[1])      // last pass writes indices
```

## clickhouse-015 — Accept a whole index range once it cannot fail the filter

### Generic form
Before:
```text
fn search(lo, hi) {
    if !can_be_true(lo, hi) {
        return
    }
    if hi - lo == 1 {
        push(out, lo)                          // reached for each block
        return
    }
    let mid = floor((lo + hi) / 2)
    search(lo, mid)
    search(mid, hi)
}
```
After:
```text
fn search(lo, hi) {
    if !can_be_true(lo, hi) {
        return
    }
    if hi - lo == 1 || !can_be_false(lo, hi) {
        push_range(out, lo, hi)                // everything matches: stop here
        return
    }
    let mid = floor((lo + hi) / 2)
    search(lo, mid)
    search(mid, hi)
}
```

## clickhouse-016 — Do not index terms that match a large part of the data

### Generic form
Before:
```text
let lists = new Map()
for r in 0..len(docs) {
    for t in docs[r] {
        lists.set(t, (lists.get(t) || []).concat([r]))
    }
}
let hits = lists.get(term) || []
```
After:
```text
let lists = new Map()
for r in 0..len(docs) {
    for t in docs[r] {
        let l = lists.has(t) ? lists.get(t) : []
        if l != null {                             // null = too frequent
            lists.set(t, len(l) < MAX_ROWS ? l.concat([r]) : null)
        }
    }
}
let hits = lists.has(term) ? lists.get(term) : []
if hits == null {
    hits = docs.map((d, r) => r).filter(r => docs[r].includes(term))   // scan
}
```

## clickhouse-017 — Run the expensive merge only where key ranges overlap

### Generic form
Before:
```text
let out = merge_dedup(files.map(f => f.blocks.flat()))
```
After:
```text
// every block is sorted and its keys are unique within the file;
// touching ranges count as overlapping
let all = files.flatMap(f => f.blocks).sort((x, y) => x[0] - y[0])
let out = [], group = [], top = -Infinity
for b in all {
    if len(group) > 0 && b[0] > top {
        append(out, len(group) == 1 ? group[0] : merge_dedup(group))
        group = []
    }
    push(group, b)
    top = max(top, b[len(b) - 1])
}
if len(group) > 0 {
    append(out, len(group) == 1 ? group[0] : merge_dedup(group))
}
```

## clickhouse-021 — Return repeated rows as an index column over the original data

### Generic form
Before:
```text
let out = []
for i in 0..len(rows) {
    for j in 0..repeat[i] {
        push(out, rows[i])              // full copy per repetition
    }
}
let result = out.map(expensive).slice(0, limit)
```
After:
```text
let index = []
for i in 0..len(rows) {
    for j in 0..repeat[i] {
        push(index, i)
    }
}
let done = rows.map(expensive)          // once per original row
let result = index.slice(0, limit).map(i => done[i])
```

## clickhouse-022 — Do not search for unmatched entries when every entry matched

### Generic form
Before:
```text
let left = []
for c in table {                       // walks the table and its rows
    for r in c.rows {
        if used[c.id] == 0 {
            push(left, r)
        }
    }
}
```
After:
```text
// used[id] for id in 0..len(used), one byte per key
let all = 1
for id in 0..len(used) {               // vectorizes: 32 or 64 flags at a time
    all &= used[id]
}
let left = []
if all == 0 {
    for c in table {
        for r in c.rows {
            if used[c.id] == 0 {
                push(left, r)
            }
        }
    }
}
```

## clickhouse-034 — Index a dense cache by the combined dictionary positions of several keys

### Generic form
Before:
```text
for i in 0..n {
    let k = dict_a[a[i]] + "|" + dict_b[b[i]]    // build and hash every row
    let g = table.get(k)
    if g == null {
        g = table.size
        table.set(k, g)
    }
    group[i] = g
}
```
After:
```text
// chosen when dict_a.length * dict_b.length <= 65536
let cache = new_array(len(dict_a) * len(dict_b), -1)   // valid for this block
for i in 0..n {
    let at = a[i] * len(dict_b) + b[i]
    if cache[at] < 0 {
        let k = dict_a[a[i]] + "|" + dict_b[b[i]]
        if !table.has(k) {
            table.set(k, table.size)
        }
        cache[at] = table.get(k)
    }
    group[i] = cache[at]
}
```

## clickhouse-036 — Cache per filter which data blocks contained no match

### Generic form
Before:
```text
fn scan(part, cond) {
    let out = []
    for b in 0..len(part.blocks) {
        for r in part.blocks[b] {
            if cond.test(r) {
                push(out, r)
            }
        }
    }
    return out
}
```
After:
```text
// may_match: cache shared by all queries; parts never change
fn scan(part, cond) {
    let key = part.id + ":" + cond.hash
    let bits = may_match.get(key) || new_array(len(part.blocks), 1)
    let out = []
    for b in 0..len(part.blocks) {
        if bits[b] {
            let hits = part.blocks[b].filter(r => cond.test(r))
            append(out, hits)
            bits[b] = len(hits) > 0 ? 1 : 0
        }
    }
    may_match.set(key, bits)
    return out
}
```

## clickhouse-037 — Cache the result of a rounded, wider condition when the clock is involved

### Generic form
Before:
```text
fn find(now) {
    let t0 = now - WINDOW
    return scan_cached("time>=" + t0, r => r.time >= t0)   // a new key each second
}
```
After:
```text
fn find(now) {
    let t0 = now - WINDOW
    let grid = t0 - t0 % STEP                   // t0 >= 0; STEP a fraction of WINDOW
    let rows = scan_cached("time>=" + grid, r => r.time >= grid)
    return rows.filter(r => r.time >= t0)       // exact test
}
```

## clickhouse-040 — Cache what the exception unwinder decodes for each address

### Generic form
Before:
```text
fn unwind(stack) {
    return stack.map(ip => decode_rule(ip))     // parses tables every time
}
let out = throws.map(s => unwind(s))
```
After:
```text
// rules: fixed-size table, one entry per slot, read without a lock
fn unwind(stack) {
    return stack.map(ip => {
        let s = ip % SLOTS
        if rules[s] == null || rules[s].ip != ip {
            rules[s] = { ip: ip, rule: decode_rule(ip) }
        }
        return rules[s].rule
    })
}
let out = throws.map(s => unwind(s))
```

## clickhouse-041 — Compare the field that differed last time first

### Generic form
Before:
```text
fn differs(a, b) {
    for c in 0..fields {
        if a[c] != b[c] {
            return true
        }
    }
    return false
}
```
After:
```text
// last: kept between calls, starts at 0; needs fields > 0
fn differs(a, b) {
    if a[last] != b[last] {
        return true
    }
    for c in 0..fields {
        if a[c] != b[c] {
            last = c
            return true
        }
    }
    return false
}
```

## clickhouse-049 — Prove time zone properties once and use plain arithmetic

### Generic form
Before:
```text
fn hour_of(t) {
    let day = zone.day_containing(t)            // table search
    let s = t - day.start
    if s >= day.change_at {
        s += day.change_by
    }
    return floor(s / 3600)
}
let out = times.map(t => hour_of(t))
```
After:
```text
// zone.fixed was checked at load over all days that times can fall in
fn hour_of(t) {
    let s = (t + zone.offset) % 86400           // t + offset >= 0
    return floor(s / 3600)
}
fn hour_slow(t) {
    let day = zone.day_containing(t)
    let s = t - day.start
    return floor((s >= day.change_at ? s + day.change_by : s) / 3600)
}
let out = times.map(zone.fixed ? hour_of : hour_slow)    // chosen once
```

## clickhouse-050 — Check overflow against bounds computed before the loop

### Generic form
Before:
```text
let out = v.map(x => {
    let y = x * SCALE
    if y > MAX || y < -MAX {                     // needs wider arithmetic
        return x > 0n ? MAX : -MAX
    }
    return y
})
```
After:
```text
let hi = MAX / SCALE                             // one division, SCALE > 0
let lo = -hi
let out = v.map(x => {
    if x > hi {
        return MAX
    }
    if x < lo {
        return -MAX
    }
    return x * SCALE                             // fits by construction
})
```

## clickhouse-051 — Multiply wide integers with two-limb halves

### Generic form
Before:
```text
fn mul(a, b) {                              // little-endian 32-bit limbs
    let r = new_array(8, 0n)
    for i in 0..8 {
        let carry = 0n
        for j in 0..8 - i {
            let t = r[i + j] + limb(a, i) * limb(b, j) + carry
            r[i + j] = t & 0xFFFFFFFFn
            carry = t >> 32n
        }
    }
    return r.reduce((s, x, i) => s + (x << BigInt(32 * i)), 0n)
}
```
After:
```text
// a = a1 * 2^128 + a0, same for b; a1 * b1 lies above 2^256 and is left out
fn mul(a, b) {
    let a0 = a & M128, a1 = a >> 128n
    let b0 = b & M128, b1 = b >> 128n
    let high = (a1 * b0 + a0 * b1) & M128   // only the low half matters
    return (a0 * b0 + (high << 128n)) & M256
}
```

## clickhouse-054 — Place the functions that run at start next to each other

### Generic form
Before:
```text
// linker default: functions stay beside their source file's other code
link(objects, { output: "app" })
```
After:
```text
link(objects, { output: "app.traced" })
let order = trace_first_calls("app.traced", ["--query", "SELECT 1"])
write_lines("startup_order.txt", order)
link(objects, {
    output: "app",
    keep_startup_section: true,            // static initializers in one group
    symbol_ordering_file: "startup_order.txt"
})
```

## clickhouse-055 — Pack relative relocations and export no symbols from an executable

### Generic form
Before:
```text
link(objects, {
    pie: true,
    export_dynamic: true                  // every symbol, "just in case"
})
```
After:
```text
link(objects, {
    pie: true,
    export_dynamic: false,
    pack_relative_relocs: true            // needs a loader that knows them
})
```

## clickhouse-057 — Compare a block with itself shifted by one to find runs, then look up once per run

### Generic form
Before:
```text
for i in 0..n {
    count.set(key[i], (count.get(key[i]) || 0) + 1)
}
```
After:
```text
for i in 0..n step 32 {
    let rows = min(32, n - i)
    let ends = 1 << (rows - 1)              // the last row always ends a run
    for j in 0..rows - 1 {                  // one vector compare
        ends |= (key[i + j] != key[i + j + 1] ? 1 : 0) << j
    }
    let from = i                            // many runs: use the plain loop instead
    while ends != 0 {
        let k = key[from], end = i + ctz(ends) + 1
        count.set(k, (count.get(k) || 0) + end - from)
        from = end
        ends &= ends - 1
    }
}
```

## clickhouse-058 — Assemble a compound key with one byte shuffle per column

### Generic form
Before:
```text
for r in 0..rows {
    let at = 0
    for c in 0..cols {
        for b in 0..width[c] {                  // variable-size copy
            key[r][at + b] = data[c][r * width[c] + b]
        }
        at += width[c]
    }
}
```
After:
```text
// mask[c][j] = source byte for output byte j, or -1 for zero; sum of widths <= 16
for r in 0..rows {
    let acc = new_array(16, 0)
    for c in 0..cols {
        let raw = load16(data[c], r * width[c])   // reads up to 15 bytes past it
        for j in 0..16 {                          // one shuffle and one OR
            acc[j] |= mask[c][j] < 0 ? 0 : raw[mask[c][j]]
        }
    }
    key[r] = acc
}
```

## clickhouse-060 — Gather the summaries of many blocks into columns before testing them

### Generic form
Before:
```text
let keep = []
for b in 0..blocks {
    let summary = { lo: lo[b], hi: hi[b] }
    if evaluate(cond, summary) {                 // interpreter start per block
        push(keep, b)
    }
}
```
After:
```text
let ok = new_array(blocks, 0)
for b in 0..blocks {                             // one operator, all blocks
    ok[b] = (hi[b] >= cond.from ? 1 : 0) & (lo[b] <= cond.to ? 1 : 0)
}
let keep = []
for b in 0..blocks {
    if ok[b] {
        push(keep, b)
    }
}
```

## clickhouse-064 — Store a one-word state in the table slot that would hold its pointer

### Generic form
Before:
```text
let slot = new Map()
let states = []                      // one allocated state per group
let place = new_array(n, 0)
for i in 0..n {
    if !slot.has(key[i]) {
        slot.set(key[i], len(states))
        push(states, 0)
    }
    place[i] = slot.get(key[i])
}
for i in 0..n {
    states[place[i]] += 1            // second random access
}
let result = [...slot].map(e => [e[0], states[e[1]]])
```
After:
```text
let slot = new Map()
for i in 0..n {
    let old = slot.get(key[i])       // the slot word is the count itself
    slot.set(key[i], (old == null ? 0 : old) + 1)
}
let result = [...slot]
```

## clickhouse-065 — Fill the hash table more densely before giving up on memory

### Generic form
Before:
```text
fn before_insert(t) {
    if t.count * 2 >= t.slots {
        if t.slots * 2 * SLOT_BYTES > memory_left() {
            spill_to_disk(t)
        } else {
            grow(t, t.slots * 2)
        }
    }
}
```
After:
```text
fn before_insert(t) {
    let limit = t.dense ? t.slots * 0.9 : t.slots * 0.5
    if t.count >= limit {
        if t.slots * 2 * SLOT_BYTES <= memory_left() {
            grow(t, t.slots * 2)
        } else if !t.dense {
            reorder_by_home_slot(t)       // in place, same buffer
            t.dense = true
        } else {
            spill_to_disk(t)
        }
    }
}
```

## clickhouse-070 — Keep positions and values of non-default rows only

### Generic form
Before:
```text
let total = 0
let smallest = Infinity
for i in 0..rows {
    let v = f(dense[i])
    total += v
    smallest = min(smallest, v)
}
```
After:
```text
// sparse form: at[j] = row of vals[j]; all other rows hold 0
let total = 0
let smallest = Infinity
for v in vals {
    total += f(v)
    smallest = min(smallest, f(v))
}
let defaults = rows - len(vals)
if defaults > 0 {                       // one call for all of them
    total += defaults * f(0)
    smallest = min(smallest, f(0))
}
```

## clickhouse-071 — Do not embed a process-wide statistics object in every small object

### Generic form
Before:
```text
fn open_reader(file) {
    let r = { file: file, counters: new_array(1144, 0) }   // every reader
    return r
}
fn on_read(r, id) {
    r.counters[id] += 1
}
fn count(r, id) {
    return r.counters[id]
}
```
After:
```text
fn open_reader(file) {
    let r = { file: file, counters: null }
    return r
}
fn on_read(r, id) {
    if r.counters == null {
        r.counters = new Map()                 // only the ids that occur
    }
    r.counters.set(id, (r.counters.get(id) || 0) + 1)
}
fn count(r, id) {
    return r.counters == null ? 0 : r.counters.get(id) || 0
}
```

## clickhouse-074 — Limit merged blocks by bytes as well as rows

### Generic form
Before:
```text
let rows_per_block = MAX_ROWS                     // 65,536 whatever the width
let blocks = ceil(total_rows / rows_per_block)
```
After:
```text
let rows_per_block = MAX_ROWS
if total_rows > 0 && total_bytes > 0 {
    let width = max(1, floor(total_bytes / total_rows))
    rows_per_block = min(MAX_ROWS, max(128, floor(TARGET_BYTES / width)))
}
let blocks = ceil(total_rows / rows_per_block)
```

## clickhouse-075 — Do not keep index columns that can never decide a search

### Generic form
Before:
```text
fn load_index(rows, cols) {
    return rows.map(r => r.slice(0, cols))         // the whole key
}
```
After:
```text
fn load_index(rows, cols) {
    let keep = cols
    for c in reverse 0..cols {
        let changes = 0
        for i in 1..len(rows) {
            changes += rows[i][c] != rows[i - 1][c] ? 1 : 0
        }
        if len(rows) > 1 && changes >= 0.9 * (len(rows) - 1) {
            keep = c + 1                           // the first such column wins
        }
    }
    return rows.map(r => r.slice(0, keep))         // missing columns: any value
}
```

## clickhouse-076 — Store a table of equal numbers as one number and a count

### Generic form
Before:
```text
let start = [0]
for r in rows_of_block {
    push(start, start[len(start) - 1] + r)
}
fn first_row(b) {
    return start[b]                              // 8 bytes for every block
}
```
After:
```text
// all blocks but the last have the same number of rows
let each = len(rows_of_block) > 0 ? rows_of_block[0] : 0
let blocks = len(rows_of_block)
let last = blocks > 0 ? rows_of_block[blocks - 1] : 0
fn first_row(b) {                                // b in 0..=blocks
    return b < blocks ? b * each : max(0, blocks - 1) * each + last
}
```

## clickhouse-078 — Move an argument into a call and back rather than sharing it

### Generic form
Before:
```text
for op in program {
    let args = op.args.map(i => add_ref(slots[i]))    // atomic increments
    slots[op.out] = op.f(args)
    args.forEach(a => drop_ref(a))                    // atomic decrements
}
```
After:
```text
// op.unique[k]: argument k occurs once in op.args (computed at build time)
for op in program {
    // take(i) empties slot i and returns its value: no reference counting
    let args = op.args.map((i, k) => op.unique[k] ? take(i) : add_ref(slots[i]))
    let r = op.f(args)
    for k in 0..len(args) {
        if op.unique[k] {
            slots[op.args[k]] = args[k]               // given back
        } else {
            drop_ref(args[k])
        }
    }
    slots[op.out] = r
}
```

## clickhouse-080 — Reserve a hash table from the size it reached last time

### Generic form
Before:
```text
fn run(job) {
    let table = make_table(16)
    for k in job.keys {
        table.insert(k)              // grows many times
    }
    return table.size()
}
```
After:
```text
// last_size: a small LRU map shared by all runs, starts empty
fn run(job) {
    let hint = last_size.get(job.shape)
    let table = make_table(16)
    if hint != null && hint >= WORTH_IT && hint <= MAX_PREALLOC {
        table.reserve(hint)
    }
    for k in job.keys {
        table.insert(k)
    }
    last_size.set(job.shape, table.size())
    return table.size()
}
```

## clickhouse-081 — Destroy large result sets on several threads, and only if they own anything

### Generic form
Before:
```text
fn finish(parts) {
    for p in parts {
        destroy_all(p)               // one thread, millions of frees
    }
}
finish(parts)
```
After:
```text
fn finish(parts) {
    let big = parts.filter(p => len(p) >= 100000)
    let small = parts.filter(p => len(p) < 100000)
    if len(big) > 1 {
        parallel_for_each(big, destroy_all)
    } else {
        big.forEach(destroy_all)
    }
    small.forEach(destroy_all)       // cheaper than starting a thread
}
finish(parts)
```

## clickhouse-085 — Put long-lived metadata into its own allocator arena

### Generic form
Before:
```text
fn add_file(f) {
    return alloc_from("shared", f.meta_bytes)
}
fn run_query(q) {
    return alloc_from("shared", q.bytes)       // same pages as the metadata
}
```
After:
```text
fn add_file(f) {
    return alloc_from("metadata", f.meta_bytes)
}
fn run_query(q) {
    return alloc_from("shared", q.bytes)
}
```

## clickhouse-086 — Use fewer allocator arenas in programs that run briefly

### Generic form
Before:
```text
fn arena_count(kind) {
    return cpus()                          // 64 arenas for a one-second run
}
```
After:
```text
fn arena_count(kind) {
    if kind == "short-lived" {
        return max(2, floor(cpus() / 8))
    }
    return cpus()
}
```

## clickhouse-087 — Let each thread keep frequent keys and route rare keys to one owner

### Generic form
Before:
```text
let tables = []
for t in 0..THREADS {
    let table = new Map()                   // grows to all distinct keys
    for r in input[t] {
        table.set(r, (table.get(r) || 0) + 1)
    }
    push(tables, table)
}
let result = merge_counts(tables, [])
```
After:
```text
let tables = [], staged = []
for t in 0..THREADS {
    let table = new Map()
    let part = new_array(PARTS, 0).map(z => [])
    for r in input[t] {
        if table.has(r) || table.size < LIMIT {   // LIMIT keeps it in L2
            table.set(r, (table.get(r) || 0) + 1)
        } else {
            push(part[hash(r) % PARTS], r)       // append only
        }
    }
    push(tables, table)
    push(staged, part)
}
let result = merge_counts(tables, staged)   // in parallel, one task per partition
```

## clickhouse-089 — Try every free lock once, then block on one instead of spinning

### Generic form
Before:
```text
let todo = shuffled(targets)
while len(todo) > 0 {
    let t = todo.shift()
    if try_lock(t) {
        write(t)
        unlock(t)
    } else {
        push(todo, t)                  // spins while others compress
    }
}
```
After:
```text
let busy = []
for t in shuffled(targets) {
    if try_lock(t) {
        write(t)
        unlock(t)
    } else {
        push(busy, t)
    }
}
for t in busy {
    lock(t)                            // sleep until it is free
    write(t)
    unlock(t)
}
```

## clickhouse-096 — Replace one all-to-all exchange by several smaller ones

### Generic form
Before:
```text
fn hub(input, output) {
    return 0                                // a single lock for all streams
}
let groups = input_ids.map(i => hub(i, 0))
let busiest = len(groups)
```
After:
```text
let G = max(1, floor(sqrt(input_ids.length)))
fn hub(input, output) {
    return input % G                        // one lock per group
}
let groups = input_ids.map(i => hub(i, 0))
let users = new_array(G, 0)
for g in groups {
    users[g] += 1
}
let busiest = max(0, ...users)
```

## clickhouse-099 — Merge fewer files at a time when the number of files nears the limit

### Generic form
Before:
```text
fn max_files_per_merge(files_now) {
    return WIDE                                   // 100, regardless of pressure
}
```
After:
```text
// files_limit: inserts fail at this count
fn max_files_per_merge(files_now) {
    let fullness = min(1, files_now / files_limit)
    let width = WIDE * pow(NARROW / WIDE, fullness)   // geometric interpolation
    return max(NARROW, floor(width))
}
```

## clickhouse-101 — Plan each job with its share of the processors, not all of them

### Generic form
Before:
```text
fn plan(job) {
    return make_streams(CORES)               // 96 streams, 5 cores to run them
}
let streams = plan(0)
```
After:
```text
// live: number of jobs that hold slots now
fn plan(job) {
    let share = max(1, floor(CORES / (live + 1)))
    return make_streams(job.asked != null ? job.asked : share)
}
let streams = plan({ asked: null })
```

## clickhouse-102 — Keep later stages as narrow as the reader chose to be

### Generic form
Before:
```text
fn next_width(reader) {
    return CORES                                   // always everything
}
let width = next_width(reader)
```
After:
```text
// reader.reduced: set when it used fewer streams than asked for
fn next_width(reader) {
    if reader.reduced {
        return min(CORES, reader.streams)
    }
    return CORES
}
let width = next_width(reader)
```

## clickhouse-104 — Count waiting submitters before letting a worker exit

### Generic form
Before:
```text
fn may_exit(p) {
    return p.threads > p.jobs + MAX_FREE
}
let leave = may_exit(p)
```
After:
```text
// p.waiting: callers blocked in submit(), counted under the pool's lock
fn may_exit(p) {
    return p.threads > min(p.max_threads, p.jobs + p.waiting + MAX_FREE)
}
let leave = may_exit(p)
```

## clickhouse-106 — Move size-reducing functions down and other functions up

### Generic form
Before:
```text
let rows = input.map(r => [r.id, r.text, slow(r.id)])
rows.sort((x, y) => x[0] - y[0])                  // carries the text
let out = rows.slice(0, limit).map(r => [r[0], len(r[1]), r[2]])
```
After:
```text
let rows = input.map(r => [r.id, len(r.text)])    // small value, no text
rows.sort((x, y) => x[0] - y[0])
let out = rows.slice(0, limit).map(r => [r[0], r[1], slow(r[0])])
```

## clickhouse-109 — Write all files first, then sync them together before acknowledging

### Generic form
Before:
```text
fn insert(parts) {
    for p in parts {
        write_files(p)
        fsync_files(p)              // waits here for every part
    }
    acknowledge()
}
insert(parts)
```
After:
```text
fn insert(parts) {
    let open = []
    for p in parts {
        write_files(p)
        push(open, p)
    }
    parallel_for_each(open, fsync_files)
    acknowledge()                   // nothing was promised before this line
}
insert(parts)
```

## clickhouse-111 — Encode what start-up needs in the file name

### Generic form
Before:
```text
fn load(names) {
    return names.map(n => ({ offset: Number(n), size: stat(n) }))   // call per file
}
let entries = load(plain_names)
```
After:
```text
// a finished file is renamed from "4096" to "4096_1000"
fn load(names) {
    return names.map(n => {
        let p = n.split("_")
        let known = len(p) == 2
        return { offset: Number(p[0]), size: known ? Number(p[1]) : stat(n) }
    })
}
let entries = load(sized_names)
```

## clickhouse-112 — Start the local disk write and the network send at the same time

### Generic form
Before:
```text
fn commit_time(disk, peers) {
    let sorted_peers = peers.slice().sort((a, b) => a - b)
    let need = floor((len(peers) + 1) / 2)         // peers besides the leader
    return disk + (need > 0 ? sorted_peers[need - 1] : 0)
}
```
After:
```text
fn commit_time(disk, peers) {
    let done = peers.concat([disk]).sort((a, b) => a - b)
    let majority = floor((len(peers) + 1) / 2) + 1
    return done[majority - 1]                      // any majority will do
}
```

## clickhouse-113 — Decode across short gaps and drop the unwanted values afterwards

### Generic form
Before:
```text
let out = []
for r in runs {                                 // [from, to), ascending
    append(out, decode(r[0], r[1]))             // restart per run
}
```
After:
```text
let out = []
let i = 0
while i < len(runs) {
    let j = i
    while j + 1 < len(runs) && runs[j + 1][0] - runs[j][1] <= GAP {
        j += 1
    }
    let from = runs[i][0]
    let buf = decode(from, runs[j][1])          // one call for runs i..=j
    for k in i..=j {
        append(out, buf.slice(runs[k][0] - from, runs[k][1] - from))
    }
    i = j + 1
}
```

## clickhouse-114 — Give the first attempt a short timeout and later ones the normal one

### Generic form
Before:
```text
fn fetch(req) {
    for attempt in 0..TRIES {
        let r = send(req, LONG_MS)            // 30 s lost on a stuck node
        if r != null {
            return r
        }
    }
    return null
}
```
After:
```text
fn fetch(req) {
    for attempt in 0..TRIES {
        let quick = req.cheap && attempt == 0
        let r = send(req, quick ? SHORT_MS : LONG_MS)
        if r != null {
            return r
        }
    }
    return null
}
```

## clickhouse-115 — Ask a second replica when the first is late, without dropping the first

### Generic form
Before:
```text
fn ask(replicas) {
    return replicas[0].latency          // the user waits for this one
}
```
After:
```text
// returns when the first answer arrives; the loser is cancelled then
fn ask(replicas) {
    let best = replicas[0].latency
    let start = HEDGE_MS
    for r in replicas.slice(1) {
        if best <= start {
            break                       // answered before the next hedge
        }
        best = min(best, start + r.latency)
        start += HEDGE_MS
    }
    return best
}
```

## clickhouse-117 — Request exactly the bytes you will read so that the connection can be reused

### Generic form
Before:
```text
fn read_range(obj, from, to) {
    let range = to < obj.size ? [from, to] : [from, null]    // open at the end
    let body = open_request(obj, range)
    let data = body.read(to - from)
    if body.knows_complete {
        pool_put(body.conn)
    }
    return data
}
```
After:
```text
fn read_range(obj, from, to) {
    let range = obj.size == null ? [from, null] : [from, min(to, obj.size)]
    let body = open_request(obj, range)
    let data = body.read(to - from)
    if body.knows_complete {                 // true after the last byte
        pool_put(body.conn)
    }
    return data
}
```

## clickhouse-118 — Put random characters at the front of object names

### Generic form
Before:
```text
fn object_name(table, part) {
    return table + "/" + part + ".bin"          // one hot prefix per table
}
let name = object_name(table, part)
catalogue.set(table + "/" + part, name)
```
After:
```text
fn object_name(table, part) {
    let r = random_letters(32)
    return r.slice(0, 3) + "/" + r.slice(3)     // 26^3 possible prefixes
}
let name = object_name(table, part)
catalogue.set(table + "/" + part, name)
```

## clickhouse-121 — Avoid a memory mapping per small stack

### Generic form
Before:
```text
fn make_stack(bytes) {
    let p = map_memory(bytes + PAGE)
    protect_none(p, PAGE)                  // two mappings per stack
    return p + PAGE
}
```
After:
```text
fn make_stack(bytes) {
    if DEBUG_BUILD {
        let p = aligned_alloc(PAGE, bytes + PAGE)
        protect_none(p, PAGE)              // remove before freeing
        return p + PAGE
    }
    return aligned_alloc(PAGE, bytes)
}
```

## clickhouse-122 — Trigger a strategy change by the memory of the structure itself

### Generic form
Before:
```text
fn after_block(table) {
    if job_memory() > LIMIT {            // includes buffers of other steps
        partition(table)
    }
}
```
After:
```text
fn update(table, block) {
    let before = my_allocated_bytes()
    add_rows(table, block)
    table.bytes += my_allocated_bytes() - before
    if table.bytes > LIMIT {
        partition(table)
    }
}
```
