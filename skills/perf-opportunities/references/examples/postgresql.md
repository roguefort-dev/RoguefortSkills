# Before/after examples for postgresql cards (123 cards)

Each `## <card id>` section holds one or more examples. A "Generic form" example is language-neutral pseudocode of the technique; the others are real changes, cut down to the lines that show the technique and distilled from the cited commits, not verbatim. Fetch one card's examples with:
awk '/^## postgresql-NNN /{p=1;print;next} /^## /{p=0} p' postgresql.md

## postgresql-002 — Keep O(1) handles: tail pointers, stored lengths and back links

### Generic form
Before:
```text
function append(queue, item):
    if queue.head is null: queue.head = item; return
    node = queue.head
    while node.next: node = node.next      # walks whole queue
    node.next = item
```
After:
```text
function append(queue, item):
    if queue.tail: queue.tail.next = item
    else: queue.head = item
    queue.tail = item
# sorted insert: check the tail first; start from that stream's last node
```

## postgresql-004 — Make recursive rewrites visit each node once

### Generic form
Before:
```text
function simplify(node):
    if node.left == null: return node.value
    if simplify(node.left) == 0: return 0
    return simplify(node.left) * node.factor        // the subtree again: doubles per level
```
After:
```text
function simplify(node):
    if node.left == null: return node.value
    v = simplify(node.left)
    if v == 0: return 0
    return v * node.factor
// 1.15x for a chain of 2, 7x for 6, about 700x for 14: twice the work per level
```

## postgresql-006 — Prefer contiguous arrays and direct indexing over linked structures and searches

### Generic form
Before:
```text
function lookup(entries, id):        // a list of {id, value}, searched in order
    for e in entries:
        if e.id == id: return e.value
    return none
```
After:
```text
function lookup(value_of, id):       // one slot for every possible id; none where nothing is stored
    if id >= len(value_of): return none
    return value_of[id]
// against the list 8-2000x, growing with its length; against binary search 4-29x
// ids must come from a small dense range: memory follows the largest id, not the number of entries
```

## postgresql-007 — Engineer the hash table: a well-mixing hash, power-of-two buckets, open addressing

### Generic form
Before:
```text
hash(k) = k[0]*73856093 xor k[1]*19349663 xor k[2]*83492791
p = hash(k) mod table_size           // low bits barely vary for
                                     // structured keys
```
After:
```text
// k holds 3 unsigned 32-bit values; 64-bit wrapping arithmetic
h = (k[0] | (k[1] << 32)) * 0x9E3779B97F4A7C15
h = h xor (h >> 32)
h = (h xor k[2]) * 0xD6E8FEB86659FD93
h = h xor (h >> 32)
p = h & (table_size - 1)             // table_size is a power of two
```

## postgresql-011 — Make each sort comparison cheap

### Generic form
Before:
```text
library_sort(array, count, element_size, compare_callback)
```
After:
```text
SORT_TEMPLATE(array, count, ElementType, (a.key > b.key) - (a.key < b.key))
# expands to an in-place quicksort with the comparison expression inlined,
# typed swaps, median-of-3 pivot, explicit small stack, small ranges finished directly
```

## postgresql-015 — Shape B-tree pages for the insert pattern to avoid splits

### Generic form
Before:
```text
function split(pages, p):                    // page p is full
    page = pages[p]
    half = floor(len(page) / 2)
    insert_at(pages, p + 1, page[half..len(page)])
    truncate(page, half)                     // ascending keys leave every page half empty
```
After:
```text
function split(pages, p, new_key):
    page = pages[p]
    at = floor(len(page) / 2)
    if p == len(pages) - 1 and new_key > page[len(page) - 1]:
        at = len(page)                       // ascending: keep this page full
    insert_at(pages, p + 1, page[at..len(page)])
    truncate(page, at)
// if at == len(page), the new page is empty and takes the new key as its first one
// 100,000 ascending keys: 782 pages instead of 1,562, and 1.26x faster; random keys: no change
```

## postgresql-016 — End and narrow ordered scans using page-level proofs

### Generic form
Before:
```text
function range_sum(pages, low, high):        // pages in key order; items: [key, value]
    s = 0
    for p in pages:
        for (k, v) in p:
            if k > high: return s
            if k >= low: s += v
    return s
```
After:
```text
function range_sum(pages, low, high):
    s = 0
    for p in pages:
        if p[len(p) - 1][0] < low: continue
        if p[0][0] > high: return s
        if p[0][0] >= low and p[len(p) - 1][0] <= high:
            for (k, v) in p: s += v          // proven for the whole page: no test per item
        else:
            for (k, v) in p:
                if k >= low and k <= high: s += v
    return s
// 3.4-5.0x for a range over many pages
// no gain (0.97-1.0x) for a range that covers half a page
```

## postgresql-017 — Seek instead of scan: skip scan and skip-ahead intersection

### Generic form
Before:
```text
advance two cursors one element at a time until both inputs end
```
After:
```text
j = 0
for x in the sparse input a:
    step = 1
    while b[j + step - 1] < x: j += step; step *= 2     // bounds checked
    j = lower_bound(b[j .. j+step], x)
    if b[j] == x: emit x
```

## postgresql-018 — Rule work out with small lossy summaries

### Generic form
Before:
```text
function find(runs, key):
    for run in runs:
        i = binary_search(run, key)
        if i >= 0: return run[i]
    return null
```
After:
```text
function build_filter(runs, bits):           // bits: a power of two, about 10 per key; one filter for all runs
    filter = 0                               // stored as an array of words
    for run in runs:
        for key in run: filter |= (1 << (hash1(key) & (bits - 1))) | (1 << (hash2(key) & (bits - 1)))
    return filter
function find(runs, filter, bits, key):
    if ((filter >> (hash1(key) & (bits - 1))) & 1) == 0: return null     // certainly absent
    if ((filter >> (hash2(key) & (bits - 1))) & 1) == 0: return null
    for run in runs:
        i = binary_search(run, key)
        if i >= 0: return run[i]
    return null
// 20-22x when no key is present (8 runs of 25,000), 1.1x when 90% are present
// lowest and highest value per 1,024 rows: 47-66x on clustered rows, 0.93x on random ones
```

## postgresql-019 — Store large sorted ID sets compactly with deltas and adaptive nodes

### Generic form
Before:
```text
function pack(ids): return ids       // sorted, 8 bytes each
function unpack(ids): return ids
```
After:
```text
function pack(ids):                  // sorted: store the gaps, 7 bits per byte, low bits first
    out = []; last = 0
    for id in ids:
        d = id - last
        last = id
        while d > 127:
            out.append((d & 127) | 128)        // the top bit says that more follows
            d = d >> 7
        out.append(d)
    return out
function unpack(bytes):
    out = []; id = 0; d = 0; shift = 0
    for b in bytes:
        d = d | ((b & 127) << shift); shift += 7
        if b < 128:
            id += d
            out.append(id); d = 0; shift = 0
    return out
// 8x less memory with gaps below 100, 2.8x with gaps up to 100,000
// scanning in memory loses: 0.1x and 0.03x of a plain array; pays only when it saves I/O or fits in memory
```

## postgresql-021 — Use sublinear, byte-wise and backtrack-free text algorithms

### Generic form
Before:
```text
for i in 0..=len(h)-len(p):
    j = 0
    while j < len(p) and h[i+j] == p[j]: j += 1
    if j == len(p): return i
```
After:
```text
m = len(p); shift[all bytes] = m
for j in 0..m-1: shift[p[j]] = m-1-j
i = 0
while i + m <= len(h):
    c = h[i+m-1]
    if c == p[m-1] and h[i .. i+m] == p: return i
    i += shift[c]                      // skips up to m bytes
// pays for long needles, or a common first byte
```

## postgresql-025 — Prune partitions with structured bound lookups, at plan time and again at run time

### Generic form
Before:
```text
function partition_for(partitions, key):     // {from, to}, no overlap
    found = -1
    for i in 0..len(partitions):
        if not contradicts(partitions[i], key):      // a proof per partition
            found = i
    return found
```
After:
```text
function partition_for(bounds, key):         // sorted; partition i holds bounds[i]..bounds[i + 1]
    lo = 0
    hi = len(bounds)
    while lo < hi:                           // number of bounds <= key
        mid = floor((lo + hi) / 2)
        if bounds[mid] <= key:
            lo = mid + 1
        else:
            hi = mid
    if lo == 0 or lo == len(bounds):
        return -1                            // outside; here the default partition would come in
    return lo - 1
// 12-45x for 1,000 partitions, 2.0-2.6x for 8
// also at run time, for keys that are only known then; null keys need a rule of their own
```

## postgresql-027 — Split aggregation into partial and combine steps, and divide work by partition

### Generic form
Before:
```text
function sums(orders, region_of, regions):   // sum of amount per region
    out = array(regions)
    for o in orders:
        if has(region_of, o.customer):       // a probe per row
            out[region_of[o.customer]] += o.amount
    return out
```
After:
```text
function sums(orders, region_of, regions):
    partial = {}                             // first per customer
    for o in orders:
        if not has(partial, o.customer):
            partial[o.customer] = 0
        partial[o.customer] += o.amount
    out = array(regions)
    for c in keys_of(partial):               // then a probe per customer
        if has(region_of, c):
            out[region_of[c]] += partial[c]
    return out
// 1.6-2.0x for 100,000 rows of 1,000 customers, first step with an array instead of a map
// loses when most customers have one row. Averages: carry sum and count, not the average
```

## postgresql-029 — Use monotonicity and ranges to stop early

### Generic form
Before:
```text
number every row of every partition
keep the rows with row_number <= 3
```
After:
```text
for each partition:
    row_number = 1
    while in partition:
        if row_number > 3:               // can only grow, so the rest fails too
            skip to the next partition;  break
        emit(row);  row_number += 1
```

## postgresql-031 — Charge true costs and optimize for what the consumer needs

### Generic form
Before:
```text
function choose(plans, limit):
    best = plans[0]
    for p in plans:
        if p.total < best.total:         // the cost for all rows, also if only 10 are wanted
            best = p
    return best
```
After:
```text
function choose(plans, limit):           // p.start: cost before the first row
    best = none
    for p in plans:                      // p.rows: how many rows it would give
        part = 1.0
        if limit != none and limit < p.rows:
            part = limit / p.rows
        c = p.start + (p.total - p.start) * part
        if best == none or c < best_cost:
            best = p
            best_cost = c
    return best
// timed, the first rows by day out of 400,000 through an index instead of sorting all: 10 rows
// 28,000x faster, 1,000 rows 2,000x, 100,000 rows 4x
// assumes that matches lie evenly: if they all come last in the index, the walk reads everything
```

## postgresql-033 — Offer alternative algorithms and decide by cost, or defer the decision to run time

### Generic form
Before:
```text
function group_counts(rows):
    m = map()                            // always by hashing, however many groups there are
    for r in rows:
        add_one(m, r)
    return m
```
After:
```text
function group_counts(rows, groups):     // groups: estimate
    if is_sorted_by_index(rows):
        return count_runs(rows)          // no memory at all
    if groups * ENTRY <= MEMORY:
        return count_by_hash(rows, groups)             // may still find out that the estimate was wrong
    return count_runs(external_sort(rows))
function count_by_hash(rows, groups):
    m = map()
    for i in 0..len(rows):
        add_one(m, rows[i])
        if len(m) * ENTRY > MEMORY:
            return merge(m, count_runs(external_sort(rows[i + 1..])))
    return m
// counted, 100,000 groups, MEMORY for 1,000: at most 1,001 entries instead of 100,000; 50 groups:
// no sorting
```

## postgresql-034 — Compile expression trees into flat step programs with specialized steps

### Generic form
Before:
```text
eval(node, row):
    match node.kind:
        COLUMN: return row[node.col]
        CONST:  return node.value
        ADD:    return eval(node.left, row) + eval(node.right, row)
        LESS:   return eval(node.left, row) < eval(node.right, row)
```
After:
```text
// once: write the tree in post-order into a flat array of steps
// per row:
for s in steps:
    match s.kind:
        COLUMN: push row[s.col]
        CONST:  push s.value
        ADD:    y = pop;  top = top + y
        LESS:   y = pop;  top = (top < y)
return top
```

## postgresql-035 — Pass decoded column arrays between operators and decode records once

