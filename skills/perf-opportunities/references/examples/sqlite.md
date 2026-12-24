# Before/after examples for sqlite cards (157 cards)

Each `## <card id>` section holds one or more examples. A "Generic form" example is language-neutral pseudocode of the technique; the others are real changes, cut down to the lines that show the technique and distilled from the cited commits, not verbatim. Fetch one card's examples with:
awk '/^## sqlite-NNN /{p=1;print;next} /^## /{p=0} p' sqlite.md

## sqlite-001 — Hunt down hidden quadratic work

### Generic form
Before:
```text
function resolve(wanted, list):              // both mostly in the same order
    out = []
    for name in wanted:
        i = 0
        while i < len(list) and list[i] != name: i += 1  // from the start each time: n * n / 2
        out.append(i)                        // len(list) when absent
    return out
```
After:
```text
function resolve(wanted, list):              // the names in list are distinct
    out = []
    n = len(list)
    p = 0
    for name in wanted:
        tried = 0
        while tried < n and list[p] != name:
            p = (p + 1) % n                  // goes on where the last search ended
            tried += 1
        if tried == n: out.append(n)
        else: out.append(p)
    return out
// 555x for 2,000 names in the same order; names in random order gain nothing: use a map then
// removing entries from the list makes p wrong: reset it
```

## sqlite-002 — Choose the container by size, density and key type

### Generic form
Before:
```text
function count_members(members, queries):    // integers below 1,024
    n = 0
    for q in queries:
        for m in members:
            if m == q:
                n += 1
                break
    return n
```
After:
```text
function count_members(members, queries):
    bits = array(16, 0)                      // 1,024 bits, 128 bytes
    for m in members: bits[m >> 6] |= 1 << (m & 63)
    n = 0
    for q in queries: n += (bits[q >> 6] >> (q & 63)) & 1
    return n
// 1.7-3.1x at 4 to 16 members, 6x at 64, 18-26x at 256
// for keys without a small bound: the list won up to 64 members (hash set 0.1-0.35x, sorted array 0.4-1.4x)
```

## sqlite-003 — Make key lookups cheap: compare a hash or identity before the key, and order by frequency

### Generic form
Before:
```text
function find(head, mask, key):
    e = head[hash64(key) & mask]
    while e is not none:
        if e.key == key: return e.value    // follows a pointer, compares bytes
        e = e.next
    return none
```
After:
```text
function find(head, mask, key):
    h = hash64(key);  e = head[h & mask]
    while e is not none:
        if e.hash == h and e.key == key: return e.value
        e = e.next                         // most mismatches end at the integer compare
    return none
// keep e.hash next to e.next in the entry: in a separate array it gained less
// 1.25x with one entry per chain, 1.7-2x with four
```

## sqlite-005 — Give the append-at-the-end case its own cheap path

### Generic form
Before:
```text
function insert(t, x):               // sorted blocks of up to 4 (real: 128); a full search each time
    b = find_block(t, x)             // the first block whose last element is not below x, else the last
    insert_sorted(t.blocks[b], x)
    if len(t.blocks[b]) == 4: split_half(t, b)
```
After:
```text
function insert(t, x):               // t.blocks holds at least one block, empty only when t is
    last = t.blocks[len(t.blocks) - 1]
    if len(last) == 0 or x >= last[len(last) - 1]:
        if len(last) == 3: t.blocks.append([x])          // a fresh block, nothing is moved
        else: last.append(x)
        return
    b = find_block(t, x)
    insert_sorted(t.blocks[b], x)
    if len(t.blocks[b]) == 4: split_half(t, b)
// 8.7-13x for sorted input, 5-7x with 5% late arrivals
// blocks end up full, so later inserts in the middle split at once
```

## sqlite-006 — Return what you already computed; never recompute it downstream

### Generic form
Before:
```text
r = convert(in, i, n, out + o)
if r.error:
    // recompute how much the prefix produced
    o += output_length(in, i, r.position)
    i = r.position
```
After:
```text
r = convert(in, i, n, out + o)
if r.error:
    o += r.written                    // pointer difference
    i = r.position
```

## sqlite-007 — Sort with buffered runs and a k-way merge, not by inserting into a tree

### Generic form
Before:
```text
function f(input):
    t = ordered_tree()
    for x in input: t.insert(x)            // one descent per record
    return [x for x in t]
```
After:
```text
function f(input, RUN = 4):            // RUN: as many records as fit the sort buffer
    runs = []
    for s in range(0, length(input), RUN):
        r = input[s : s+RUN];  sort(r)
        runs.append(r)                     // write out here if memory is full
    h = [(runs[r][0], r, 0) for r in 0..length(runs)];  heapify(h)
    out = []
    while h:
        (x, r, i) = h[0];  out.append(x)
        if i+1 < length(runs[r]): heapreplace(h, (runs[r][i+1], r, i+1))
        else: heappop(h)
    return out
// all in memory it gained only 1.1-1.5x over a B-tree; the point is sequential spill
// if everything fits, one sort of the buffer needs no merge
```

## sqlite-008 — Don't fully sort when you only need part of the order

### Generic form
Before:
```text
function f(a, k):                    // k-th smallest, e.g. the median
    sort(a)
    return a[k]
```
After:
```text
function f(a, k):                      // reorders a; 0 <= k < length(a)
    lo = 0;  hi = length(a)-1
    while lo < hi:
        p = a[lo + random_below(hi-lo+1)]
        i = lo;  j = hi
        while i <= j:
            while a[i] < p: i += 1
            while a[j] > p: j -= 1
            if i <= j: a[i], a[j] = a[j], a[i];  i += 1;  j -= 1
        if k <= j: hi = j
        else if k >= i: lo = i
        else: return a[k]
    return a[k]
// against a fast library sort: 2x at 1M, a tie at 1000, 0.3x at 31; expected O(n), worst case O(n^2)
```

## sqlite-009 — Drive recursive and best-first evaluation from a work queue

### Generic form
Before:
```text
function all_reachable(start):
    out = []
    current = [start]
    while len(current) > 0:
        next = []
        for x in current: next.extend(children(x))
        out.extend(current)
        current = copy(next)                 // two tables, copied in each round
    return out
```
After:
```text
function all_reachable(start):
    out = []
    queue = [start]
    while len(queue) > 0:
        x = queue.pop_front()                // O(1): a ring buffer or a read position
        out.append(x)
        queue.extend(children(x))
    return out
// 24x for a chain (one row per round), 1.1x for a tree that doubles; the same order as before
// both run forever on cycles: then keep a set of the rows already seen
```

## sqlite-010 — Edit in place with the minimum movement

### Generic form
Before:
```text
function replace(list, key, value):  // sorted by key; key is present
    i = lower_bound(list, key)
    remove_at(list, i)               // shifts the tail down
    i = lower_bound(list, key)       // searches again
    insert_at(list, i, {key: key, value: value})         // and shifts it back up
```
After:
```text
function replace(list, key, value):
    list[lower_bound(list, key)].value = value           // same size, same place
// 10x with 32 records, 64-70x with 4,000
// only when the new record has the same size and key; otherwise take the general path
```

## sqlite-011 — Shape linked structures for the dominant operations

### Generic form
Before:
```text
function remove_entry(h, e):
    if h.first == e:
        h.first = e.next
    else:
        p = h.first
        while p.next != e:               // or a test for the first entry with a list in both directions
            p = p.next
        p.next = e.next
```
After:
```text
function add_entry(h, e):
    e.next = h.first
    if e.next != none:
        e.next.back = place_of(e, "next")
    h.first = e
    e.back = place_of(h, "first")        // the place that points to e: in the head or in another entry
function remove_entry(e):
    write_place(e.back, e.next)          // no special case for the first one, h is not even needed
    if e.next != none:
        e.next.back = e.back
// counted, chains of 8: 0 steps instead of 3.9; entries cannot be moved without correcting two places
```

## sqlite-012 — Shortcut trivial, degenerate and no-op inputs before the general algorithm

### Generic form
Before:
```text
function power(b, e):                        // e: a whole number, 0 or more
    v = 1
    while e > 0:
        if (e & 1) == 1: v = v * b
        b = b * b
        e = e >> 1
    return v
```
After:
```text
function power(b, e):
    if e == 2: return b * b                  // by far the most frequent
    if e < 2: return if e == 1 then b else 1
    v = 1
    while e > 0:
        if (e & 1) == 1: v = v * b
        b = b * b
        e = e >> 1
    return v
// 1.5-2.3x for exponents from 0 to 2
// 1.0-1.4x for exponents spread from 0 to 63: hardly a loss even there
```

## sqlite-013 — Prune tree walks that cannot find anything

### Generic form
Before:
```text
function find(e, kind, out):         // collect all nodes of one kind
    if e.kind == kind: out.append(e.id)
    for c in e.child: find(c, kind, out)   // also into subtrees that cannot hold one
```
After:
```text
// may_hold[k]: kinds that can occur at or below a node of kind k, as a bit set
// derived once from the grammar: start with k itself, add the sets of its child kinds, repeat
function find(e, kind, out):
    if ((may_hold[e.kind] >> kind) & 1) == 0: return     // prune
    if e.kind == kind: out.append(e.id)
    for c in e.child: find(c, kind, out)
// if one hit is enough, also return as soon as it is found
// a kind that is not listed must default to "all bits set", or new node types are skipped
// 6x at 1000 nodes and far more at 100k, where most nodes lay in prunable subtrees
```

## sqlite-014 — Fuse separate passes over the same data

### Generic form
Before:
```text
for i in 0..n: out[i] = src[i] * gain
peak = 0
for i in 0..n: peak = max(peak, abs(src[i]))
```
After:
```text
peak = 0
for i in 0..n:
    v = src[i]                       # loaded once
    out[i] = v * gain
    peak = max(peak, abs(v))         # use a select so it still vectorises
```

## sqlite-015 — Step forward a bounded number of times, then fall back to a seek

### Generic form
Before:
```text
for x in a:
    i = lower_bound(b, x)            // full search per element
    if b[i] == x: emit x
```
After:
```text
j = 0
for x in a (sorted):
    steps = 0
    while b[j] < x and steps < LIMIT: j += 1; steps += 1
    if steps == LIMIT: j = lower_bound(b[j..], x)      // give up, seek
    if b[j] == x: emit x
```

## sqlite-016 — Prove a step unnecessary, then delete it; drop clever algorithms that buy little

### Generic form
Before:
```text
function merge_runs(runs):
    out = []
    for r in runs:                           // each run is sorted and starts after the last one
        extend(out, r)
    sort(out)                                // changes nothing, ever
    return out
```
After:
```text
function merge_runs(runs):
    out = []
    for r in runs:
        extend(out, r)
    assert(is_sorted(out))                   // debug builds only
    return out
// 1.8-2.2x for 20,000 values, with a sort that notices sorted input; far more with one that does not
// if damaged input can break the order, check it once where it enters
```

## sqlite-017 — Make backtracking matchers skip ahead and abort early

### Generic form
Before:
```text
function match(p, s):
    if p is empty: return s is empty
    if p[0] == '*':
        return match(p[1..], s) or (s not empty and match(p, s[1..]))
    return s not empty and (p[0] == '?' or p[0] == s[0])
           and match(p[1..], s[1..])
```
After:
```text
// returns YES, NO or ABORT (text ran out: no later start can help)
function match(p, s):
    while p not empty:
        c = p[0];  p = p[1..]
        if c == '*':
            while p not empty and (p[0] == '*' or p[0] == '?'):
                if p[0] == '?': { if s is empty: return ABORT;  s = s[1..] }
                p = p[1..]
            if p is empty: return YES
            for each i in 0..s.length where s[i] == p[0]:
                r = match(p[1..], s[(i + 1)..]);  if r != NO: return r
            return ABORT
        if s is empty: return ABORT
        if c != '?' and c != s[0]: return NO else s = s[1..]
    return s is empty ? YES : NO      // no escapes or character classes
```

## sqlite-018 — Use logarithmic and exact-integer numeric algorithms

### Generic form
Before:
```text
function f(b, e):                    // b to the power e, e >= 0
    r = 1
    for i in 0..e: r = r * b
    return r
```
After:
```text
function f(b, e):
    r = 1
    while e > 0:
        if e & 1: r = r * b
        e = e >> 1
        b = b * b                          // the last square is unused and may overflow
    return r
// 4-9x for exponents of 500-1000
// no gain for exponents up to 60 with 64-bit integers (0.7-1.1x): the branch on random
// exponent bits costs as much as the products saved; it pays earlier with big numbers or matrices
```

## sqlite-019 — Use order that already exists instead of sorting

### Generic form
Before:
```text
function first_rows(table, index, limit):    // order by amount, id
    list = []
    for id in 0..len(table):
        append(list, {amount: table[id].amount, id: id})
    sort_by_amount_and_id(list)              // reads and sorts everything
    out = []
    for e in list[0..min(limit, len(list))]:
        append(out, table[e.id])
    return out
```
After:
```text
function first_rows(table, index, limit):    // index: {amount, id}, kept in this order
    out = []
    for e in index:
        if len(out) >= limit:
            return out                       // the rest is never read
        append(out, table[e.id])
    return out
// reading everything: 43x for 100,000 rows in memory; with limit 10 a few ns instead of 2 ms
// from disk, a table read in index order needs one random access per row: sort then, unless limit is small
```

## sqlite-020 — Answer from the narrowest structure that has the data

### Generic form
Before:
```text
function sum_amount(index, table, from, to):         // index: {key, id}, sorted by key
    s = 0
    i = lower_bound(index, from)
    while i < len(index) and index[i].key < to:
        s += table[index[i].id].amount       // a random access per row
        i += 1
    return s
```
After:
```text
function sum_amount(index, table, from, to):         // index: {key, id, amount}
    s = 0
    i = lower_bound(index, from)
    while i < len(index) and index[i].key < to:
        s += index[i].amount                 // the table is not needed
        i += 1
    return s
// 5.1-6.2x for 5,000 of 100,000 rows of 128 bytes in memory, more from disk
// each added column makes the index larger and has to be updated with the table
```

## sqlite-021 — Push filters and limits toward the data source

### Generic form
Before:
```text
function run(orders, customers):             // where region = 7 and amount < 1000
    by_id = {}
    for c in customers:
        by_id[c.id] = c
    joined = []
    for o in orders:
        if has(by_id, o.customer):
            append(joined, {region: by_id[o.customer].region, amount: o.amount})
    out = []
    for j in joined:
        if j.region == 7 and j.amount < 1000:
            append(out, j)
    return out
```
After:
```text
function run(orders, customers):
    by_id = {}
    for c in customers:
        if c.region == 7:                    // smaller hash table
            by_id[c.id] = c
    out = []
    for o in orders:
        if o.amount < 1000 and has(by_id, o.customer):       // no probe for rows that are lost anyway
            append(out, {region: 7, amount: o.amount})
    return out
// 8.3-8.5x for 100,000 x 1,000 rows, filters that keep 10% and 2%
// inner joins only: a filter on the optional side of an outer join gives another result
```

## sqlite-022 — Rewrite predicates into forms an index can use

### Generic form
Before:
```text
function find_prefix(index, prefix):     // name LIKE 'abc%'
    out = []
    for e in index:                      // every entry
        if starts_with(e, prefix):
            append(out, e)
    return out
```
After:
```text
function find_prefix(index, prefix):     // index is sorted by the same rules as the comparison
    out = []
    i = lower_bound(index, prefix)
    while i < len(index) and starts_with(index[i], prefix):
        append(out, index[i])
        i += 1
    return out
// counted, 100,000 names, 5 found: 22 entries looked at instead of 100,000
// LIKE that ignores case needs an index that ignores case; a pattern that starts with % gains nothing
```

## sqlite-023 — Stream intermediate results instead of materializing them

### Generic form
Before:
```text
function run(rows, limit):                   // select .. from (subquery) limit ..
    inner = []
    for r in rows:
        if r.amount < 5000:
            append(inner, {key: r.key, value: r.amount * 3})
    return inner[0..min(limit, len(inner))]
```
After:
```text
function run(rows, limit):
    out = []
    for r in rows:                           // the inner query runs only as far as rows are asked for
        if len(out) >= limit:
            return out
        if r.amount < 5000:
            append(out, {key: r.key, value: r.amount * 3})
    return out
// 1.5x when everything is read (100,000 rows), 10 ns instead of 0.4 ms with limit 10
// a result that is read several times should be stored once
```

## sqlite-025 — Build a transient index when it beats repeated scans

### Generic form
Before:
```text
function join(outer, inner, emit):
    for o in outer:
        for r in inner:                   // the whole table for each outer row
            if r.key == o.key: emit(o, r)
```
After:
```text
function join(outer, inner, emit):
    index = sorted_by_key(inner)          // stable; built only for this statement
    for o in outer:
        i = first_not_less(index, o.key)
        while i < len(index) and index[i].key == o.key:
            emit(o, index[i]); i += 1
// 1,000 inner rows: 4.7-10x for 1,000 outer rows, 0.67-1.4x for 64, 0.05-0.09x for 4
// decide by estimate: about outer * inner against inner * log2(inner); slow scans move the limit down
```

## sqlite-026 — Drive choices with measured statistics and a calibrated cost model

### Generic form
Before:
```text
function find_rows(t, low, high):
    return by_index(t, low, high)        // or by a fixed guess such as "a range gives 5%"
```
After:
```text
function build_stats(t):                 // now and then: 101 values at equal distances
    sorted = sort_copy(sample(t))
    t.marks = []
    for i in 0..=100:
        append(t.marks, sorted[floor(i * (len(sorted) - 1) / 100)])
function find_rows(t, low, high):        // rows with low <= value < high
    n = 0
    for m in t.marks:                    // binary search if there are many
        if low <= m and m < high:
            n += 1
    if n / 101 * COST_INDEX_ROW < COST_SCAN_ROW:      // both measured on this machine, with the
        return by_index(t, low, high)                 // way from the index to the row included
    return by_scan(t, low, high)
// counted, 4000 random ranges: 0 times the wrong choice by more than 10%; timed, 400,000 rows:
// index 40-800x faster for 0.1-2% of the rows, 6x for 50%, scan 1.1x faster for 95%
// a limit that was guessed (5% instead of 80%) lost 6-10x between them
```

## sqlite-027 — Do cost arithmetic in small log-scale integers

### Generic form
Before:
```text
cost = outer_rows * inner_cost + outer_cost            // floating point
if cost < best: best = cost
```
After:
```text
// every value stands for 10 * log2(x) in 16 bits: 1 is 0, 2 is 10, 1000 is 99
DELTA = [10, 10, 9, 9, 8, 8, 7, 7, 7, 6, 6, 6, 5, 5, 5, 4, 4, 4, 4, 3, 3, 3, 3, 3, 3, 2, 2, 2, 2, 2, 2, 2]
function log_add(a, b):                                // log of the sum
    h = max(a, b); d = h - min(a, b)
    if d > 49: return h
    if d > 31: return h + 1
    return h + DELTA[d]
function plan_cost(outer_rows, inner_cost, outer_cost):
    return log_add(outer_rows + inner_cost, outer_cost)      // a product is a sum
// 0.43x against doubles: the gain is 2 bytes per estimate, no overflow, the same plan on every machine
// steps of 7%: closer costs compare as equal, so fix the order of ties
```

## sqlite-028 — Bound the planner's own work: fast paths, beam search and budgets

### Generic form
Before:
```text
function order_joins(t):                 // one plan, always extended by the cheapest table
    return beam(t, 1)
```
After:
```text
function beam(t, width):                 // width: 1 for 1 table, 5 for 2, 8 to 18 for more
    plans = []
    for i in 0..t.n:
        append(plans, {set: 1 << i, rows: t.rows[i], cost: 0})
    for round in 1..t.n:
        next = map()                     // the best plan for each set of tables
        for p in plans:
            for i in 0..t.n:
                b = 1 << i
                if (p.set & b) == 0 and connected(t, p.set, b):
                    q = join(t, p, {set: b, rows: t.rows[i], cost: 0})
                    if next[q.set] == none or q.cost < next[q.set].cost:
                        next[q.set] = q
        plans = cheapest(next, width)
    return plans[0]
// counted, 8 tables, random sizes: cost compared with the best order (duckdb-028): 1 plan at each
// step 1.4x, 8 plans 1.0x, for 28 and 118 joins tried instead of 214
// only plans that add one table at a time: a join of two joins is never found
```

## sqlite-029 — Rewrite to a cheaper equivalent shape

### Generic form
Before:
```text
function above_average(orders):
    out = []
    for o in orders:                     // the inner query runs for each row
        sum = 0
        n = 0
        for x in orders:
            if x.customer == o.customer:
                sum += x.amount
                n += 1
        if o.amount * n > sum:
            append(out, o)
    return out
```
After:
```text
function above_average(orders):          // the same question as a join with one row per customer
    sum = {}
    n = {}
    for x in orders:
        sum[x.customer] = (sum[x.customer] or 0) + x.amount
        n[x.customer] = (n[x.customer] or 0) + 1
    out = []
    for o in orders:
        if o.amount * n[o.customer] > sum[o.customer]:
            append(out, o)
    return out
// timed, 40 outer rows, 400,000 rows inside: 20-30x faster than an inner query that scans; the gain
// grows with the number of outer rows
// with few outer rows and an index on the customer the inner query for each row was 16x faster
```

## sqlite-030 — Use declared constraints to delete runtime work

### Generic form
Before:
```text
function compile_distinct(q):
    emit("open set")
    emit("skip row if in set")           // for each row, also if q.column can have no value twice
    emit("output row")
```
After:
```text
function compile_distinct(q):
    if q.column.unique and q.column.not_null and q.tables == 1:     // from the schema; a join could
        emit("output row")                                          // repeat rows
        return
    emit("open set")
    emit("skip row if in set")
    emit("output row")
// timed, 400,000 different numbers: 28x faster without the set
// compile again when the constraint is dropped
```

## sqlite-031 — Stop as soon as the answer is fixed

### Generic form
Before:
```text
function join3(a, b, c, emit):
    for x in a:
        for y in b:
            if matches(x, y):
                for z in c:                  // c is empty: all the work above is in vain
                    if matches(y, z):
                        emit(x, y, z)
```
After:
```text
function join3(a, b, c, emit):
    if len(b) == 0 or len(c) == 0:           // an inner join with an empty side is empty
        return
    for x in a:
        for y in b:
            if matches(x, y):
                for z in c:
                    if matches(y, z):
                        emit(x, y, z)
// 62 us become 1-2 ns for 2,000 x 50 x 0 rows; two tests when no side is empty
// a left join must still emit its left rows
```

## sqlite-032 — Evaluate cheap and selective work first; verify expensive terms on survivors

### Generic form
Before:
```text
for row in rows:
    if expensive(row) and cheap(row): emit(row)
```
After:
```text
for row in rows:
    if not cheap(row): continue          // rejects most rows first
    if expensive(row): emit(row)
// legal only without side effects; no gain when cheap(row) is nearly always true
```

## sqlite-033 — Put a Bloom filter in front of expensive probes, but only where it can pay

### Generic form
Before:
```text
for key in probes:
    row = tree.find(key)                 // most probes find nothing
```
After:
```text
// while building the tree, set 2 hashed bits per key; about 10 bits per key
for key in probes:
    if bits[h1(key)] == 0 or bits[h2(key)] == 0: continue
    row = tree.find(key)
// about 7% slower when every probe finds a row
```

## sqlite-034 — Seek over runs of uninteresting rows instead of stepping through them

### Generic form
Before:
```text
for i in 0..n:                           // sorted keys
    if key[i] != last: emit(key[i]);  last = key[i]
```
After:
```text
i = 0
while i < n:
    emit(key[i])
    i = first position after i with key > key[i]     // binary or tree search
// needs long runs: in memory it lost at 64 rows per value and won at 4096
```

## sqlite-035 — Answer OR with a union of index lookups

### Generic form
Before:
```text
function count_either(rows, by_key, by_amount, limit, amount):
    n = 0
    for r in rows:                           // two columns: no single index helps
        if r.key < limit or r.amount == amount:
            n += 1
    return n
```
After:
```text
function count_either(rows, by_key, by_amount, limit, amount):
    seen = array(len(rows), false)           // one bit per row
    n = 0
    for id in ids_below(by_key, limit):      // an index lookup per term
        if not seen[id]:
            seen[id] = true
            n += 1
    for id in ids_equal(by_amount, amount):
        if not seen[id]:                     // both terms can be true for one row
            seen[id] = true
            n += 1
    return n
// 290-305x when 0.1% of 100,000 rows match; still 7-10x at 50% if only counting
// if the rows themselves are fetched by id, a full scan wins for large shares
```

## sqlite-037 — Do modifications in one pass and never repeat a seek

### Generic form
Before:
```text
function delete_where(t, test):
    ids = []
    for id in t.rows:
        if test(t.rows[id]):
            append(ids, id)
    for id in ids:
        seek(t, id)                      // finds each row a second time
        delete_here(t)
```
After:
```text
function delete_where(t, test, simple):  // simple: no trigger, and test does not read t elsewhere
    if not simple:
        delete_in_two_passes(t, test)
        return
    c = first(t)
    while c != none:
        n = next(t, c)                   // before c is gone
        if test(t.rows[c]):
            delete_at(t, c)
        c = n
// counted, 1 row in 3 deleted: no second search instead of 3,349 for 10,000 rows
// an UPDATE that moves rows forward in the index it walks along would meet them again: two passes
```

## sqlite-038 — Specialize plans on bound values, and re-plan only when the value class changes

### Generic form
Before:
```text
function execute(s, values):
    if s.plan == none:
        s.plan = make_plan(s.query, none)          // must suit any value
    return run(s.plan, values)
```
After:
```text
function execute(s, values):
    if s.plan != none and class_of(s, values) != s.class:
        s.plan = none                    // the other kind of value wants another plan
    if s.plan == none:
        s.class = class_of(s, values)
        s.plan = make_plan(s.query, values)
    return run(s.plan, values)
function class_of(s, values):            // cheap: only the values that the plan depends on
    c = ""
    for i in s.query.sensitive:          // for example the end of a range
        c = c + (values[i] < s.query.middle[i]) + ","
    return c
// counted, 1,000 runs, 2% of them with a wide range: 40 instead of 1 plans made, 32x fewer rows
// touched; timed: a range of 0.1-2% of the rows 40-800x faster by the index
```

## sqlite-039 — Build persistent access paths for the query shapes you expect

### Generic form
Before:
```text
function documents_with_prefix(terms, prefixes, p):  // terms: sorted {word, documents}
    list = []
    i = lower_bound(terms, p)
    while i < len(terms) and starts_with(terms[i].word, p):
        extend(list, terms[i].documents)     // a list per matching word, to be merged
        i += 1
    return sorted_unique(list)
```
After:
```text
function build_prefixes(terms, length):      // for the prefix length that is queried
    lists = {}
    for t in terms:
        if len(t.word) >= length:
            k = t.word[0..length]
            if not has(lists, k):
                lists[k] = []
            extend(lists[k], t.documents)
    for k in keys_of(lists):
        lists[k] = sorted_unique(lists[k])
    return lists
function documents_with_prefix(terms, prefixes, p):  // len(p) == length
    if not has(prefixes, p):
        return []
    return prefixes[p]                       // one lookup
// 174-179x for a prefix shared by 1,000 words of 20 documents each
// a second copy of the lists to store and to update: build only the lengths that are used
```

## sqlite-040 — Create expensive resources on first real use

### Generic form
Before:
```text
buffer = allocate(BLOCK);  used = 0        # always, up to megabytes
for each c in chunks:
  if used == 0 and size(c) == BLOCK: emit(c)
  else: used = gather(buffer, used, c)
```
After:
```text
buffer = NONE;  used = 0
for each c in chunks:
  if used == 0 and size(c) == BLOCK: emit(c)
  else:
    if buffer == NONE: buffer = allocate(BLOCK)    # first partial piece
    used = gather(buffer, used, c)
```

## sqlite-041 — Defer the expensive fetch until a row survives filtering

### Generic form
Before:
```text
function scan(table, index, limit):          // index: (key, row id); rows of 256 bytes
    out = []
    for (key, id) in index:
        row = copy(table[id])
        if key < limit: out.append(row)
    return out
```
After:
```text
function scan(table, index, limit):
    out = []
    for (key, id) in index:
        if key < limit: out.append(copy(table[id]))        // id is kept, the row is fetched last
    return out
// rows in random order: 32x when 1% survive (7x with AVX-512 copies), 1.7-1.9x at 50%, a tie at 100%
```

## sqlite-042 — Answer from metadata without loading the payload

### Generic form
Before:
```text
function length_of(record):                  // 4-byte length, then the bytes
    value = copy(record.bytes[4 .. 4 + read_u32(record.bytes, 0)])
    return len(value)
```
After:
```text
function length_of(record):
    return read_u32(record.bytes, 0)
// 100x for values of about 16 bytes, 180x for about 1,000
// valid only if the header states the length in the unit the caller asked for (bytes, not characters)
```

## sqlite-043 — Skip derived-state maintenance when the inputs did not change

### Generic form
Before:
```text
function update_row(t, id, row):
    old = t.rows[id]
    t.index.remove((old.key, id))
    t.rows[id] = row
    t.index.insert((row.key, id))
```
After:
```text
function update_row(t, id, row):
    old = t.rows[id]
    t.rows[id] = row
    if row.key != old.key:
        t.index.remove((old.key, id))
        t.index.insert((row.key, id))
// ordered index over 4,096 rows: 74-107x when keys never change, 9-10x when 10% of the updates change one
// a tie when all do; an index over an expression must compare every column it reads
```

## sqlite-044 — Don't produce what nobody consumes

### Generic form
Before:
```text
for item in items:
  result = process(item)
  save_history(item, result)       // for later items
  backup_unfiltered(item)          // for other threads
```
After:
```text
for item in items:
  result = process(item)
  if item.may_be_referenced:
    save_history(item, result)
  if worker_count > 1:
    backup_unfiltered(item)
// later stages see the same data in every case they look
```

### curl 4b02b84897 2015-03-23 · `lib/http2.c` · `Curl_http2_request_upgrade`
Signal: protocol state is allocated and initialized when an upgrade is merely offered in a request, rather than when the switch actually happens, so the work (and memory) is wasted whenever the peer declines.
Source: https://github.com/curl/curl/commit/4b02b84897 (curl)
Before:
```c
CURLcode Curl_http2_request_upgrade(Curl_send_buffer *req,
                                    struct connectdata *conn)
{
  result = Curl_http2_init(conn);
  if(result)
    return result;

  /* build base64 settings for the Upgrade: header */
  /* ... */
}

CURLcode Curl_http2_setup(struct connectdata *conn)
{
  struct http_conn *httpc = &conn->proto.httpc;
  conn->handler = &Curl_handler_http2;

  infof(conn->data, "Using HTTP2\n");
  /* ... */
}
```
After:
```c
CURLcode Curl_http2_request_upgrade(Curl_send_buffer *req,
                                    struct connectdata *conn)
{
  /* build base64 settings for the Upgrade: header */
  /* ... */
}

CURLcode Curl_http2_setup(struct connectdata *conn)
{
  CURLcode result;
  struct http_conn *httpc = &conn->proto.httpc;
  conn->handler = &Curl_handler_http2;

  result = Curl_http2_init(conn);
  if(result)
    return result;

  infof(conn->data, "Using HTTP2\n");
  /* ... */
}
```

## sqlite-045 — Don't encode what you are about to decode

### Generic form
Before:
```text
function pass_row(row, callee):
    record = encode(row)                     // variable-length integers
    callee.receive(record)
function receive(c, record): c.process(decode(record))
```
After:
```text
function pass_row(row, callee): callee.receive(row)        // borrowed until receive returns
function receive(c, row): c.process(row)
// 18-21x with 4 integer columns, 42-72x with 32, when processing is one pass over the values
// a callee that keeps the row must copy it
```

## sqlite-046 — Defer work until it is certainly needed, and skip work a later step redoes

### Generic form
Before:
```text
function select_rows(rows, limit):
    out = []
    for r in rows:
        d = decode(r.payload)                // costly, for every row
        if r.kind < limit:
            append(out, d)
    return out
```
After:
```text
function select_rows(rows, limit):
    out = []
    for r in rows:
        if r.kind < limit:                   // the cheap test first
            append(out, decode(r.payload))
    return out
// 10x when the test keeps 5% of the rows and decoding costs 12 ns; nothing when it keeps all
// decode must have no effect that others rely on, such as reporting damaged rows
```

## sqlite-047 — Validate once, at the boundary or on the slow path