### Generic form
Before:
```text
function sum_two(rows):              // each row: fields one after the other, each with its length first
    s = 0
    for r in rows:
        s += number(field(r, 3)) * number(field(r, 5))   // each call walks from the start of the row
    return s
```
After:
```text
function sum_two(rows, at):              // at: scratch list of positions
    s = 0
    for r in rows:
        p = 0
        for k in 0..=5:                  // up to the last field that is needed, and no further
            at[k] = p
            p += 1 + r[p]
        s += number_at(r, at[3]) * number_at(r, at[5])
    return s
// counted, fields 3 and 5 of 8: 6 steps over a field for each row instead of 8
// the positions point into the row: use them before its page is given back
```

## postgresql-036 — Process a page of items per call, lock and check

### Generic form
Before:
```text
function scan_page(t, page):
    out = []
    i = 0
    while true:
        lock_shared(page.lock)           // for each row: lock, find the place, unlock
        row = next_visible(page, i)
        unlock_shared(page.lock)
        if row == none:
            return out
        append(out, row.value)
        i = row.index + 1
```
After:
```text
function scan_page(t, page):
    out = []
    lock_shared(page.lock)
    for row in page.rows:
        if is_visible(row):
            append(out, row.value)       // copies: the page may change after the unlock
    unlock_shared(page.lock)
    return out                           // a reader that wants one row should not take this way
// counted, pages of up to 99 rows: 100 instead of 3,582 times the lock is taken
// the page must be kept in memory by a pin as long as the rows are not copied
```

## postgresql-037 — Build hash joins that obey a memory budget and survive bad estimates

### Generic form
Before:
```text
function build(rows):
    b = filled(ESTIMATE, none)           // stays like this, however wrong the estimate was
    for r in rows:
        k = hash(r.key) % len(b)
        b[k] = {row: r, next: b[k]}
    return b
```
After:
```text
function build(rows):                    // the number of buckets is a power of 2
    b = filled(START, none)
    n = 0
    for r in rows:
        if r.key == none:
            continue                     // can never match in an inner join
        if n == len(b):
            b = grow(b)
        k = hash(r.key) & (len(b) - 1)
        b[k] = {row: r, next: b[k]}
        n += 1
    return b
function grow(b):
    c = filled(len(b) * 2, none)
    for e in b:
        while e != none:
            next = e.next
            k = hash(e.row.key) & (len(c) - 1)
            e.next = c[k]                // the entries move, nothing is allocated for them
            c[k] = e
            e = next
    return c
// counted, 100,000 rows where 1,000 were expected: 1.4 entries looked at per search instead of 50
// one key that occurs very often stays in one chain however large the table is
```

## postgresql-038 — Aggregate by hashing and spill only what does not fit

### Generic form
Before:
```text
sort rows by key                         // O(n log n)
scan, adding up each run of equal keys
```
After:
```text
table = empty hash table
for row in rows:
    slot = table.find_or_insert(row.key)
    slot.sum += row.value
emit all slots
// over the memory limit: keep updating existing groups and write rows of new
// groups to partitions by hash.  Sorting wins on sorted input or nearly unique keys
```

## postgresql-039 — Keep aggregate transition state cheap, shared and incremental

### Generic form
Before:
```text
function moving_sum(v, w):               // the sum of the last w values, for each place
    out = []
    for i in 0..len(v):
        s = 0
        for k in max(0, i - w + 1)..=i:
            s += v[k]
        append(out, s)
    return out
```
After:
```text
function moving_sum(v, w):               // whole numbers; w >= 1
    out = []
    s = 0
    for i in 0..len(v):
        s += v[i]
        if i >= w:
            s -= v[i - w]
        append(out, s)
    return out
// 100,000 values: 3.4-4.0x for w = 4, 5.4x for 16, 25-41x for 256
// floating point: the errors stay in the sum, and one infinity spoils all that follows
// minimum and maximum cannot be taken back: keep a queue of candidates for them
```

## postgresql-040 — Decouple index lookups from row fetches with a TID bitmap

### Generic form
Before:
```text
function fetch(ids, emit):                // row numbers in index order: jumps all over the table
    for id in ids: emit(read_row(id))
```
After:
```text
function fetch(ids, emit):
    bits = zeros(PAGES)                   // one word of row bits per page, 32 rows here
    for id in ids: bits[id >> 5] = bits[id >> 5] | (1 << (id & 31))
    for p in 0..PAGES:                    // each page once, in the order of the table
        w = bits[p]
        while w != 0:
            emit(read_row(32 * p + ctz(w)))
            w = w & (w - 1)
// bitmaps of several indexes combine with AND and OR before any row is read
// rows already in memory: 0.68-0.73x for 50,000 of 2^20; it pays where a page costs a read
// index order and duplicates are lost: sort again if the query wants them
```

## postgresql-041 — Ask components only for the capabilities you will use

### Generic form
Before:
```text
fn call(target, request) {
  result = start(target, request)
  shared = make_shareable(result)           // allocation
  early_calls = make_queue_for(shared)      // allocation
  return {result: shared, early_calls: early_calls}
}
```
After:
```text
fn call(target, request, no_early_calls) {  // the flag comes from the result's type
  result = start(target, request)
  if no_early_calls {
    return {result: result, early_calls: DISABLED}   // static, raises an error if used
  }
  shared = make_shareable(result)
  early_calls = make_queue_for(shared)
  return {result: shared, early_calls: early_calls}
}
```

## postgresql-042 — Bypass the general engine with a dedicated path for fixed simple operations

### Generic form
Before:
```text
function add_order(db, order):
    r = run_query(db, "select 1 from customers where id = ?", order.customer)
    if len(r) == 0:                      // plan, snapshot, executor: for one lookup
        return ERROR
    insert(db.orders, order)
    return OK
```
After:
```text
function add_order(db, order):
    index = db.customer_index
    if index.special:                    // own operators, partitions, rights: the general way
        return add_order_general(db, order)
    if not index_contains(index, order.customer):    // must see and lock what the query would
        return ERROR
    insert(db.orders, order)
    return OK
// timed, a small expression over rows: its own loop is 16 to 17x faster than the general tree walk,
// but only 1.2 to 1.5x faster than general code that works on batches
// the special path has to keep all rules of the general one: rights, isolation, conversions
```

## postgresql-043 — Parallelize by splitting work and sharing structures, not duplicating them

### Generic form
Before:
```text
function join(pool, build, probe):
    counts = filled(8, 0)
    pool.each(8, i => worker(i, build, probe, counts))
    return sum(counts)
function worker(i, build, probe, counts):
    t = new_table(length(build))         // every thread builds the whole table
    for k in build:
        t.insert(k)
    for k in part(probe, i, 8):
        if t.contains(k):
            counts[i] += 1
```
After:
```text
function join(pool, build, probe):
    // below about 50,000 rows let one thread do all of it
    t = new_table(length(build))         // one table; insert claims a slot by compare and swap
    counts = filled(8, 0)
    pool.each(8, i => fill(t, part(build, i, 8)))
    pool.each(8, i => count(t, part(probe, i, 8), counts, i))      // starts when all parts are in
    return sum(counts)
function fill(t, keys):
    for k in keys:
        t.insert(k)
function count(t, keys, counts, i):
    n = 0
    for k in keys:
        if t.contains(k):
            n += 1
    counts[i] = n
// timed with 200,000 and a million rows: 2.8 to 4.6x faster than one thread; a table for each thread 1.0 to 1.4x
// with 1,000 and 5,000 rows 0.19 to 0.85x: too small
```

## postgresql-053 — Change schemas in metadata instead of rewriting data

### Generic form
Before:
```text
function add_column(table, value):
    for r in 0..len(table.rows):
        row = array(table.columns + 1)       // every row is written again
        copy(row, 0, table.rows[r])
        row[table.columns] = value
        table.rows[r] = row
    table.columns += 1
function read(table, r, c):
    return table.rows[r][c]
```
After:
```text
function add_column(table, value):           // value must be a constant
    table.missing[table.columns] = value   // one entry in the schema
    table.columns += 1
function read(table, r, c):
    row = table.rows[r]
    if c < len(row):
        return row[c]
    return table.missing[c]                  // the row is older than the column
// adding a column to 10,000 rows: 360 us before, 4 ns after
// reading the new column ran at 0.6-1.4x because of the length test
```

## postgresql-054 — Do not create auxiliary structures that cannot be used

### Generic form
Before:
```text
function match_all(build, probes):
    index = map()
    for i in 0..len(build):
        put(index, build[i], i)              // keys are unique
    out = []
    for p in probes:
        append(out, get(index, p))
    return out
```
After:
```text
function match_all(build, probes):
    if len(build) * len(probes) <= 20 * (len(build) + len(probes)):  // too little to repay an index
        out = []
        for p in probes:
            append(out, find_linear(build, p))       // position or none
        return out
    index = map()
    for i in 0..len(build):
        put(index, build[i], i)
    out = []
    for p in probes:
        append(out, get(index, p))
    return out
// 20x for 4 rows and 4 probes, 14-17x for 1,000 rows and 4 probes
// the factor depends on hash and allocator: measure where building starts to pay
```

## postgresql-055 — Do not optimize or cache work that runs only once

### Generic form
Before:
```text
function execute(text, params):
    plan = get(plans, text)
    if plan == none:
        plan = make_plan(text)
        put(plans, copy(text), copy_plan(plan))      // also for text that never comes again
        evict_oldest_if_full(plans)
    return run(plan, params)
```
After:
```text
function execute(text, params, one_shot):    // one_shot: the caller says so, or text has literals
    if one_shot:
        return run(make_plan(text), params)  // lives until the end of the call
    plan = get(plans, text)
    if plan == none:
        plan = make_plan(text)
        put(plans, copy(text), copy_plan(plan))
        evict_oldest_if_full(plans)
    return run(plan, params)
// 2.3-2.7x around a cheap plan of 256 bytes; with real planning the gain is small
// it also keeps useful plans from being pushed out; a wrong one_shot inside a loop costs a plan each time
```

## postgresql-057 — Drop work the consumer will discard, at the source

### Generic form
Before:
```text
function publish(changes, consumer):
    queue = []
    for c in changes:
        append(queue, clone(c))              // buffered and sent, then thrown away
    for c in queue:
        if c.table in consumer.tables:
            apply(consumer, c)
```
After:
```text
function publish(changes, consumer):
    queue = []
    for c in changes:
        if c.table in consumer.tables:       // the consumer's rule, applied before the copy
            append(queue, clone(c))
    for c in queue:
        apply(consumer, c)
// 3.3-6x when the consumer keeps 1 record in 4
// each consumer needs its own filter
```

## postgresql-058 — Use the cheapest check and semantics the data's provenance allows

### Generic form
Before:
```text
function append_number(out, digits):         // digits: made by our own number formatter
    append(out, QUOTE)
    for c in digits:
        if needs_escape(c):
            extend(out, escape(c))
        else:
            append(out, c)
    append(out, QUOTE)
```
After:
```text
function append_number(out, digits):
    append(out, QUOTE)
    extend(out, digits)                      // digits, sign, point and exponent never need escapes
    append(out, QUOTE)
// 1.9-2.1x per value of 13 to 17 characters
// trust the producer, not the content: text from outside keeps the full check
```

## postgresql-060 — Replace one query per object with one query for all objects

### Generic form
Before:
```text
function columns_of(index, tables, out):  // index: ordered by table, column
    for t in tables:
        for c in 0..t.columns: append(out, index.find(t.id, c))      // a descent from the root for each
```
After:
```text
function columns_of(index, tables, out):  // tables in order of id
    if len(tables) == 0: return
    k = 0
    for row in index.range(tables[0].id, tables[len(tables) - 1].id):     // one descent, then neighbours
        while tables[k].id < row.table: k += 1
        if tables[k].id == row.table: append(out, row)
// 1,000 rows of adjacent tables: 20-29x; 10 rows: 3.6-4.7x (in memory; a round trip adds far more)
// ids far apart: split into several ranges, or the scan reads what nobody asked for
```

## postgresql-063 — Pay setup once per batch, plan or command, not per item

### Generic form
Before:
```text
for frame in frames:
    value = evaluate_text("expression text", variables)   # tokenises each time
    coefs = build_filter_vectors(params); apply(coefs); free(coefs)
```
After:
```text
compiled = parse("expression text")        # once: tree
coefs = build_filter_vectors(params)       # once: kept in context
for frame in frames:
    value = evaluate(compiled, variables)
    apply(coefs)
```

## postgresql-067 — Give the hottest struct a hard size budget

### Generic form
Before:
```text
record Step:                                 // 88 bytes: most steps lie on two cache lines
    opcode: 32 bits
    target: 32 bits
    arguments: 7 words
    rare_details: 3 words                    // read by few opcodes
```
After:
```text
record Step, aligned to 64 bytes:
    opcode: 32 bits
    target: 32 bits
    arguments: 6 words
    details: pointer to rare_details         // one more load, only in the rare opcodes
assert size_of(Step) == 64                   // at compile time, so that it stays that way
// 1.1-1.2x for a walk over 20,000 steps, 1.0x for 20 steps that sit in the first-level cache
```