### Generic form
Before:
```text
function read_u16(page, offset):
    if page.header is invalid: fail          // cannot change between the calls
    return page.data[offset], page.data[offset + 1] as u16

for o in offsets: sum += read_u16(page, o)
```
After:
```text
if page.header is invalid: fail              // once, at the boundary
for o in offsets: sum += read_u16_unchecked(page, o)
// 1.2-1.4x for 4,096 reads
// checks that depend on the offset stay in the loop; with no offsets at all the check now still runs
```

## sqlite-048 — Write immutable batches and merge them, instead of updating large structures in place

### Generic form
Before:
```text
function insert(sorted_list, x):
    i = first_not_less(sorted_list, x)
    insert_at(sorted_list, i, x)          // moves everything behind it
```
After:
```text
function insert(store, x):                // store.fresh: unsorted list, store.segments: sorted lists
    append(store.fresh, x)
    if len(store.fresh) == 64: flush(store)
function flush(store):
    s = sorted(store.fresh); store.fresh = []
    segs = store.segments
    while len(segs) > 0 and len(segs[len(segs) - 1]) <= len(s):
        s = merge(pop_last(segs), s)      // equal sizes merge, like the carry of a binary counter
    append(segs, s)
// building one list of 100: 4.1x; 3,000: 11-12x; 30,000: 21-22x
// until all is merged, a lookup has to search each segment (about log2(n / 64)) and fresh
```

## sqlite-049 — Split big maintenance jobs into bounded, resumable steps

### Generic form
Before:
```text
function allocate(size):
    used += size
    if used > limit: collect_everything()     // long pause
    return new_block(size)
```
After:
```text
function allocate(size):
    used += size
    if used > threshold: maintenance_step()
    return new_block(size)

function maintenance_step():
    budget = STEP_COST
    while budget > 0:
        budget -= run_one_unit(state)   // returns its cost
        if state is FINISHED: threshold = next_cycle_start(); return
    threshold = used + STEP_SIZE
```

## sqlite-050 — Maintain aggregates and membership incrementally instead of scanning

### Generic form
Before:
```text
function set(s, i, v): s.items[i] = v
function total(s):
    sum = 0
    for x in s.items: sum += x
    return sum
```
After:
```text
function set(s, i, v):                       // s.sum starts as the sum of the items
    s.sum += v - s.items[i]
    s.items[i] = v
function total(s): return s.sum
// 1,024 items: 34-74x with one write per query, only 1.1-1.2x with 1,024 writes per query
// with far more writes than that the scan is cheaper; floating-point sums drift, integer sums do not
```

## sqlite-051 — Check rare conditions periodically, not on every step

### Generic form
Before:
```text
for each instruction in program:
    if stop_flag is set: return        // polled on every instruction
    execute(instruction)
```
After:
```text
for each instruction in program:
    execute(instruction)               // no poll in straight-line code
    // inside backward jumps only:
    //     if stop_flag is set: return
    //     pc = target
// every long run passes a backward jump, so the flag is still seen soon
```

## sqlite-052 — Reset many flags in O(1) with a generation counter

### Generic form
Before:
```text
reset():
  for each entry in table:
    entry.valid = false
lookup(key):
  e = table[key]
  if not e.valid: e = compute(key); e.valid = true
```
After:
```text
reset():
  generation += 1
  if generation == 0:          # wrapped: do the rare real clear
    zero(table); generation = 1
lookup(key):
  e = table[key]
  if e.generation != generation:
    e = compute(key); e.generation = generation
```

## sqlite-053 — Generate in blocks and serve from a buffer

### Generic form
Before:
```text
next(): 
    state = permute(state)
    return first word of state
```
After:
```text
next():
    if pos == BUFFER_WORDS:          # rare
        state = permute(state)
        pos = RESERVED_WORDS         # inner part is never handed out
    word = state[pos];  pos += 1
    return word
# a different, equally valid sequence: all words of a round are used
```

## sqlite-054 — Shrink hot structs: group fields by size and put hot fields first

### Generic form
Before:
```text
struct Object:          // 32 bytes on a 64-bit machine
    flag: 8-bit         // 7 bytes of padding
    next: 64-bit
    kind: 8-bit         // 7 bytes of padding
    data: 64-bit
```
After:
```text
struct Object:          // 24 bytes
    next: 64-bit
    data: 64-bit
    flag: 8-bit
    kind: 8-bit         // 6 bytes left for later fields
```

## sqlite-055 — Overlap mutually exclusive fields and move rare fields to side objects

### Generic form
Before:
```text
struct Decoder:
    HeaderScratch header       // used only while a header is parsed
    BodyTables    body         // used only between two headers
```
After:
```text
struct Decoder:
    union:                     // the state machine never needs both at once
        HeaderScratch header
        BodyTables    body     // must be rebuilt after each header
```

## sqlite-056 — Pack booleans into a flag word and size each field to its range

### Generic form
Before:
```text
function is_special(e):                      // one byte per flag
    return e.is_view or e.is_temp or e.has_trigger or e.is_virtual or e.is_shadow
```
After:
```text
VIEW = 1
TEMP = 2
TRIGGER = 4
VIRTUAL = 8
SHADOW = 16
SPECIAL = 31                                 // the five bits together
function is_special(e):                      // one 16-bit word holds up to 16 flags
    return (e.flags & SPECIAL) != 0
// 2.3x (baseline) to 9.7x (native vectors) for 4,096 objects and five flags
// one flag alone: 0.8-1.8x. Threads that write different flags lose updates: they share the word
```

## sqlite-057 — Encode each stored value in the fewest bytes, and omit what can be inferred

### Generic form
Before:
```text
function put_value(out, v):
    append(out, 8)
    put_bytes(out, v, 8)
```
After:
```text
function put_value(types, out, v):       // integers of up to 48 bits with sign; big end first
    if v == 0 or v == 1:
        append(types, 8 + v)             // the value is in its type, no bytes at all
        return
    for n in 1..=6:
        limit = 2 ** (8 * n - 1)
        if n != 5 and -limit <= v and v < limit:
            append(types, SIZE_CODE[n])  // 1, 2, 3, 4, 6 bytes -> 1, 2, 3, 4, 5
            put_bytes(out, v, n)
            return
function get_value(type, in_bytes, at):
    if type >= 8:
        return type - 8
    return get_signed(in_bytes, at, CODE_SIZE[type])
// counted, mostly small numbers: 2.8 instead of 9 bytes for each value with its type
```

## sqlite-058 — Use a flat, directly searchable representation instead of a pointer structure

### Generic form
Before:
```text
function open_page(bytes):                   // bytes[0] = n, then n sorted cell offsets, then cells
    cells = []
    for i in 0..bytes[0]:
        append(cells, new_object(parse_cell(bytes, bytes[1 + i])))
    return cells
function find(cells, key):
    i = lower_bound(cells, key)
    if i < len(cells) and cells[i].key == key:
        return cells[i].value
    return none
```
After:
```text
function open_page(bytes):
    return bytes                             // nothing to build
function find(bytes, key):                   // cell at offset p: key, value
    lo = 0
    hi = bytes[0]
    while lo < hi:
        mid = floor((lo + hi) / 2)
        if bytes[bytes[1 + mid]] < key:
            lo = mid + 1
        else:
            hi = mid
    if lo < bytes[0] and bytes[bytes[1 + lo]] == key:
        return bytes[bytes[1 + lo] + 1]
    return none
// 800x for one lookup in a page of 200 cells, still 2.2x after 1,000 lookups
// check offsets from outside before following them
```

## sqlite-059 — Choose array-of-structs or struct-of-arrays by access pattern

### Generic form
Before:
```text
records = array of {a, b, ...other fields}
for i in 0..n:
    sum += records[i].a        // loads the whole record for one field
```
After:
```text
a = array of a;  b = array of b
for i in 0..n:
    sum += a[i]                // every loaded byte is used
// keep the record form when the fields are always read together
```

## sqlite-060 — Derive redundant state instead of storing it

### Generic form
Before:
```text
function push(list, x):                      // {data, n, capacity, bytes}, all kept in step
    if list.n == list.capacity:
        list.capacity = max(1, list.capacity * 2)
        list.data = resized(list.data, list.capacity)
    list.data[list.n] = x
    list.n += 1
    list.bytes = list.n * ITEM_SIZE
```
After:
```text
function push(list, x):                      // {data, n}
    if (list.n & (list.n - 1)) == 0:         // 0 or a power of two: exactly then it is full
        list.data = resized(list.data, max(1, list.n * 2))
    list.data[list.n] = x
    list.n += 1
// two fields less per list; 1.0-1.2x per push
// removing items breaks the rule: a list that shrank to a power of two is reallocated at the next push
```

## sqlite-061 — Use one bit per item when only membership matters

### Generic form
Before:
```text
function first_visit(seen, i):       // seen: one 32-bit counter per item
    if seen[i] != 0: return false
    seen[i] = 1
    return true
```
After:
```text
function first_visit(seen, i):       // seen: one bit per item
    bit = 1 << (i & 63)
    if (seen[i >> 6] & bit) != 0: return false
    seen[i >> 6] = seen[i >> 6] | bit
    return true
// 16 million items in random order: 1.7-2x over 32-bit entries, 1.0-1.3x over bytes, at 1/32 and 1/8 of the memory
// loses with 4,096 items, where everything fits in the first cache level: 0.6-0.8x
```

## sqlite-062 — Store small values inline instead of in a side allocation

### Generic form
Before:
```text
function make_literal(text):
    return {kind: "text", text: copy_string(text)}   // an allocation per literal
function value_of(node):
    return parse_integer(node.text)          // parsed again at every use
```
After:
```text
function make_literal(text):
    if fits_int32(text):
        return {kind: "int", value: parse_integer(text)}     // stored in the node itself
    return {kind: "text", text: copy_string(text)}
function value_of(node):
    if node.kind == "int":
        return node.value
    return parse_integer(node.text)
// 8x for literals that are built once and read three times
```

## sqlite-064 — Use alignment padding as scratch space

### Generic form
Before:
```text
function make_record(values, out):
    n = 0
    for v in values:
        n += 1 + size_of_type(type_of(v.value))
    reserve(out, n)
    for v in values:
        append(out, type_of(v.value))        // the same classification again
    for v in values:
        append_bytes(out, v.value, size_of_type(type_of(v.value)))
```
After:
```text
function make_record(values, out):           // v.scratch: 4 bytes that were alignment padding
    n = 0
    for v in values:
        v.scratch = type_of(v.value)
        n += 1 + size_of_type(v.scratch)
    reserve(out, n)
    for v in values:
        append(out, v.scratch)
    for v in values:
        append_bytes(out, v.value, size_of_type(v.scratch))
// 1.4x for a record of 16 integers
// assert the size of the value struct, or a reordering makes the field cost memory
```

## sqlite-065 — Serve small, short-lived objects from a per-owner slab with a free list

### Generic form
Before:
```text
function acquire(size): return allocate(size)
function release(p): free(p)
```
After:
```text
function make_slab(slab, count):     // SLOT bytes each, in one block of count * SLOT bytes
    slab.base = allocate(count * SLOT)
    slab.end = slab.base + count * SLOT
    slab.free = 0                    // 0: no free slot
    for i in 0..count: release(slab, slab.base + i * SLOT)
function acquire(slab, size):
    if size > SLOT or slab.free == 0: return allocate(size)      // the general allocator
    p = slab.free
    slab.free = load(p)              // the free slot stores the address of the next one
    return p
function release(slab, p):
    if p < slab.base or p >= slab.end: free(p)
    else:
        store(p, slab.free)
        slab.free = p
// 12-13x while requests fit; 1.1-1.3x with 2,000 live objects on 512 slots
// single-threaded: give each thread or connection its own slab
```

## sqlite-066 — Tune slab geometry to the request histogram and encode the size class in the address

### Generic form
Before:
```text
function free(c, p):
    for r in c.pieces:                   // or a header in front of each piece
        if r == p:
            append(c.spare, p)
            return
    system_free(p)
```
After:
```text
function setup(c, base):                 // 1,200-byte pieces first, 128-byte pieces behind them
    c.start = base
    c.middle = base + LARGE_COUNT * 1200
    c.end = c.middle + SMALL_COUNT * 128
function allocate(c, n):
    if n <= 128 and len(c.small) > 0:
        return pop(c.small)
    if n <= 1200 and len(c.large) > 0:
        return pop(c.large)
    return system_allocate(n)
function free(c, p):                     // switched off: start, middle and end are 0
    if p < c.end and p >= c.start:
        if p >= c.middle:
            append(c.small, p)
        else:
            append(c.large, p)
        return
    system_free(p)
// counted, 30 pieces: 2 to 3 compares for each free instead of up to 30, no header
```

## sqlite-067 — Keep a buffer when its contents change, and check capacity before resizing

### Generic form
Before:
```text
assign(v, src, n):
    free(v.data)
    v.data = alloc(n)
    copy(v.data, src, n)
    v.length = n
```
After:
```text
assign(v, src, n):
    if n > v.capacity:
        free(v.data)                     # old contents are not needed
        v.data = alloc(n)
        v.capacity = usable_size(v.data)
    copy(v.data, src, n)
    v.length = n
# on reset: v.length = 0; free only if v.capacity > KEEP_LIMIT
```

## sqlite-068 — Grow transient buffers geometrically; size long-lived ones exactly

### Generic form
Before:
```text
function append(s, x):
    if s.len == s.cap: resize(s, s.cap + 64)   // a fixed step: total copying is quadratic
    s.data[s.len] = x
    s.len += 1
```
After:
```text
function append(s, x):
    if s.len == s.cap: resize(s, max(64, s.cap * 2))
    s.data[s.len] = x
    s.len += 1
function finish(s): resize(s, s.len)           // exact size if it will live long
// 3.5-7.2x
// up to half the space is unused until finish, and the copy needs both buffers at once
```

## sqlite-069 — Make one allocation for an object and its variable-size parts

### Generic form
Before:
```text
for k in 0..count
    array[k] = aligned_alloc(64, size[k])
```
After:
```text
total = 0
for k in 0..count
    offset[k] = total
    total += round_up(size[k], 64)
base = aligned_alloc(huge_page_size if total is large else 64, total)
advise_huge_pages(base, total)              // optional hint
for k in 0..count: array[k] = base + offset[k]
```

### Opus 02a3527a 2010-08-27 · `libcelt/celt.c` · `celt_decoder_create`
Signal: A constructor that mallocs a struct and then mallocs several member buffers whose sizes depend only on construction parameters, with a destructor that frees each of them.
Source: https://github.com/xiph/opus/commit/02a3527a (BSD-3-Clause)
Before:
```c
struct CELTDecoder {
   /* ... */
   celt_sig *_decode_mem;
   celt_word16 *oldBandE;
   celt_word16 *lpc;
};
st = celt_alloc(sizeof(CELTDecoder));
st->_decode_mem = (celt_sig*)celt_alloc((DECODE_BUFFER_SIZE+st->overlap)*C*sizeof(celt_sig));
st->oldBandE = (celt_word16*)celt_alloc(C*mode->nbEBands*sizeof(celt_word16));
st->lpc = (celt_word16*)celt_alloc(C*LPC_ORDER*sizeof(celt_word16));
/* destroy: */
celt_free(st->_decode_mem);
celt_free(st->oldBandE);
celt_free(st->lpc);
celt_free(st);
```
After:
```c
struct CELTDecoder {
   /* ... */
   celt_sig _decode_mem[1];
};
int celt_decoder_get_size(const CELTMode *mode, int channels)
{
   return sizeof(struct CELTDecoder)
        + (channels*(DECODE_BUFFER_SIZE+mode->overlap)-1)*sizeof(celt_sig)
        + channels*LPC_ORDER*sizeof(celt_word16)
        + channels*mode->nbEBands*sizeof(celt_word16);
}
st = celt_alloc(celt_decoder_get_size(mode, channels));
/* in decode: */
lpc = (celt_word16*)(st->_decode_mem+(DECODE_BUFFER_SIZE+st->overlap)*C);
oldBandE = lpc+C*LPC_ORDER;
/* destroy: */
celt_free(st);
```

### Opus bcdfe634 2010-08-31 · `src/hybrid_encoder.c` · `hybrid_encoder_create`
Signal: A wrapper constructor that callocs itself and then separately mallocs or creates each owned sub-component, with matching individual frees in the destructor.
Source: https://github.com/xiph/opus/commit/bcdfe634 (BSD-3-Clause)
Before:
```c
st = calloc(sizeof(HybridEncoder), 1);
ret = SKP_Silk_SDK_Get_Encoder_Size(&encSizeBytes);
st->silk_enc = malloc(encSizeBytes);
/* ... */
st->celt_mode = celt_mode_create(Fs, Fs/50, NULL);
st->celt_enc = celt_encoder_create(st->celt_mode, 1, NULL);
/* destroy: */
free(st->silk_enc);
celt_encoder_destroy(st->celt_enc);
celt_mode_destroy(st->celt_mode);
free(st);
```
After:
```c
celtMode = celt_mode_create(Fs, Fs/50, NULL);
ret = SKP_Silk_SDK_Get_Encoder_Size(&silkEncSizeBytes);
celtEncSizeBytes = celt_encoder_get_size(celtMode, 1);
raw_state = calloc(sizeof(HybridEncoder)+silkEncSizeBytes+celtEncSizeBytes, 1);
st = (HybridEncoder*)raw_state;
st->silk_enc = (void*)(raw_state+sizeof(HybridEncoder));
st->celt_enc = (CELTEncoder*)(raw_state+sizeof(HybridEncoder)+silkEncSizeBytes);
/* ... */
st->celt_enc = celt_encoder_init(st->celt_enc, st->celt_mode, 1, NULL);
/* destroy: */
celt_mode_destroy(st->celt_mode);
free(st);
```

## sqlite-070 — Zero and write only the memory that will be read before it is written

### Generic form
Before:
```text
// struct Cursor {page, key, count, flags, byte scratch[2048]}
function init(c, page):
    fill(c, 0)                               // 2,072 bytes
    c.page = page
```
After:
```text
// the fields that need a value stand first; scratch is always written before it is read
function init(c, page):
    c.page = page
    c.key = 0; c.count = 0; c.flags = 0      // 24 bytes
// 14x
// clear the rest too before the struct leaves the process: it still holds old data
```

### Opus 4a4a5464 2011-08-29 · `libcelt/os_support.h` · `celt_alloc`
Signal: A generic allocation wrapper that always calls calloc even though its callers initialise the memory themselves.
Source: https://github.com/xiph/opus/commit/4a4a5464 (BSD-3-Clause)
Before:
```c
static inline void *celt_alloc (size_t size)
{
   return calloc(size,1);
}
static inline void *celt_alloc_scratch (size_t size)
{
   /* Scratch space doesn't need to be cleared */
   return calloc(size,1);
}
```
After:
```c
static inline void *celt_alloc (size_t size)
{
   return malloc(size);
}
static inline void *celt_alloc_scratch (size_t size)
{
   /* Scratch space doesn't need to be cleared */
   return malloc(size);
}
```

## sqlite-071 — Move, share or reference data instead of copying it

### Generic form
Before:
```text
copy(history, work[tail], overlap)           # every frame
copy(prev_bands, cur_bands)
filter_input = allocate_frame(); copy(filter_input, decoded_frame)
tmp = complex_multiply(a, b); out[i] = tmp.re; out[j] = tmp.im
```
After:
```text
work buffer holds [overlap | new]; next frame reads overlap from the tail in place
cur, prev = prev, cur                        # swap indices
filter_input = new_reference(decoded_frame)  # refcount, release callback
complex_multiply_into(out[i], out[j], a, b)
```

## sqlite-072 — Pass values in the form the consumer needs and write results straight into their destination

### Generic form
Before:
```text
function next_id(value): return to_string(value)
function store(slot, text): slot.value = parse_integer(text) + 1
store(slot, next_id(value))
```
After:
```text
function store(slot, value): slot.value = value + 1     // the number itself, into its final place
store(slot, value)
// 44-47x for a 6-digit number: formatting, allocating and parsing are gone
```

## sqlite-073 — Size allocations from actual need, and use all of what the allocator returns

### Generic form
Before:
```text
function balance(pages):
    cells = array(MAX_CELLS * len(pages))    // the theoretical maximum
    n = 0
    for p in pages:
        for c in p.cells:
            cells[n] = c
            n += 1
    return cells[0..n]
```
After:
```text
function balance(pages):
    total = 0
    for p in pages:
        total += len(p.cells)                // known already, one addition per page
    cells = array(total)
    n = 0
    for p in pages:
        for c in p.cells:
            cells[n] = c
            n += 1
    return cells
// 45x for 200 cells against a maximum of 65,536; 8x for 4,000
```

### Opus b76888dc 2014-01-07 · `src/opus_decoder.c` · `opus_decode_float`
Signal: a wrapper that allocates a temporary buffer sized from the caller-supplied maximum length even though the input determines a much smaller real length.
Source: https://github.com/xiph/opus/commit/b76888dc (BSD-3-Clause)
Before:
```c
if(frame_size<=0)
   return OPUS_BAD_ARG;
ALLOC(out, frame_size*st->channels, opus_int16);
ret = opus_decode_native(st, data, len, out, frame_size, decode_fec, 0, NULL, 0);
```
After:
```c
if(frame_size<=0)
   return OPUS_BAD_ARG;
if (data != NULL && len > 0)
{
   nb_samples = opus_decoder_get_nb_samples(st, data, len);
   if (nb_samples>0)
      frame_size = IMIN(frame_size, nb_samples);
   else
      return OPUS_INVALID_PACKET;
}
ALLOC(out, frame_size*st->channels, opus_int16);
ret = opus_decode_native(st, data, len, out, frame_size, decode_fec, 0, NULL, 0);
```

### Opus 6b9087aa 2013-09-28 · `src/opus_encoder.c` · `opus_encode`
Signal: a conversion loop that copies a full lookahead-sized input into a temporary buffer while the consumer only reads the first frame of it.
Source: https://github.com/xiph/opus/commit/6b9087aa (BSD-3-Clause)
Before:
```c
ALLOC(in, analysis_frame_size*st->channels, float);
for (i=0;i<analysis_frame_size*st->channels;i++)
   in[i] = (1.0f/32768)*pcm[i];
ret = opus_encode_native(st, in, frame_size, data, max_data_bytes, 16, pcm, analysis_frame_size, /* ... */);
```
After:
```c
ALLOC(in, frame_size*st->channels, float);
for (i=0;i<frame_size*st->channels;i++)
   in[i] = (1.0f/32768)*pcm[i];
ret = opus_encode_native(st, in, frame_size, data, max_data_bytes, 16, pcm, analysis_frame_size, /* ... */);
```

## sqlite-075 — Bound stack usage: compute the maximum, move big locals out, iterate instead of recurse

### Generic form
Before:
```text
function count_nodes(e):
    if e == none:
        return 0
    return 1 + count_nodes(e.left) + count_nodes(e.right)    // a OR b OR c ...: 10,000 deep
```
After:
```text
function count_nodes(e):
    n = 0
    while e != none:
        n += 1
        if e.right != none:
            n += count_nodes(e.right)    // only the short side recurses
        e = e.left                       // the parser builds long chains on the left
    return n
// counted, a chain of 200,000 terms: 2 levels of calls; the first version runs out of stack
// a long chain on the right still goes deep: limit the depth in the parser, or keep a list of work
```

## sqlite-076 — Allocate scratch space once per owner, not once per operation

### Generic form
Before:
```text
operation(owner, n):
    scratch = heap_allocate(n)
    use(scratch);  free(scratch)
```
After:
```text
open(owner): owner.scratch = heap_allocate(initial size)
operation(owner, n):
    if n > owner.scratch.capacity: grow(owner.scratch, n)   // rare
    use(owner.scratch)                        // not reentrant per owner
```

## sqlite-078 — Offer a deterministic allocator over a fixed memory region

### Generic form
Before:
```text
function allocate(z, n):
    for k in 0..length(z.free):
        f = z.free[k]
        if f[1] >= n:                    // the time depends on what happened before
            z.free[k] = [f[0] + n, f[1] - n]
            return f[0]
    return none
```
After:
```text
TOP = 16                                 // region of 2^16 bytes; z.list[k]: set of free blocks of 2^k bytes
function allocate(z, n):                 // at most TOP - 4 steps, whatever happened before
    k = max(4, 32 - leading_zeros(n - 1))
    j = k
    while j <= TOP and length(z.list[j]) == 0:
        j += 1
    if j > TOP:
        return none
    a = take_one(z.list[j])
    while j > k:                         // halve it, keep the upper halves
        j -= 1
        add(z.list[j], a + (1 << j))
    z.size[a >> 4] = k
    return a
function release(z, a):
    k = z.size[a >> 4]
    while k < TOP and has(z.list[k], a ^ (1 << k)):    // the other half is free: join them
        remove(z.list[k], a ^ (1 << k))
        a = a & ~(1 << k)
        k += 1
    add(z.list[k], a)
// timed against first fit: 2.6 to 3.7x faster with 100 living blocks, 25 to 41x with 1,000 to 3,000, 119 to 168x with 50,000
// against taking any hole that fits
// took 1.1 to 1.8x the memory that was asked for
```

## sqlite-079 — Allocate uniform nodes in large chunks and free them all at once

### Generic form
Before:
```text
function new_node(set):              // one allocation per node
    p = allocate(NODE)
    set.all.append(p)
    return p
function destroy(set):
    for p in set.all: free(p)
```
After:
```text
PER_CHUNK = 32                       // set starts as {chunks: [], used: PER_CHUNK}
function new_node(set):
    if set.used == PER_CHUNK:
        set.chunks.append(allocate(PER_CHUNK * NODE))
        set.used = 0
    p = set.chunks[len(set.chunks) - 1] + set.used * NODE
    set.used += 1
    return p
function destroy(set):
    for c in set.chunks: free(c)
// 7.4-10x to build and free
// single nodes cannot be returned; a set of one node still takes a whole chunk
```

## sqlite-080 — Cache the decoded form next to the raw data, and decode only as far as needed

### Generic form
Before:
```text
function column(row, c):
    p = 0
    at = 0
    for i in 0..=c:                          // from the start of the header for each column
        [n, p] = read_varint(row.header, p)
        if i == c: return row.body[at..at + n]
        at += n
```
After:
```text
// cursor = {known: 0, p: 0, at: [0]}; do this again whenever the cursor moves or the row changes
function column(row, c):
    while cursor.known <= c:                 // only as far as somebody asked
        [n, cursor.p] = read_varint(row.header, cursor.p)
        cursor.at.append(cursor.at[cursor.known] + n)
        cursor.known += 1
    return row.body[cursor.at[c]..cursor.at[c + 1]]
// columns 4 to 15 of each row: 3.6-5.7x, two columns: 1.6x; one column per row gains nothing
```

## sqlite-082 — Compute an expensive per-item value on first use and cache it behind a sentinel

### Generic form
Before:
```text
on ask(i):
    return expensive(item[i])
```
After:
```text
cached[0..n] = UNKNOWN               // sentinel, never a legal value
on ask(i):
    if cached[i] == UNKNOWN:
        cached[i] = expensive(item[i])
    return cached[i]
on change(i): cached[i] = UNKNOWN
```

## sqlite-083 — Maintain cheap summary flags so the common "nothing to do" case skips work

### Generic form
Before:
```text
function run_special(items):
    for x in items:
        if x.special: handle(x)
```
After:
```text
function add(s, x):
    s.items.append(x)
    if x.special: s.special_count += 1       // remove subtracts it again
function run_special(s):
    if s.special_count == 0: return
    for x in s.items:
        if x.special: handle(x)
// 256 items: 21-55x when none is special
// no gain (0.6-1.0x) when at least one is: the scan runs as before
```

## sqlite-084 — Keep a small bounded cache of parsed or compiled objects, keyed by input identity

### Generic form
Before:
```text
function parsed(text):
    if last != null and last.text == text: return last.tree
    last = {text: text, tree: parse(text)}   // two inputs in turn miss every time
    return last.tree
```
After:
```text
// recent: at most 4 entries, newest first
function parsed(text):
    i = 0
    while i < len(recent) and not same_buffer(recent[i].text, text): i += 1      // address and length
    if i == len(recent):
        i = 0
        while i < len(recent) and recent[i].text != text: i += 1                 // then the bytes
    if i == len(recent): e = {text: text, tree: parse(text)}
    else: e = recent.splice(i, 1)[0]
    recent.splice(0, 0, e)
    if len(recent) > 4: recent.pop()
    return e.tree
// 3 texts of 200 bytes in turn: 44-46x over parsing, one slot 0.95x; one text only: 160x, one slot 285x
// 8 texts in turn: 0.94x, all miss. An address says nothing once the buffer has been freed or written
```

## sqlite-085 — Cache large reassembled values, with invalidation scoped as narrowly as possible

### Generic form
Before:
```text
function large_value(row, col):
    pages = chain(row, col)
    out = []
    for p in pages: out.extend(p.bytes)      // hundreds of pages, for every read of the column
    return out
```
After:
```text
// kept = {place: null, value: null}, one per cursor
function large_value(row, col):
    place = [row.id, col, row.version]
    if same(kept.place, place): return kept.value        // a counted reference; callers must not write to it
    out = []
    for p in chain(row, col): out.extend(p.bytes)
    if len(out) >= 4096: kept = {place: place, value: out}
    return out
// 4.0x for 4 reads of a 400 KB value from memory, the bound for 4 reads; a value read once gains nothing
// it holds the memory until the cursor moves on, so drop it when the cursor closes
```

## sqlite-086 — Guess with a tiny hint, verify cheaply, fall back to the full search

### Generic form
Before:
```text
for key in keys:
    use(search(index, key))
```
After:
```text
hint[0..16] = empty
for key in keys:
    h = hint[top_4_bits(hash(key))]
    if h.key != key:               // verify every time
        h.key = key; h.value = search(index, key)
    use(h.value)
```

## sqlite-087 — Validate a cache with a cheap version stamp instead of discarding it

### Generic form
Before:
```text
on write(v):
    input = v
on read(i):
    rebuild(table, input)          // O(n) on every read
    return table[i]
```
After:
```text
on write(v):
    input = v; version += 1
on read(i):
    if table_version != version:
        rebuild(table, input); table_version = version
    return table[i]
// unlike a dirty flag, many independent caches can check one counter
```

## sqlite-088 — Invalidate narrowly, and not at all when nothing relevant changed

### Generic form
Before:
```text
function table_changed(t):
    for q in queries: q.plan = null          // every plan is made again
function plan_for(q):
    if q.plan == null: q.plan = make_plan(q)
    return q.plan
```
After:
```text
function table_changed(t):
    version[t] += 1
function plan_for(q):                        // q.seen: version[q.table] when q.plan was made
    if q.plan == null or q.seen != version[q.table]:
        q.plan = make_plan(q)
        q.seen = version[q.table]
    return q.plan
// 4.4x with 200 plans over 20 tables and one change in 50 operations
// a plan that reads several tables must check each of them; one forgotten dependency is a wrong answer
```

## sqlite-089 — Delete caches whose upkeep costs more than recomputation

### Generic form
Before:
```text
ctx.split_flag[x][y] = decode_split()        # frame-sized array
if ctx.split_flag[x][y]: recurse
ctx.default_list = build(); list = copy(ctx.default_list); modify(list)
coeffs = ctx.dedicated_coefficient_buffer
```
After:
```text
split = decode_split()                        # local
if split: recurse
list = build(); modify(list)                  # built directly where used
coeffs = ctx.existing_scratch_buffer          # idle during this stage
```

## sqlite-090 — Make cache eviction aware of write cost and memory pressure

### Generic form
Before:
```text
function take_victim():                      // pages from the oldest to the newest
    p = oldest
    while p != null and p.dirty: p = p.newer // the same dirty pages again for each eviction
    if p != null: unlink(p)
    return p
```
After:
```text
// first_clean: every page older than it is dirty
function take_victim():
    p = first_clean
    while p != null and p.dirty: p = p.newer
    if p == null: first_clean = null
    else:
        first_clean = p.newer
        unlink(p)
    return p
// when a page is cleaned: first_clean = the older one of the two. A new newest page: set it if it is null
// 160x for 200 evictions with 1,800 of 2,000 pages dirty, 1.0x with none dirty; the victims are the same
```

## sqlite-091 — Store data in the form readers need: normalize once at write time

### Generic form
Before:
```text
function add(name): names.append(name)
function find(query):
    q = fold_case(query)
    for i in 0..len(names):
        if fold_case(names[i]) == q: return i            // converted again on each search
    return -1
```
After:
```text
function add(name):
    names.append(name)                       // the original, for display
    folded.append(fold_case(name))
function find(query):
    q = fold_case(query)
    for i in 0..len(folded):
        if folded[i] == q: return i
    return -1
// 40x for 1,000 names with a Unicode conversion that allocates, but 0.92-1.06x for an ASCII compare that ignores case
// 0.06x when 1,000 names are stored for one search. A new folding rule means converting all stored names again
```