## postgresql-068 — Compute addresses from layout instead of storing pointers

### Generic form
Before:
```text
struct Table { tags*, slots*, size, capacity, growth_left, profile* }
slot_address(i) = slots + i * SLOT
```
After:
```text
struct Table { tags*, packed_size_and_capacity }
# block: [padding][rare fields][tags: capacity + GROUP][slots]
slot_address(i) = tags + capacity + GROUP + i * SLOT
```

## postgresql-069 — Size headers and arrays to the actual value

### Generic form
Before:
```text
function put_value(out, v):
    append_u32(out, len(v))                  // 4 bytes, and often 3 of padding before them
    append_bytes(out, v)
function get_value(b, at):                   // returns the first byte and the size
    return at + 4, read_u32(b, at)
```
After:
```text
function put_value(out, v):                  // len(v) < 2^30
    if len(v) < 128:
        append(out, len(v))                  // top bit 0: one byte, no alignment
    else:
        n = len(v)
        append(out, 128 | (n >> 24))
        append(out, (n >> 16) & 255)
        append(out, (n >> 8) & 255)
        append(out, n & 255)
    append_bytes(out, v)
function get_value(b, at):
    if b[at] < 128:
        return at + 1, b[at]
    n = ((b[at] & 127) << 24) | (b[at + 1] << 16) | (b[at + 2] << 8) | b[at + 3]
    return at + 4, n
// 29 -> 25 bytes per value of 10 to 39 bytes; walking over them 0.9-1.2x
// values are unaligned now: copy numbers out before use
```

## postgresql-070 — Use a slimmer format where some fields are not needed

### Generic form
Before:
```text
function form_sort_tuple(row):
    return {transaction: row.transaction, command: row.command, place: row.place,
            flags: row.flags, values: row.values}
```
After:
```text
function form_sort_tuple(row):           // 24 bytes less; it never goes to a page of a table
    return {flags: row.flags, values: row.values}
function as_full_tuple(t):               // for code that wants the other form
    return {transaction: none, command: none, place: none, flags: t.flags, values: t.values}
// calculated, rows with 40 bytes of values: 64 KB hold 1,365 rows of 48 bytes instead of 910 of
// 72
```

## postgresql-071 — Strip in-memory alignment padding when writing out

### Generic form
Before:
```text
function save_row(out, row):                 // the row as it lies in memory
    append_bytes(out, row.bytes)             // {1 byte, 7 of padding, 8 bytes, 2 bytes, 6 more}
function load_row(src, at):
    return {bytes: copy(src[at..at + 24])}
```
After:
```text
function save_row(out, row):
    append_bytes(out, row.bytes[0..1])
    append_bytes(out, row.bytes[8..16])
    append_bytes(out, row.bytes[16..18])
function load_row(src, at):                  // puts every field back to its aligned place
    b = array(24)
    copy_into(b, 0, src[at..at + 1])
    copy_into(b, 8, src[at + 1..at + 9])
    copy_into(b, 16, src[at + 9..at + 11])
    return {bytes: b}
// 11 bytes instead of 24 for this row; no gain if there is no padding inside
// save and load copy field by field, and stored rows cannot be read in place
```

## postgresql-072 — Precompute field offsets and decode records in one pass

### Generic form
Before:
```text
function field(row, k):              // each field is a length byte followed by that many bytes
    at = 0
    for i in 0..k: at += 1 + row[at]           // starts over for every field
    n = row[at]
    return row[at + 1..at + 1 + n]
function read_fields(row, count):
    out = []
    for k in 0..count: out.append(field(row, k))
    return out
```
After:
```text
function read_fields(row, count):    // one walk
    out = []; at = 0
    for k in 0..count:
        n = row[at]
        out.append(row[at + 1..at + 1 + n])
        at += 1 + n
    return out
// 1.7-2.7x for 4 fields, 5.4-6.9x for 16
// no gain, or 0.63x, when only one field near the end is wanted and the rest are extracted too
```

## postgresql-073 — Pack big in-memory lists: shared data, offsets, chunks

### Generic form
Before:
```text
function build(events, table):
    list = []
    for e in events:
        append(list, new_object({page: e.page, slot: e.slot, value: e.value, table: table}))
    return list                              // a pointer plus an allocation of 40 bytes or more each
function visit_all(list, visit):
    for t in list:
        visit(t.table, t.page, t.slot, t.value)
```
After:
```text
function build(events, table):
    list = {table: table, items: []}         // shared data once; reserve len(events) items up front
    for e in events:
        append(list.items, {value: e.value, page: e.page, slot: e.slot})     // 12 bytes, stored inline
    return list
function visit_all(list, visit):
    for t in list.items:
        visit(list.table, t.page, t.slot, t.value)
// 18-21x to build and scan 100,000 items
```

## postgresql-076 — Keep a working representation separate from the stored one

### Generic form
Before:
```text
function total(values):                      // packed decimals: base-10000 digits, lowest first
    t = []
    for v in values:
        t = add_packed(t, v)                 // a new packed number on each step
    return t
```
After:
```text
function total(values):
    t = 0                                    // 128-bit integer; check that the sum cannot overflow
    for v in values:
        x = 0
        for i in reverse(0..len(v)):
            x = x * 10000 + v[i]
        t += x
    return pack(t)                           // back to the stored form once
// 17-20x for 1,000 values, 1.9x for one
```

## postgresql-077 — Run hot operations directly on the stored form

### Generic form
Before:
```text
function less(a, b):                         // packed decimals: base-10000 digits, lowest first
    x = strip_zeros(to_text(a))              // allocates and formats two strings
    y = strip_zeros(to_text(b))
    if len(x) != len(y):
        return len(x) < len(y)
    return x < y
```
After:
```text
function less(a, b):                         // no leading zero digits are stored
    if len(a) != len(b):
        return len(a) < len(b)
    for i in reverse(0..len(a)):
        if a[i] != b[i]:
            return a[i] < b[i]
    return false
// 620x or more per comparison; both sides positive integers here, so handle sign and scale first
```

## postgresql-078 — Design serialized formats for random access and zero-copy reads

### Generic form
Before:
```text
function write_items(items):
    out = []
    for x in items:
        append_u32(out, len(x))
        append_bytes(out, x)
    return out
function item(b, k):
    p = 0
    for i in 0..k:                           // walks over all items before k
        p += 4 + read_u32(b, p)
    return view(b, p + 4, p + 4 + read_u32(b, p))
```
After:
```text
function write_items(items):                 // count, then the end of each item, then the bytes
    out = []
    append_u32(out, len(items))
    end = 0
    for x in items:
        end += len(x)
        append_u32(out, end)
    for x in items:
        append_bytes(out, x)
    return out
function item(b, k):                         // k is below the count; a view into b, no copy
    base = 4 + (4 * read_u32(b, 0))
    first = 0
    if k > 0:
        first = read_u32(b, 4 * k)           // end of item k - 1
    return view(b, base + first, base + read_u32(b, 4 + (4 * k)))
// even for 4 items, 3x for 16, 270x or more for 1,000 of them
// the header cannot be written before all sizes are known
```

## postgresql-079 — Pack composite values into one machine integer

### Generic form
Before:
```text
function lower_bound(keys, k):       // sorted {block, offset}: first index not below k
    lo = 0; hi = len(keys)
    while lo < hi:
        mid = (lo + hi) >> 1; e = keys[mid]
        if e.block < k.block or (e.block == k.block and e.offset < k.offset): lo = mid + 1
        else: hi = mid
    return lo
```
After:
```text
function pack(k):                    // offset fits in 16 bits, block in 48; unsigned 64-bit result
    return (k.block << 16) | k.offset
function lower_bound(keys, k):       // keys and k are packed; the order is unchanged
    lo = 0; hi = len(keys)
    while lo < hi:
        mid = (lo + hi) >> 1
        if keys[mid] < k: lo = mid + 1
        else: hi = mid
    return lo
// 4-4.5x for the search in 100,000 keys, 1.6x for sorting them
```

## postgresql-080 — Move large values out of line and fetch only the slice needed

### Generic form
Before:
```text
function insert_row(table, id, big):
    append(table.rows, {id: id, big: big})   // every scan drags the big value along
function read_part(table, i, at, n):
    return view(table.rows[i].big, at, at + n)
```
After:
```text
function insert_row(table, id, big):         // big values only; small ones stay in the row
    ref = table.next_ref
    table.next_ref += 1
    for k in 0..ceil(len(big) / CHUNK):
        put(table.chunks, make_key(ref, k), copy(big[k * CHUNK..min((k + 1) * CHUNK, len(big))]))
    append(table.rows, {id: id, ref: ref, size: len(big)})
function read_part(table, i, at, n):
    row = table.rows[i]
    end = min(at + n, row.size)
    out = []
    p = at
    while p < end:                           // loads only the chunks that cover the range
        k = floor(p / CHUNK)
        c = get(table.chunks, make_key(row.ref, k))
        stop = min(end, (k + 1) * CHUNK)
        append_bytes(out, c[p - (k * CHUNK)..stop - (k * CHUNK)])
        p = stop
    return out
// 2-3.9x for a scan that needs only the id, with values of 100 bytes to 2 KB
// reading a whole value costs a lookup per chunk
```

## postgresql-081 — Compress adaptively, and avoid compression work when possible

### Generic form
Before:
```text
function store_text(text):
    return {packed: true, data: compress(text)}    // also if it does not get smaller
function first_part(v, n):
    return decompress(v.data)[0..n]      // all of it for the first characters
```
After:
```text
function store_text(text):
    if length(text) < 64:                // too short to gain anything
        return {packed: false, data: text}
    if length(text) >= 8192:             // a large one has to show with 4 KB that it shrinks
        if length(compress(text[0..4096])) > 3686:
            return {packed: false, data: text}
    p = compress(text)
    if length(p) >= length(text):
        return {packed: false, data: text}
    return {packed: true, data: p}
function first_part(v, n):
    if not v.packed:
        return v.data[0..n]
    return decompress_until(v.data, n)   // stops after n bytes
// timed: the first 100 of 65,536 bytes 13x faster; 64 KB of random bytes 22x faster (40 instead of
// 880 us) and never larger; the trial adds 4% for data that does shrink
// differs on purpose: a text that shrinks only after its first 4 KB is stored as it is
```

## postgresql-082 — Bit-pack small per-item states into a dedicated dense store

### Generic form
Before:
```text
function get(s, i): return s.state[i]          // one byte per item, four possible states
function set_state(s, i, v): s.state[i] = v
```
After:
```text
function get(s, i): return (s.bits[i >> 2] >> (2 * (i & 3))) & 3
function set_state(s, i, v):         // read-modify-write of a shared byte
    k = 2 * (i & 3)
    s.bits[i >> 2] = (s.bits[i >> 2] & ~(3 << k)) | (v << k)
// a quarter of the memory, and counting one state over all items is 9-10x faster (word-wide popcount)
// loses for single items: reads 0.56-0.65x in cache and 0.87x at 64 million items, writes 0.40-0.65x
```

## postgresql-083 — Spend a few header bytes on a "is there work here?" hint

### Generic form
Before:
```text
function prune(page, oldest):                // items: 0 = live, else the time it died
    n = 0
    for i in 0..len(page.items):             // usually finds nothing
        if page.items[i] != 0 and page.items[i] < oldest:
            page.items[i] = REMOVED
            n += 1
    return n
function kill(page, i, now):
    page.items[i] = now
```
After:
```text
function prune(page, oldest):                // page.hint: earliest death on the page, NEVER if none
    if page.hint >= oldest:
        return 0
    n = 0
    page.hint = NEVER
    for i in 0..len(page.items):
        t = page.items[i]
        if t != 0 and t != REMOVED:
            if t < oldest:
                page.items[i] = REMOVED
                n += 1
            else:
                page.hint = min(page.hint, t)
    return n
function kill(page, i, now):
    page.items[i] = now
    page.hint = min(page.hint, now)
// 10-17x when 5% of the pages have dead items; REMOVED is larger than any time
```

## postgresql-084 — Store a fixed-size fingerprint instead of a wide key

### Generic form
Before:
```text
function find(index, key):           // sorted copies of the wide keys, each with its row
    i = lower_bound(index, key)      // compares 40 bytes and more per step
    if i < len(index) and same(index[i].key, key): return index[i].row
    return -1
```
After:
```text
function find(index, rows, key):     // sorted {h, row}: a 32-bit hash instead of the key
    h = hash(key) & 0xFFFFFFFF
    i = lower_bound_hash(index, h)
    while i < len(index) and index[i].h == h:            // several keys may share a hash
        if same(rows[index[i].row].key, key): return index[i].row     // recheck the real key
        i += 1
    return -1
// 2.2x with 1,000 keys, 2.9-3x with 300,000, and a much smaller index
// equality only: no ranges, no ordering
```