## sqlite-092 — Split hot and cold paths: tiny inline fast path, out-of-line slow path

### Generic form
Before:
```text
function decode_block(args):           # called 16-24 times per macroblock
    if not decode_bit(has_coefficients): return 0
    ... 100 lines of coefficient decoding ...
```
After:
```text
always_inline function decode_block(args):
    if not decode_bit(has_coefficients): return 0
    return decode_block_body(args)      # noinline
```

## sqlite-093 — Control inlining deliberately: force it where it pays, block it where it hurts

### Generic form
Before:
```text
init_tables() { ... }
inline update_large(ctx, is_chroma) { ... }  // 6 call sites
report_error(ctx, text) { ... }
```
After:
```text
COLD init_tables() { ... }
COLD report_error(ctx, text) { ... }
ALWAYS_INLINE update_large(ctx, is_chroma) { ... }
NOINLINE NOCLONE update_luma(ctx):   update_large(ctx, false)
NOINLINE NOCLONE update_chroma(ctx): update_large(ctx, true)
```

## sqlite-095 — Keep the critical path minimal: move rare work, checks and stores to the branches that need them

### Generic form
Before:
```text
for op in ops:
    if pos + 5 > length: return ERROR   // every iteration
    if is_common(op):
        emit(from_history(op))
    else:
        emit(read_varint(input, pos))   // at most 5 bytes
```
After:
```text
// input is padded so that pos + 5 <= length always holds
// for valid streams, also when no more bytes are needed
for op in ops:
    if is_common(op):
        emit(from_history(op))          // touches no input
    else:
        if pos + 5 > length: return ERROR
        emit(read_varint(input, pos))
```

## sqlite-096 — Test the usually-false precondition at the call site

### Generic form
Before:
```text
write_block(coef, n)                   // large function, called for every block
    count = number of non-zero values in coef[0..n]
    write_flag(count != 0)
    if count == 0: return
    write_values(coef, n, count)
```
After:
```text
// nonzero[b] was stored by the pass that produced coef
inline write_block(b, coef, n)
    if nonzero[b] == 0
        write_flag(false)
    else
        write_block_values(coef, n)    // not inlined; writes flag and values
```

## sqlite-098 — Specialize general routines per case; unswitch loops

### Generic form
Before:
```text
function step(mode, acc, x, limit):          // called for every row
    if mode == 0: return acc + x
    if mode == 1: return max(acc, x)
    return if x > limit then acc + x else acc
function aggregate(values, mode, limit):
    acc = 0
    for x in values: acc = step(mode, acc, x, limit)
    return acc
```
After:
```text
function aggregate(values, mode, limit):
    acc = 0
    if mode == 0:
        for x in values: acc += x
    else if mode == 1:
        for x in values: acc = max(acc, x)
    else:
        for x in values:
            if x > limit: acc += x
    return acc
// 1.5-1.6x when the test sat in a function called per row
// 1.0x when the compiler sees test and loop together: it already splits the loop itself
```

## sqlite-099 — Run a cheap test before an expensive comparison

### Generic form
Before:
```text
function find(names, key):           // ASCII names, case ignored; key is not empty
    for i in 0..length(names):
        if equal_ignoring_case(names[i], key): return i        // a call per candidate
    return none
```
After:
```text
function find(names, key):
    first = key[0] | 32              // lower-case bit; also maps some symbols together
    for i in 0..length(names):
        s = names[i]
        if length(s) != length(key) or (s[0] | 32) != first: continue
        if equal_ignoring_case(s, key): return i               // still decides
    return none
// 1.9-3.4x when most candidates differ; no gain when they all match
```

## sqlite-100 — Classify characters with lookup tables, and switch on the class

### Generic form
Before:
```text
function class_of(c):                // c is an unsigned byte
    if c == 32 or (c >= 9 and c <= 13): return SPACE
    if (c >= 65 and c <= 90) or (c >= 97 and c <= 122) or c == 95: return NAME
    if c >= 48 and c <= 57: return DIGIT
    if c >= 128: return NAME
    return OTHER
```
After:
```text
function build():                    // at compile time
    T = array(256, OTHER)
    for c in 128..256: T[c] = NAME
    for c in 65..=90:
        T[c] = NAME;  T[c + 32] = NAME
    for c in 48..=57: T[c] = DIGIT
    for c in 9..=13: T[c] = SPACE
    T[95] = NAME;  T[32] = SPACE
    return T
function class_of(T, c): return T[c]           // c unsigned: a signed byte would index below T
// 1.7-7.5x on random bytes; 0.86-0.97x on plain text, where the compares predict well
```

## sqlite-102 — Choose constant values so tests become one comparison and switches become dense

### Generic form
Before:
```text
# states numbered in order of invention, 0..6
in_group(s):                 # the group is {1, 3, 5}
    switch s:
        case 1: return true
        case 3: return true
        case 5: return true
        default: return false
```
After:
```text
# renumbered once: old 0, 2, 4 -> 0, 1, 2 and old 1, 3, 5 -> 3, 4, 5
FIRST_IN_GROUP = 3
in_group(s):
    return s >= FIRST_IN_GROUP
# assert the numbering at build time; stored old numbers need a mapping
```

## sqlite-103 — Use sentinels and always-valid objects so loops and fast paths need no extra tests

### Generic form
Before:
```text
alloc(size):
  pool = thread_pool
  if pool == NULL: pool = init_pool()
  region = pool.direct[size]
  if region == NULL: return slow_alloc(size)
  if region.free == EMPTY: return slow_alloc(size)
  return pop(region.free)
```
After:
```text
EMPTY_REGION = { free: EMPTY }                      # constant
EMPTY_POOL   = { direct: all entries EMPTY_REGION }  # constant
thread_pool  = EMPTY_POOL                            # initial value

alloc(size):
  region = thread_pool.direct[size]
  if region.free == EMPTY: return slow_alloc(size)   # also creates the pool
  return pop(region.free)
```

### Opus 7adca0e6 2008-04-18 · `libcelt/quant_pitch.c` · `vq_index`
Signal: An argmin loop that checks "first iteration or smaller than best" and indexes arrays as base[2*j] and base[2*j+1] inside the inner loop.
Source: https://github.com/xiph/opus/commit/7adca0e6 (BSD-3-Clause)
Before:
```c
celt_word32_t min_dist=0;
for (i=0;i<entries;i++) {
   celt_word32_t dist=0;
   for (j=0;j<len>>1;j++) {
      celt_pgain_t tmp1 = SHR16(SUB16(in[2*j],PGAIN_EVEN(codebook, ind)),1);
      celt_pgain_t tmp2 = SHR16(SUB16(in[2*j+1],PGAIN_ODD(codebook, ind)),1);
      ind++;
      dist = MAC16_16(dist, tmp1, tmp1);
      dist = MAC16_16(dist, tmp2, tmp2);
   }
   if (i==0 || dist<min_dist) { min_dist=dist; best_index=i; }
}
```
After:
```c
celt_word32_t min_dist=VERY_LARGE32;
for (i=0;i<entries;i++) {
   celt_word32_t dist=0;
   const celt_pgain_t *inp = in;
   j=0; do {
      celt_pgain_t tmp1 = SHR16(SUB16(*inp++,PGAIN_EVEN(codebook, ind)),1);
      celt_pgain_t tmp2 = SHR16(SUB16(*inp++,PGAIN_ODD(codebook, ind)),1);
      ind++;
      dist = MAC16_16(dist, tmp1, tmp1);
      dist = MAC16_16(dist, tmp2, tmp2);
   } while (++j<len>>1);
   if (dist<min_dist) { min_dist=dist; best_index=i; }
}
```

## sqlite-104 — Offer unchecked internal variants: non-NULL, pre-validated, internal API

### Generic form
Before:
```text
skipTo(target):
    if target <= current: return current     # test on every call
    return advance(target)
```
After:
```text
skipToAhead(target):                         # needs target > current
    debugAssert(target > current)
    return advance(target)
```

## sqlite-105 — Turn checks that can no longer fire into debug-only assertions

### Generic form
Before:
```text
total = 0
a0 = R - dist2(p, corner0)
if a0 > 0: total += a0^4 * grad(corner0)
a1 = R - dist2(p, corner1)
if a1 > 0: total += a1^4 * grad(corner1)
```
After:
```text
# p is inside the cell, so both corners are within range
a0 = R - dist2(p, corner0)
total = a0^4 * grad(corner0)
a1 = R - dist2(p, corner1)
total += a1^4 * grad(corner1)
```

### Opus 711eade6 2011-08-16 · `libcelt/cwrs.c` · `ucwrs2`
Signal: A tiny inline arithmetic helper that begins with a conditional for a special argument value which most of its many call sites can never supply.
Source: https://github.com/xiph/opus/commit/711eade6 (BSD-3-Clause)
Before:
```c
static inline unsigned ucwrs2(unsigned _k){
  return _k?_k+(_k-1):0;
}
static inline opus_uint32 ncwrs2(int _k){
  return _k?4*(opus_uint32)_k:1;
}
/* callers */
p=ucwrs2(_k+1U);          /* never zero */
/* ... */
p=ucwrs2(_k);             /* may be zero */
i+=ucwrs2(k);             /* may be zero */
```
After:
```c
static inline unsigned ucwrs2(unsigned _k){
  celt_assert(_k>0);
  return _k+(_k-1);
}
static inline opus_uint32 ncwrs2(int _k){
  celt_assert(_k>0);
  return 4*(opus_uint32)_k;
}
/* callers */
p=ucwrs2(_k+1U);          /* never zero */
/* ... */
p=_k?ucwrs2(_k):0;
i+=k?ucwrs2(k):0;
```

## sqlite-106 — Hand bulk copying and scanning to optimized library primitives

### Generic form
Before:
```text
for i from size - 1 down to pos: a[i + gap] = a[i]
```
After:
```text
move_backward(a[pos..size], to end at size + gap)     # memmove for plain data
```

### liquid-dsp 3617071ec 2026-10-04 · `src/filter/src/iirfilt.proto.c` · `iirfilt_execute_norm`
Signal: a per-sample loop that shifts every element of a state array one slot toward the end, iterating from the last index down to one.
Source: https://github.com/jgaeddert/liquid-dsp/commit/3617071ec (MIT)
Before:
```c
    unsigned int i;
    // advance buffer
    for (i=_q->n-1; i>0; i--)
        _q->v[i] = _q->v[i-1];
    /* ... compute new v[0] and output ... */
```
After:
```c
    unsigned int i;
    // advance buffer
    memmove(_q->v+1, _q->v, (_q->n-1)*sizeof(*_q->v));
    /* ... compute new v[0] and output ... */
```

### liquid-dsp f394199bd 2026-10-04 · `src/matrix/src/matrix.math.proto.c` · `matrix_aug`
Signal: a nested loop copying elements one by one between rows of row-major matrices where each source row segment is contiguous in memory.
Source: https://github.com/jgaeddert/liquid-dsp/commit/f394199bd (MIT)
Before:
```c
    unsigned int r, c, n;
    for (r=0; r<_rz; r++) {
        n=0;
        for (c=0; c<_cx; c++)
            _z[r*_cz + n++] = _x[r*_cx + c];
        for (c=0; c<_cy; c++)
            _z[r*_cz + n++] = _y[r*_cy + c];
    }

    // zeros
    for (k=0; k<_r*_c; k++)
        _x[k] = 0.;
```
After:
```c
    unsigned int r;
    for (r=0; r<_rz; r++) {
        memmove(&_z[r*_cz],       &_x[r*_cx], _cx*sizeof(T));
        memmove(&_z[r*_cz + _cx], &_y[r*_cy], _cy*sizeof(T));
    }

    // zeros
    memset(_x, 0, _r*_c*sizeof(*_x));
```

### Opus ff072009 2013-12-08 · `src/opus_encoder.c` · `opus_encode_native`
Signal: a for loop whose body is only `dst[i] = src[i]` or `dst[i] = 0`, including overlapping shift-down copies of a history buffer.
Source: https://github.com/xiph/opus/commit/ff072009 (BSD-3-Clause)
Before:
```c
for (i=0;i<total_buffer*st->channels;i++)
   pcm_buf[i] = st->delay_buffer[(st->encoder_buffer-total_buffer)*st->channels+i];
/* ... */
for (i=0;i<prefill_offset;i++)
   st->delay_buffer[i]=0;
/* ... */
for (i=0;i<st->channels*(st->encoder_buffer-(frame_size+total_buffer));i++)
   st->delay_buffer[i] = st->delay_buffer[i+st->channels*frame_size];
for (;i<st->encoder_buffer*st->channels;i++)
   st->delay_buffer[i] = pcm_buf[(frame_size+total_buffer-st->encoder_buffer)*st->channels+i];
```
After:
```c
OPUS_COPY(pcm_buf, &st->delay_buffer[(st->encoder_buffer-total_buffer)*st->channels],
          total_buffer*st->channels);
/* ... */
OPUS_CLEAR(st->delay_buffer, prefill_offset);
/* ... */
if (st->channels*(st->encoder_buffer-(frame_size+total_buffer)) > 0)
{
   OPUS_MOVE(st->delay_buffer, &st->delay_buffer[st->channels*frame_size],
             st->channels*(st->encoder_buffer-frame_size-total_buffer));
   OPUS_COPY(&st->delay_buffer[st->channels*(st->encoder_buffer-frame_size-total_buffer)],
             &pcm_buf[0], (frame_size+total_buffer)*st->channels);
} else {
   OPUS_COPY(st->delay_buffer, &pcm_buf[(frame_size+total_buffer-st->encoder_buffer)*st->channels],
             st->encoder_buffer*st->channels);
}
```

## sqlite-108 — Keep calling conventions lean: fewer arguments, results returned by value, distinct status codes

### Generic form
Before:
```text
function count_chars(text):                  // read_char(p, next): writes the new position to memory
    pos = {at: 0}
    n = 0
    while pos.at < len(text):
        read_char(text, pos)                 // the caller must load pos.at again
        n += 1
    return n
```
After:
```text
function count_chars(text):                  // next_char returns the new position in a register
    at = 0
    n = 0
    while at < len(text):
        at = next_char(text, at)
        n += 1
    return n
// pays only when the result fits the return registers. Two values (a character and a pointer) went back
// through hidden memory on 64-bit Windows: 0.66-1.0x. Inlining the function removes the difference
```

## sqlite-109 — Collapse several run-time conditions into one precomputed flag test

### Generic form
Before:
```text
function transform(p):
    switch rotation:
        case A: return rotate_a(p)
        case B: return rotate_b(p)
        default:
            switch noise_kind:            # second decision
                case SIMPLEX: return rotate_default(p)
                default:      return p
```
After:
```text
function on_settings_changed():
    mode = rotation == A ? ROT_A
         : rotation == B ? ROT_B
         : noise_kind == SIMPLEX ? ROT_DEFAULT : NONE
function transform(p):
    switch mode:                          # one decision
        case ROT_A: return rotate_a(p)
        case ROT_B: return rotate_b(p)
        case ROT_DEFAULT: return rotate_default(p)
    return p
```

## sqlite-110 — Fold range checks and small decisions into arithmetic

### Generic form
Before:
```text
// after the input ended, count stays negative
new_count = count - used
if new_count < 0 and count >= 0:
  refill()
count = new_count
```
After:
```text
new_count = count - used
if as_unsigned(count) < as_unsigned(used):
  refill()                       // negative count looks huge
count = new_count
// requires used >= 0
```

## sqlite-111 — Take an ASCII fast path, and test several bytes per operation inside a register

### Generic form
Before:
```text
function count_chars(s):             // code points in valid UTF-8
    n = 0;  i = 0
    while i < length(s):
        c = s[i]
        i += 1 if c < 0x80 else 2 if c < 0xE0 else 3 if c < 0xF0 else 4
        n += 1
    return n
```
After:
```text
function count_chars(s):
    n = 0;  i = 0
    while i < length(s):
        if i + 8 <= length(s) and (load_le64(s, i) & 0x8080808080808080) == 0:
            i += 8;  n += 8          // 8 ASCII bytes with one test
            continue
        c = s[i]
        i += 1 if c < 0x80 else 2 if c < 0xE0 else 3 if c < 0xF0 else 4
        n += 1
    return n
// 2.7-5.3x on ASCII, 2.6-4.3x with 1% other characters
// slower (0.27-0.83x) with half the characters multi-byte
```

## sqlite-112 — Decode variable-length integers with an inline one-byte fast path, unrolling and branch-light tricks

### Generic form
Before:
```text
v = 0; shift = 0
loop:
    c = buf[p]; p += 1
    v |= (c and 0x7F) << shift
    if c < 0x80: break
    shift += 7
```
After:
```text
c0 = buf[p]
if c0 < 0x80: p += 1; return c0          // inline one-byte fast path
c1 = buf[p+1]; v = (c0 and 0x7F) | (c1 and 0x7F) << 7
if c1 < 0x80: p += 2; return v
c2 = buf[p+2]; v |= (c2 and 0x7F) << 14
if c2 < 0x80: p += 3; return v
... unrolled to the maximum length
```

## sqlite-113 — Pick a type-specialized comparator once per search or sort

### Generic form
Before:
```text
function sort_values(values):                // each value is [type, content], type "int" or "real"
    return sort(values, compare_any)         // looks at both types in every compare
```
After:
```text
function sort_values(values):
    all_ints = true
    for v in values:
        if v[0] != "int": all_ints = false
    if not all_ints: return sort(values, compare_any)
    return sort(values, compare_ints)        // compares the contents only
// 1.2x for 20,000 integers; 1.8-1.9x when the integers are also copied to a plain array for the sort
// a tie (0.99-1.00x) when one value has another type and the general comparator is needed
```

## sqlite-114 — Select the variant once: state-specific function pointers, and direct calls when the target is fixed

### Generic form
Before:
```text
function char_at(t, i):                      // the state is tested on each call and hardly ever changes
    if t.mode == EMPTY: return 0
    if t.encoding == TWO_BYTES: return t.data[2 * i] + 256 * t.data[2 * i + 1]
    return t.data[i]
```
After:
```text
function choose_getter(t):                   // called by every function that writes mode or encoding
    if t.mode == EMPTY: t.getter = get_nothing
    else if t.encoding == TWO_BYTES: t.getter = get_two_bytes
    else: t.getter = get_one_byte
function char_at(t, i): return t.getter(t.data, i)
function get_nothing(data, i): return 0
function get_two_bytes(data, i): return data[2 * i] + 256 * data[2 * i + 1]
function get_one_byte(data, i): return data[i]
// 1.16x with three well-predicted tests; the call through a pointer cannot be inlined
// where the compiler can inline the tests into the loop, leave them there
```

## sqlite-115 — Unroll small fixed-work loops, and process full blocks with a separate tail

### Generic form
Before:
```text
fn run(state, x) {                  // one short step for each item
  for i in 0..x.length {
    state = step(state, x[i])
  }
  return state
}
```
After:
```text
// same order of steps, so any step function is allowed
fn run(state, x) {
  let i = 0
  let full = x.length - (x.length % 4)
  while i < full {                  // one loop test for four steps
    state = step(state, x[i])
    state = step(state, x[i + 1])
    state = step(state, x[i + 2])
    state = step(state, x[i + 3])
    i += 4
  }
  while i < x.length { state = step(state, x[i]); i += 1 }
  return state
}
```

### liquid-dsp 1763681da 2012-07-23 · `src/dotprod/src/sumsq.c` · `liquid_sumsqf`
Signal: a simple reduction loop that accumulates one product per iteration into a scalar.
Source: https://github.com/jgaeddert/liquid-dsp/commit/1763681da (MIT)
Before:
```c
float r=0;
unsigned int i;
for (i=0; i<_n; i++)
    r += _v[i] * _v[i];
return r;
```
After:
```c
float r=0;
unsigned int t=(_n>>2)<<2;
unsigned int i;
for (i=0; i<t; i+=4) {
    r += _v[i  ] * _v[i  ];
    r += _v[i+1] * _v[i+1];
    r += _v[i+2] * _v[i+2];
    r += _v[i+3] * _v[i+3];
}
for ( ; i<_n; i++)
    r += _v[i] * _v[i];
return r;
```

### liquid-dsp 84bfad917 2012-04-29 · `src/fft/src/fft_radix2.c` · `FFT(_execute_radix2)`
Signal: a tight loop that performs a single indexed gather copy `out[i] = in[idx[i]]` per iteration over a power-of-two length.
Source: https://github.com/jgaeddert/liquid-dsp/commit/84bfad917 (MIT)
Before:
```c
unsigned int i;
for (i=0; i<_q->nfft; i++)
    _q->y[i] = _q->x[ _q->data.radix2.index_rev[i] ];
```
After:
```c
unsigned int i;
unsigned int nfft4 = (_q->nfft>>2)<<2;  // floor(_nfft/4)
for (i=0; i<nfft4; i+=4) {
    _q->y[i  ] = _q->x[ _q->data.radix2.index_rev[i  ] ];
    _q->y[i+1] = _q->x[ _q->data.radix2.index_rev[i+1] ];
    _q->y[i+2] = _q->x[ _q->data.radix2.index_rev[i+2] ];
    _q->y[i+3] = _q->x[ _q->data.radix2.index_rev[i+3] ];
}
```

### Opus 81fc1497 2025-08-22 · `celt/mips/pitch_mipsr1.h` · `xcorr_kernel_mips`
Signal: an unrolled accumulation loop followed by a sequence of "if (j++ < len)" blocks that each process one leftover element.
Source: https://github.com/xiph/opus/commit/81fc1497 (BSD-3-Clause)
Before:
```c
for (j=0;j<len-3;j+=4) { /* 4 steps of 4 MACs, rotating y_0..y_3 */ }
if (j++<len)
{
   opus_val16 tmp = *x++;
   y_3=*y++;
   sum_0 = __builtin_mips_madd(sum_0, tmp, y_0);
   sum_1 = __builtin_mips_madd(sum_1, tmp, y_1);
   sum_2 = __builtin_mips_madd(sum_2, tmp, y_2);
   sum_3 = __builtin_mips_madd(sum_3, tmp, y_3);
}
if (j++<len) { /* next element */ }
if (j<len)   { /* next element */ }
```
After:
```c
for (j=0;j<len-3;j+=4) { /* 4 steps of 4 MACs, rotating y_0..y_3 */ }
switch (len & 3) {
case 3:
   sum_0 = MIPS_MAC(sum_0, x[2], y_2);  /* ... */
   sum_0 = MIPS_MAC(sum_0, x[1], y_1);  /* ... */
   sum_0 = MIPS_MAC(sum_0, x[0], y_0);  /* ... */
   break;
case 2: /* x[1], x[0] */ break;
case 1:
   sum_0 = MIPS_MAC(sum_0, x[0], y_0);
   sum_1 = MIPS_MAC(sum_1, x[0], y_1);
   sum_2 = MIPS_MAC(sum_2, x[0], y_2);
   sum_3 = MIPS_MAC(sum_3, x[0], y[0]);
   break;
case 0: break;
}
```

### Opus ab9082c0 2025-08-23 · `celt/mips/kiss_fft_mipsr1.h` · `fft_downshift`
Signal: a loop over complex samples doing one or two shifts per element with no unrolling.
Source: https://github.com/xiph/opus/commit/ab9082c0 (BSD-3-Clause)
Before:
```c
if (shift == 1) {
   for (i=0;i<N;i++) {
      x[i].r = SHR32(x[i].r, 1);
      x[i].i = SHR32(x[i].i, 1);
   }
} else if (shift>0) {
   for (i=0;i<N;i++) {
      x[i].r = PSHR32(x[i].r, shift);
      x[i].i = PSHR32(x[i].i, shift);
   }
}
```
After:
```c
if (shift == 1) {
    for (i = 0; i < N - 1; i += 2) {
        x[i].r   = SHR32(x[i].r,   1);
        x[i].i   = SHR32(x[i].i,   1);
        x[i+1].r = SHR32(x[i+1].r, 1);
        x[i+1].i = SHR32(x[i+1].i, 1);
    }
    if (N & 1) { x[i].r = SHR32(x[i].r, 1); x[i].i = SHR32(x[i].i, 1); }
} else if (shift > 0) {
    for (i = 0; i < N - 3; i += 4) {
        x[i].r   = PSHR32(x[i].r,   shift);  x[i].i   = PSHR32(x[i].i,   shift);
        x[i+1].r = PSHR32(x[i+1].r, shift);  x[i+1].i = PSHR32(x[i+1].i, shift);
        x[i+2].r = PSHR32(x[i+2].r, shift);  x[i+2].i = PSHR32(x[i+2].i, shift);
        x[i+3].r = PSHR32(x[i+3].r, shift);  x[i+3].i = PSHR32(x[i+3].i, shift);
    }
    switch (N & 3) { /* 3, 2, 1 leftover elements */ }
}
```

## sqlite-116 — Turn recursion into loops, especially tail recursion on the common chain

### Generic form
Before:
```text
function count_matches(node, key):
    if node == null: return 0
    n = count_matches(node.next, key)        // a call per link of the chain
    if node.key == key: n += 1
    return n
```
After:
```text
function count_matches(node, key):
    n = 0
    while node != null:
        if node.key == key: n += 1
        node = node.next
    return n
// 2.5-3.2x for chains of 4, 1.6x for 1,000
// no stack growth; a compiler already does this when the recursive call is the last action
```

## sqlite-117 — Pad buffers and tables so hot code can over-read and skip bounds checks

### Generic form
Before:
```text
load(p, n):                        # 0 <= n <= 8
  w = 0
  for i in 0..n: w = w | (p[i] << (8 * i))
  return w
```
After:
```text
# every buffer has 8 readable bytes after its end
load(p, n):                        # 0 <= n <= 8, little-endian
  if n == 0: return 0
  return load64(p) & (ALL_ONES_64 >> (64 - 8 * n))
```

## sqlite-118 — Use masks instead of division and instead of up-front validation

### Generic form
Before:
```text
function slot(h, n):                 // h unsigned
    return h mod n
```
After:
```text
function round_size(want):           // once: smallest power of two >= want
    n = 1
    while n < want: n = n << 1
    return n
function slot(h, n):                 // n must be a power of two
    return h & (n - 1)
// 8-35x over a run-time modulo when the loop vectorises
// uses only the low bits of h, so h must be well mixed
```

## sqlite-120 — Prefer unconditional cheap work to conditional avoidance

### Generic form
Before:
```text
function pack(fields, present):      // keep only the 4-byte fields that are present
    out = [];  p = 0
    for i in 0..length(present):
        if present[i]:
            out[p .. p + 4] = fields[4 * i .. 4 * i + 4]
            p += 4
    return out
```
After:
```text
function pack(fields, present):      // the output has 4 spare bytes at the end
    out = array(length(fields) + 4);  p = 0
    for i in 0..length(present):
        out[p .. p + 4] = fields[4 * i .. 4 * i + 4]           // always copy
        p += 4 * to_integer(present[i])        // but advance only if it counts
    return out[0..p]
// 4-6x when presence is unpredictable, 1.1-1.4x when it is not
// 5.6-11x over a copy with a run-time length of 0 or 4
```

## sqlite-121 — Match arithmetic width to the hardware, with cheap overflow checks

### Generic form
Before:
```text
for i in 0..n {
    out[i] = wide_div(a[i], k)          // slow library call for a wide type
}
```
After:
```text
// k is not zero and fits the machine word; narrow = that word, signed
for i in 0..n {
    let small = narrow(a[i])
    if widen(small) == a[i] {           // value fits
        out[i] = widen(small / k)       // k == -1 needs the wide path
    } else {
        out[i] = wide_div(a[i], k)
    }
}
```

## sqlite-122 — Replace a width switch with one wide load or store plus a table-driven shift

### Generic form
Before:
```text
function read_int(buf, p, width):    // big-endian, signed, width 1..=8
    v = i8(buf[p])
    for i in 1..width:
        v = (v << 8) | buf[p + i]
    return v
```
After:
```text
SHIFT = [0, 56, 48, 40, 32, 24, 16, 8, 0]
function read_int(buf, p, width):    // 8 bytes from p must be readable: pad the buffer
    return i64(load_be64(buf, p)) >> SHIFT[width]    // arithmetic shift extends the sign
function write_int(buf, p, width, v):          // 8 bytes from p must be writable
    store_be64(buf, p, u64(v << SHIFT[width]))
// 2.2-3.2x, 3.7-4.9x for the write
// a switch on the width ran at 0.35-0.45x of the byte loop on unpredictable widths
```

## sqlite-123 — Write narrow number parsers that classify as they go

### Generic form
Before:
```text
function parse(s):                   // digits, optional point, digits
    v = 0.0;  places = 0;  seen = false
    for c in s:
        if c == 46: seen = true      // '.'
        else:
            v = v * 10.0 + (c - 48)  // floating multiply and add per digit
            if seen: places += 1
    return v / POW10[places]
```
After:
```text
function parse(s):
    m = 0;  places = 0;  seen = false          // m: unsigned 64-bit
    for c in s:
        if c == 46: seen = true
        else:
            m = m * 10 + (c - 48)
            if seen: places += 1
    if m > 2^53 or places > 22: return slow_parse(s)
    return m / POW10[places]         // one conversion, one division: correctly rounded
// 1.05-1.35x, 2.8-3.1x over a library parser; pass on numbers of more than 19 digits first
// "no point seen" also tells the caller that the value is an integer
```

## sqlite-124 — Format numbers without a general formatter: dedicated routines, two digits at a time, bulk fills

### Generic form
Before:
```text
k = 0
repeat: tmp[k] = '0' + v mod 10; v = v / 10; k += 1 until v == 0
copy tmp reversed to out
```
After:
```text
p = end of tmp
while v >= 100:
    r = v mod 100; v = v / 100           // one division per two digits
    p -= 2; tmp[p..p+2] = PAIRS[2r .. 2r+2]   // "00".."99" table
write last one or two digits
copy tmp[p..end] to out
```

## sqlite-125 — Treat floating-point values as integers when testing or splitting them

### Generic form
Before:
```text
function exponent(x):                // finite 64-bit float, x > 0
    return floor(log2(x))
```
After:
```text
function exponent(x):                // normal numbers only: zero and subnormals give -1023
    return ((bits_of_f64(x) >> 52) & 0x7FF) - 1023             // the sign bit is masked off
// 46-100x
// also exact just below a power of two, where log2 rounds up
// for "is it NaN", x != x was as fast or up to 2x faster than masking the bits
```

## sqlite-126 — Convert between binary floats and decimal with integer arithmetic

### Generic form
Before:
```text
function to_double(digits, e):           // digits * 10^e, digits below 2^64
    r = pair_of(digits)                  // a double and the part that did not fit in it
    while e > 0:
        r = pair_mul(r, TEN)             // about ten operations for each step
        e -= 1
    while e < 0:
        r = pair_mul(r, TENTH)
        e += 1
    return r.high + r.low
```
After:
```text
function to_double(digits, e):
    if is_zero(digits):
        return 0
    if e < -290 or e > 270:
        return slow_to_double(digits, e)    // tiny and huge results need their own rounding
    p = POWERS[e + 290]                  // {bits: the upper 64 bits of 10^e, place: of the lowest one}
    shift = leading_zeros_64(digits)
    product = mul_64x64(shift_left(digits, shift), p.bits)    // 128 bits, one instruction
    return round_to_53_bits(product, p.place - shift)    // half goes to the even neighbour
// timed: 2 to 4.4x faster; the table has a few KB
// 1 of 4,000 random numbers with 17 digits was one step away from the nearest double: if that matters,
// test for doubtful cases or use a library that does (it was about as fast)
```

## sqlite-127 — Prefer a register-based virtual machine over a stack machine

### Generic form
Before:
```text
for s in steps:                        // stack machine
    match s.kind:
        COLUMN: push row[s.col]
        CONST:  push s.value
        ADD:    y = pop;  top = top + y
        ...
```
After:
```text
// one register file: columns, then constants (filled once), then temporaries
copy row into reg[0 .. columns]
for s in steps:                        // only operators are left
    match s.op:
        ADD:  reg[s.dst] = reg[s.a] + reg[s.b]
        MUL:  reg[s.dst] = reg[s.a] * reg[s.b]
        LESS: reg[s.dst] = reg[s.a] < reg[s.b]
return reg[result]
```

## sqlite-129 — Fuse common instruction sequences into superinstructions, and add type-specialized opcodes