## postgresql-086 — Shrink static lookup tables: narrower element types, sparse storage

### Generic form
Before:
```text
const zero_weights: 192 bytes of zeros
const zero_block:   256 bytes of zeros
const cost_row[levels][32]: 16-bit            // only 17 entries of each row are used
```
After:
```text
const zero: 256 bytes of zeros, aligned to 64  // the maximum over all users
zero_weights = view of zero
zero_block   = view of zero
const cost_row[levels][17]: 16-bit
```

### liquid-dsp 801b0ad9a 2011-07-19 · `src/utility/src/count_bits.c`
Signal: a lookup table of small counts or flags (values under 256) declared with int or wider elements and without const.
Source: https://github.com/jgaeddert/liquid-dsp/commit/801b0ad9a (MIT)
Before:
```c
// number of ones in a byte
unsigned int liquid_c_ones[256] = {
    0, 1, 1, 2, 1, 2, 2, 3, 1, 2, 2, 3, 2, 3, 3, 4,
    /* ... */
    4, 5, 5, 6, 5, 6, 6, 7, 5, 6, 6, 7, 6, 7, 7, 8
};
unsigned char liquid_c_ones_mod2[256] = { /* ... */ };
```
After:
```c
// auto-generated file (do not edit)
unsigned const char liquid_c_ones[256] = {
    0, 1, 1, 2, 1, 2, 2, 3, 1, 2, 2, 3, 2, 3, 3, 4,
    /* ... */
    4, 5, 5, 6, 5, 6, 6, 7, 5, 6, 6, 7, 6, 7, 7, 8};
unsigned const char liquid_c_ones_mod2[256] = { /* ... */ };
```

### Opus c1ca587d 2010-05-15 · `libcelt/modes.c`
Signal: A large constant array declared as int (or another wide type) whose literal values all fit in 0..255.
Source: https://github.com/xiph/opus/commit/c1ca587d (BSD-3-Clause)
Before:
```c
#define BITALLOC_SIZE 12
static const int band_allocation[BARK_BANDS*BITALLOC_SIZE] =
   {  4,  0,  0,  0,  0,  0,  0,  0,  0,  0, /* ... */
      2,  2,  1,  1,  2,  2,  1,  1,  1,  1, /* ... */
      /* ... all values small ... */
   };
```
After:
```c
#define BITALLOC_SIZE 12
static const unsigned char band_allocation[BARK_BANDS*BITALLOC_SIZE] =
   {  4,  0,  0,  0,  0,  0,  0,  0,  0,  0, /* ... */
      2,  2,  1,  1,  2,  2,  1,  1,  1,  1, /* ... */
      /* ... all values small ... */
   };
```

### Opus 41a5593c 2010-07-08 · `libcelt/kiss_fft.c` · `kiss_fft_alloc_twiddles`
Signal: An index or permutation array, sized by a transform length that is always small, stored with a full machine-word element type.
Source: https://github.com/xiph/opus/commit/41a5593c (BSD-3-Clause)
Before:
```c
struct kiss_fft_state {
    int nfft;
    int factors[2*MAXFACTORS];
    int *bitrev;
    kiss_twiddle_cpx *twiddles;
};
/* ... */
st->bitrev = (int*)KISS_FFT_MALLOC(sizeof(int)*nfft);
compute_bitrev_table(0, st->bitrev, 1, 1, st->factors, st);
```
After:
```c
struct kiss_fft_state {
    int nfft;
    int factors[2*MAXFACTORS];
    celt_int16 *bitrev;
    kiss_twiddle_cpx *twiddles;
};
/* ... */
st->bitrev = (celt_int16*)KISS_FFT_MALLOC(sizeof(celt_int16)*nfft);
compute_bitrev_table(0, st->bitrev, 1, 1, st->factors, st);
```

## postgresql-089 — Choose the allocator by lifetime pattern (slab, generation)

### Generic form
Before:
```text
function acquire(size): return allocate(size)            // general allocator, one free for each
function release(p): free(p)
```
After:
```text
function acquire(g, size):           // blocks of BLOCK bytes aligned to BLOCK; size is at most BLOCK - 16
    size = (size + 15) & ~15
    if g.block == none or g.used + size > BLOCK:
        if g.block != none:
            header(g.block).closed = true
            if header(g.block).live == 0: free_block(g.block)
        g.block = new_block()        // header {live: 0, closed: false} in the first 16 bytes
        g.used = 16
    p = g.block + g.used
    g.used += size
    header(g.block).live += 1
    return p
function release(p):
    b = p & ~(BLOCK - 1)             // the block is found from the address
    header(b).live -= 1
    if header(b).live == 0 and header(b).closed: free_block(b)
// first in, first out lifetimes: 10x with 50 live, 2.4-2.6x with 5,000
// one long-lived object keeps its whole block; the open block is freed at shutdown
```

## postgresql-095 — Make arenas cheap to create, reset and recycle

### Generic form
Before:
```text
function begin_cycle(arena):
    arena.blocks = [malloc(BLOCK)]           // even for cycles that allocate nothing
    arena.used = 0
function end_cycle(arena):
    for b in arena.blocks:
        free(b)
    arena.blocks = []
```
After:
```text
function arena_allocate(arena, size):        // {blocks: [], used: 0, clean: true}; size <= BLOCK
    if len(arena.blocks) == 0 or arena.used + size > BLOCK:
        append(arena.blocks, malloc(BLOCK))
        arena.used = 0
    arena.clean = false
    at = arena.used
    arena.used += size
    return {block: arena.blocks[len(arena.blocks) - 1], at: at}
function end_cycle(arena):
    if arena.clean:                          // the common case is one test
        return
    while len(arena.blocks) > 1:
        free(pop(arena.blocks))
    arena.used = 0                           // the first block stays warm
    arena.clean = true
// 72-81x when 3 of 4 cycles use no memory
```

## postgresql-096 — Shrink the per-allocation header; tag metadata in spare bits

### Generic form
Before:
```text
function header_of(owner, block, size):  // 16 bytes in front of each piece
    return {owner: owner, block: block, size: size}
```
After:
```text
function header_of(kind, class, at):     // 8 bytes; at: distance to the block, a multiple of 8
    return (at / 8) * 512 + class * 16 + kind
function free(p):
    h = read_word(p - 8)
    kind = h % 16                        // selects the functions of this allocator
    class = floor(h / 16) % 32
    block = p - 8 - floor(h / 512) * 8   // the owner is written there once
    FREE[kind](block, class, p)
// counted, pieces of 32 bytes: 40 instead of 48 bytes each
```

## postgresql-097 — Tune size classes to the real request mix

### Generic form
Before:
```text
function class_of(n):
    c = 8
    while c < n:
        c = c * 2                        // 65 bytes take 128
    return c
```
After:
```text
function class_of(n):                    // powers of two and the value halfway between, from 16 on
    c = 8
    while c < n:
        if c >= 16 and c + c / 2 >= n:
            return c + c / 2             // 24, 48, 96, ...
        c = c * 2
    return c
// counted, sizes of 1 to 1,024 bytes used alike: 14% lost instead of 25%
// more classes also mean more lists that hold unused blocks
```

## postgresql-098 — Account for real memory use and cap sizes by the budget

### Generic form
Before:
```text
function add_entry(t, e):
    t.bytes += e.size                    // the real memory is twice that for small entries
    if t.bytes > t.budget:
        spill(t)
```
After:
```text
function add_entry(t, e):                // t.array_bytes: the table of places, counted too
    t.bytes += allocated_size(e.size)    // rounded to its class, with the header
    if t.bytes + t.array_bytes > t.budget:
        spill(t)
function first_capacity(t, estimate):    // an estimate can be wrong by a factor of 1,000
    fits = floor(t.budget / PLACE_SIZE / 4)
    return max(16, min(next_power_of_two(estimate), previous_power_of_two(max(fits, 1))))
// counted, entries of 1 to 40 bytes: at most 1.00x the budget in use instead of 2.23x
```

## postgresql-102 — Cache derived metadata on the long-lived descriptor

### Generic form
Before:
```text
function insert_row(t, row):
    for i in list_indexes(t):                // the catalogue is searched for each row
        f = find_function(i.type, "insert")
        call(f, i, row)
```
After:
```text
function describe(t):
    if t.indexes == none:
        list = []
        for i in list_indexes(t):
            append(list, {index: i, insert: find_function(i.type, "insert")})
        t.indexes = list
    return t.indexes
function insert_row(t, row):
    for x in describe(t):
        call(x.insert, x.index, row)
function on_definition_change(t):            // every session has to be told
    t.indexes = none
// counted, 500 rows into a table with 3 indexes: 7 instead of 1,750 lookups in the catalogue
// one way to change a definition that does not call on_definition_change gives wrong results
```

## postgresql-103 — Resolve once per query or call site, reuse for every row

### Generic form
Before:
```text
function print_column(rows, type_name):
    for row in rows:
        f = output_functions.get(type_name)  // the same answer for every row
        out.append(f(row))
```
After:
```text
function print_column(rows, type_name):
    f = output_functions.get(type_name)      // once per statement; keep it in the call site's own slot
    for row in rows: out.append(f(row))
// 11-13x for 10,000 rows and a string-keyed table, 0.97-1.0x for one row per statement
// only for what is fixed during the statement; the slot dies with it, so nothing needs invalidation
```

## postgresql-105 — Memoize expensive pure resolutions in a lookaside cache

### Generic form
Before:
```text
function resolve(op, left, right):
    for schema in search_path:               // one lookup per schema until something matches
        f = lookup(schema, op, left, right)
        if f != none:
            return f
    return none
```
After:
```text
memo = map()                                 // cleared by every catalog or path change
function resolve(op, left, right):
    key = make_key(op, left, right)          // must hold every input that decides the answer
    f = get(memo, key)
    if f != none:
        return f
    for schema in search_path:
        f = lookup(schema, op, left, right)
        if f != none:
            put(memo, key, f)
            return f
    return none                              // a miss is not remembered
// 3.6x when the match is in the 4th schema, about even when it is in the 1st
```

## postgresql-108 — Cache plans, with a one-shot path and cheap revalidation

### Generic form
Before:
```text
function execute(s, text, values, once):
    p = s.plans[text]
    if p == none:
        p = plan(text)
        s.plans[text] = copy_plan(p)         // also for a text that never comes again
    else if catalogue_version() != p.version:
        p = plan(text)
        s.plans[text] = copy_plan(p)
    return run(p, values)
```
After:
```text
function execute(s, text, values, once):
    if once:
        return run(plan(text), values)       // no copy, no entry
    p = s.plans[text]
    if p == none or (not p.fixed and catalogue_version() != p.version):
        p = plan(text)                       // p.fixed: a kind of statement that cannot go stale
        s.plans[text] = p                    // kept as it is, without a copy
    return run(p, values)
// counted, 1,000 statements, half of them run once: 0 instead of 516 copies, 4 instead of 504 plans
// kept, 248 instead of 496 checks of the version
// a kept plan can be much worse than one made for the actual values
```

## postgresql-109 — Memoize repeated parameterized subcomputations under a memory budget

### Generic form
Before:
```text
function join(outer, inner):
    total = 0
    for row in outer: total += sum_matching(inner, row.key)      // the same keys again and again
    return total
```
After:
```text
function join(outer, inner):
    memo = bounded_map(BUDGET)               // evicts old entries when full
    total = 0
    for row in outer:
        v = memo.get(row.key)
        if v == null:
            v = sum_matching(inner, row.key)
            memo.set(row.key, v)
        total += v
    return total
// 3.0-3.4x for 100 distinct keys in 10,000 rows; 0.43-0.45x for 5,000 keys in 1,024 places, 0.32x for all distinct
// estimate the distinct keys first, and drop the memo when the measured hit rate is low
```

## postgresql-111 — Memoize derived values on shared nodes, and intern for pointer equality

### Generic form
Before:
```text
function same_expr(a, b):                    // called for many pairs during a search
    if a.op != b.op or a.value != b.value or len(a.args) != len(b.args):
        return false
    for i in 0..len(a.args):
        if not same_expr(a.args[i], b.args[i]):
            return false
    return true
```
After:
```text
known = map()                                // lives as long as one search
function intern(op, value, args):            // args are interned nodes already
    key = make_key(op, value, ids_of(args))
    n = get(known, key)
    if n == none:
        n = {id: len(known), op: op, value: value, args: args}
        put(known, key, n)
    return n
function same_expr(a, b):
    return a.id == b.id
// comparing: 25x for trees of 7 nodes, 200x or more for 63; building costs one lookup per node
// interned nodes must never be changed; costs and other derived values can be kept on them
```