### Generic form
Before:
```text
for s in steps: s.fn(state, s)
// frequent pair:  ADD_IMM d1, a1, k   followed by   XOR d2, a2, b2
```
After:
```text
fused_add_imm_xor(state, s):
    state.r[s.d1] = state.r[s.a1] + s.k
    state.r[s.d2] = state.r[s.a2] xor state.r[s.b2]     // reads after the first write
// when building the steps
i = 0
while i < n:
    if i + 1 < n and op[i] is ADD_IMM and op[i+1] is XOR:
        emit one fused step;  i += 2
    else:
        emit step i;  i += 1
for s in steps: s.fn(state, s)
// never fuse when the second instruction is a jump target
```

## sqlite-130 — Evaluate constant subexpressions once, in the program prologue

### Generic form
Before:
```text
for row in rows:
    if row.x < parse_number("500") + 1: emit(row)    // constant part redone per row
```
After:
```text
limit = parse_number("500") + 1                      // once, before the loop
for row in rows:
    if row.x < limit: emit(row)
```

## sqlite-131 — Fold constants at compile time and specialize code for known literals

### Generic form
Before:
```text
function run(rows, limit, test):             // test: "false and x > 1000", as written in the query
    out = []
    for r in rows:
        if evaluate(test, r):
            if len(out) >= limit:
                return out
            append(out, r)
    return out
```
After:
```text
function fold(e):                            // {op, a, b}; op "const" keeps its value in a
    if e.op != "and":
        return e
    a = fold(e.a)
    b = fold(e.b)
    if is_false(a) or is_false(b):           // also when the other side would be null
        return {op: "const", a: false, b: none}
    return {op: "and", a: a, b: b}
function run(rows, limit, test):
    e = fold(test)
    if is_false(e) or limit == 0:
        return []                            // not one row is read
    out = []
    for r in rows:
        if evaluate(e, r):
            if len(out) >= limit:
                return out
            append(out, r)
    return out
// the scan disappears; the check costs nanoseconds per query
// not in the ON clause of an outer join; e.b must not have side effects
```

## sqlite-134 — Keep hot opcodes simple: split variants, and lower rare cases into instruction sequences

### Generic form
Before:
```text
function copy_value(regs, x):                // one operation with options
    v = regs[x.from]
    if (x.options & CLEAR_SOURCE) != 0:
        regs[x.from] = 0
    if (x.options & TO_REAL) != 0:
        v = to_real(v)
    if (x.options & NEGATE) != 0:
        v = -v
    regs[x.to] = v
```
After:
```text
function lower(x):                           // once, when the program is generated
    code = [{op: "copy", to: x.to, from: x.from}]
    if (x.options & CLEAR_SOURCE) != 0:      // to != from; with to == from emit no copy at all
        code = [{op: "move", to: x.to, from: x.from}]
    if (x.options & TO_REAL) != 0:
        append(code, {op: "to_real", to: x.to, from: x.to})
    if (x.options & NEGATE) != 0:
        append(code, {op: "negate", to: x.to, from: x.to})
    return code
function op_copy(regs, x):                   // the frequent case tests nothing
    regs[x.to] = regs[x.from]
// 1.4-1.6x for plain copies; the rare options cost one more dispatch each
```

## sqlite-135 — Put a common-type fast path at the top of polymorphic opcodes

### Generic form
Before:
```text
c = compare_any(a, b)                    // ranks types, handles null, text, real
```
After:
```text
if a.type is INT and b.type is INT:
    c = (a.int > b.int) - (a.int < b.int)
else:
    c = compare_any(a, b)
```

## sqlite-136 — Peephole and whole-program passes over generated bytecode, with measured reverts

### Generic form
Before:
```text
function finish(code):
    return code
```
After:
```text
function finish(code):                   // is_target: some jump leads there
    out = []
    for c in code:
        p = none
        if len(out) > 0:
            p = out[len(out) - 1]
        if (c.op == COPY and p != none and p.op == COPY and not c.is_target and
                c.from == p.from + p.n and c.to == p.to + p.n and not overlaps(p, c)):
            p.n += c.n                   // one instruction for several registers
        else:
            append(out, copy_record(c))
    return out
// counted, code with rows of copies: 1.9x fewer instructions
// jump targets must be translated to the new places; better still: do not produce the single copies
```

## sqlite-137 — Self-patching instructions: do one-time work on first execution and rewrite the opcode

### Generic form
Before:
```text
op LOAD_TEXT_NUMBER:
    reg[dst] = parse_number(op.text)     // for every row
```
After:
```text
op LOAD_TEXT_NUMBER:
    op.value = parse_number(op.text)
    op.code  = LOAD_NUMBER               // the instruction rewrites itself
    reg[dst] = op.value
op LOAD_NUMBER:
    reg[dst] = op.value                  // every later row
// not safe when several threads run the same program
```

## sqlite-138 — Reuse decoded values in generated code, and remove the cache when it stops paying

### Generic form
Before:
```text
function visit(rows):                        // where c > 10 and c < 90: sum of c
    s = 0
    for r in rows:
        if column(r, 5) > 10 and column(r, 5) < 90:  // walks over the fields in front each time
            s += column(r, 5)
    return s
```
After:
```text
function visit(rows):
    s = 0
    for r in rows:
        c = column(r, 5)                     // decoded once, then a register
        if c > 10 and c < 90:
            s += c
    return s
// 2.3x for three uses of column 5 in rows with fields of variable length
// a code generator must forget the register when it is overwritten or filled on one branch only
```

## sqlite-139 — Compile lazy operators to jumps, and evaluate the cheap operand first

### Generic form
Before:
```text
function coalesce_row(row):
    values = [evaluate(FIRST, row), evaluate(SECOND, row)]            // both, always
    for v in values:
        if v != null: return v
    return null
```
After:
```text
function coalesce_row(row):
    v = evaluate(FIRST, row)
    if v != null: return v                   // jumps over the expensive part
    return evaluate(SECOND, row)
// 10-12.5x when the first is set in 95% of the rows and the second takes 14 ns; 1.0x when it never is
// SECOND must have no side effects and no errors that a reader of the query relies on
```

## sqlite-140 — Use static knowledge to omit runtime checks and conversions

### Generic form
Before:
```text
function emit_compare(out, column, value):
    append(out, "if " + column.name + " is empty: skip row")
    append(out, "convert " + column.name + " to " + value.type)
    append(out, "if " + column.name + " != " + value.text + ": skip row")
```
After:
```text
function emit_compare(out, column, value):       // out.known: columns that are not empty from here on
    if not column.never_empty and not has(out.known, column.name):
        append(out.lines, "if " + column.name + " is empty: skip row")
        add(out.known, column.name)
    if column.type != value.type:        // the type that is guaranteed, not only the declared one
        append(out.lines, "convert " + column.name + " to " + value.type)
    append(out.lines, "if " + column.name + " != " + value.text + ": skip row")
// counted for a number that is never empty: 1 instead of 3 steps for each row
// in doubt keep the test: a wrong "never empty" gives wrong answers
```

## sqlite-142 — Let instructions take arrays of registers instead of serialized records

### Generic form
Before:
```text
function lookup(index, r, n):                // key fields in registers r[0..n]
    record = encode(r[0..n])                 // types, sizes and values in a new buffer
    return index.search(record)              // decodes them again for the first compare
```
After:
```text
function lookup(index, r, n):
    return index.search_fields(r, n)         // reads the registers directly
function compare_fields(entry, r, n):        // used by search_fields at each step
    for i in 0..n:
        c = compare(field(entry, i), r[i])
        if c != 0: return c
    return 0
// 69x for passing 4 integers (124 ns against 2 ns); the search itself is not part of it
// the registers must not change during the call. If the record is stored anyway, build it once and pass it
```

## sqlite-143 — Embed constants in the instruction in binary form

### Generic form
Before:
```text
function run_compare(row, instr):
    return row.value > parse_integer(instr.text)         // parsed again for each row
```
After:
```text
function compile_compare(text):
    v = parse_integer(text)
    if v == null: return generic_compare(text)           // does not fit, or is no number
    return {op: GREATER_INT, value: v}       // lies in the instruction itself, no pointer
function run_compare(row, instr): return row.value > instr.value
// 5.7-6.3x for a literal of 6 digits. Mind the sign when a 64-bit value is split over two fields
```

## sqlite-144 — Guard one-time initialization with a run-once instruction, and reset it with an epoch counter

### Generic form
Before:
```text
function start_run():
    for i in 0..len(has_run): has_run[i] = false         // all of them, before each run
function once(i):
    if has_run[i]: return false
    has_run[i] = true
    return true
```
After:
```text
// run = 0, ran_in[i] = 0 at first
function start_run():
    run += 1
    if run == LIMIT:                         // before the counter wraps
        for i in 0..len(ran_in): ran_in[i] = 0
        run = 1
function once(i):
    if ran_in[i] == run: return false
    ran_in[i] = run
    return true
// 3.8x with 4,096 flags of which 4 are used per run, 0.93x with 8 flags; 4 bytes per flag instead of 1
```

## sqlite-145 — Shape the grammar and the LR engine so each token needs fewer actions

### Generic form
Before:
```text
RULES = [["query", "SELECT", "list", "where"], ["list", "item"], ["list", "list", ",", "item"], ["item", "NAME"], ["where"], ["where", "WHERE", "item"]]
function take(p, token):                 // p.states: starts as [0]; the table is made from RULES
    repeat:
        p.actions += 1
        a = p.table[p.states[length(p.states) - 1]][token]
        if a == none:
            return false
        if a.shift != none:
            append(p.states, a.shift)
            return true
        reduce(p, RULES[a.rule], length(RULES[a.rule]) - 1)      // also for "item" and an empty "where"
```
After:
```text
RULES = [["query", "SELECT", "list"], ["query", "SELECT", "list", "WHERE", "NAME"], ["list", "NAME"], ["list", "list", ",", "NAME"]]
function take(p, token):                 // the same language without empty rules and rules that only rename
    repeat:
        p.actions += 1
        a = p.table[p.states[length(p.states) - 1]][token]
        if a == none:
            return false
        if a.shift != none and a.rule == none:
            append(p.states, a.shift)
            return true
        if a.shift != none:              // this token completes a rule: both in one action
            reduce(p, RULES[a.rule], length(RULES[a.rule]) - 2)  // the token was never pushed
            return true
        reduce(p, RULES[a.rule], length(RULES[a.rule]) - 1)
// counted for SELECT a, b, c: 8 instead of 15 actions for 7 tokens
// changed rules can make the grammar ambiguous: compare the tables and run all tests of the parser
```

## sqlite-146 — Compress parser tables

### Generic form
Before:
```text
function next_state(t, state, token):
    return t.full[state][token]          // most entries say: error
```
After:
```text
function next_state(t, state, token):   // all rows lie in one list, shifted so that they do not collide
    i = t.shift[state] + token
    if t.owner[i] == token:              // owner has as many entries as the longest shift + tokens
        return t.action[i]
    return t.default[state]
function build(t, rows, tokens):         // rows[s]: map from token to action; the fullest ones first
    for s in by_size(rows):
        k = 0
        while collides(t, rows[s], k):
            k += 1
        for token in rows[s]:
            t.owner[k + token] = token
            t.action[k + token] = rows[s][token]
        t.shift[s] = k
function collides(t, row, k):
    for token in row:
        if t.owner[k + token] != none:
            return true
    return contains(t.shift, k)          // two rows at one place could not be told apart
// counted, 300 states, 60 tokens, 1 in 12 entries used: 3,484 entries instead of 18,000, for one
// compare more
```

## sqlite-147 — Generate the keyword recognizer offline: packed strings, a tuned hash, early rejects

### Generic form
Before:
```text
for k in keywords:
    if equal_ignore_case(word, k): return k
```
After:
```text
// a generator script builds: text (keywords overlapped), offset, len, head, next
if length(word) < MIN or length(word) > MAX: return none
i = head[hash(first letter, last letter, length)]         // letters in lower case
while i is not none:
    if len[i] == length(word) and word matches text at offset[i], ignoring case:
        return i
    i = next[i]                          // chains ordered by frequency
return none
```

## sqlite-148 — Let builds remove whole features and debug machinery at compile time

### Generic form
Before:
```text
# one build, everything in it
cc -O3 -c library.c
# dispatch table refers to all kernels: nothing can be stripped
```
After:
```text
# only the needed families; entries vanish from the dispatch table
cc -O3 -DFEATURES="a,b" -c library.c
# or generate a single file with just those parts
make-single-file --with-a --with-b
```

## sqlite-151 — Keep constant data read-only and shared, and encode tables compactly

### Generic form
Before:
```text
function open_connection():
    c = {functions: new_map()}
    for f in BUILT_IN:                   // 200 names copied for each connection
        set(c.functions, f.name, f)
    return c
function find_function(c, name):
    return get(c.functions, name)
```
After:
```text
SHARED = new_map()                       // filled once, or laid out by the compiler; never changed
for f in BUILT_IN:
    set(SHARED, f.name, f)
function open_connection():
    return {own: none}                   // a table of its own only after add_function()
function add_function(c, f):
    if c.own == none:
        c.own = new_map()
    set(c.own, f.name, f)
function find_function(c, name):
    if c.own != none and has(c.own, name):
        return get(c.own, name)
    return get(SHARED, name)
// timed: a connection with one look-up takes 16 ns instead of 8.8 us, with 100 of them 5x less
// about 10 KB less memory for each connection
```

## sqlite-152 — Shape internal APIs for small call sites

### Generic form
Before:
```text
function code_insert(p, table, row):     // such pairs of calls stand at 3,000 places
    at = add_step(p, OP_INSERT, table, row)
    set_text(p, at, "insert")            // the result of set_text is never used
```
After:
```text
function add_step_with_text(p, op, a, b, text):    // plain integers, no result
    set_text(p, add_step(p, op, a, b), text)
function code_insert(p, table, row):
    add_step_with_text(p, OP_INSERT, table, row, "insert")
// counted: 54 instead of 145 bytes of object code for each place, with narrow argument types before
// no result means that nobody hears of an error: keep it in p and look at the end
```

## sqlite-155 — Never write or log data whose content does not matter

### Generic form
Before:
```text
function free_page(t, p):
    log_old_content(t, p)                // for going back
    write_page(t, p, ZEROS)
    append(t.free, p)
```
After:
```text
function free_page(t, p):
    if p >= t.pages_at_start:            // new in this transaction: going back just cuts it off
        append(t.free, p)
        return
    if not contains(t.logged, p):
        log_old_content(t, p)            // the old content is needed to go back, once
        t.logged[p] = true
    append(t.free, p)                    // what a free page contains is never read
function use_free_page(t):
    return pop(t.free)                   // already logged, or new: just write to it
// counted: no page written to free a page, before 1 each time
// only if the page was logged before: a page that was free already at the start needs no log at all
```

## sqlite-156 — Don't read what you will overwrite, discard, or not inspect

### Generic form
Before:
```text
function get_page(c, no):
    p = get(c.pages, no)
    if p == none:
        p = {data: read_page(c.file, no), dirty: false}
        put(c.pages, no, p)
    return p
function replace_page(c, no, data):
    p = get_page(c, no)                  // waits for bytes that nobody will look at
    p.data = data
    p.dirty = true
```
After:
```text
function replace_page(c, no, data):      // data: a whole page
    p = get(c.pages, no)
    if p == none:
        p = {data: none, dirty: false}
        put(c.pages, no, p)              // no read
    p.data = data                        // before anybody else can see the page
    p.dirty = true
// one device read less for each page that is not in memory
// only for whole pages: a page that is filled in part must be read
```

## sqlite-157 — Compare before writing: dirty only what really changed

### Generic form
Before:
```text
function update_bytes(c, p, at, data):
    before_change(c, p)                  // the undo log gets a copy of the page
    copy_into(p.data, at, data)
    p.dirty = true                       // written and synced later
```
After:
```text
function update_bytes(c, p, at, data):
    if equal(view(p.data, at, at + len(data)), data):
        return                           // no undo copy, no write, no sync
    before_change(c, p)
    copy_into(p.data, at, data)
    p.dirty = true
// the test costs 1-20 ns more than a plain copy of 16 bytes to 4 KB; a skipped write saves far more
// no gain when the values nearly always differ
```

## sqlite-158 — Overwrite in place instead of delete-plus-insert or append

### Generic form
Before:
```text
function update_cell(page, i, data):
    remove_cell(page, i)
    insert_cell(page, i, data)           // looks for room, may move all the other cells
```
After:
```text
function update_cell(page, i, data):
    c = page.cells[i]
    if len(data) == c.size:
        copy_into(page.bytes, c.at, data)
        return
    remove_cell(page, i)
    insert_cell(page, i, data)
// counted, 70% of the updates keep the size: 3.9x fewer bytes moved
// needs an undo copy like any other change; a crash in the middle leaves half of each
```