## postgresql-112 — Pay for LRU bookkeeping only when it earns its keep

### Generic form
Before:
```text
function lookup(key):
    e = table.get(key)
    if e == null: return null
    unlink(e)
    push_front(recent, e)                    // six pointer writes on each hit
    return e.value
```
After:
```text
function lookup(key):
    e = table.get(key)
    if e == null: return null
    if not e.used: e.used = true             // no write when it is set already
    return e.value
// eviction walks the entries in a circle: clear a set flag and go on, take the first entry without one
// hits among 100,000 entries 1.65-1.85x, among 1,000 1.05-1.3x; no order at all 2.1-2.3x and 1.1-1.25x
// the order is approximate: the victim is an entry not used since the last pass, not the oldest one
```

## postgresql-113 — Engineer the hot cache's lookup path

### Generic form
Before:
```text
function lookup(cache, key):                 // key: array of cache.arity values
    h = 0
    for i in 0..cache.arity: h = rotate_left(h, 1) xor cache.hash_fn[i](key[i])     // indirect calls
    for e in cache.buckets[h & cache.mask]:
        if e.hash == h:
            same = true
            for i in 0..cache.arity:
                if not cache.equal_fn[i](e.key[i], key[i]): same = false
            if same: return e
    return fill(cache, key, h)
```
After:
```text
function lookup_2_ints(cache, a, b):         // one such function per arity and key type that is hot
    h = rotate_left(mix(a), 1) xor mix(b)    // the same hash as the general function
    for e in cache.buckets[h & cache.mask]:
        if e.hash == h and e.key[0] == a and e.key[1] == b: return e
    return fill(cache, [a, b], h)            // kept out of line
// 2.3-2.5x per hit for two integer keys and 1,024 entries; more code to load, so only for proven hot caches
```

## postgresql-114 — Accept bounded staleness, and refresh only when stale data says to act

### Generic form
Before:
```text
function has_room(s, n):
    lock(s.lock)                         // each writer, for each record
    free = s.size - (s.written - s.freed)
    unlock(s.lock)
    return free >= n
```
After:
```text
function has_room(my, s, n):             // my.written: exact, only this writer changes it
    if s.size - (my.written - my.freed_seen) >= n:
        return true                      // freed only grows: an old value is on the safe side
    my.freed_seen = load(s.freed)        // it looks full: now it is worth a fresh look
    return s.size - (my.written - my.freed_seen) >= n
// counted: 9 instead of 10,000 looks at the shared value
// only for values that move in one direction, or where a wrong yes is found out later; one writer
```

## postgresql-115 — Collapse redundant lookups inside one operation

### Generic form
Before:
```text
function fetch_range(index, lo, count):      // index: {key, value}, sorted, keys are unique
    out = []
    for k in lo..lo + count:
        p = lower_bound(index, k)            // a full descent per key
        if p < len(index) and index[p].key == k:
            append(out, index[p].value)
    return out
```
After:
```text
function fetch_range(index, lo, count):
    out = []
    p = lower_bound(index, lo)               // one descent, then neighbours
    while p < len(index) and index[p].key < lo + count:
        append(out, index[p].value)
        p += 1
    return out
// 3-4x for 16 keys, 20x for 200, about even for 2 (index of 1,000,000)
// only when the wanted keys are close together
```

## postgresql-116 — Precompute at build or plan time what execution keeps asking

### Generic form
Before:
```text
function changed_rows(rows, modified_tables):               // a short list of table numbers
    n = 0
    for row in rows:
        for t in modified_tables:
            if t == row.table:
                n += 1
                break
    return n
```
After:
```text
// before execution: for t in modified_tables: bits[t >> 5] |= 1 << (t & 31)
function changed_rows(rows, bits):
    n = 0
    for row in rows: n += (bits[row.table >> 5] >> (row.table & 31)) & 1
    return n
// 2.4-2.7x for a list of 2, 6-6.8x for a list of 50. The list must not change while this runs
// bits needs a word for every possible table number, else check the range first
```

## postgresql-117 — Persist a snapshot of hot cache entries for warm starts

### Generic form
Before:
```text
function start_process(p):
    for name in CORE_NAMES:
        p.cache[name] = look_up(name)        // hundreds of lookups for each new process
```
After:
```text
function start_process(p):
    f = read_file("cache.init")              // none if it is missing or damaged
    if f != none and f.version == VERSION:
        p.cache = f.entries
        return
    seen = change_count()
    for name in CORE_NAMES:
        p.cache[name] = look_up(name)
    lock(FILE)
    if change_count() == seen:               // else somebody changed a definition meanwhile
        write_and_rename("cache.init", {version: VERSION, entries: p.cache})
    unlock(FILE)
function change_definition(name, value):
    lock(FILE)
    store_definition(name, value)            // also counts the change
    delete_file("cache.init")
    unlock(FILE)
// counted: one read instead of a lookup per entry, for every process after the first
// 3,000 random schedules: no stale file stays behind; a process that is already running needs its
// own notice of the change
```

## postgresql-118 — Carry hot reference data with the object that needs it

### Generic form
Before:
```text
function is_visible(snapshot, id):
    if id >= snapshot.end:
        return false
    parent = lookup_parent(id)           // shared table, perhaps on disk, for each row
    return not contains(snapshot.running, parent)
```
After:
```text
function take_snapshot(shared):
    s = {end: shared.next, running: copy_of(shared.running), children: none}
    if shared.child_count <= MAX_CHILDREN:
        s.children = copy_of(shared.children)    // ids of the running parts, taken together
    return s
function is_visible(snapshot, id):
    if id >= snapshot.end:
        return false
    if snapshot.children != none:
        return not contains(snapshot.running, id) and not contains(snapshot.children, id)
    return not contains(snapshot.running, lookup_parent(id))    // too many: as before
// counted, half of the snapshots small enough to carry the list: 5,711 instead of 11,377 lookups in
// the shared table
// the object grows with the list, so it needs the limit and the old way as a fallback
```

## postgresql-123 — Remove branches from tiny hot code: dead checks, dummy targets, branchless arithmetic

### Generic form
Before:
```text
function count_matches(ids, table, lowest, want):  // ids below lowest are not valid
    n = 0
    for i in ids:
        if i >= lowest and table[i] == want: n += 1
    return n
```
After:
```text
// entry 0 is a dummy that never holds a wanted value
function count_matches(ids, table, lowest, want):
    n = 0
    for i in ids:
        j = select(i >= lowest, i, 0)          // conditional move, not a branch
        n += to_integer(table[j] == want)      // always loads, always adds
    return n
// 2-5x when validity is unpredictable
// slower (0.8-0.96x) when 99% are valid
```

## postgresql-125 — Vector-scan for rare special bytes and bulk-copy the clean chunks

### Generic form
Before:
```text
function copy_plain(src):            // copy up to the first quote or backslash
    out = [];  i = 0
    while i < length(src) and src[i] != 34 and src[i] != 92:
        out.append(src[i])
        i += 1
    return out
```
After:
```text
function copy_plain(src):            // the output needs room for length(src) bytes
    out = [];  i = 0
    while i + 16 <= length(src):
        lanes = src[i .. i + 16]               // load 16 lanes, store them all
        hit = equal_mask(lanes, 34) | equal_mask(lanes, 92)
        if hit != 0: return out + list(lanes[0 .. count_trailing_zeros(hit)])
        out.extend(lanes)
        i += 16
    while i < length(src) and src[i] != 34 and src[i] != 92:
        out.append(src[i])
        i += 1
    return out
// 1.2x at 8 bytes, 3.9x at 40, 13-14x at 1000
```

## postgresql-126 — SIMD linear search over small arrays (often instead of a hash table)

### Generic form
Before:
```text
function find(keys, key):
    for i in 0..length(keys):
        if keys[i] == key: return i
    return none
```
After:
```text
function find(keys, key):            // 32-bit keys
    i = 0
    while i + 16 <= length(keys):    // four 4-lane compares, one branch
        hit = 0
        for r in 0..4: hit = hit | (equal_mask(keys[i + 4 * r .. i + 4 * r + 4], key) << (4 * r))
        if hit != 0: return i + count_trailing_zeros(hit)
        i += 16
    while i < length(keys):
        if keys[i] == key: return i
        i += 1
    return none
// 3.5-8x from 32 keys up; slower (0.6-0.97x) at 4 keys
// from 256 keys a hash table was 5-65x faster still
```

## postgresql-127 — Write SIMD once behind a tiny portable vector API, with a scalar fallback

### Generic form
Before:
```text
function has_control(text):              // any byte below 32?
    for c in text:
        if c < 32:
            return true
    return false
```
After:
```text
// lanes16.h: the only file with instructions of a processor; the plain version returns the same
function load16(text, i):
    return text[i..i + 16]
function any_below(v, limit):
    for k in 0..16:                      // SSE2: _mm_min_epu8, _mm_cmpeq_epi8, _mm_movemask_epi8
        if v[k] < limit:
            return true
    return false
// the search itself is written once
function has_control(text):
    i = 0
    while i + 16 <= length(text):
        if any_below(load16(text, i), 32):
            return true
        i += 16
    while i < length(text):
        if text[i] < 32:
            return true
        i += 1
    return false
// timed: 3.4x faster for 16 bytes, 7 to 10x from 256; 8 bytes in a plain 64-bit number gave 2.3 to 4x
// no gain where the first bytes usually decide
```

## postgresql-129 — Inline the small case before dispatch, and delete micro-optimizations that no longer pay

### Generic form
Before:
```text
function find(data, n, key):       // compiled for WIDE, not inlined
  if n < 32: return find_short(data, n, key)
  ... wide vector loop ...
```
After:
```text
inline function find(data, n, key):  // plain code, inlines in callers
  if n < 32: return find_short(data, n, key)
  return find_wide(data, n, key)

function find_wide(data, n, key):    // compiled for WIDE
  ... wide vector loop ...
```

## postgresql-130 — Shape loops so the compiler auto-vectorizes them, and enable vector flags per file

### Generic form
Before:
```text
function is_ascii(data):
    for b in data:
        if b >= 128: return false            // an exit in the loop: it stays one byte per step
    return true
```
After:
```text
function is_ascii(data):
    acc = 0
    for b in data: acc = acc | b             // no exit, no other dependency: the compiler vectorises it
    return acc < 128
// all ASCII: 2-2.9x for 16 bytes, 18-88x for 4 KB
// a hit in the first bytes of 4 KB runs at 0.04-0.11x: then test in blocks of 64 bytes to 1 KB
// a loop bound that is read from memory each time blocks the same step: 1.8x at 16, 4.6-8x at 4 K items
```

## postgresql-132 — Compute in the machine's native width and representation

### Generic form
Before:
```text
function sort_rows(rows):                    // [a, b, c]: 32, 16 and 16 bits
    return sort_with(rows, compare_fields)   // up to three comparisons per step
```
After:
```text
function sort_rows(rows):
    keys = [(q[0] << 32) | (q[1] << 16) | q[2] for q in rows]
    keys = sort_integers(keys)
    return [[k >> 32, (k >> 16) & 0xffff, k & 0xffff] for k in keys]
// 2.7-2.9x for 50,000 rows of three fields
// 8-byte strings turned into big-endian integers once: 5.6-5.8x against comparing bytes by a call
```

## postgresql-133 — Avoid hardware division and checked arithmetic in hot loops

### Generic form
Before:
```text
function f(xs, d):                   // d is a run-time value, usually one of a few
    out = []
    for x in xs: out.append(x mod d)
    return out
```
After:
```text
function f(xs, d):                   // test d once, outside the loop
    if d == 1000: return [x mod 1000 for x in xs]     // multiply and shift
    if d == 1024: return [x mod 1024 for x in xs]     // a mask, for unsigned x
    if d == 60: return [x mod 60 for x in xs]
    return [x mod d for x in xs]     // rare divisors keep the division
// unsigned 32-bit: 2.8-14x for 1000, 8-34x for 1024; no gain for a divisor not listed
```

## postgresql-135 — Tight lexers: no backtracking, process runs not characters, bulk-decode common shapes

### Generic form
Before:
```text
function write_quoted(out, text):
    for c in text:
        if c == QUOTE or c == BACKSLASH or c < 32:
            write_escape(out, c)
        else:
            append(out, c)               // room is checked for each character
```
After:
```text
PLAIN = filled(256, true)
for c in 0..32:
    PLAIN[c] = false
PLAIN[QUOTE] = false
PLAIN[BACKSLASH] = false
function write_quoted(out, text):
    from = 0
    for i in 0..length(text):
        if not PLAIN[text[i]]:
            append_all(out, text[from..i])    // one copy for the whole run, which may be empty
            write_escape(out, text[i])
            from = i + 1
    append_all(out, text[from..])
// timed: 1.1 to 2.7x faster with an escape in 30 characters or fewer, 0.4 to 0.8x with one in 4 or
// with texts of 12 characters
// faster in every case (1.5 to 19x): copy 16 characters at once while testing them for escapes
```

## postgresql-136 — Initialize only what is read, and make size checks fold at compile time

### Generic form
Before:
```text
function call(f, a, b):
    s = {left: 0, right: 0, buffer: array(1024, 0)}   // clears a kilobyte per call
    s.left = a
    s.right = b
    return f(s)
```
After:
```text
function call(f, a, b):
    s = uninitialised_state()                // on the stack, not cleared
    s.left = a
    s.right = b                              // f writes the buffer before it reads it
    return f(s)
// 6.2-16.5x for 1 KB of state when the work itself is tiny
// a field that is read without being set is now a real bug: check builds with a memory checker
```

## postgresql-137 — Give the optimizer facts it cannot prove, and avoid constructs that generate poor code

### Generic form
Before:
```text
// handle packs state:4 op:4 target:3 flags:5 into one word
function start(h):
    state = h.word & 15
    h.word = (h.word & ~15) | ((state + 1) & 15)         // load, mask, merge, store
    h.word = (h.word & ~240) | (((state ^ 3) & 15) << 4)
    h.word = h.word | (1 << 11)
```
After:
```text
// one byte per field: {state, op, target, flags}
function start(h):
    state = h.state
    h.state = (state + 1) & 15               // plain byte stores
    h.op = (state ^ 3) & 15
    h.flags = h.flags | 1
// 1.6-1.7x per update, for 4 bytes instead of 2
// keep the packed form for large arrays that are mostly read, or when all fields must change atomically
```

## postgresql-138 — Shape thin wrappers so they compile to tail (sibling) calls

### Generic form
Before:
```text
invoke(self, a, b, c):
    return self.target(self.storage, a, b, c)
type of target: (storage, reference a, reference b, reference c)
```
After:
```text
invoke(self, a, b, c):
    return self.target(a, b, c, self.storage)
type of target: (a, b, c, storage)      # small values by value
```

## postgresql-139 — JIT-compile hot expressions, specialized to runtime constants, but gate it on cost

### Generic form
Before:
```text
function count_matching(filter, rows):
    n = 0
    for r in rows:
        if run_steps(filter, r):         // a jump for each step, the same steps for each row
            n += 1
    return n
```
After:
```text
function count_matching(filter, rows):   // filter.code: none until it is compiled
    if filter.code == none and length(rows) > 5000:    // the planner's estimate of the work
        filter.code = compile_steps(filter)    // columns and constants are written into the code
    n = 0
    for r in rows:
        if filter.code != none:
            if filter.code(r):
                n += 1
        else if run_steps(filter, r):
            n += 1
    return n
// timed in JavaScript: 1.8 instead of 56 ns for each row; compiling took as long as about 200 rows,
// and the new code was slow at first: 0.5x with 1,000 rows, 8x with 100,000
// a wrong estimate makes short queries much slower, so set the limit high and keep the compiled code
```

## postgresql-140 — Make per-statement bookkeeping cheap: fast clocks, armed timers, lean OS calls

### Generic form
Before:
```text
function run_statement(s):
    t = system_time()
    set_timer(s.timeout)                 // two calls to the system for each statement
    execute(s)
    clear_timer()
    s.time = system_time() - t
```
After:
```text
function run_statement(p, s):            // p.fires: when the armed timer will go off, or none
    t = read_counter()                   // cycles; only if the counter runs at a fixed rate
    p.deadline = t + s.timeout
    if p.fires == none or p.fires > p.deadline:
        p.fires = p.deadline
        set_timer(p.fires - t)
    execute(s)
    p.deadline = none                    // the timer stays armed
    s.time = read_counter() - t
function on_timer(p):
    p.fires = none
    if p.deadline == none:
        return
    if read_counter() >= p.deadline:
        cancel_statement(p)
    else:
        p.fires = p.deadline             // a later statement: wait for the rest
        set_timer(p.fires - read_counter())
// counted, 5,000 short statements with a time limit: 36 instead of 20,000 calls to the system;
// the same statements are stopped, at the same time
```

## postgresql-141 — Shrink generated code and constant tables

### Generic form
Before:
```text
function convert(text, to_middle, from_middle):    // through a common third code
    out = []
    for c in text:
        append(out, from_middle[to_middle[c]])
    return out
```
After:
```text
function make_direct(to_middle, from_middle):    // once; for pairs that are used often
    t = zeros(256)
    for c in 0..256:
        t[c] = from_middle[to_middle[c]]
    return t
function convert(text, direct):
    out = []
    for c in text:
        append(out, direct[c])
    return out
// timed: 4.6 to 7x faster, 25x for a text of 1 MB whose middle form did not fit in the cache
// n codes need up to n * n direct tables, but only 2 * n tables through the middle; keep both ways
```

## postgresql-142 — Treat build time as a performance target

### Generic form
Before:
```text
function build(files):                   // each file starts with the same six large headers
    for f in files:
        compile(f, {headers: "read"})    // most of the time goes into reading them again
```
After:
```text
function build(files):
    precompile("common.h")               // only headers that rarely change
    for f in files:
        compile(f, {headers: "common.pch"})
// timed with cl, 12 small files: 0.76 instead of 3.36 s; only the needed headers in each file: 2.12 s
// 12 compilers side by side without the common file: 0.46 s
// build now and then without it: it hides headers that a file forgot to name
```

## postgresql-149 — Use memory barriers, not locks, when only ordering is needed

### Generic form
Before:
```text
function publish(q, item):                   // one writer
    lock(q.mutex)
    q.slots[q.count] = item
    q.count += 1
    unlock(q.mutex)
function read_new(q, seen):
    lock(q.mutex)
    n = q.count
    unlock(q.mutex)
    return q.slots[seen..n]                  // entries never change once they are counted
```
After:
```text
function publish(q, item):                   // still one writer; q.count is atomic
    n = load_relaxed(q.count)
    q.slots[n] = item
    store_release(q.count, n + 1)            // the item becomes visible before the count
function read_new(q, seen):
    n = load_acquire(q.count)                // pairs with the release above
    return q.slots[seen..n]
// 440-600x with 8 threads (228 ns -> 0.5 ns), 19-26x with one (3.1 ns -> 0.15 ns)
// x86 hides a missing barrier: test on ARM, or with a race detector
// slots must not move while readers look: fixed size, or publish the new array as well
```

## postgresql-152 — Answer from private or cached state before touching shared state

### Generic form
Before:
```text
function is_finished(shared, own, id):
    read_lock(shared)
    f = id < shared.finished                 // only ever grows
    unlock(shared)
    return f
```
After:
```text
function is_finished(shared, own, id):       // own.finished = 0 at the start of each thread
    if id < own.finished:                    // true once, true forever
        return true
    read_lock(shared)
    own.finished = shared.finished
    unlock(shared)
    return id < own.finished
// 23-24x with 8 threads when old ids are asked for, 2.4-2.6x with one
// no gain when the questions are about the newest ids: each of them refreshes the copy
```

## postgresql-153 — Use change counters: lock-free readers and reuse of unchanged results

### Generic form
Before:
```text
read:  lock(m); copy = data; unlock(m)
write: lock(m); data = new; unlock(m)
```
After:
```text
write (writers serialised by a lock):
    store(seq, seq + 1);  release_fence()    // odd: in progress
    store the words of data, relaxed atomic
    store_release(seq, seq + 1)              // even again
read:
    repeat:
        s = load_acquire(seq);  if s is odd: retry
        copy = the words of data, relaxed atomic
        acquire_fence()
    until load(seq) == s
    use copy
```

## postgresql-155 — Fast-path weak locks in per-thread slots; go global only when a strong lock appears

### Generic form
Before:
```text
lockShared(): fetchAdd(lock.readers, 1)       # one hot line
unlockShared(): fetchSub(lock.readers, 1)
```
After:
```text
lockShared():
    # tryClaim backs out by itself if a writer is active
    if contended(lock) and tryClaim(slot[mine], lock): return mine
    fetchAdd(lock.readers, 1)
unlockShared(token):
    if token is a slot and release(slot[token], lock): return
    fetchSub(lock.readers, 1)
lockExclusive(): set writer bit, move matching slots into lock.readers
```

## postgresql-156 — Spin briefly, then sleep with randomized backoff; let the releaser barge

### Generic form
Before:
```text
delay(n): return random(0, 128 us * 2^min(n, 11))      # 0 .. 256 ms
```
After:
```text
delay(n):
    low = 128 us * 2^min(n / 8, 4)                     # 128 us .. 2 ms
    return low + random(0, low)                        # below 4 ms
```

## postgresql-159 — Skip lock acquisitions already covered by a stronger lock you hold

### Generic form
Before:
```text
function add_row(table, page, row):          // the caller may hold table.lock exclusively
    lock(page.lock)
    append(page.rows, row)
    unlock(page.lock)
```
After:
```text
function add_row(table, page, row, me):
    if table.exclusive_owner == me:          // then nobody else can reach any page
        append(page.rows, row)
        return
    lock(page.lock)
    append(page.rows, row)
    unlock(page.lock)
// 2x for one of two uncontended lock pairs (6 ns -> 3 ns); more when a lock is a shared table entry
// holds only if every path to a page takes table.lock first, at least shared
// and if the stronger lock is kept until the change is complete
```

## postgresql-160 — Traverse linked structures optimistically, with fewer pins and relocks

### Generic form
Before:
```text
function find(t, key):
    n = t.root
    lock_shared(n)
    while not n.is_leaf:
        c = child_for(n, key)
        lock_shared(c)                   // two locks at a time, and a split has to lock the parent
        unlock_shared(n)
        n = c
    v = lookup(n, key)
    unlock_shared(n)
    return v
```
After:
```text
function find(t, key):                   // n.high: no key above it is in n; n.right: the next node
    n = t.root
    repeat:
        lock_shared(n)
        while n.right != none and key > n.high:
            r = n.right                  // it was split since we read the parent
            unlock_shared(n)
            n = r
            lock_shared(n)
        if n.is_leaf:
            v = lookup(n, key)
            unlock_shared(n)
            return v
        c = child_for(n, key)
        unlock_shared(n)                 // one lock at a time; nodes are not freed while readers run
        n = c
// simulated, 3,000 random schedules of 1 writer that splits leaves and 2 readers: no key missed;
// a reader holds 1 lock instead of 2
```

## postgresql-163 — Do more work per lock acquisition, sized by observed contention

### Generic form
Before:
```text
function next_id(shared, own):
    lock(shared)
    v = shared.next
    shared.next += 1
    unlock(shared)
    return v
```
After:
```text
function next_id(shared, own):               // own.next = own.end = 0 at the start of each thread
    if own.next == own.end:
        lock(shared)
        n = BATCH + BATCH * shared.waiters   // more when others are queueing
        own.next = shared.next
        own.end = own.next + n
        shared.next = own.end
        unlock(shared)
    own.next += 1
    return own.next - 1
// 31x with 8 threads and a fixed batch of 32, 2.3x with one
// ids are unique but no longer in time order; those left when a thread ends are lost
```

## postgresql-164 — Defer globally ordered identities and shared registration until first write

### Generic form
Before:
```text
function begin(tx, shared):
    lock(shared.mutex)
    tx.id = shared.next_id
    shared.next_id += 1
    add(shared.running, tx.id)
    unlock(shared.mutex)
function write_row(tx, shared, row):
    row.author = tx.id
```
After:
```text
function begin(tx, thread):
    thread.serial += 1
    tx.local_id = [thread.number, thread.serial]         // for locks and logs; no shared state
    tx.id = none
function write_row(tx, shared, row):
    if tx.id == none:                        // first change: now others have to know
        lock(shared.mutex)
        tx.id = shared.next_id
        shared.next_id += 1
        add(shared.running, tx.id)
        unlock(shared.mutex)
    row.author = tx.id
// 3.5x for a transaction that only reads (24 ns -> 7 ns), 35-40x with 8 threads
// code that expects every transaction to have an id has to be checked
```