## sqlite-159 — Create logs and coordination files only when what they protect can actually happen

### Generic form
Before:
```text
function begin_statement(s):
    s.undo = create_file(s.name)         // for every statement
function before_change(s, page_no, old):
    append_record(s.undo, page_no, old)
function end_statement(s):
    close(s.undo)
    delete_file(s.name)
```
After:
```text
function begin_statement(s):
    s.undo = none
function before_change(s, page_no, old):
    if not s.can_stop_halfway:           // proven when it was compiled, e.g. it writes one row
        return
    if s.undo == none:
        s.undo = create_file(s.name)
    append_record(s.undo, page_no, old)
function end_statement(s):
    if s.undo != none:
        close(s.undo)
        delete_file(s.name)
        s.undo = none
// create, write and delete of a small file: 0.27 ms saved for each statement that writes nothing
// the proof has to be careful: a missed way to stop halfway damages the data
```

## sqlite-160 — Scale commit work to what was actually written

### Generic form
Before:
```text
function commit(dbs):
    for d in dbs:
        sync(d.log)
        write_header(d)
        sync(d.file)
        release_locks(d)
```
After:
```text
function commit(dbs):                    // d.changed: set by the first write
    for d in dbs:
        if d.changed:
            sync(d.log)
            write_header(d)
            sync(d.file)
            d.changed = false
        release_locks(d)                 // the readers need this part too
// counted, 1 of 4 changed: 8 syncs -> 2
```

## sqlite-161 — Invalidate and recycle log files instead of deleting and recreating them

### Generic form
Before:
```text
function begin(t):
    t.log = create_file(t.name)
function log_page(t, no, old):
    write_file(t.log, record(no, old))
function end(t):
    close(t.log)
    delete_file(t.name)                  // changes the folder, twice per transaction
```
After:
```text
function begin(t):                       // t.log stays open; t.salt is in every record
    t.salt = next_salt(t.salt)
    t.at = HEADER_SIZE
function log_page(t, no, old):
    r = record_with_salt(no, old, t.salt)
    write_file_at(t.log, t.at, r)
    t.at += len(r)
    if t.at == HEADER_SIZE + len(r):     // the header comes after the first record
        write_file_at(t.log, 0, header(t.salt))
function end(t):
    write_file_at(t.log, 0, NO_HEADER)   // invalid now; the old records may stay
function recover(t):                     // records with another salt are left over: stop there
    return records_with(t.log, read_file_at(t.log, 0, HEADER_SIZE))
// without a sync: 89x (270 us -> 3 us); when each transaction waits for a sync: 1.0x
// the salt has to differ from that of any old record still in the file
```

## sqlite-162 — Keep scratch data in memory or fast storage; spill only past a threshold

### Generic form
Before:
```text
function sort_large(rows):
    f = create_file(scratch_path())      // also for a few rows
    write_runs(f, rows)
    return merge_runs(f)
```
After:
```text
function sort_large(rows):               // rows: an iterator
    s = {memory: [], bytes: 0, file: none}
    for r in rows:
        append(s.memory, r)
        s.bytes += size(r)
        if s.bytes > LIMIT:              // only now a file is needed; no sync, it need not survive
            if s.file == none:
                s.file = create_file(scratch_path())
            sort(s.memory)
            write_run(s.file, s.memory)
            s.memory = []
            s.bytes = 0
    sort(s.memory)
    if s.file == none:
        return s.memory
    return merge_runs(s.file, s.memory)  // the last rows need not be written
// timed: in memory 0.2-0.3 us instead of 195-316 us for 16 KB, 6-9 instead of 325-549 us for 256
// KB, 2x at 4 MB; beyond the limit up to 1.2x slower
```

## sqlite-163 — Ask the storage what it guarantees and drop safeguards it makes redundant

### Generic form
Before:
```text
function commit(db, pages):
    db.journal.write_old(pages)
    db.journal.sync()
    db.file.write(pages)
    db.file.sync()
    db.journal.delete()
```
After:
```text
function open(db):
    db.can = db.file.system.capabilities()       // once; let the user overrule it
function commit(db, pages):
    if length(pages) == 1 and db.can.atomic_page_writes:         // all of the page or nothing, even without power
        if db.file.write(pages):
            db.file.sync()
            return
        // an error: go on in the safe way
    db.journal.write_old(pages)
    if not db.can.keeps_order:           // else the journal arrives before the data anyway
        db.journal.sync()
    db.file.write(pages)
    db.file.sync()
    db.journal.delete()
// counted for a change of one page: 1 instead of 2 syncs, 1 instead of 2 pages written
// a disk that promises too much destroys data
```

## sqlite-164 — Make storage access sequential: allocate adjacent and ascending, bulk-load in order

### Generic form
Before:
```text
function build(rows):
    t = new_tree()
    for r in rows:                       // in the order in which they came
        insert(t, r)                     // splits pages, half of each stays empty
    return t
```
After:
```text
function build(rows):
    sort(rows)
    pages = []
    i = 0
    while i < len(rows):                 // each page full, and the next one behind it on disk
        append(pages, rows[i..min(i + PER_PAGE, len(rows))])
        i += PER_PAGE
    return write_in_order(pages)         // then the levels above, from the first key of each page
// counted, 4,000 rows, 8 on a page: 500 instead of 691 pages; timed, 2,048 pages of 16 KB from an
// NVMe disk: neighbours in 45-48 ms, scattered ones in 135-158
// leave some room in the pages if many inserts will follow
```

## sqlite-165 — Write back from a log in target order, newest version only, resuming from a watermark

### Generic form
Before:
```text
function write_back(log, file):              // log: {page, data}, oldest first
    for e in log.entries:                    // a hot page is written again and again, all over
        write_page(file, e.page, e.data)
```
After:
```text
function write_back(log, file, limit):       // log.done: entries already applied, at first 0
    newest = map()                           // limit: no reader needs a state older than this
    for i in log.done..limit:
        put(newest, log.entries[i].page, i)  // a later one replaces an earlier one
    for p in sorted_keys(newest):            // ascending, so neighbours merge
        write_page(file, p, log.entries[get(newest, p)].data)
    sync(file)
    log.done = max(log.done, limit)          // only after the sync
// counted, 20 hot pages: 1,049 page writes instead of 2,143, and they ascend
// a crash before log.done is saved repeats some writes: that must be harmless
```

## sqlite-166 — Read without intermediate copies: memory-mapping, direct reads, borrowed pointers

### Generic form
Before:
```text
function read_part(f, offset, n):
    page = cache_read(f, offset / PAGE)  // the file is copied into the cache of the program first
    return copy(page.data, offset % PAGE, n)
```
After:
```text
function open_db(path):
    f = open(path)
    f.map = map_file(f, read_only)       // none if the system refuses
    f.mapped = file_size(f)              // the file may grow later
    return f
function read_part(f, offset, n):
    if f.map != none and offset + n <= f.mapped:
        return view(f.map, offset, n)    // no copy; the reader must not keep it past close(f)
    return read_at(f, offset, n)
// timed, an open cached file: random pages 11-14x faster through a mapping with one thread, 45-64x
// with 4-16 threads, than with a call and a copy for each page
// whole files are read 1.3-2.8x faster into one buffer that is used again; a disk error stops the
// program instead of returning a code
```

## sqlite-167 — Track file state in memory instead of asking the kernel

### Generic form
Before:
```text
function append_to(f, data):
    at = file_info(f.fd).size            // a system call to learn what we wrote ourselves
    write_file_at(f.fd, at, data)
```
After:
```text
function append_to(f, data):             // f.size: read once when the file was opened
    write_file_at(f.fd, f.size, data)    // only if nobody else changes the file
    f.size += len(data)                  // not after a failed write: then ask again
// one system call less per append
```

## sqlite-169 — Grow files in large chunks and record the logical size separately

### Generic form
Before:
```text
function append_data(f, data):
    write_file_at(f.fd, f.size, data)    // makes the file longer, each time
    f.size += len(data)
function commit(f):
    sync(f.fd)
```
After:
```text
function append_data(f, data):           // f.used: from the header, HEADER_SIZE at first
    need = f.used + len(data)
    if need > f.size:
        f.size = ceil(need / GROW) * GROW    // e.g. 1 MB at a time
        reserve_blocks(f.fd, f.size)
    write_file_at(f.fd, f.used, data)
    f.used = need
function commit(f):
    sync(f.fd)                           // the data first
    write_file_at(f.fd, 0, u64_bytes(f.used))    // what lies behind it is not data
    sync(f.fd)
// 4 KB per write: 1.2-1.3x; 64 bytes: 0.9-1.1x, on NTFS without syncs
// the file is up to GROW bytes too long, and a commit needs a second sync
```

## sqlite-170 — Evict what is cheap to drop, and start flushing before you must

### Generic form
Before:
```text
function make_room(c):
    p = c.pages[0]                       // the one unused for longest
    if p.dirty:
        sync(c.log)                      // the slowest thing there is, inside a read
        write_page(c.file, p)
    remove(c.pages, p)
```
After:
```text
function make_room(c):                   // c.pages: the one unused for longest comes first
    for i in 0..min(len(c.pages), 32):   // a limit, or hot clean pages would go
        p = c.pages[i]
        if not p.dirty:
            remove(c.pages, p)
            return
    sync(c.log)                          // one sync for a whole group
    for i in 0..min(len(c.pages), 32):
        if c.pages[i].dirty:
            write_page(c.file, c.pages[i])
            c.pages[i].dirty = false
    remove(c.pages, c.pages[0])
// simulated, 30% writes: 32x fewer syncs inside the operation
// clean pages in use may go before dirty ones that nobody needs: keep the limit small
```

## sqlite-171 — Batch writes under one transaction; flush hot aggregates once per commit

### Generic form
Before:
```text
function import_rows(db, rows):
    for r in rows:
        begin(db)
        insert(db, r)
        add_to_total(db, r.group, r.amount)         // the same few records, again and again
        commit(db)                       // waits for the disk each time
```
After:
```text
function import_rows(db, rows):
    totals = {}
    begin(db)
    n = 0
    for r in rows:
        insert(db, r)
        totals[r.group] = (totals[r.group] or 0) + r.amount
        n += 1
        if n % 10000 == 0:               // a limit for the log, and for how long others wait
            finish(db, totals)
            totals = {}
            begin(db)
    finish(db, totals)
function finish(db, totals):
    for group, sum in totals:
        add_to_total(db, group, sum)     // in the same transaction as the rows
    commit(db)
// counted, 25,000 rows: 3 instead of 25,000 commits, 12 instead of 25,000 updates of totals; timed,
// 1,000 inserts: 4-5 ms in one commit instead of 2,000
// after a crash up to 10,000 rows are missing, not one
```

## sqlite-173 — Skip synchronization entirely when the configuration rules out sharing

### Generic form
Before:
```text
function step(db, x):
    lock(db.mutex)                           // even when only one thread ever uses db
    db.total += x
    unlock(db.mutex)
```
After:
```text
function open(options):
    db = {total: 0, mutex: none}
    if options.shared:                       // the caller promises: one thread, or say so here
        db.mutex = new_mutex()
    return db
function step(db, x):
    if db.mutex != none:
        lock(db.mutex)
    db.total += x
    if db.mutex != none:
        unlock(db.mutex)
// 4.3x for three lock pairs (9 ns -> 2 ns)
// the mode is fixed at open: switching with calls under way would unlock what was never locked
// a wrong promise is a data race; check the thread id in debug builds
```

## sqlite-176 — One lock per independent object, not one global lock

### Generic form
Before:
```text
lock(global)
objects[i].update()
unlock(global)
```
After:
```text
// every object holds its own lock, on its own cache line
lock(objects[i].lock)
objects[i].update()
unlock(objects[i].lock)
// 16 objects: 1.0x on 1 thread, 6x on 4, 3.2-3.4x on 12
// no gain if all threads want the same object; take several locks only in a fixed order
// the table of objects needs its own protection if it can change
```

## sqlite-178 — Keep per-slot holder counts instead of scanning all lock holders

### Generic form
Before:
```text
function can_read(table):
    for p in participants:                   // under the lock that guards all of this
        if p.table == table and p.mode == EXCLUSIVE: return false
    return true
```
After:
```text
// table.holders: number of shared holders, or -1 for one exclusive holder
function can_read(table):
    return table.holders >= 0

on grant:    table.holders = -1 if exclusive else table.holders + 1
on release:  table.holders = 0 if exclusive else table.holders - 1
// 1.8-2x for 2 participants, 8-9x for 12, 57-60x for 100
// every path that takes or drops a lock must update it; an upgrade has to check for holders == 1
```

## sqlite-179 — Let readers ignore entries past their snapshot instead of locking an append-only index

### Generic form
Before:
```text
function add(log, page, data):
    write_lock(log.lk)                       // waits for all readers, and they for it
    append(log.entries, {page: page, data: data})
    write_unlock(log.lk)
function find(log, page):
    read_lock(log.lk)
    r = none
    for i in 0..len(log.entries):
        if log.entries[i].page == page:
            r = log.entries[i].data
    read_unlock(log.lk)
    return r
```
After:
```text
function add(log, page, data):               // one writer; entries never move or change
    log.entries[log.end] = {page: page, data: data}
    store_release(log.end, log.end + 1)      // visible after the entry is complete
function begin_read(log):
    return load_acquire(log.end)             // the reader's mark, kept for its whole transaction
function find(log, page, mark):
    r = none
    for i in 0..mark:                        // newer entries are ignored
        if log.entries[i].page == page:
            r = log.entries[i].data
    return r                                 // none: read the main file
// 8 readers: 4-7x for searching 64 entries; one reader: about even
// the space may be reused only when no reader holds an older mark
```

## sqlite-180 — Parallelize independent bulk work and stream the final merge

### Generic form
Before:
```text
function sorted_sum(items, use):
    sort(items)                          // one thread
    for x in items:
        use(x)
```
After:
```text
function sorted_sum(pool, items, use):
    n = length(items)
    if n < 100000:                       // starting and merging would cost more than they save
        sort(items)
        for x in items:
            use(x)
        return
    w = ceil(n / 8)
    pool.each(8, i => sort_part(items, min(i * w, n), min(i * w + w, n)))
    heap = new_heap()                    // the next item of each run
    for i in 0..8:
        if i * w < n:
            heap.push({x: items[i * w], run: i, at: i * w})
    while heap.size > 0:
        h = heap.pop()
        use(h.x)                         // while merging: no second array, and the first items come early
        if h.at + 1 < min(h.run * w + w, n):
            heap.push({x: items[h.at + 1], run: h.run, at: h.at + 1})
// timed with 8 threads: 1.2 to 1.6x faster for 300,000 text keys (1.1 to 1.4x with an array in between)
// slower for plain 64-bit numbers: 0.72 to 1.0x with a million, 0.28 to 0.36x with 2,000
```

## sqlite-181 — Order side effects so concurrent observers never see a state that forces a retry

### Generic form
Before:
```text
function commit(db, change):
    db.version += 1                          // observers reload now, and see the old data
    write_pages(db, change)
function refresh(db, me):
    if me.version != db.version:
        me.version = db.version
        me.data = read_pages(db)
```
After:
```text
function commit(db, change):                 // one writer at a time
    write_pages(db, change)
    store_release(db.version, db.version + 1)            // last: it says "the change is there"
function refresh(db, me):
    v = load_acquire(db.version)             // before the data, never after
    if me.version != v:
        me.version = v
        me.data = read_pages(db)             // may be newer than v: then it is read once more
// in 1,000 random schedules, 319 left the reader with old data for good; now none
// no change in speed on one machine; it also removes repeated reloads
```

## sqlite-182 — Measure with deterministic instruction counts on a fixed, representative workload

### Generic form
Before:
```text
fn measure(operation, n) {
  let start = clock()
  for i in 0..n { operation(i) }
  return { per_second: n / (clock() - start) } // moves by some percent from
}                                              // run to run
```
After:
```text
fn measure(operation, n) {
  let start = clock(), count = instructions_retired() // of this thread
  for i in 0..n { operation(i) }
  return {
    per_second: n / (clock() - start),
    // hardly changes between runs, so a change of one percent is visible;
    // says nothing about cache misses and stalls
    instructions: (instructions_retired() - count) / n
  }
}
```