## postgresql-165 — Maintain summaries at points that already hold the lock; publish per-worker flags instead of a global lock

### Generic form
Before:
```text
function newest_finished(s):
    lock(s.mutex)
    m = 0
    for w in s.workers:                  // each reader goes through all of them
        m = max(m, w.last_finished)
    unlock(s.mutex)
    return m
```
After:
```text
function finish(s, w, id):
    lock(s.mutex)                        // needed here anyway
    w.running = none
    if id > s.newest:
        store(s.newest, id)              // one compare in the place that knows it
    unlock(s.mutex)
function newest_finished(s):
    return load(s.newest)                // no lock
// counted, 100 workers: a reader does 1 load without a lock instead of 100 loads under it
```

## postgresql-166 — A disabled or unused subsystem must not touch shared state

### Generic form
Before:
```text
function touch_row(tracker, row):
    lock(tracker.mutex)                      // even if nobody has ever asked for tracking
    if tracker.users > 0:
        add(tracker.seen, row)
    unlock(tracker.mutex)
```
After:
```text
function touch_row(tracker, row):
    if load_acquire(tracker.users) == 0:     // see add_user for the first one
        return
    lock(tracker.mutex)
    if tracker.users > 0:
        add(tracker.seen, row)
    unlock(tracker.mutex)
function add_user(tracker):
    lock(tracker.mutex)
    store_release(tracker.users, tracker.users + 1)
    unlock(tracker.mutex)
    wait_for_running_calls()                 // until then, a call may have seen users == 0
// 1.7x with one thread, 15x with 8 while nobody uses the tracker
// without the wait in add_user, the first user can miss calls that are under way
```

## postgresql-168 — Size worker pools from observed demand

### Generic form
Before:
```text
function start(p):
    for i in 0..8:                       // too many at night, too few at noon
        start_worker(p, i)
```
After:
```text
function submit(p, job, now):            // p.mutex is held
    append(p.queue, job)
    i = lowest_idle(p)                   // so that the high numbers fall asleep
    if i != none:
        wake(p, i)
    else if p.count < p.limit and now - p.last_start >= 100:
        if now - p.queue[0].since >= 10: // the oldest one waits already for 10 ms
            p.last_start = now
            start_worker(p, p.count)
            p.count += 1
function on_idle_timeout(p, i):          // worker i had nothing to do for a minute
    if i == p.count - 1 and p.count > p.minimum:
        p.count -= 1
        return "stop"                    // only the last one goes: the numbers stay without holes
    return "wait on"
// simulated, a burst between quiet times: 5.0 workers on average, longest wait 229 ms; 2 fixed
// workers: 7962 ms, 16 fixed: 0 ms
// the same check of the oldest job must also run from a timer, for a burst that ends
```

## postgresql-169 — Avoid dependent loads: compute addresses and keep chased fields in locals

### Generic form
Before:
```text
function f(ctx, xs, out):            // out may alias memory reached from ctx
    for i in 0..length(xs):
        if xs[i] < ctx.scan.range.limit:       // two hops, reloaded after every store
            out[i] = xs[i] + ctx.scan.range.base
        else: out[i] = 0
```
After:
```text
function f(ctx, xs, out):
    limit = ctx.scan.range.limit     // read once: fixed for the whole loop
    base = ctx.scan.range.base
    for i in 0..length(xs):
        if xs[i] < limit: out[i] = xs[i] + base
        else: out[i] = 0
// 2.6x in a baseline x86-64 build, 10x with AVX-512, because the loop now vectorises
// in the same way, computing base + i * size beat a table of pointers 1.4-2x
```

## postgresql-171 — Walk memory forward and sequentially so hardware prefetchers help

### Generic form
Before:
```text
function total(grid, rows, cols):            // stored row after row
    s = 0
    for c in 0..cols:
        for y in 0..rows: s += grid[y * cols + c]     // a new cache line on every step
    return s
```
After:
```text
function total(grid, rows, cols):
    s = 0
    for y in 0..rows:
        for c in 0..cols: s += grid[y * cols + c]     // neighbours in memory
    return s
// 57-68x for 64 MB in rows of 4 KB
// only turning a backward loop forward: 1.0-1.13x; sorting 50,000 scattered reads first: 0.9x
```

## postgresql-173 — Keep hot working buffers and hot paths small enough to stay in cache

### Generic form
Before:
```text
function send(data):
    whole = array(len(data), 0)
    for i in 0..len(data): whole[i] = encode(data[i])
    return checksum(0, whole)                // the start has left the cache by now
```
After:
```text
function send(data):
    piece = array(16384, 0)                  // fits the first cache level
    c = 0
    for at in 0..len(data) step 16384:
        n = min(16384, len(data) - at)
        for i in 0..n: piece[i] = encode(data[at + i])
        c = checksum(c, piece[0..n])
    return c
// 1.16-1.19x for 4 MB with two very fast passes; the buffer also shrinks from 4 MB to 16 KB
```

## postgresql-177 — Look ahead and keep many I/Os in flight

### Generic form
Before:
```text
function visit(f, blocks):
    for b in blocks:
        handle(read_block(f, b))
```
After:
```text
function visit(f, blocks):               // blocks: known before they are needed
    asked = 0
    window = []
    for i in 0..len(blocks):
        while asked < len(blocks) and len(window) < DEPTH:
            append(window, start_read(f, blocks[asked]))
            asked += 1
        handle(finish_read(pop_front(window)))   // in the order of blocks
// simulated, 100 us per read, 16 at a time: 16x without work on a block, 1.5x for 200 us of work
// no gain on a device that does one thing at a time, or if the scan stops early
```

## postgresql-181 — Make cache replacement cheap and contention-free (clock sweep)

### Generic form
Before:
```text
on hit(i):
    lock(m); lru.move_to_front(i); unlock(m)
on miss:
    victim = lru.last()
```
After:
```text
on hit(i):
    u = usage[i].load(relaxed)
    if u < 5: usage[i].compare_exchange(u, u + 1, relaxed)   // a lost bump does no harm
on miss:                                     // under the eviction lock
    loop:
        i = hand; hand = (hand + 1) mod N
        u = usage[i].load(relaxed)
        if u == 0 and entry i is not in use: victim = i; break
        if u > 0: usage[i].compare_exchange(u, u - 1, relaxed)
// hits only: 2.4x on 1 thread, 190-210x on 4, 520-550x on 12
// hit rate on a skewed load as good as LRU (59.5% against 58.8%); 0.8x on 1 thread with 40% misses
```

## postgresql-183 — Cache kernel answers and remove redundant syscalls

### Generic form
Before:
```text
function disc_size(d):
    return ask_device(d, "size")         // for every block that is read
```
After:
```text
function disc_size(d):                   // d.size starts as none
    if d.size == none:
        d.size = ask_device(d, "size")
    return d.size
function on_disc_changed(d):             // the only event that can change the answer
    d.size = none                        // forget this once and the program is wrong
// counted: one call per disc instead of one per read
```

## postgresql-187 — Keep the pin when the next access hits the same page

### Generic form
Before:
```text
function read_rows(pool, refs, emit):        // refs: {page, slot}
    for r in refs:
        p = pin(pool, r.page)                // a lookup and an atomic count, for every row
        emit(p.rows[r.slot])
        unpin(pool, p)
```
After:
```text
function read_rows(pool, refs, emit):
    p = none
    for r in refs:
        if p == none or p.number != r.page:
            if p != none:
                unpin(pool, p)
            p = pin(pool, r.page)
        emit(p.rows[r.slot])                 // emit must not keep the row without a pin
    if p != none:
        unpin(pool, p)                       // on every way out, also after an error
// 2.3x for 3 rows per page in a row, 7x for 50, 1.1x when every row is on another page
// the page stays pinned while emit runs: a slow emit blocks its eviction
```

## postgresql-188 — Invalidate by key instead of sweeping the whole pool

### Generic form
Before:
```text
function drop_blocks(pool, file, count):
    for s in pool.slots:                 // millions of them, to drop perhaps one block
        if s.file == file:
            free_slot(pool, s)
```
After:
```text
function drop_blocks(pool, file, count):     // count: number of blocks of this file
    if count >= floor(len(pool.slots) / 32):
        for s in pool.slots:             // large file: one sweep is cheaper
            if s.file == file:
                free_slot(pool, s)
        return
    for b in 0..count:
        s = find_slot(pool, file, b)
        if s != none:
            free_slot(pool, s)
// pool of 1M slots: 400 us -> 6 us for 1,000 blocks, 1.8x for 32,768
// needs a cheap and exact number of blocks: one that is too small leaves stale blocks behind
```

## postgresql-190 — Move, truncate or reuse files instead of copying or rewriting them

### Generic form
Before:
```text
function move_file(from, to):
    copy_file(from, to)                  // every byte is read and written
    delete_file(from)
```
After:
```text
function move_file(from, to):
    r = rename(from, to)                 // changes the directory only, whatever the size
    if r == OTHER_DEVICE:
        copy_file(from, to)
        delete_file(from)
    else if r != OK:
        fail(r)
// 4 KB: 1.2x; 16 MB: 14x (5 ms -> 0.35 ms)
// others see the file appear at once and whole, but only on the same device
```

## postgresql-192 — Size chunks to match how clients write

### Generic form
Before:
```text
CHUNK = 5000
function write(store, at, data):         // clients write 8,192 bytes at a time, at multiples of that
    while length(data) > 0:
        n = min(CHUNK - at % CHUNK, length(data))
        c = zeros(CHUNK)
        if n < CHUNK:
            c = store.read(floor(at / CHUNK))    // a part of a chunk: read, change, write
        c[at % CHUNK..at % CHUNK + n] = data[0..n]
        store.write(floor(at / CHUNK), c)
        at += n
        data = data[n..]
```
After:
```text
CHUNK = 2048                             // a power of two that divides what clients send
function write(store, at, data):
    while length(data) > 0:
        n = min(CHUNK - at % CHUNK, length(data))
        c = zeros(CHUNK)
        if n < CHUNK:
            c = store.read(floor(at / CHUNK))
        c[at % CHUNK..at % CHUNK + n] = data[0..n]
        store.write(floor(at / CHUNK), c)
        at += n
        data = data[n..]
// counted for 100 such writes: 0 instead of 199 chunks read before they are written
// look at the sizes that clients really send; leave room in the page for the headers
```

## postgresql-194 — Skip logging for data that a final sync or a crash makes moot

### Generic form
Before:
```text
function fill_new_table(t, pages):
    for p in pages:
        write_file(LOG, p)               // everything is written twice
        write_file(t.file, p)
    write_file(LOG, COMMIT)
    sync(LOG)
```
After:
```text
function fill_new_table(t, pages):       // t was created by this same transaction
    if len(pages) < SMALL:
        for p in pages:
            write_file(LOG, p)           // cheaper than a sync for one more file
            write_file(t.file, p)
    else:
        for p in pages:
            write_file(t.file, p)
        sync(t.file)                     // must be safe before the commit record says so
    write_file(LOG, COMMIT)
    sync(LOG)                            // crash before this: t is dropped, nobody has seen it
// counted: half the bytes written, for one more sync
// replicas that live on the log get nothing: not possible when there are any
```

## postgresql-197 — Let writers copy into the shared log buffer in parallel

### Generic form
Before:
```text
function append_record(l, rec):
    lock(l.mutex)
    at = l.end.value
    copy_into(l.buf, at, rec)            // all others wait for this copy
    l.end.value = at + len(rec)
    unlock(l.mutex)
function safe_end(l):                    // the flusher may write out what lies before this
    lock(l.mutex)
    end = l.end.value
    unlock(l.mutex)
    return end
```
After:
```text
function append_record(l, slot, rec):    // slot: one per thread; slot.busy starts at INFINITY
    store(slot.busy, load(l.end))        // first: "I may be writing from here on"
    at = atomic_add(l.end, len(rec))     // the place is mine: never before slot.busy
    copy_into(l.buf, at, rec)            // at the same time as the others
    store(slot.busy, INFINITY)
function safe_end(l):
    end = load(l.end)                    // before the slots, not after them
    for s in l.slots:
        end = min(end, load(s.busy))     // someone is still copying
    return end
// 4-8 threads: 2.4-4.1x for records of 64 bytes, 1.9-3.3x for 1 KB; 0.8x for 1 KB with 2 threads
// all of these are sequentially consistent; one thread that stops halfway holds up the flusher
```

## postgresql-198 — Log fewer, denser records: deltas, deduplicated plans, one record per page operation

### Generic form
Before:
```text
function log_update(log, old, value):        // old and value have the same length
    append(log, {first: 0, bytes: clone(value), check: checksum(value)})
function replay(old, r):
    return r.bytes
```
After:
```text
function log_update(log, old, value):
    a = 0
    while a < len(value) and old[a] == value[a]:
        a += 1
    b = len(value)
    while b > a and old[b - 1] == value[b - 1]:
        b -= 1
    append(log, {first: a, bytes: clone(value[a..b]), check: checksum(value[a..b])})
function replay(old, r):
    out = clone(old)
    copy(out, r.first, r.bytes)
    return out
// 3.5-4.3x for 6 changed bytes in rows of 200, with a bitwise checksum: 6 bytes logged, not 200
// replay needs the old version; log the full row where that may be missing
```

## postgresql-199 — Shrink full-page images: drop the hole, then compress with a fast codec

### Generic form
Before:
```text
function log_page(log, page):
    log.extend(page.bytes)                   // 8 KB, the free space in the middle included
```
After:
```text
// bytes[page.low..page.high] is free space and holds zeros
function log_page(log, page):
    log.append(page.low)
    log.append(page.high)
    log.extend(page.bytes[0..page.low])
    log.extend(page.bytes[page.high..len(page.bytes)])
function read_page(log, at):
    low = log[at]
    high = log[at + 1]
    head = log[at + 2..at + 2 + low]
    tail = log[at + 2 + low..at + 2 + low + PAGE - high]
    return head + zeros(high - low) + tail
// 2.3-2.5x with 60% free, and 2.5 times fewer bytes; 1.1x with 10% free (copying in memory only)
// check low <= high <= PAGE when reading. A fast codec for the rest saves more, for more time
```

## postgresql-201 — Keep short-lived durable state in the log, and defer or drop fsyncs that crash handling already covers

### Generic form
Before:
```text
function prepare(s, x):
    write_file(s, x.id, x.state)
    sync_file(s, x.id)                   // a file that lives for a few milliseconds
function finish(s, x):
    delete_file(s, x.id)
```
After:
```text
function prepare(s, x):
    x.at = append_and_sync(s.log, [PREPARED, x.id, x.state])    // shares the sync with others
    s.open[x.id] = x
function finish(s, x):
    append_and_sync(s.log, [FINISHED, x.id])
    remove_key(s.open, x.id)
function checkpoint(s):                  // the log before this point will be thrown away
    for id, x in s.open:
        write_file(s, id, x.state)       // only those that are still open
        sync_file(s, id)
        x.in_file = true                 // finish has to delete this file later
// counted, 2,000 short transactions and 10 checkpoints: 3 instead of 2,000 files made and synced,
// for 4,000 log records that share their syncs
// timed: a file of its own 4,300 to 4,600 us, a record in the log with a sync 2,000 alone and 0.1
// to 6 in a batch
```

## postgresql-202 — Make replay fast: decode ahead, prefetch, skip reads and take the weakest correct lock

### Generic form
Before:
```text
function replay(log, cache):
    for r in log:
        page = cache.read(r.page)        // waits for the disk at each page that is not there
        apply(page, r)
```
After:
```text
function replay(log, cache):
    ahead = 0
    for i in 0..length(log):
        while ahead < min(i + 64, length(log)):
            if not log[ahead].whole_page:
                cache.start_read(log[ahead].page)        // does nothing if it is there or on its way
            ahead += 1
        r = log[i]
        if r.whole_page:
            page = cache.empty_page(r.page)      // everything is overwritten: do not read it
        else:
            page = cache.read(r.page)
        apply(page, r)
// simulated for 10,000 records on 2,000 pages, 1 ms for a read: waits for 1 instead of 1,981 ms
// not across records that create or shorten files
```

## postgresql-203 — Filter and parallelize change streams at the source

### Generic form
Before:
```text
function on_change(d, t, c):
    append(t.changes, c)                 // spilled to disk when large, dropped at the end
function on_commit(d, t):
    for c in t.changes:
        if wanted(d, c.table):
            send(d.peer, c)
```
After:
```text
function on_change(d, t, c):
    if t.dead or not wanted(d, c.table):
        return
    if len(t.changes) == 0 and aborted_already(t.id):       // a cheap look-up, before storing
        t.dead = true
        return
    append(t.changes, c)
function on_commit(d, t):
    for c in t.changes:
        send(d.peer, c)
// simulated, 200 transactions, a quarter of the tables wanted, a fifth aborted: 918 instead of 4000
// changes stored for the same output
// wanted() must judge by the state of the tables at the time of the change
```

## postgresql-205 — Keep a tiny per-page summary bitmap and skip pages it proves clean

### Generic form
Before:
```text
function count_rows(pages, snapshot):
    n = 0
    for p in pages:
        for row in p.rows:
            if visible(row, snapshot): n += 1
    return n
```
After:
```text
// p.all_visible: set by the clean-up pass when every snapshot sees every row of p
function count_rows(pages, snapshot):
    n = 0
    for p in pages:
        if p.all_visible: n += len(p.rows)
        else:
            for row in p.rows:
                if visible(row, snapshot): n += 1
    return n
function change(p, row, value):
    p.all_visible = false                    // before the change can be seen, and logged with it
    write(p, row, value)
// 67-74x with 99% clean pages of 100 rows, 1.0x when no bit is set
```

## postgresql-206 — Update in the same page without touching indexes (HOT), and clean up per page

### Generic form
Before:
```text
function update_row(t, id, row):         // id: where the current version is
    new_id = insert_somewhere(t, row)
    t.rows[id].next = new_id
    for ix in t.indexes:
        index_insert(ix, row[ix.column], new_id)     // also when that column did not change
    return new_id
```
After:
```text
function update_row(t, id, row):
    old = t.rows[id]
    same = true
    for ix in t.indexes:
        if row[ix.column] != old.row[ix.column]:
            same = false
    if same and has_room(t, page_of(id), row):
        new_id = insert_on_page(t, page_of(id), row)
        t.rows[new_id].in_chain = true   // no index entry: reached through the chain only
        old.next = new_id
        return new_id
    new_id = insert_somewhere(t, row)
    old.next = new_id
    for ix in t.indexes:
        index_insert(ix, row[ix.column], new_id)
    return new_id
function rows_at(t, id):                 // what an index entry stands for
    out = [t.rows[id].row]
    while t.rows[id].next != none and t.rows[t.rows[id].next].in_chain:
        id = t.rows[id].next
        append(out, t.rows[id].row)
    return out
// counted, 3 indexes, 1 of 10 updates changes an indexed value: 2.9x fewer index entries
// needs free space on the page: leave some when filling it, and remove dead versions there
```

## postgresql-207 — Clean up opportunistically during normal access

### Generic form
Before:
```text
function lookup(ix, key, oldest):        // oldest: no reader needs versions that died before it
    out = []
    for e in entries_of(ix, key):
        r = read_row(e.id)               // dead for a long time, and read again each time
        if r.died == none or r.died >= oldest:
            append(out, r)
    return out
```
After:
```text
function lookup(ix, key, oldest):        // e.dead starts as false
    out = []
    for e in entries_of(ix, key):
        if e.dead:
            continue
        r = read_row(e.id)
        if r.died == none or r.died >= oldest:
            append(out, r)
        else:
            e.dead = true                // only a hint: it may get lost, it is never wrong
    return out
function make_room(page):                // before a split
    kept = []
    for e in page.entries:
        if not e.dead:
            append(kept, e)
    page.entries = kept
// simulated, rows that change often: 14x fewer rows read
// a row's place must not be used again before all entries that point to it are gone
```

## postgresql-208 — Skip maintenance phases that provably have nothing, or too little, to do

### Generic form
Before:
```text
function finish_vacuum(table):
    for index in table.indexes:
        n = 0
        for i in 0..len(index):              // full scan of every index
            if has(table.dead, index[i]):
                index[i] = REMOVED
                n += 1
    table.dead = {}
```
After:
```text
function finish_vacuum(table):
    if table.dead_count == 0:                // no index can hold a pointer to a dead row
        return
    for index in table.indexes:
        for i in 0..len(index):
            if has(table.dead, index[i]):
                index[i] = REMOVED
    table.dead = {}
// saves 41-48 us for 3 indexes of 50,000 entries, 1.0x as soon as one row is dead
// skipping a few dead rows too needs a limit on age or number that forces the scan later
```

## postgresql-209 — Do deferrable work when its fixed cost is already paid, with caps

### Generic form
Before:
```text
function log_page_change(p, change):
    write_log(full_image(p))             // the first change after a checkpoint logs all of it
    apply(p, change)
```
After:
```text
function log_page_change(p, change):
    apply(p, change)
    if p.all_old_enough:                 // every row is visible to all: then finish the page now
        freeze_rows(p)                   // else it would be read, logged and written once more
    write_log(full_image(p))             // costs the same with the rows frozen
// simulated, 200 pages, 1,000 changes, then all must be frozen: 36 instead of 200 extra page images
// in the log
// wasted for pages that change again soon: leave out the ones changed lately
```

## postgresql-210 — Write bulk-loaded data in its final state

### Generic form
Before:
```text
function load_rows(t, rows):
    for r in rows:
        put(t, r, {state: "in progress"})
    commit()                             // later: set the state, freeze, mark the page: 3 rewrites
```
After:
```text
function load_rows(t, rows):
    final = t.created_by_me and not t.has_readers    // nobody else can see t before the commit
    for r in rows:
        if final:
            put(t, r, {state: "frozen"})
        else:
            put(t, r, {state: "in progress"})
    if final:
        mark_all_visible(t)              // after an abort the whole file is thrown away
    commit()
// counted: a page is written once instead of up to four times
```

## postgresql-212 — Parallelize independent maintenance units

### Generic form
Before:
```text
function maintain(table):
    for index in table.indexes:
        clean(index)
```
After:
```text
function maintain(pool, table):
    big = []
    for index in table.indexes:
        if index.size >= WORTH_IT:       // the others do not pay for waking a worker
            append(big, index)
    pool.each(min(length(big), pool.size), length(big), i => clean(big[i]))
    for index in table.indexes:
        if index.size < WORTH_IT:
            clean(index)
WORTH_IT = 1000
// timed for 12 units of 30 to 140 us: 2.9 to 3.3x faster with 4 threads, 5.0 to 6.3x with 12
// for units below 0.2 us 0.43 to 0.97x and 0.03 to 0.06x; share one budget for disk load between the workers
```

## postgresql-213 — Leave headroom on bulk-built pages, and don't build side structures for tiny objects

### Generic form
Before:
```text
function build_leaves(keys):             // sorted
    pages = []
    at = 0
    while at < len(keys):
        n = min(CAPACITY, len(keys) - at)
        append(pages, view(keys, at, at + n))
        at += n
    return pages
```
After:
```text
function build_leaves(keys):
    fill = floor(CAPACITY * 0.9)         // keys that only grow at the end need no room
    pages = []
    at = 0
    while at < len(keys):
        n = min(fill, len(keys) - at)
        append(pages, view(keys, at, at + n))
        at += n
    return pages
// simulated, 5% more keys at random places: 4 page splits instead of 498, for 11% more pages
// for data that never changes, fill the pages
```

## postgresql-215 — Make instrumentation cheap enough to leave on

### Generic form
Before:
```text
function run_node(node, instrument):
    start = system_clock()
    row = node.next()
    node.time += system_clock() - start
    node.rows += 1
    return row
```
After:
```text
function run_node(node, instrument):
    if instrument == "rows":             // most questions need only the counts
        row = node.next()
        node.rows += 1
        return row
    start = cycle_counter()              // of the processor; to ns only in the report
    row = node.next()
    node.time += cycle_counter() - start
    node.rows += 1
    return row
// timed: counting costs nothing measurable; around 5 ns of work the counter of the processor was 3.5x faster
// than the system clock and still 3.3x slower than no timing; no difference from 60 ns of work on
// check at the start that the counter runs at a steady rate, else use the system clock
```

## postgresql-217 — Keep telemetry in memory and persist it rarely, on demand

### Generic form
Before:
```text
function on_change(s, k, v):
    s.values[k] = v
    write_file(PATH, serialize(s.values))
```
After:
```text
function on_change(s, k, v):
    s.values[k] = v                      // in shared memory: readers look here
    s.changed = true
function on_request(s, t):               // somebody needs the file; t: time of the request
    if s.written < t - 500 and s.changed:                // written starts as -INFINITY, times in ms
        save(s, t)                       // several requests in a row share one file
function on_exit(s, t):
    if s.changed:
        save(s, t)
function save(s, t):
    s.changed = false
    write_file(PATH, serialize(s.values))
    s.written = t
// counted, 1,000 changes and 2 requests per second: 61 files written in 1 minute instead of 60,000
// after a crash the values are lost since the last file
```
