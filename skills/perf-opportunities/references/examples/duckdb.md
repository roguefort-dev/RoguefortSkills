# Before/after examples for duckdb cards (134 cards)

Each `## <card id>` section holds one or more examples. A "Generic form" example is language-neutral pseudocode of the technique; the others are real changes, cut down to the lines that show the technique and distilled from the cited commits, not verbatim. Fetch one card's examples with:
awk '/^## duckdb-NNN /{p=1;print;next} /^## /{p=0} p' duckdb.md

## duckdb-001 — Replace hashing with direct addressing when the key domain is small and dense

### Generic form
Before:
```text
m = hash_map or tree with one node per entry
lookup(k): follow node pointers until key == k
```
After:
```text
t = array of size (max - min + 1), filled with EMPTY
insert(k, v): t[k - min] = v
lookup(k): return t[k - min]        // no hash, no key compare
```

## duckdb-003 — Hunt down hidden quadratic and exponential behavior

### Generic form
Before:
```text
function match(s, i, p, j):                  // "%" stands for any run of characters
    if j == len(p): return i == len(s)
    if p[j] == "%":
        for k in i..=len(s):
            if match(s, k, p, j + 1): return true     // each "%" multiplies the work
        return false
    return i < len(s) and s[i] == p[j] and match(s, i + 1, p, j + 1)
```
After:
```text
function match(s, i, p, j):
    star, mark = -1, 0
    while i < len(s):
        if j < len(p) and p[j] == "%":
            star, mark = j, i
            j += 1
        else if j < len(p) and p[j] == s[i]: i, j = i + 1, j + 1
        else if star >= 0:                   // only the last "%" ever has to try again
            mark += 1
            i, j = mark, star + 1
        else: return false
    while j < len(p) and p[j] == "%": j += 1
    return j == len(p)
// 7,200-8,800x for %a%a%a%b on a run of a's without a b, 1.55-2.1x for an easy pattern
```

## duckdb-004 — Choose the sort algorithm by key shape, size and presortedness

### Generic form
Before:
```text
function f(a):                       // one general sort for every input
    quicksort(a)
    return a
```
After:
```text
function f(a):                         // unsigned 64-bit keys
    n = length(a)
    if n <= 24:
        insertion_sort(a)
    else if already_sorted(a):             // one pass, stops at the first descent
        pass
    else if n >= 256:
        radix_sort(a)                      // by byte; skip bytes that are equal in all keys
    else:
        branchless_quicksort(a)
    return a
// 3-13x over a plain quicksort; measure the thresholds on the target
// a modern library sort already does most of this: radix won only at 1M random keys (1.5x)
// and lost on few distinct values (0.6x)
```

## duckdb-005 — Encode composite keys into one byte-comparable string

### Generic form
Before:
```text
# a: unsigned byte ascending, b: signed 32-bit descending
less(x, y):
    if x.a != y.a: return x.a < y.a
    return x.b > y.b
sort(rows, less)
```
After:
```text
encode(r):
    v = r.b xor 0x80000000          # signed order becomes unsigned order
    v = not v                       # descending
    return byte(r.a) ++ bigEndian32(v)
keys = [(encode(r), r) for r in rows]
sort(keys by byte-wise comparison of the encoding)
```

## duckdb-006 — Keep only the best K with a bounded heap and a shared cutoff

### Generic form
Before:
```text
copy = a[0..n]
sort(copy)
return copy[0..k]
```
After:
```text
h = max_heap(a[0..k])
for i in k..n:
    if a[i] < h.top:          // one compare rejects most rows
        h.top = a[i]; sift_down(h)
return sorted(h)
// best for small k; input arriving worst-first makes every row enter the heap
```

## duckdb-007 — Probe a small array of tagged pointers; keep payloads elsewhere

### Generic form
Before:
```text
function find(table, mask, key):     // open addressing, whole rows in the slots
    i = hash64(key) & mask
    while table[i] is not none:
        if table[i].key == key: return table[i]
        i = (i + 1) & mask                 // steps over a whole row
    return none
```
After:
```text
function find(slots, rows, mask, key): // slot = top 16 hash bits | row number + 1; 0 = empty
    h = hash64(key);  i = h & mask
    while slots[i] != 0:
        if slots[i] >> 48 == h >> 48:      // salt matches: now look at the row
            row = rows[(slots[i] & 0xffffffffffff) - 1]
            if row.key == key: return row
        i = (i + 1) & mask
    return none
// rows are stored densely and never move; resizing touches the slots only
// 64-byte rows: 1.1-1.3x when most probes miss and n >= 20k
// when every probe hits, the extra dereference made it slower (0.6-0.8x)
```

## duckdb-008 — Spend a few cycles on hash quality to avoid long probe chains

### Generic form
Before:
```text
function bucket(color):
    r = (color >> 16) & 31; g = (color >> 8) & 31; b = color & 31
    return r << 10 | g << 5 | b          # similar colours collide
```
After:
```text
function bucket(color):
    x = color
    x ^= x >> 16; x *= ODD_CONST_1
    x ^= x >> 15; x *= ODD_CONST_2
    x ^= x >> 16
    return x & (TABLE_SIZE - 1)
```

## duckdb-009 — Probe a batch of keys at once with match and no-match lists

### Generic form
Before:
```text
function find_all(t, keys):              // keys[c][row]: column c; the types are known only at run time
    out = []
    for row in 0..length(keys[0]):
        slot = hash_row(keys, row) & t.mask
        while t.entry[slot] >= 0 and not row_equal(t, t.entry[slot], keys, row):
            slot = (slot + 1) & t.mask   // row_equal looks up each column's type again
        append(out, t.entry[slot])       // -1: not found
    return out
```
After:
```text
function find_all(t, keys):
    n = length(keys[0])
    out = filled(n, -1)
    slot = hash_rows(keys, n)            // one loop for each column
    todo = rows_from(0, n)
    while length(todo) > 0:
        same = []
        for row in todo:
            slot[row] = slot[row] & t.mask
            if t.entry[slot[row]] >= 0:
                append(same, row)        // the others hit an empty slot: not found
        next = []
        for c in 0..length(keys):        // one comparison routine for each column type
            same = keep_equal(t, c, keys[c], slot, same, next)    // the others go to next
        for row in same:
            out[row] = t.entry[slot[row]]
        for row in next:
            slot[row] += 1
        todo = next
    return out
// timed: up to 2.3x faster than comparing row by row through the types, never slower
// keys known at compile time: fetching the slots of 12 rows ahead was the fastest (up to 3.1x)
```

## duckdb-010 — Keep pre-aggregation tables cache-sized, reset them instead of growing them, and switch them off when they don't help

### Generic form
Before:
```text
function count_by_key(keys):
    t = map()
    for k in keys: t.set(k, (t.get(k) or 0) + 1)         // grows, is rehashed, leaves the cache
    return entries(t)
```
After:
```text
function count_by_key(keys):
    t = map()                                // never more than LOCAL entries: fits in the fast cache
    parts = array_of_lists(64)
    for k in keys:
        if not t.has(k) and len(t) == LOCAL: spill(t, parts)
        t.set(k, (t.get(k) or 0) + 1)
    spill(t, parts)
    out = []
    for p in parts: out.extend(merge(p))     // adds up entries of the same key; one part at a time in cache
    return out
function spill(t, parts):
    for [k, n] in entries(t): parts[hash(k) >> 26].append([k, n])        // upper 6 of 32 bits
    t.clear()
// 1,000,000 rows: 2.4x for 1,000 keys, 1.15-1.26x for 3,000,000 keys (LOCAL = 4,096)
// nearly unique keys: append each row to its part at once and skip the table, 1.6-1.8x; 0.3x for few keys
```

## duckdb-011 — Size hash tables from known counts and store hashes so growth never rehashes keys

### Generic form
Before:
```text
function grow(t):
    big = new_table(2 * length(t.head))
    for e in t.head:
        while e is not none:
            next = e.next
            b = hash64(e.key) & (length(big.head) - 1)     // reads and hashes every key again
            e.next = big.head[b];  big.head[b] = e;  e = next
    return big
```
After:
```text
function grow(t):                      // e.hash was stored when the row was inserted
    big = new_table(2 * length(t.head))
    for e in t.head:
        while e is not none:
            next = e.next
            b = e.hash & (length(big.head) - 1)            // the key is not touched
            e.next = big.head[b];  big.head[b] = e;  e = next
    return big
// better still: collect the rows first and allocate the slots once the count is known
// whole build 1.05-1.2x faster with 8-byte keys, 1.25-1.4x with 40-byte keys; costs 8 bytes a row
```

## duckdb-012 — Exploit key uniqueness and existence-only semantics in joins

### Generic form
Before:
```text
function count_matching(probe, build):       // is there a partner? which one does not matter
    chains = new_chains()
    for i in 0..len(build): chains.add(build[i], i)   // every row, repeated keys too
    n = 0
    for k in probe:
        if chains.first(k) != null: n += 1
    return n
```
After:
```text
function count_matching(probe, build):
    seen = new_set()
    for k in build: seen.add(k)              // each key once: a table as small as the number of keys
    n = 0
    for k in probe:
        if seen.has(k): n += 1
    return n
// 1.0-3.0x, varying from run to run, for 40,000 rows with 400 distinct keys and 2,000 probes
// no gain in the table when nearly all keys differ
```

## duckdb-013 — Join on inequalities by sorting and sweeping, not by nested loops

### Generic form
Before:
```text
function f(ranges, keys):            // all pairs (i, j) with lo <= keys[j] < hi
    out = []
    for i in 0..length(ranges):
        for j in 0..length(keys):
            if ranges[i].lo <= keys[j] and keys[j] < ranges[i].hi: out.append((i, j))
    return out
```
After:
```text
function f(ranges, keys):
    out = [];  start = 0
    P = [(ranges[i].lo, ranges[i].hi, i) for i in 0..length(ranges)];  sort(P)
    K = [(keys[j], j) for j in 0..length(keys)];  sort(K)
    for (lo, hi, i) in P:
        while start < length(K) and K[start][0] < lo: start += 1    // never moves back
        s = start
        while s < length(K) and K[s][0] < hi:
            out.append((i, K[s][1]));  s += 1
    return out
// pairs come out in another order; still quadratic if most pairs match
// with 3-5 rows on one side the two sorts cost 5-10x more than the nested loop
```

## duckdb-014 — Update state incrementally as a window slides instead of recomputing it

### Generic form
Before:
```text
function f(v, W):                    // distinct values among the last W rows, per row
    out = []
    for i in 0..length(v):
        out.append(length({x for x in v[max(0, i-W+1) : i+1]}))    // whole frame per row
    return out
```
After:
```text
function f(v, W):                      // W >= 1
    out = [];  distinct = 0;  count = hash_map()
    for i in 0..length(v):
        count[v[i]] = count.get(v[i], 0) + 1       // value entering the frame
        if count[v[i]] == 1: distinct += 1
        if i >= W:
            count[v[i-W]] -= 1                     // value leaving it
            if count[v[i-W]] == 0: distinct -= 1
        out.append(distinct)
    return out
// 5x at W = 8, 600x at W = 1000; a sliding integer sum gained 4x and 80-140x
// needs an operation that can be undone: not MIN or MAX; floating-point sums drift
```

### liquid-dsp d5f541a9b 2011-02-10 · `src/filter/src/autocorr.c` · `AUTOCORR(_get_energy)`
Signal: a function that reads an entire sliding window and sums all elements every time a total is needed, while elements are pushed one at a time.
Source: https://github.com/jgaeddert/liquid-dsp/commit/d5f541a9b (MIT)
Before:
```c
void AUTOCORR(_push)(AUTOCORR() _q, TI _x)
{
    /* ... */
    windowf_push(_q->we2, crealf( _x*conjf(_x) ));
}

float AUTOCORR(_get_energy)(AUTOCORR() _q)
{
    // normalize by energy (slow method)
    unsigned int i;
    float e2 = 0.0f;
    float * r;
    windowf_read(_q->we2, &r);
    for (i=0; i<_q->window_size; i++)
        e2 += r[i];
    return e2;
}
```
After:
```c
void AUTOCORR(_push)(AUTOCORR() _q, TI _x)
{
    /* ... */
    float e2 = creal( _x*conj(_x) );
    _q->e2_sum -= _q->we2[ _q->ie2 ];
    _q->e2_sum += e2;
    _q->we2[ _q->ie2 ] = e2;
    _q->ie2 = (_q->ie2+1) % _q->window_size;
}

float AUTOCORR(_get_energy)(AUTOCORR() _q)
{
    return _q->e2_sum;
}
```

### liquid-dsp 71ffde866 2012-12-18 · `src/equalization/src/eqlms.c` · `EQLMS(_step)`
Signal: a loop that sums all elements of a fixed-length sliding window every time a new sample arrives or a result is needed.
Source: https://github.com/jgaeddert/liquid-dsp/commit/71ffde866 (MIT)
Before:
```c
// push: store |x|^2 in a window
windowf_push(_eq->ex2_buffer, crealf(_x*conj(_x)));

// step: re-sum the window every time
float *x2, ex2=0.0f;
windowf_read(_eq->ex2_buffer, &x2);
for (i=0; i<p; i++)
    ex2 += x2[i];

for (i=0; i<p; i++)
    _eq->w1[i] = _eq->w0[i] + (_eq->mu)*conj(alpha)*r[i]/ex2;
```
After:
```c
// push: update running sum in O(1)
float x2_n = crealf(_x * conjf(_x));    // newest |x|^2
float x2_0;                             // oldest |x|^2
wdelayf_read(_eq->x2, &x2_0);
wdelayf_push(_eq->x2, x2_n);
_eq->x2_sum = _eq->x2_sum + x2_n - x2_0;

// step: use the maintained sum directly
for (i=0; i<p; i++)
    _eq->w1[i] = _eq->w0[i] + (_eq->mu)*conj(alpha)*r[i]/_eq->x2_sum;
```

### Opus 64ba502e 2013-05-25 · `celt/pitch.c` · `remove_doubling`
Signal: a loop over candidate offsets that, for each offset, recomputes the sum of squares of an N-sample window shifted by that offset.
Source: https://github.com/xiph/opus/commit/64ba502e (BSD-3-Clause)
Before:
```c
for (k=2;k<=15;k++)
{
   /* ... compute T1, T1b ... */
   xy=yy=0;
   for (i=0;i<N;i++)
   {
      xy = MAC16_16(xy, x[i], x[i-T1]);
      yy = MAC16_16(yy, x[i-T1], x[i-T1]);
      xy = MAC16_16(xy, x[i], x[i-T1b]);
      yy = MAC16_16(yy, x[i-T1b], x[i-T1b]);
   }
   /* ... */
}
```
After:
```c
ALLOC(yy_lookup, maxperiod+1, opus_val32);
yy_lookup[0] = xx;
yy=xx;
for (i=1;i<=maxperiod;i++)
{
   yy = yy+MULT16_16(x[-i],x[-i])-MULT16_16(x[N-i],x[N-i]);
   yy_lookup[i] = MAX32(0, yy);
}
for (k=2;k<=15;k++)
{
   /* ... compute T1, T1b ... */
   xy=0;
   for (i=0;i<N;i++)
   {
      xy = MAC16_16(xy, x[i], x[i-T1]);
      xy = MAC16_16(xy, x[i], x[i-T1b]);
   }
   yy = yy_lookup[T1] + yy_lookup[T1b];
   /* ... */
}
```

## duckdb-015 — Answer arbitrary range queries with precomputed trees

### Generic form
Before:
```text
function query(v, a, b):             // maximum of v[a] to v[b-1]
    m = -infinity
    for i in a..b: m = max(m, v[i])
    return m
```
After:
```text
function build(v):                     // tree in one array; leaves at n to 2n-1
    n = length(v);  t = array(n) + v
    for i in n-1 down to 1: t[i] = max(t[2*i], t[2*i+1])
    return t
function query(t, a, b):
    n = length(t) div 2;  a += n;  b += n;  m = -infinity
    while a < b:
        if a & 1: m = max(m, t[a]);  a += 1
        if b & 1: b -= 1;  m = max(m, t[b])
        a = a div 2;  b = b div 2
    return m
// for operations where order matters, collect the left and right parts separately
// 100k rows: 1.9x for ranges up to 300, 50x up to 50k
// slower for ranges up to 16 (0.5x) or when only a few ranges are asked for (0.3x)
```

## duckdb-017 — Use small probabilistic sketches for counts and heavy hitters

### Generic form
Before:
```text
function f(values):                  // number of distinct values
    seen = hash_set()
    for x in values: seen.add(x)           // memory grows with the answer
    return length(seen)
```
After:
```text
function f(values):                    // HyperLogLog with M = 2^B one-byte registers
    M = 1 << B;  rank = array(M)
    for x in values:
        h = hash64(x);  i = h >> (64 - B)
        r = 64 - B - bit_width(h & ((1 << (64 - B)) - 1)) + 1  // leading zeros of the rest, plus 1
        if r > rank[i]: rank[i] = r
    e = 0.7213 / (1 + 1.079 / M) * M * M / sum(2.0 ** -r for r in rank)
    empty = rank.count(0)
    if e <= 2.5 * M and empty > 0: e = M * ln(M / empty)       // small counts
    return round(e)
// typical error 1.04 / sqrt(M): 1.6% for 4 KB; merge two sketches by taking the larger register
// 16-22x at 4M distinct, 2-3x at 4M rows of 100 values, no gain at 1000 rows
```

## duckdb-018 — Drive substring search with memchr and recognize pattern shapes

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
i = 0
loop:
    i = find_byte(h, p[0], from i)      // compares 16+ bytes at a time
    if i is none or i > len(h)-len(p): return none
    if h[i .. i+len(p)] == p: return i
    i += 1
```

## duckdb-019 — Build indexes bulk-wise from (approximately) sorted input

### Generic form
Before:
```text
function build(keys):
    tree = new_tree()
    for k in keys: tree.insert(k)            // a search from the root, and splits, per key
    return tree
```
After:
```text
function build(keys):
    s = sort(keys)
    return tree_from_sorted(s)               // fills the leaves left to right, then the levels above
// 3.7x for 20,000 random integers, 1.65-1.7x for 100
// sorting first but still inserting one by one: 1.26x at 20,000, 0.73-0.76x at 100
```

## duckdb-021 — Partition a batch with counting sort into one selection array

### Generic form
Before:
```text
for i in 0..n:
    append(buffer[part[i]], i)      # one growing buffer per partition
for p in 0..P: emit(p, buffer[p])
```
After:
```text
start[0..P+1] = 0
for i in 0..n: start[part[i] + 1] += 1
for p in 0..P: start[p + 1] += start[p]
next = copy of start[0..P]
for i in 0..n:
    sel[next[part[i]]] = i
    next[part[i]] += 1
for p in 0..P: emit(p, sel[start[p] .. start[p + 1]])
```

## duckdb-022 — Compute a position directly instead of walking to it

### Generic form
Before:
```text
function skip(r, count):             // width-bit values packed back to back
    for i in 0..count:
        r.bit += r.width
        while r.bit >= 64:
            r.bit -= 64
            r.word += 1
```
After:
```text
function skip(r, count):
    at = r.word * 64 + r.bit + count * r.width
    r.word = at >> 6
    r.bit = at & 63
// constant time: several hundred times for 1,000 values
// only while every value has the same width; add up the block sizes when it changes per block
```

## duckdb-023 — Use known-better algorithms for big-number arithmetic and conversion

### Generic form
Before:
```text
function parse_big(digits):                  // decimal digits into 64-bit words, lowest first
    words = []
    for d in digits:
        carry = d
        for i in 0..len(words):
            t = words[i] * 10 + carry
            words[i] = wrap64(t)
            carry = t >> 64
        if carry > 0: words.append(carry)
    return words
```
After:
```text
function parse_big(digits):
    words = []
    at = 0
    while at < len(digits):
        n = min(18, len(digits) - at)        // 18 digits fit in one word
        carry = 0
        for d in digits[at..at + n]: carry = carry * 10 + d
        for i in 0..len(words):
            t = words[i] * power10(n) + carry         // 128-bit product
            words[i] = wrap64(t)
            carry = t >> 64
        if carry > 0: words.append(carry)
        at += n
    return words
// 2.2x for 32 digits, 6.6-6.8x for 512
// multiplying by 64-bit words in place of 8-bit ones: 5.6x at 128 bits, 33-35x at 2,048 bits
```

## duckdb-025 — Read and carry only the columns that are still needed

### Generic form
Before:
```text
function filter_rows(columns, needed):       // keep rows with columns[0][i] < 1000
    out = []
    for c in columns:
        append(out, [])
    for i in 0..len(columns[0]):
        if columns[0][i] < 1000:
            for c in 0..len(columns):        // carries columns that nobody reads later
                append(out[c], columns[c][i])
    return out
```
After:
```text
function filter_rows(columns, needed):       // needed[c]: read by a later step
    out = []
    for c in columns:
        append(out, [])
    for i in 0..len(columns[0]):
        if columns[0][i] < 1000:
            for c in needed:
                append(out[c], columns[c][i])
    return out
// 4.0-4.4x when 1 of 10 columns is needed later; the same saving returns in joins and sorts
// the filter column itself is not carried unless it is listed in needed
```

## duckdb-026 — Keep per-block min/max summaries and skip blocks that cannot match

### Generic form
Before:
```text
for block in blocks:
    for x in block: if lo <= x <= hi: emit(x)
```
After:
```text
for block in blocks:                     // min and max stored when the block is written
    if block.max < lo or block.min > hi: continue
    for x in block: if lo <= x <= hi: emit(x)
// needs data sorted or clustered on x; on random data nothing is skipped
```

## duckdb-027 — Rewrite predicates into forms that block-skipping can use

### Generic form
Before:
```text
function count_year(blocks, y):              // block: {rows, low, high}
    n = 0
    for b in blocks:
        for t in b.rows:
            if year_of(t) == y:              // no index or block statistics can use this
                n += 1
    return n
```
After:
```text
function count_year(blocks, y):
    from = start_of_year(y)                  // year_of never decreases, so it maps to one range
    to = start_of_year(y + 1)
    n = 0
    for b in blocks:
        if b.high >= from and b.low < to:    // else skip the block unread
            for t in b.rows:
                if t >= from and t < to:
                    n += 1
    return n
// 170-270x for one year out of 23 in data stored in time order
// data in random order skips nothing; the cheaper test per row remains
// compute the range in the time zone that year_of uses
```

## duckdb-028 — Order joins by cost with exact search, bounded by a budget

### Generic form
Before:
```text
function order_joins(t):                 // in the order in which they were written
    p = {set: 1, rows: t.rows[0], cost: 0}
    for i in 1..t.n:
        p = join(t, p, {set: 1 << i, rows: t.rows[i], cost: 0})
    return p
```
After:
```text
function order_joins(t):                 // t.n: at most 12, above that use sqlite-028
    best = filled(1 << t.n, none)
    for i in 0..t.n:
        best[1 << i] = {set: 1 << i, rows: t.rows[i], cost: 0}
    for s in 1..(1 << t.n):              // every part of s is a smaller number: done before
        a = (s - 1) & s
        while a > 0:
            b = s ^ a
            if a > b and best[a] != none and best[b] != none and connected(t, a, b):
                p = join(t, best[a], best[b])
                if best[s] == none or p.cost < best[s].cost:
                    best[s] = p
            a = (a - 1) & s              // the next smaller part of s
    return best[(1 << t.n) - 1]          // none if the tables are not all connected
// counted, 8 tables, random sizes: cost compared with the best order: as written 13.8x, 1 plan at
// each step 1.4x, 8 plans (sqlite-028) 1.0x, this 1x; joins tried: 28, 118 and 214
```

## duckdb-030 — Pick the build side by size, and by what it lets you filter

### Generic form
Before:
```text
function join(left, right, emit):            // equal keys, right side always builds
    table = {}
    for r in right:
        if not has(table, r.key):
            table[r.key] = []
        append(table[r.key], r)
    for l in left:
        if has(table, l.key):
            for r in table[l.key]:
                emit(l, r)
```
After:
```text
function join(left, right, emit):
    swap = len(left) < len(right)            // estimates before the run, real counts if known
    build = right
    probe = left
    if swap:
        build = left
        probe = right
    table = make_table(build)                // key -> list of rows; stays in cache if small
    for p in probe:
        if has(table, p.key):
            for b in table[p.key]:
                if swap:
                    emit(b, p)
                else:
                    emit(p, b)
// 3.7-3.9x when the table is built on 200 instead of 100,000 rows
// differs: other order of the results. Outer joins need the mirrored join type
```

## duckdb-031 — Pass runtime join filters sideways into the probe-side scan

### Generic form
Before:
```text
function hash_join(build, probe, emit):
    table = hash_table(build)
    for r in probe:                       // every row is read, decoded and hashed
        for b in table.find(r.key): emit(r, b)
```
After:
```text
function hash_join(build, probe, emit):   // integer keys, 0 or larger, in a moderate range
    table = hash_table(build)
    low = min_key(build); high = max_key(build)
    bits = bitmap_of(build, low, high)    // one bit per possible key; else a Bloom filter
    for r in probe:                       // low and high go into the scan: it skips whole blocks
        if r.key < low or r.key > high: continue
        if not bits.has(r.key - low): continue
        for b in table.find(r.key): emit(r, b)
// 10,000 keys, 1% of the probe rows match: bitmap 17-19x, row by row and with a slow hash
// the range alone: 17-19x when the keys are clustered, 0.97x when they cover the whole range
// useless when most probe rows match: watch the pass rate and switch the filter off
```

## duckdb-032 — Publish a tightening Top-N boundary as a live scan filter

### Generic form
Before:
```text
for block in blocks:
    for i in block: offer(heap, key[i], i)           // keeps the k smallest
```
After:
```text
bound = +infinity
for block in blocks:
    if heap is full and block.min >= bound: continue // block cannot improve the result
    for i in block:
        if heap is not full or key[i] < bound:
            offer(heap, key[i], i)
            if heap is full: bound = largest key in heap
```

## duckdb-033 — Push predicates, projections, casts and field extraction into the data source

### Generic form
Before:
```text
function read_rows(file, test, columns):
    out = []
    for g in file.groups:
        rows = decode_all(g, columns)    // also the wide columns of rows that are dropped
        for r in rows:
            if test.passes(r[test.column]):
                append(out, r)
    return out
```
After:
```text
function read_rows(file, test, columns):
    out = []
    for g in file.groups:
        keys = decode(g, test.column)
        chosen = []
        for i in 0..len(keys):
            if test.passes(keys[i]):
                append(chosen, i)
        if len(chosen) == 0:
            continue                     // the other columns are not even read
        parts = {}
        for c in columns:
            parts[c] = decode_rows(g, c, chosen)
        for i in 0..len(chosen):
            append(out, row_from(parts, i))
    return out
// counted, about a tenth of the rows pass: 13,020 instead of 30,519 values decoded
// if most rows pass, decoding by row numbers is slower than decoding all; a test that can fail with
// an error must not see more rows than before
```

## duckdb-034 — Late materialization: choose rows on narrow data, then fetch wide rows by id

### Generic form
Before:
```text
heap = the k best full rows              // wide rows read and moved
for row in table: offer(heap, row.key, row)
```
After:
```text
heap = the k best (key, row_id)          // reads only the key column
for i in 0..n: offer(heap, key[i], i)
for (key, id) in sorted(heap): emit(fetch_row(id))
```

## duckdb-035 — Propagate value statistics to select cheaper kernels

### Generic form
Before:
```text
function total(values):
    s = to_int128(0)
    for v in values:
        s = add_checked_128(s, v)            // could overflow, for all we know
    return s
```
After:
```text
function total(values, statistics):          // {min, max} of the column, exact or too wide
    m = max(abs(statistics.min), abs(statistics.max))
    if len(values) == 0 or m <= floor(MAX_INT64 / len(values)):      // proof for the whole sum
        s = 0                                // 64 bits, no checks: the loop can be vectorised
        for v in values:
            s += v
        return to_int128(s)
    s = to_int128(0)
    for v in values:
        s = add_checked_128(s, v)
    return s
// 5.0-5.2x for 100,000 values below 10,000
// statistics that are too narrow give wrong sums without any error: update them on every write
```

## duckdb-036 — Prove predicates and subtrees trivial, then delete them

### Generic form
Before:
```text
function count_where_less(column, limit):
    n = 0
    for v in column.values:
        if v < limit:
            n += 1
    return n
```
After:
```text
function count_where_less(column, limit):    // column: {values, min, max}, no nulls
    if len(column.values) == 0 or column.min >= limit:
        return 0                             // proved false: the data is not read
    if column.max < limit:
        return len(column.values)            // proved true: the filter is gone
    n = 0
    for v in column.values:
        if v < limit:
            n += 1
    return n
// 36-38 us saved per 100,000 values when a proof succeeds, two comparisons lost when not
// the statistics must include changes that are not committed yet
```

## duckdb-037 — Answer aggregates from metadata instead of data

### Generic form
Before:
```text
count = 0
for block in blocks:
    for x in block: if lo <= x <= hi: count += 1
```
After:
```text
for block in blocks:
    if block.max < lo or block.min > hi: continue
    if block.min >= lo and block.max <= hi: count += block.rows      // no scan
    else: for x in block: if lo <= x <= hi: count += 1
// the stored counts, min and max must be exact
```

## duckdb-038 — Compute shared subexpressions and subplans once

### Generic form
Before:
```text
function run(rows, expressions):             // evaluates each tree completely
    out = []
    for r in rows:
        line = []
        for e in expressions:
            append(line, evaluate(e, r, []))
        append(out, line)
    return out
```
After:
```text
function share(e, list, seen):               // returns e with inner nodes replaced by slot numbers
    if e.op == "column" or e.volatile:
        return e                             // random() must run once per use
    args = []
    for a in e.args:
        append(args, share(a, list, seen))
    k = signature(e.op, args)                // equal text for equal trees
    if not has(seen, k):
        seen[k] = len(list)
        append(list, {op: e.op, args: args})
    return {op: "slot", index: seen[k]}
function run(rows, expressions):
    list = []
    seen = {}
    roots = []
    for e in expressions:
        append(roots, share(e, list, seen))
    return evaluate_rows(rows, list, roots)  // per row: the list in order, then the roots
// 2.0x for a string function used twice; planning costs one pass over the expressions
// parts under a condition may be evaluated now although the condition is false: leave them out
```

## duckdb-039 — Rewrite aggregates algebraically into cheaper or shared primitives

### Generic form
Before:
```text
for k in 0..90: result[k] = sum(x[i] + k for i in 0..n)
```
After:
```text
s = sum(x[i] for i in 0..n)              // one pass
for k in 0..90: result[k] = s + k * n    // n counts the non-null rows
// not for floats or types where the sum can overflow
```

## duckdb-040 — Aggregate early: push partial aggregation below joins, and derive coarse groupings from fine ones

### Generic form
Before:
```text
for f in facts:
    for d in matches(f.key):             // the join multiplies the rows
        total[d.group] += f.value
```
After:
```text
for f in facts: partial[f.key] += f.value            // collapse before the join
for (key, value) in partial:
    for d in matches(key): total[d.group] += value
// no use when f.key is nearly unique
```

## duckdb-041 — Choose the physical algorithm from estimated sizes, using thresholds

### Generic form
Before:
```text
function count_matches(left, right):
    table = make_hash_set(right)             // allocates, even for a handful of keys
    n = 0
    for k in left:
        if has(table, k):
            n += 1
    return n
```
After:
```text
function count_matches(left, right):         // keys in right are unique
    n = 0
    if len(left) * len(right) <= SMALL:      // from a benchmark of the two loops
        for k in left:
            for r in right:
                if r == k:
                    n += 1
        return n
    table = make_hash_set(right)
    for k in left:
        if has(table, k):
            n += 1
    return n
// nested loop, 4 x 4 keys: 19-24x against a general hash map, 5-6x against a flat table
// 64 x 64 keys: still 3.6-7.7x against the general map, but 0.3-0.6x against the flat table
// so the limit depends on the implementation: measure again when one of them changes
```

## duckdb-042 — Turn a large literal IN-list into a hash semi-join

### Generic form
Before:
```text
for row in rows:
    if any(row.x == c for c in list): emit(row)
```
After:
```text
if length(list) is large:
    set = hash set of list               // built once
    for row in rows: if row.x in set: emit(row)
else:
    compare with each value              // faster for 16 values or fewer here
```

## duckdb-043 — Eliminate operators whose effect is provably nil

### Generic form
Before:
```text
function run_plan(p):
    return run(p)                        // also a join whose columns nobody reads
```
After:
```text
function simplify(p, wanted, ordered):   // wanted: columns that are read above this step; ordered:
    if p.kind == "count":                // whether the step above sees the order of the rows
        p.input = simplify(p.input, [], false)
        return p
    if p.kind == "sort":
        if not ordered:
            return simplify(p.input, wanted, false)
        p.input = simplify(p.input, union(wanted, p.keys), false)
        return p
    if p.kind == "left join":            // keeps each row of p.left once if the key is unique
        if p.right.unique_key == p.right_key and not overlaps(wanted, p.right.columns):
            return simplify(p.left, wanted, ordered)
        p.left = simplify(p.left, union(wanted, [p.left_key]), ordered)
        return p
    return p
function run_plan(p):
    return run(simplify(p, p.columns, true))
// counted, 400 random plans: 319 instead of 600 joins and sorts; timed, 400,000 rows: without the
// join 17-19x faster, without the sort 24-29x
// unique must be guaranteed by a constraint; that the data looks unique today is not enough
```

## duckdb-044 — Rewrite general operations into specialized primitives at plan time

### Generic form
Before:
```text
for s in strings: if like(s, "abc%"): emit(s)        // general matcher per row
```
After:
```text
// once, at plan time
if the pattern is literal text followed by one trailing '%', without '_' or escapes:
    prefix = the literal text
    for s in strings: if s starts with prefix: emit(s)
else:
    for s in strings: if like(s, pattern): emit(s)
```

## duckdb-045 — Order predicates by estimated cost so cheap ones run first

### Generic form
Before:
```text
filter(rows, name matches '%ab%cd%' and k < 10)      // evaluated in written order
```
After:
```text
// at plan time give each term a cost: compare 5, cast 200, pattern match 1000, ...
sort the terms by cost
filter(rows, k < 10 and name matches '%ab%cd%')
// no gain when the cheap term keeps almost every row
```

## duckdb-046 — Exploit existing partitioning and clustering of the data

### Generic form
Before:
```text
function sums(keys, values, emit):           // equal keys are stored next to each other
    table = {}
    for i in 0..len(keys):
        if not has(table, keys[i]):
            table[keys[i]] = 0
        table[keys[i]] += values[i]
    for k in keys_of(table):
        emit(k, table[k])
```
After:
```text
function sums(keys, values, emit):
    i = 0
    while i < len(keys):
        k = keys[i]
        s = 0
        while i < len(keys) and keys[i] == k:
            s += values[i]
            i += 1
        emit(k, s)                           // complete: nothing is kept in memory
// 5.4x for 10,000 groups of 10 rows
// only with a guarantee that a key never returns later, else the group is reported twice
```

## duckdb-047 — Fold constants and cast the constant, not the column

### Generic form
Before:
```text
for row in rows:
    if to_float(row.x) < 501.0: emit(row)            // casts every row
```
After:
```text
c = to_integer(501.0)                                // exact, so order is preserved
for row in rows:
    if row.x < c: emit(row)
// do not rewrite when the cast loses information
```

## duckdb-049 — Evaluate each later step only on the rows still undecided

### Generic form
Before:
```text
for i in 0..n:
    if test_a(i) and test_b(i) and expensive(i):   // unpredictable branches
        emit(i)
```
After:
```text
for each batch of rows:
    k = 0
    for i in batch: sel[k] = i; k += test_a(i)        // branch-free append
    j = 0
    for q in 0..k: i = sel[q]; sel[j] = i; j += test_b(i)
    for q in 0..j: if expensive(sel[q]): emit(sel[q])
// best near 50% selectivity; at a few percent, plain short-circuit is faster
```

## duckdb-050 — Skip work whose result cannot change the output

### Generic form
Before:
```text
function update_row(t, row, values):
    delete_from_indexes(t, row)
    write_row(t, row, values)
    insert_into_indexes(t, row)
```
After:
```text
function update_row(t, row, values):     // a trigger on updates still has to see the row
    changed = false
    keys_changed = false
    for column, v in values:
        if row[column] != v:
            changed = true
            if t.indexed[column]:
                keys_changed = true
    if not changed:
        return
    if keys_changed:
        delete_from_indexes(t, row)
    write_row(t, row, values)
    if keys_changed:
        insert_into_indexes(t, row)
// counted, 40% of the updates change nothing, 5% change a key: 2,045 instead of 9,000 writes
// reading the old row must be cheap; keep the write if it is wanted for its own sake, for a time
// stamp or a lock
```

## duckdb-051 — Skip pipeline phases whose output will not be used

### Generic form
Before:
```text
function handle(db, request):
    plan = optimize(bind(parse(request.text)))
    if request.only_describe:
        return plan.columns
    return execute(plan)
```
After:
```text
function handle(db, request):
    if request.creates != none and exists(db, request.creates) and request.if_missing:
        return DONE                      // the source of the new table is not looked at
    p = db.prepared[request.text]
    if p == none or p.schema_version != db.schema_version:
        p = {bound: bind(parse(request.text)), plan: none, schema_version: db.schema_version}
        db.prepared[request.text] = p
    if request.only_describe:
        return p.bound.columns           // types are known here, no plan is needed
    if p.plan == none:
        p.plan = optimize(p.bound)
    return execute(p.plan)
// counted, 20 texts, 30% only described: 40 instead of 1,000 optimized plans, 80 instead of 2,000
// steps of parsing and binding
// the kept statements need a limit; plans that depend on the values may have to be made again
```

## duckdb-052 — Keep summary flags so one check stands for many items

### Generic form
Before:
```text
function sum_visible(values, deleted_at, snapshot):
    s = 0
    for i in 0..len(values):                 // 0 means "not deleted"
        if deleted_at[i] == 0 or deleted_at[i] > snapshot: s += values[i]
    return s
```
After:
```text
function sum_visible(values, deleted_at, block_has_deletes, snapshot):
    s = 0
    for b in 0..len(block_has_deletes):      // blocks of 2,048 rows; the row count is a multiple of it
        rows = b * 2048 .. (b + 1) * 2048
        if not block_has_deletes[b]:
            for i in rows: s += values[i]
        else:
            for i in rows:
                if deleted_at[i] == 0 or deleted_at[i] > snapshot: s += values[i]
    return s
// 7-9x when 0 to 3% of the blocks contain deletes, 18-26x with AVX-512
// a tie when every block contains one
```

## duckdb-053 — Bound exploratory work: sample by block, and draw only what you need

### Generic form
Before:
```text
for row in rows:                             // Bernoulli sample
    if random() < fraction: sample.append(row)
```
After:
```text
BLOCK = 100
for b in 0 .. ceil_div(len(rows), BLOCK):
    if random() < fraction:                  // one random number per block
        sample.append_all(rows[b * BLOCK .. min((b + 1) * BLOCK, len(rows))])
// 91-111x for 10,000 to 1,000,000 rows
// a different sample: the same expected size, but neighbours come together,
// so it is a poor sample when nearby rows are alike
```

## duckdb-054 — Hand out results that materialize on access

### Generic form
Before:
```text
function to_host(column):
    out = []
    for i in 0..column.count:                // one string object per row
        out.append(new_string(column.bytes[column.offset[i] .. column.offset[i + 1]]))
    return out
```
After:
```text
function to_host(column): return Proxy(column)       // keeps the native buffers alive
function get(proxy, i):
    c = proxy.column
    return new_string(c.bytes[c.offset[i] .. c.offset[i + 1]])
// reads of 1% of the rows 160x, 50% 2.7x, each row once 1.4x
// loses when rows are read again: 0.4x at three reads per row; keep the converted value in that case
```

## duckdb-055 — Group many small operations so fixed per-call costs are paid once

### Generic form
Before:
```text
function add_rows(table, rows):              // called by every worker
    for r in rows:
        lock(table.mutex)
        append(table.rows, r)
        unlock(table.mutex)
```
After:
```text
function add_rows(table, rows):
    if len(rows) == 0:
        return
    lock(table.mutex)                        // once per batch, not once per row
    extend(table.rows, rows)
    unlock(table.mutex)
// batches of 256: 21-55x with 8 threads (330-415 ns -> 8-16 ns per row), 2.3-3.2x with one
// rows of one batch now stay together; before, those of several threads could mix
// sorting by target only pays when the sort is cheaper than the misses it saves:
// sorting 1M random updates of a 64 MB table first took 1.7 times as long
```

## duckdb-056 — Replace many small sorts with one large sort keyed by group

### Generic form
Before:
```text
function sort_groups(rows):                  // (group, value); values are 32-bit
    buffers = one list per group
    for (g, v) in rows: buffers[g].append(v)
    for b in buffers:
        sort(b)
        emit(b)
```
After:
```text
function sort_groups(rows):
    keys = [(g << 32) | v for (g, v) in rows]              // 64-bit keys, group first
    sort(keys)
    for each run of keys with equal high half: emit(low halves of the run)
// 65,536 rows: 2.6x with 3 rows per group, 1.06-1.09x with 128
// loses a little (0.93x) with 4,096 rows per group; groups without rows emit nothing here
```

## duckdb-057 — Keep setup alive across iterations of an iterative computation

### Generic form
Before:
```text
function iterate(steps):
    for rows in steps:
        table = new hash table
        for r in rows: table.insert(r)
        use(table)
```
After:
```text
function iterate(steps):
    table = new hash table
    for rows in steps:
        table.clear()                        // keeps the capacity
        for r in rows: table.insert(r)
        use(table)
// 64 iterations: 3.3x with 8 rows each, 3.75x with 1,000
// clear costs time in proportion to the capacity: after one huge step, small steps pay for it
```

## duckdb-058 — Represent a filtered subset as an index list, not a copy

### Generic form
Before:
```text
function totals(cols, key, limit):   // keep rows with key < limit, then sum each column
    kept = lists(len(cols))
    for c in 0..len(cols):
        for i in 0..len(key):
            if key[i] < limit: kept[c].append(cols[c][i])      // copies every column
    out = []
    for c in kept:
        s = 0
        for x in c: s += x
        out.append(s)
    return out
```
After:
```text
function totals(cols, key, limit):
    rows = array(len(key), 0); n = 0
    for i in 0..len(key):
        rows[n] = i                  // always write, advance only when kept
        if key[i] < limit: n += 1
    out = []
    for c in cols:
        s = 0
        for i in rows[0..n]: s += c[i]
        out.append(s)
    return out
// 1.0-1.1x when each column is read once afterwards
// loses with 8 later passes over the kept rows: 0.3-0.4x at 50-98% kept, 0.6-0.95x at 2%: compact first
```

## duckdb-060 — Fixed-size string headers with an inline prefix (short strings fully inline)

### Generic form
Before:
```text
equal(a, b):
    return a.length == b.length and bytes_equal(a.pointer, b.pointer, a.length)
```
After:
```text
header (16 bytes) = length, first 4 bytes, then rest of a short string or pointer
// short strings: zero-padded, no heap
equal(a, b):
    if first 8 bytes of a and b differ: return false     // length + prefix
    if a.length <= 12: return last 8 bytes of a and b are equal
    return bytes_equal(a.pointer, b.pointer, a.length)
```

## duckdb-061 — Keep NULLs in a separate, lazily allocated bitmap where "absent" means "all valid"

### Generic form
Before:
```text
function sum(col):                   // {valid, value} pairs, 16 bytes each
    s = 0
    for x in col:
        if x.valid: s += x.value
    return s
```
After:
```text
function sum(values, mask):          // mask is none when nothing is missing, else 1 bit per value
    s = 0
    if mask == none:
        for v in values: s += v
        return s
    for i in 0..len(values):
        s += values[i] & -((mask[i >> 6] >> (i & 63)) & 1)     // 0 or all ones, no branch
    return s
// no missing values: 5.8-8.4x; 10% missing: a tie with SSE2, 5x with AVX-512
// against a separate byte-flag column, 10% missing: 1.1x with SSE2 but 0.6-0.8x with AVX-512
```

## duckdb-062 — Use row-major layout for data accessed by key; give each row one contiguous heap area

### Generic form
Before:
```text
function row_total(cols, rows):      // one array per field; rows are visited by key, in random order
    s = 0
    for r in rows:
        for c in cols: s += c[r]     // one cache line per field
    return s
```
After:
```text
function row_total(table, width, rows):        // fields of one row side by side
    s = 0
    for r in rows:
        at = r * width
        for x in table[at..at + width]: s += x
    return s
// 4.7-5.9x when all 8 fields are read
// loses when one field is wanted: 0.5-0.8x for random rows, 0.06-0.13x for a full scan
```

## duckdb-063 — Store variable-length values as one byte blob plus an offsets array; derive what you can

### Generic form
Before:
```text
strings = array of separately allocated strings
for s in strings: visit(s.bytes, s.length)    // pointer chase per string
```
After:
```text
blob = all bytes back to back;  offsets = n + 1 positions
for i in 0..n:
    visit(blob[offsets[i] .. offsets[i+1]])   // length = difference of offsets
```

## duckdb-064 — Inline small payloads into pointer slots and use spare pointer bits as tags

### Generic form
Before:
```text
struct Text { node* tree }           # every value lives on the heap
length(t) = t.tree == null ? 0 : t.tree.length
```
After:
```text
struct Text { 16 bytes }             # byte 0 = tag
is_tree(t) = tag & 1
length(t)  = is_tree(t) ? pointer_part(t).length : tag >> 1
data(t)    = is_tree(t) ? ... : bytes 1..=15 of the handle
```

## duckdb-065 — Align and pad record fields, but only when something needs alignment

### Generic form
Before:
```text
function layout(fields):
    at = 0
    for f in fields:
        at = round_up(at, 8)
        f.at = at                        // 8 bytes for each flag and short number
        at += f.size
    return round_up(at, 8)
```
After:
```text
function layout(fields):                 // returns the size of the record
    at = 0
    widest = 1
    for f in fields:                     // f.align: 1 if it is read with loads that allow any address
        at = round_up(at, f.align)
        f.at = at
        at += f.size
        widest = max(widest, f.align)
    return round_up(at, widest)          // so that the next record is right as well
// counted, records of 1 to 8 short fields, 3 in 10 with a field that needs alignment: 1.8x
// smaller
```

## duckdb-066 — Co-locate on disk what is read together

### Generic form
Before:
```text
function append_rows(w, batch):
    for c in 0..w.columns:
        for piece in split(encode(batch.column[c]), BLOCK):
            write_block(w.file, piece)   // blocks of all columns take turns
```
After:
```text
function append_rows(w, batch):
    for c in 0..w.columns:
        extend(w.pending[c], batch.column[c])
    w.rows += batch.rows
    if w.rows >= GROUP:                  // e.g. 100,000 rows
        flush_group(w)
function flush_group(w):                 // also at the end
    for c in 0..w.columns:
        for piece in split(encode(w.pending[c]), BLOCK):
            write_block(w.file, piece)   // one column in one run
        clear(w.pending[c])
    w.rows = 0
// counted, 200,000 rows in batches of 1,000, reading 1 of 10 columns: 50 blocks in 2 runs instead
// of 200 in 200
```

## duckdb-067 — Keep data encoded through execution and work once per distinct value

### Generic form
Before:
```text
function upper_all(rows):                    // rows: decoded strings
    return [to_upper(s) for s in rows]
```
After:
```text
function upper_all(codes, dictionary):       // the batch stays encoded
    return codes, [to_upper(s) for s in dictionary]
// 76-119x for 8,192 rows with 16 distinct strings (uppercase, then hash)
// 0.97-1.04x when every row differs
```

## duckdb-068 — Let codecs compete per block: analyze cheaply, pick the smallest, fall back to raw

### Generic form
Before:
```text
function store_block(values):
    return {codec: PACKED, data: encode(PACKED, values)}
```
After:
```text
function store_block(values):            // CODECS: constant, run length, difference, packed
    best = RAW
    size = raw_size(values)
    for c in CODECS:
        s = estimate(c, values, size)    // stops as soon as it is over size; INFINITY: not possible
        if s < size:
            best = c
            size = s
    return {codec: best, data: encode(best, values)}
// counted, columns of 4 kinds, bytes: always packed 2,881, best for each block 1,187
// the smallest is not always the fastest to read: give fast ones a small advantage for hot data
```

## duckdb-069 — Narrow values before materializing them (frame of reference on intermediates)

### Generic form
Before:
```text
function sum_at(times, picks):               // 64-bit values that all lie close together
    s = 0
    for i in picks: s += times[i]
    return s
```
After:
```text
function narrow(times):                      // before the data is buffered; not for an empty list
    base = min_of(times)
    return base, [t - base for t in times]   // stored in the smallest type that holds the range
function sum_at(base, small, picks):
    s = 0
    for i in picks: s += small[i]
    return s + base * len(picks)
// 4,000,000 values in 32 bits: random reads 1.06-1.19x, sorting 1.03-1.12x
// 100,000 values in 16 bits: sum 1.0-1.8x, sorting 1.0x. The sure gain is memory: a half to a quarter
```

## duckdb-070 — Bitpack integers with frame-of-reference and delta modes

### Generic form
Before:
```text
for v in values: emit v as a variable-length integer    // branch per byte
```
After:
```text
for each group of up to 32 values:
    base = min(group)                   // delta mode: value before the group
    d[i] = group[i] - base              // delta mode: group[i] - previous value
    width = bits needed for the OR of all d
    store base, width, then 32 fields of width bits (pad a short group with 0)
decode group:
    unpack[width](packed, d)            // one fixed loop per width, no branches
    out[i] = d[i] + base                // delta mode: running sum from base
    copy only the values that exist in a short last group
```

## duckdb-071 — Dictionary-encode repetitive strings per block, with a purpose-built builder

### Generic form
Before:
```text
function count_equal(values, wanted):
    n = 0
    for s in values:
        if s == wanted: n += 1               // a string comparison per row
    return n
```
After:
```text
function count_equal(codes, dictionary, wanted):
    k = index_of(dictionary, wanted)         // each distinct value is stored, and compared, once
    if k < 0: return 0
    n = 0
    for c in codes:
        if c == k: n += 1
    return n
// filter over 20,000 rows: 20-63x, for 50 as for 20,000 distinct values
// building the dictionary was not timed; with nearly unique values it also saves no space
```

## duckdb-072 — Encode runs, constants and sparse bitmaps compactly

### Generic form
Before:
```text
store every value;  decode by copying or decoding each one
```
After:
```text
encode:
    for v in values:
        if there is a last run and last.value == v: last.count += 1
        else: append run (v, 1)
decode:
    i = 0
    for (v, count) in runs:
        fill out[i .. i+count] with v;  i += count
// larger than raw when values rarely repeat: compare sizes per block, pick one
```

## duckdb-073 — Push filters and row selections into the decoder

### Generic form
Before:
```text
decode every row
for each row: if test(value): emit row
```
After:
```text
run-length data:
    row = 0
    for (v, count) in runs:
        if test(v): emit rows row .. row+count
        row += count
dictionary data:
    pass[c] = test(dictionary[c]) for each entry c
    for each row: if pass[code[row]]: emit row
```

## duckdb-074 — Write each decoder for its common case

### Generic form
Before:
```text
function decode(runs, n):                    // runs: [value, length]
    out = []
    k, left = 0, 0
    for i in 0..n:
        while left == 0:
            left = runs[k][1]
            k += 1
        out.append(runs[k - 1][0])
        left -= 1                            // tested for every value
    return out
```
After:
```text
function decode(runs, n):
    out = array(n + 8, 0)                    // 8 spare places
    at = 0
    for (v, length) in runs:
        end = at + length
        while at < end:
            for i in 0..8: out[at + i] = v   // one or two vector stores, may write past the end
            at += 8
        at = end
    return out[0..n]
// 5.9-6.3x for runs of about 2 and 7.9-9.2x for runs of about 64
// a library fill per run: 8.4-8.7x at 64 but only 0.92-0.94x at 2
```

## duckdb-075 — Use heavyweight compression only where it pays: cold or large values, and adaptively for spill

### Generic form
Before:
```text
function write_column(f, values):
    write(f, gzip(join(values)))         // one value costs the unpacking of all
```
After:
```text
function write_column(f, values):        // values: large, seldom read
    f.index = []
    block = []
    size = 0
    for i in 0..len(values):
        append(block, values[i])
        size += len(values[i])
        if size >= BLOCK or i == len(values) - 1:
            append(f.index, {first: i + 1 - len(block), at: f.pos, sizes: sizes_of(block)})
            write(f, zstd(join(block)))  // advances f.pos
            block = []
            size = 0
function read_value(f, i):
    k = last_not_above(f.index, i)       // binary search by .first
    e = f.index[k]
    data = unzstd(read_block(f, k))
    skip = 0
    for j in 0..i - e.first:
        skip += e.sizes[j]
    return data[skip..skip + e.sizes[i - e.first]]
// timed, 500 values of 1 to 4 KB: one value in 0.07 instead of 1.4 ms; 253 instead of 216 KB
// small values that are read all the time stay unpacked, or get a light encoding
```

## duckdb-076 — Compress strings with a per-block symbol table that keeps each string separately decodable (FSST)

### Generic form
Before:
```text
function read_string(c, i):
    b = c.blocks[c.block_of[i]]
    data = decompress(b)                 // 64 KB for a string of 50 bytes
    return data[c.start[i] .. c.start[i + 1]]
```
After:
```text
function pack(t, s):                     // t.codes: text of 1 to 8 bytes -> code 0 to 254, chosen
    out = []                             // from a sample by length times frequency
    i = 0
    while i < len(s):
        code = none
        for n in 1..=min(8, len(s) - i) down:
            code = t.codes[s[i..i + n]]
            if code != none:
                break
        if code != none:
            append(out, code)
            i += n
        else:
            append(out, 255)             // the next byte stands for itself
            append(out, byte_at(s, i))
            i += 1
    return out
function read_string(c, i):              // needs nothing but its own bytes
    out = ""
    k = c.start[i]
    while k < c.start[i + 1]:
        if c.data[k] == 255:
            out = out + to_char(c.data[k + 1])
            k += 2
        else:
            out = out + c.table.texts[c.data[k]]     // copy 8 bytes, advance by the real length
            k += 1
    return out
// timed, web addresses: one string in 10 ns instead of 50,000 with blocks of 64 KB and LZ, 4.8x
// smaller instead of 2.8x, reading all 3.4x faster; packing 4.5x slower
// equal strings have equal codes, so a search for one packs it once and compares packed bytes: 18x
```

## duckdb-077 — Compress floats by exploiting their structure: XOR with similar neighbours, or recover hidden decimals (Chimp/Patas, ALP)

### Generic form
Before:
```text
store(block)                              // 64 bits for each double
```
After:
```text
function encode(block, scale):            // scale: 100 for prices; sampled per block
    ints = []; exceptions = []
    for (i, x) in indexed(block):
        n = to_integer(round_even(x * scale))
        if same_bits(n / scale, x): append(ints, n)
        else: append(exceptions, [i, x]); append(ints, 0)      // -0.0, NaN and odd values land here
    low = smallest(ints)
    for i in 0..len(ints): ints[i] -= low       // then bit-pack with the width of the largest
    return [low, ints, exceptions]
function decode(low, ints, exceptions, scale):
    out = []
    for n in ints: append(out, (n + low) / scale)
    for e in exceptions: out[e[0]] = e[1]
    return out
// prices with 2 decimals: 17 bits per value; XOR with the previous value: 64
// encoding takes 1.4-2.4x as long as XOR; random doubles are all exceptions: keep such a block raw
```

## duckdb-078 — Allocate once, reset and reuse per batch

### Generic form
Before:
```text
while hasMore():
    line = readLine()                # new string each time
    handle(line)
```
After:
```text
line = new string
while hasMore():
    line.length = 0                  # capacity stays
    readLineInto(line)
    handle(line)
```

## duckdb-079 — Bump-allocate same-lifetime objects from an arena and free them all at once

### Generic form
Before:
```text
for each object of the request: p = heap_allocate(size)
at request end: for each object: free(p)
```
After:
```text
alloc(arena, size):
    p = align(arena.next)
    if p + size > arena.end: return allocate_from_new_block(arena, size)
    arena.next = p + size
    return p
at request end: release the arena's blocks    // no per-object free
```

## duckdb-080 — Use fixed-size slab allocators and block pools for uniform objects

### Generic form
Before:
```text
get():  return heap_allocate(OBJECT_SIZE)
put(p): heap_free(p)
```
After:
```text
slab = N equal slots;  free = one bit per slot, set when free
get():
    w = a word of free that is not zero
    b = count_trailing_zeros(free[w]);  clear bit b of free[w]
    return slab + (w * WORD_BITS + b) * OBJECT_SIZE
put(p):
    i = (p - slab) / OBJECT_SIZE
    set bit i of free
```

## duckdb-081 — Choose and tune the general-purpose allocator, and size requests to its classes

### Generic form
Before:
```text
// default: the system allocator
link(program, system_libc)
```
After:
```text
// one global replacement, no source changes
link(program, thread_caching_allocator, system_libc)
// verify that it is really in use:
assert allocator_version() is not none
// compare wall time and peak memory on real inputs
```

## duckdb-082 — Start small, grow geometrically, and pre-size when the size is known

### Generic form
Before:
```text
out = empty array
for x in input: out.append(f(x))              // regrows and copies as it goes
```
After:
```text
out = empty array with capacity reserved for input.count
for x in input: out.append(f(x))              // one allocation, no copies
```

## duckdb-083 — Allocate on first write; skip side structures nobody uses

### Generic form
Before:
```text
function make_partitions(n):
    parts = []
    repeat n times:
        append(parts, {rows: array(CAPACITY), used: 0})      // full buffer for every partition
    return parts
function add(part, row):                     // used < CAPACITY
    part.rows[part.used] = row
    part.used += 1
```
After:
```text
function make_partitions(n):
    parts = []
    repeat n times:
        append(parts, {rows: none, used: 0})
    return parts
function add(part, row):
    if part.rows == none:                    // readers must accept none when used is 0
        part.rows = array(CAPACITY)
    part.rows[part.used] = row
    part.used += 1
// 18x when 4 of 64 partitions receive rows, 1.0x when all do
```

## duckdb-084 — Build outputs at their final size, in their final place

### Generic form
Before:
```text
tmp = allocate(max_size)
n = encode(input, tmp)
out = allocate(n); copy(out, tmp, n); free(tmp)
```
After:
```text
out = caller_get_buffer(known_size)    # caller may supply its own memory
encode(input, out)
```

## duckdb-085 — Eliminate hidden copies and per-row temporaries

### Generic form
Before:
```text
function hash_ignore_case(s):                // s: bytes
    t = lower(s)                             // a whole copy, only to hash it
    h = SEED
    for c in t:
        h = mix(h, c)
    return h
```
After:
```text
function hash_ignore_case(s):
    h = SEED
    for c in s:
        h = mix(h, lower_byte(c))            // folded on the fly, no copy
    return h
// 4x for 12 bytes, 2x for 40, 1.35x for 400, where hashing itself dominates
```

## duckdb-086 — Route big memory through one buffer manager with a limit, pinning and cheap approximate eviction

### Generic form
Before:
```text
function touch(m, page):                 // m.mutex: one lock for all threads
    lock(m.mutex)
    move_to_end(m.lru, page)
    unlock(m.mutex)
function evict_one(m):
    lock(m.mutex)
    page = remove_first_unpinned(m.lru)
    unlock(m.mutex)
    return page
```
After:
```text
function unpin(m, page):
    if fetch_sub(page.pins, 1) == 1:
        t = fetch_add(page.stamp, 1) + 1
        push(m.queue, {page: page, stamp: t})    // old entries of this page stay and are skipped later
function evict_one(m):                   // m.queue: a queue for many threads without a lock
    repeat:
        e = take(m.queue)
        if e == none:
            return none
        if e.page.stamp != e.stamp:
            continue                     // used again since then
        if cas(e.page.pins, 0, EVICTING):
            if e.page.stamp == e.stamp:
                return e.page            // no reader can pin it while pins is EVICTING
            store(e.page.pins, 0)
            push(m.queue, {page: e.page, stamp: e.page.stamp})   // its entry may be lost by now
// simulated, 4,000 random schedules of 4 threads: no page in use evicted, none lost; a use costs
// 2 atomic steps and a push instead of a lock for all
// throw old entries away now and then, or the queue grows with each use
```

## duckdb-087 — Pack many small objects into shared full-size blocks

### Generic form
Before:
```text
function store(item):                        // len(item) <= BLOCK
    b = new zeroed block of BLOCK bytes      // one block per item, mostly empty
    copy(item, b[0..len(item)])
    return (b, 0, len(item))
```
After:
```text
current = NONE; at = BLOCK                   // the block that is being filled
function store(item):                        // len(item) <= BLOCK
    if at + len(item) > BLOCK:
        current = new zeroed block of BLOCK bytes
        at = 0
    copy(item, current[at..at + len(item)])
    ref = (current, at, len(item))
    at += len(item)
    return ref
// 4 KB blocks, build and read back: 13-46x for 40-byte items, 7-13x for 300, 2.7-3.8x for 1,500
// a block can be freed only when its last item is gone: do not mix short and long lifetimes
```

## duckdb-088 — Release memory as soon as a phase is done; stream instead of buffering

### Generic form
Before:
```text
let img = open(name)
render(img)
// caches and the file stay until the collector removes img
```
After:
```text
let img = open(name)
render(img)
for stage in img.stages {
    stage.drop_caches()               // must be able to start again if asked
}
```

## duckdb-089 — Make in-memory structures relocatable so they can spill (pointer swizzling)

### Generic form
Before:
```text
function spill(rows):                        // row: a separately allocated string
    file = []
    for r in rows:
        append(file, len(r))                 // written item by item
        extend(file, r)
    return file
function load(file):
    rows = []
    p = 0
    while p < len(file):
        append(rows, clone(file[p + 1..p + 1 + file[p]]))    // one allocation per row
        p += 1 + file[p]
    return rows
```
After:
```text
function spill(block):                       // {heap, rows}: row = {address, length} into heap
    base = address_of(block.heap)
    for r in block.rows:
        r.address -= base                    // pointer -> offset
    return {heap: clone(block.heap), rows: block.rows}       // two plain block writes
function load(block):
    base = address_of(block.heap)            // the heap may lie anywhere now
    for r in block.rows:
        r.address += base
    return block
// 31-34x for 2,000 strings of 20 to 80 bytes, written to and read from memory
// every pointer field must be converted exactly once in each direction
```

## duckdb-090 — Spill by hash partition, and adapt partition count and order to memory

### Generic form
Before:
```text
function count_groups(rows):
    groups = map()                           // may not fit into memory
    for r in rows:
        put(groups, r.key, get_or(groups, r.key, 0) + r.n)
    return groups
```
After:
```text
function count_groups(rows, parts, emit):    // parts: a power of two, size / memory rounded up
    files = []
    for p in 0..parts:
        append(files, new_file())
    for r in rows:
        append(files[hash_bits(r.key) & (parts - 1)], r)             // sequential writes
    for f in files:                          // equal keys are in the same file
        groups = map()                       // one part at a time
        for r in f:
            put(groups, r.key, get_or(groups, r.key, 0) + r.n)
        for k, n in groups:
            emit(k, n)                       // a part that is still too big: split it again
// 1M groups, all in memory: 2.7x, since each part fits in the cache; 1,000 groups: 0.2x
// choose it by the expected size; one key with most of the rows makes one part too big anyway
```

## duckdb-092 — Cache expensive-to-build handles, artifacts and learned state across calls

### Generic form
Before:
```text
function wait_for_events(n):
    lib = load_library("system")
    f = find_symbol(lib, "wait_many")    // compares names, on each call
    if f != none:
        r = f(n)
    else:
        r = wait_one()
    release_library(lib)
    return r
```
After:
```text
function resolve_once():                 // under a once-guard, or at the start of the program
    lib = load_library("system")         // stays loaded
    WAIT_MANY = find_symbol(lib, "wait_many")    // none on an older system
function wait_for_events(n):
    if WAIT_MANY != none:
        return WAIT_MANY(n)
    return wait_one()
// counted: 1 lookup by name for the whole run instead of one for each call
// a feature that is found at run time needs this fallback anyway; the library must not be unloaded
// while the address is in use
```

## duckdb-093 — Cache per-distinct-value results next to the dictionary, keyed by dictionary identity

### Generic form
Before:
```text
function add_batch(batch):                   // codes into a dictionary of byte strings
    h = [hash(s) for s in batch.dictionary]
    for c in batch.codes: use(h[c])
```
After:
```text
function add_batch(state, batch):
    if batch.dictionary_id != state.id:      // unique number per dictionary, not its address
        state.hashes = [hash(s) for s in batch.dictionary]
        state.id = batch.dictionary_id
    for c in batch.codes: use(state.hashes[c])
// batches of 2,048 rows, 2,048 distinct strings: 14x when 32 batches share a dictionary
// a tie (1.02-1.05x) when every batch brings a new one
```

## duckdb-094 — One-entry "same as last time?" memo in front of an expensive lookup

### Generic form
Before:
```text
function convert_all(days):
    out = []
    for d in days: out.append(lookup(d))     // a map lookup or a date formula
    return out
```
After:
```text
function convert_all(days):
    out = []
    has_last = false
    for d in days:
        if not has_last or d != last:
            value = lookup(d)
            last = d
            has_last = true
        out.append(value)
    return out
// 11-16x with runs of 100 equal inputs, 1.7-1.9x with runs of 2
// about a tie (0.92-1.08x) when neighbours never repeat
```

## duckdb-095 — Replace unpredictable branches with arithmetic (predication)

### Generic form
Before:
```text
k = 0
for i in 0..n:
    if value[i] < limit:             # near-random outcome
        out[k] = i
        k += 1
```
After:
```text
k = 0
for i in 0..n:                       # out needs one spare slot
    out[k] = i                       # always write
    k += int(value[i] < limit)       # advance by 0 or 1
```

## duckdb-096 — Hoist invariant work and checks out of the hot loop

### Generic form
Before:
```text
for name in names:                     // short strings
  i = find(name, ".suffix.")           // prepares a searcher each time
  use(name[0..i] if i != NONE else name)
```
After:
```text
searcher = prepare_search(".suffix.")  // once, reusable by all threads
for name in names:
  i = searcher.find(name)
  use(name[0..i] if i != NONE else name)
```

### Opus 5da938b2 2011-01-21 · `libcelt/bands.c` · `anti_collapse`
Signal: A nested loop over channels then bands whose inner body recomputes transcendental or division-based values that depend only on the band index.
Source: https://github.com/xiph/opus/commit/5da938b2 (BSD-3-Clause)
Before:
```c
c=0; do
{
   for (i=start;i<end;i++)
   {
      N0 = m->eBands[i+1]-m->eBands[i];
      depth = (1+(pulses[i]>>BITRES))/(m->eBands[i+1]-m->eBands[i]<<LM);
      thresh = .3f*celt_exp2(-depth);
      Ediff = MAX16(0, logE[c*m->nbEBands+i]-MIN16(prev1logE[c*m->nbEBands+i],prev2logE[c*m->nbEBands+i]));
      r = 2.f*celt_exp2(-Ediff);
      r = MIN16(thresh, r);
      r = r*celt_rsqrt(N0<<LM);
      /* ... inject noise, renormalise ... */
   }
} while (++c<C);
```
After:
```c
for (i=start;i<end;i++)
{
   N0 = m->eBands[i+1]-m->eBands[i];
   depth = (1+(pulses[i]>>BITRES))/(m->eBands[i+1]-m->eBands[i]<<LM);
   thresh = .3f*celt_exp2(-depth);
   sqrt_1 = celt_rsqrt(N0<<LM);
   c=0; do
   {
      Ediff = MAX16(0, logE[c*m->nbEBands+i]-MIN16(prev1logE[c*m->nbEBands+i],prev2logE[c*m->nbEBands+i]));
      r = 2.f*celt_exp2(-Ediff);
      r = MIN16(thresh, r);
      r = r*sqrt_1;
      /* ... inject noise, renormalise ... */
   } while (++c<C);
}
```

### Opus 43a0de4a 2011-10-24 · `silk/fixed/encode_frame_FIX.c` · `silk_encode_frame_FIX`
Signal: A loop that memcpy's a large state structure into a backup at the start of every iteration and restores from that backup at the end, so the backup is identical each time.
Source: https://github.com/xiph/opus/commit/43a0de4a (BSD-3-Clause)
Before:
```c
for( iter = 0; ; iter++ ) {
    /* Copy part of the input state */
    silk_memcpy( &sRangeEnc_copy, psRangeEnc, sizeof( ec_enc ) );
    silk_memcpy( &sNSQ_copy, &psEnc->sCmn.sNSQ, sizeof( silk_nsq_state ) );
    seed_copy = psEnc->sCmn.indices.Seed;
    /* ... trial encode ... */
    /* Restore part of the input state */
    silk_memcpy( psRangeEnc, &sRangeEnc_copy, sizeof( ec_enc ) );
    silk_memcpy( &psEnc->sCmn.sNSQ, &sNSQ_copy, sizeof( silk_nsq_state ) );
    /* ... */
}
```
After:
```c
/* Copy part of the input state */
silk_memcpy( &sRangeEnc_copy, psRangeEnc, sizeof( ec_enc ) );
silk_memcpy( &sNSQ_copy, &psEnc->sCmn.sNSQ, sizeof( silk_nsq_state ) );
seed_copy = psEnc->sCmn.indices.Seed;
for( iter = 0; ; iter++ ) {
    /* ... trial encode ... */
    /* Restore part of the input state */
    silk_memcpy( psRangeEnc, &sRangeEnc_copy, sizeof( ec_enc ) );
    silk_memcpy( &psEnc->sCmn.sNSQ, &sNSQ_copy, sizeof( silk_nsq_state ) );
    /* ... */
}
```

## duckdb-097 — Make hot calls inlinable: static dispatch and header-visible accessors

### Generic form
Before:
```text
# in a separate file
now(): 
    src = load_acquire(override)
    return src == null ? read_counter() >> SHIFT : src() >> SHIFT
```
After:
```text
# in the header
inline now():
    src = load(override)                     # plain load is enough on x86
    if src != null: return slow_now(src)     # unlikely
    return read_counter() >> SHIFT
```

## duckdb-099 — Strength reduction and closed-form arithmetic

### Generic form
Before:
```text
function f(xs, d):                   // unsigned 32-bit values, divisor known only at run time
    return [x mod d for x in xs]
```
After:
```text
function f(xs, d):                   // 1 <= d < 2^32
    m = u64((2^64 - 1) div d + 1)    // once per divisor; unsigned 64-bit, wraps to 0 for d = 1
    out = []
    for x in xs:
        low = u64(m * x)             // low 64 bits: the fraction x/d
        out.append((low * d) >> 64)  // high half of a 64 x 64 -> 128-bit product
    return out
// 2.6-3.5x, exact for every unsigned 32-bit x
// a divisor fixed in the source is reduced by the compiler, up to 4x faster still
```

### Opus ec5d01cb 2014-01-20 · `celt/entcode.h` · `celt_udiv`
Signal: an unsigned integer division `n / d` in a hot path where d is known to be small (a few hundred at most) and the target has no fast divide instruction.
Source: https://github.com/xiph/opus/commit/ec5d01cb (BSD-3-Clause)
Before:
```c
unsigned ec_decode(ec_dec *_this,unsigned _ft){
  unsigned s;
  _this->ext=_this->rng/_ft;
  s=(unsigned)(_this->val/_this->ext);
  return _ft-EC_MINI(s+1,_ft);
}
```
After:
```c
/* SMALL_DIV_TABLE[i] = 2^32/(2*i+1) */
static inline opus_uint32 celt_udiv(opus_uint32 n, opus_uint32 d) {
   if (d>256)
      return n/d;
   else {
      opus_uint32 t, q;
      t = EC_ILOG(d&-d);
      q = (opus_uint64)SMALL_DIV_TABLE[d>>t]*(n>>(t-1))>>32;
      return q+(n-q*d >= d);
   }
}
unsigned ec_decode(ec_dec *_this,unsigned _ft){
  unsigned s;
  _this->ext=celt_udiv(_this->rng,_ft);
  s=(unsigned)(_this->val/_this->ext);
  return _ft-EC_MINI(s+1,_ft);
}
```

### Opus ad7b28ff 2014-01-30 · `celt/rate.c` · `interp_bits2pulses`
Signal: an integer division whose divisor is built as `small << k`, on a path where small divisors are much cheaper to divide by.
Source: https://github.com/xiph/opus/commit/ad7b28ff (BSD-3-Clause)
Before:
```c
ebits[j] = IMAX(0, (bits[j] + offset + (den<<(BITRES-1))));
ebits[j] = celt_udiv(ebits[j], den<<BITRES);
/* bands.c */
depth = celt_udiv(1+pulses[i], (m->eBands[i+1]-m->eBands[i])<<LM);
```
After:
```c
ebits[j] = IMAX(0, (bits[j] + offset + (den<<(BITRES-1))));
ebits[j] = celt_udiv(ebits[j], den)>>BITRES;
/* bands.c */
depth = celt_udiv(1+pulses[i], (m->eBands[i+1]-m->eBands[i]))>>LM;
```

## duckdb-100 — Precomputed lookup tables instead of computation or comparison chains

### Generic form
Before:
```text
function date_of(day):               // days since 1970-01-01, day >= 0
    y = 1970
    while day >= days_in_year(y):
        day -= days_in_year(y)
        y += 1
    m = 1
    while day >= days_in_month(y, m):
        day -= days_in_month(y, m)
        m += 1
    return (y, m, day + 1)
```
After:
```text
function build(slow, count):         // once; 29585 days (1970 to 2050) is 118 KB packed
    return [slow(d) for d in 0..count]
function date_of(T, slow, day):
    if day >= 0 and day < length(T): return T[day]
    return slow(day)                 // the general formula, for the rest
// 40-65x over the loop, 2.2x-25x over a closed formula
// with the table evicted: 1.75-3.9x over the loop, 0.55-2.3x of the formula
```

## duckdb-101 — Use the full machine word: bit-parallel logic over 64 elements at a time

### Generic form
Before:
```text
function count_both(a, b):           // two arrays of booleans, one byte each
    n = 0
    for i in 0..length(a):
        if a[i] != 0 and b[i] != 0: n += 1
    return n
```
After:
```text
function count_both(a, b, bits):     // the same flags packed in unsigned 64-bit words
    n = 0
    whole = bits div 64
    for i in 0..whole: n += popcount(a[i] & b[i])
    rest = bits & 63
    if rest != 0:                    // mask the unused bits of the last word
        n += popcount(a[whole] & b[whole] & ((1 << rest) - 1))
    return n
// 18-365x, and 8x less memory
// testing packed bits one by one was slower than bytes
```

## duckdb-102 — Specialize copies on fixed widths and coalesce adjacent copies

### Generic form
Before:
```text
function gather(src, pieces, width, out):   // width: length of all pieces, 0 if they differ
    for p in pieces:                         // at least one piece
        append_bytes(out, src, p.start, p.len)               // library call, branches on size
```
After:
```text
function gather(src, pieces, width, out):   // same bytes in out
    if width == 8: for p in pieces: append_fixed(out, src, p.start, 8)       // size known when compiled
    else if width == 32: for p in pieces: append_fixed(out, src, p.start, 32)
    else:                                    // other lengths: join neighbours
        start = pieces[0].start; len = pieces[0].len
        for p in pieces[1..]:
            if p.start == start + len:
                len += p.len                 // touches the piece before
            else:
                append_bytes(out, src, start, len)
                start = p.start; len = p.len
        append_bytes(out, src, start, len)
// fixed length: 7-12x at 4 and 8 bytes, 4-7x at 16, 2.6-6x at 32; list only the widths that occur
// joined: 1.73-2.42x for rows of 64 bytes without gaps; a loss once joined copies reach 2 MB (Windows C library)
```

## duckdb-103 — Accumulate in registers and write back once per run

### Generic form
Before:
```text
let total = new_array(groups, 0)
for i in 0..n {
    total[group[i]] += x[i]
}
```
After:
```text
let total = new_array(groups, 0)
let i = 0
while i < n {
    let g = group[i], sum = 0
    while i < n && group[i] == g {
        sum += x[i]                  // stays in a register
        i += 1
    }
    total[g] += sum                  // one store per run
}
```

## duckdb-104 — Fast number formatting and wide-word arbitrary-precision arithmetic

### Generic form
Before:
```text
format digits into a temporary, then copy to the output
```
After:
```text
k = digit_count(v)                       // leading-zero count * 1233 >> 12, fix with powers-of-ten table
p = k
while v >= 100:
    r = v mod 100; v = v / 100
    p -= 2; out[p..p+2] = PAIRS[2r .. 2r+2]  // written straight into final buffer
write last one or two digits at out[0]
return k
```

## duckdb-105 — Detect the easy input class once, then take a cheaper byte-level path (ASCII)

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
    any = 0
    for c in s: any = any | c        // vectorises
    if any < 0x80: return length(s)  // all ASCII: one byte per character
    return count_general(s)
// 25-55x on ASCII; no gain with 1% other characters, down to 0.6x with half
// counting the bytes with (c & 0xC0) != 0x80 was 1.3-11x faster than decoding on any text
```

## duckdb-106 — Unroll stubborn search loops by hand, and make the unrolled body cover whole blocks

### Generic form
Before:
```text
function next_set(words, start):      // index of the first set bit at or after "start"
    i = start
    while i < 64 * length(words):
        if ((words[i div 64] >> (i & 63)) & 1) != 0: return i
        i += 1
    return none
```
After:
```text
function next_set(words, start):      // unsigned 64-bit words; start < 64 * length(words)
    w = start div 64;  n = length(words)
    first = words[w] & u64(ALL_ONES << (start & 63))
    if first != 0: return 64 * w + count_trailing_zeros(first)
    w += 1
    while w + 4 <= n:                // four words, one branch
        if (words[w] | words[w + 1] | words[w + 2] | words[w + 3]) != 0: break
        w += 4
    while w < n:
        if words[w] != 0: return 64 * w + count_trailing_zeros(words[w])
        w += 1
    return none
// 95-270x when the next bit is far; the unrolled part gave 1.5-4x of that, nothing if it is near
```

## duckdb-107 — Let the compiler and linker work for you: ISA baseline, LTO, release flags, binary size

### Generic form
Before:
```text
function build(files):
    for f in files:
        compile(f, ["-O2"])              // calls between files stay calls; checks stay in
    return link(files, [])
```
After:
```text
function build(files, checks_wanted):
    options = ["-O2", "-flto"]
    if not checks_wanted:
        append(options, "-DNDEBUG")      // assertions only in builds for tests
    for f in files:
        compile(f, options)
    return link(files, ["-O2", "-flto"])    // small functions of other files are inlined here
// timed: small functions from another file 3.9 to 7x faster, a loop over numbers 1.1x; with newer
// instructions (AVX2) as well that loop gained 2.1x, but such a build stops on older processors
// builds take longer, so keep a quick one for daily work
```

## duckdb-108 — Process data a cache-sized batch at a time, and keep batches full

### Generic form
Before:
```text
for row in rows:
    sum += expr.eval(row)                // virtual call per node per row
```
After:
```text
for start in 0..n step 2048:
    k = min(2048, n - start)
    out = expr.eval_batch(start, k)      // virtual call per node per batch
    sum += sum of out[0..k]
ADD.eval_batch(start, k):
    a = left.eval_batch(start, k);  b = right.eval_batch(start, k)
    for i in 0..k: self.out[i] = a[i] + b[i]    // plain loop, vectorises
    return self.out                      // own buffer: a may be the table itself
```

## duckdb-109 — Specialize the inner loop per case at compile time

### Generic form
Before:
```text
for i in 0..n:                           // generic: any encoding of either input
    out[i] = a.data[a.sel[i]] * 3 + b.data[b.sel[i]]
```
After:
```text
// choose the loop once per batch
if a is flat and b is flat:
    for i in 0..n: out[i] = a.data[i] * 3 + b.data[i]
elif a is flat and b is constant:
    for i in 0..n: out[i] = a.data[i] * 3 + b.value
elif a is constant and b is flat:
    for i in 0..n: out[i] = a.value * 3 + b.data[i]
else:
    generic loop
```

## duckdb-110 — Check once per batch, then run a check-free loop (no-NULL and dense fast paths)

### Generic form
Before:
```text
for i in 0..n:
    if valid(i): sum += x[i];  count += 1
```
After:
```text
for each word w of the validity mask, 64 rows at a time:
    if w has all 64 bits set:            // no nulls in this group
        sum += sum of the 64 values;  count += 64
    else:
        for i in the group: if bit i of w: sum += x[i];  count += 1
// mask the last word to the rows that exist
```

## duckdb-111 — Let batches carry cheap encodings, read through one zero-copy accessor

### Generic form
Before:
```text
a = flatten(input_a);  b = flatten(input_b)       // copies constants and dictionaries
for i in 0..n: out[i] = f(a[i], b[i])
```
After:
```text
// each encoding is viewed as (data, sel) without copying
flat       -> (values, 0,1,2,...)
constant   -> (address of the value, 0,0,0,...)
dictionary -> (dictionary, codes)
for i in 0..n: out[i] = f(a.data[a.sel[i]], b.data[b.sel[i]])
// for full batches of flat or constant input a direct loop is much faster
```

## duckdb-112 — Compute once for constant inputs

### Generic form
Before:
```text
for i in 0..n: out[i] = f(a[i], b[i])
```
After:
```text
if a is constant and b is constant:
    out = constant(f(a.value, b.value))  // one evaluation, result stays constant
else:
    for i in 0..n: out[i] = f(a[i], b[i])
// only for functions without side effects or randomness
```

## duckdb-113 — Keep hot paths on raw typed arrays, not boxed dynamic values

### Generic form
Before:
```text
for v in values:                         // each v is a tagged union
    match v.tag: INT -> sum += v.int,  NULL -> skip,  TEXT -> ...
```
After:
```text
// column known to be INT: raw array plus a validity array
for i in 0..n:
    sum += valid[i] ? x[i] : 0           // no tag test, vectorises
```

## duckdb-114 — Split mixed per-row work into tight single-purpose passes

### Generic form
Before:
```text
for i in 0..n:
    if valid[i]:
        h = hash(x[i])
        rank = trailing_zeros(h >> 6) + 1
        reg[h & 63] = max(reg[h & 63], rank)
```
After:
```text
// one batch at a time; the temporaries stay in cache
for i in 0..n: h[i] = hash(x[i])                          // vectorises
for i in 0..n: rank[i] = trailing_zeros(h[i] >> 6) + 1    // vectorises
for i in 0..n:
    if valid[i]: reg[h[i] & 63] = max(reg[h[i] & 63], rank[i])
// only a few percent here; building a list of valid rows first was slower
```

## duckdb-115 — Use SIMD and SWAR (8 bytes per register) for byte scanning, and lean on vectorized libraries

### Generic form
Before:
```text
function find_stop(text, i):          // a stop byte always follows
    while not is_stop[text[i]]: i += 1
    return i
```
After:
```text
function find_stop(text, i):          // 16 bytes are readable past the last stop byte
    loop:
        v = load_16_bytes(text, i)
        hit = (v == QUOTE) or (v == BACKSLASH) or (v < 32)     // per byte, unsigned
        mask = one bit per byte of hit
        if mask != 0: return i + count_trailing_zeros(mask)
        i += 16
// 4.7-8.3x for runs of 1000 bytes or more, 1.7-2.8x for 20 to 100 bytes
// 0.5x for runs that are always 8 bytes long, where the byte loop predicts well
```

## duckdb-116 — Overlap cache misses: touch or prefetch a batch of addresses before the dependent loop

### Generic form
Before:
```text
function probe_all(T, keys):         // open addressing, EMPTY ends a search
    out = []
    for key in keys:
        i = slot(T, key)
        while T[i] != EMPTY and T[i] != key: i = (i + 1) & (length(T) - 1)
        out.append(T[i] == key)
    return out
```
After:
```text
AHEAD = 12
function probe_all(T, keys):
    out = []
    for j in 0..length(keys):
        if j + AHEAD < length(keys):
            prefetch(address_of(T, slot(T, keys[j + AHEAD])))
        i = slot(T, keys[j])
        while T[i] != EMPTY and T[i] != keys[j]: i = (i + 1) & (length(T) - 1)
        out.append(T[i] == keys[j])
    return out
// 2-2.1x at 128 MB; slower (0.8-1.0x) in cache: enable by table size
// a separate pass that only reads the first slot of each of 256 keys gave 1.3-1.46x
```

## duckdb-119 — Cache remote bytes in fixed, aligned blocks

### Generic form
Before:
```text
function read_range(c, at, n):           // ranges that overlap are fetched again
    key = at + ":" + n
    if not has(c.ranges, key):
        put(c.ranges, key, remote_read(c.url, at, n))
    return get(c.ranges, key)
```
After:
```text
function read_range(c, at, n):           // c.blocks: keeps insertion order, starts empty
    out = []
    end = min(at + n, c.size)
    while at < end:
        b = floor(at / BLOCK)
        x = get(c.blocks, b)
        if x == none:
            x = remote_read(c.url, b * BLOCK, min(BLOCK, c.size - (b * BLOCK)))
            if len(c.blocks) == c.limit:
                remove(c.blocks, keys(c.blocks)[0])      // the one unused for longest
        else:
            remove(c.blocks, b)
        put(c.blocks, b, x)              // now the newest
        from = at - (b * BLOCK)
        to = min(BLOCK, end - (b * BLOCK))
        append_bytes(out, view(x, from, to))     // or lend a reference to the block
        at += to - from
    return out
// counted for ranges that overlap: 4.8x fewer requests, 1.9x fewer bytes
// small ranges far apart: each one costs a whole block
```

## duckdb-120 — Make persistence cost proportional to what changed

### Generic form
Before:
```text
function checkpoint(db):
    root = []
    for u in db.units:
        append(root, write_blocks(db.file, encode(u)))   // the whole database, each time
    write_root(db.file, root)
```
After:
```text
function checkpoint(db):                 // u.dirty is set by each change; new units are dirty
    if not db.changed:                   // set by changes, and when a unit is added or removed
        return
    root = []
    freed = db.dropped                   // places of the units that were removed
    for u in db.units:
        if u.dirty:
            if u.place != none:
                append(freed, u.place)
            u.place = write_blocks(db.file, encode(u))   // never over the old copy
            u.dirty = false
        append(root, u.place)
    write_root(db.file, root)            // syncs the blocks, then switches over
    for p in freed:
        free_blocks(db.file, p)          // only now: the old root needed them until here
    db.dropped = []
    db.changed = false
// counted, 1 change per checkpoint on average: 4.7x fewer units written
// the file gets holes over time: reuse the freed places, and compact now and then
```

## duckdb-121 — Write bulk data as it is produced; commit by linking, log pointers not payload

### Generic form
Before:
```text
function save_large(db, data):
    log_append(db, data)                 // the payload goes to the log
    sync(db.log)
    write_at(db.file, allocate_place(db, len(data)), data)     // and a second time to its place
```
After:
```text
function save_large(db, data):
    if len(data) < LIMIT:                // 1 MB here: below it the log is as fast, one sync less
        return save_in_log(db, data)
    place = allocate_place(db, len(data))           // free space, so nothing valid is overwritten
    write_at(db.file, place, data)
    sync(db.file)                        // must be safe before the log mentions it
    log_append(db, {place: place, size: len(data), sum: checksum(data)})
    sync(db.log)                         // now it is committed; a crash before leaves free space
// timed, NVMe: safe after 1.7-2x the time up to 1 MB, 1.0-1.3x from 16 MB on, but written once: all
// work done 1.2x sooner at 1 MB and 1.8-2.3x from 16 MB on
```

## duckdb-122 — Group commit: one fsync for many committers, with I/O outside the lock

### Generic form
Before:
```text
function commit(d, t):
    lock(d.mutex)
    append_to_log(d, t.data)             // the large part, while all others wait
    append_to_log(d, t.marker)
    sync(d.log)
    unlock(d.mutex)
```
After:
```text
function commit(d, t):                   // d.written, d.synced: positions in the log
    write_reserved(d, t.data)            // its own part of the log: several can write at once
    lock(d.mutex)
    append_to_log(d, t.marker)
    d.written += 1
    mine = d.written
    unlock(d.mutex)
    lock(d.sync_mutex)
    if d.synced < mine:                  // else somebody else's sync has covered it
        upto = load(d.written)           // everything appended so far goes along
        sync(d.log)
        d.synced = upto
    unlock(d.sync_mutex)
// simulated, 8 threads: 15 syncs for 40 commits instead of 40
// one thread alone gains nothing; the marker holds a checksum of the data, as both are synced together
```

## duckdb-124 — Turn random point accesses into computed seeks or sorted batches

### Generic form
Before:
```text
function fetch_rows(t, ids):
    out = []
    for id in ids:                       // random order: the same blocks come again and again
        b = read_block(t, floor(id / t.rows_per_block))
        append(out, b[id % t.rows_per_block])
    return out
```
After:
```text
function fetch_rows(t, ids):
    order = sort_by(range(len(ids)), id_of(ids))     // positions in ids, by row id
    out = array(len(ids))
    have = -1
    for k in order:
        b = floor(ids[k] / t.rows_per_block)     // computed, not searched for
        if b != have:
            block = read_block(t, b)     // ascending, so the device can read ahead
            have = b
        out[k] = block[ids[k] % t.rows_per_block]
    return out                           // in the order that the caller asked for
// counted, 30 rows out of 30 blocks: 1.7x fewer block reads, and in ascending order
// no gain for ids that are sorted already; the first row comes later
```

## duckdb-125 — Open lazily: read metadata only when it is first touched

### Generic form
Before:
```text
function open_db(file):
    root = read_root(file)
    tables = new_map()
    for e in root:
        put(tables, e.name, load_table(file, e.at))      // 1,000 tables to use one
    return {file: file, tables: tables}
function table(db, name):
    return get(db.tables, name)
```
After:
```text
function open_db(file):
    places = new_map()
    for e in read_root(file):
        put(places, e.name, e.at)
    return {file: file, places: places, tables: new_map()}
function table(db, name):                // under a lock if several threads can get here
    t = get(db.tables, name)
    if t == none and has(db.places, name):
        t = load_table(db.file, get(db.places, name))
        put(db.tables, name, t)
    return t
// opening costs one small read, whatever the number of tables
// the first use of each table waits; do not let a cheap command touch them all
```

## duckdb-126 — Overlap I/O with compute through async queues with memory backpressure

### Generic form
Before:
```text
function write_out(blocks):
    for b in blocks:
        r = compute(b)
        write_file(r)                    // the processor waits for the disk
```
After:
```text
function write_out(q, blocks):           // q.queued starts as 0, q.error as none
    for b in blocks:
        r = compute(b)
        while q.queued + len(r) > MAX_QUEUED and q.queued > 0:
            wait_for_one(q)              // lowers q.queued; may set q.error
        if q.error != none:
            fail(q.error)
        q.queued += len(r)
        start_write(q, r)
    while q.queued > 0:                  // an error can still come with the last one
        wait_for_one(q)
    if q.error != none:
        fail(q.error)
// simulated, 10 ms to compute and 8 ms to write each block: 1.8x sooner; never more than MAX_QUEUED
// bytes, except for one block that is larger than that
```

## duckdb-127 — Flush in right-sized batches, sized by the expected volume per destination

### Generic form
Before:
```text
function write_rows(w, rows):            // splits the rows over many files
    for r in rows:
        append_file(w, part_of(r), [r])  // a tiny write each time
```
After:
```text
function write_rows(w, rows):            // w.parts: part -> waiting rows; w.held starts at 0
    for r in rows:
        p = part_of(r)
        if not has(w.parts, p):
            put(w.parts, p, [])
        append(get(w.parts, p), r)
        w.held += 1
        if len(get(w.parts, p)) >= WORTH_IT:
            flush_part(w, p)
        else if w.held >= w.limit:       // memory is short: the fullest one goes
            flush_part(w, fullest(w.parts))
function flush_part(w, p):
    rows = get(w.parts, p)
    append_file(w, p, rows)
    w.held -= len(rows)
    remove(w.parts, p)
function finish(w):
    for p in keys(w.parts):
        flush_part(w, p)
// counted, 7 parts: 6.6x fewer writes
// rows wait in memory and are lost in a crash: flush after some time as well
```

## duckdb-130 — Ingest in bulk: parse raw, convert by column, never seek backwards, bound detection

### Generic form
Before:
```text
// field(r, c) = text of column c in row r; parse[c] = parser of column c
for r in 0..rows {
    for c in 0..cols {
        let text = next_field(r, c)
        push(out[c], parse[c](text))         // indirect call per field
    }
}
```
After:
```text
let index = []
for r in 0..rows {
    for c in 0..cols {
        push(index, locate(r, c))            // positions only
    }
}
for c in 0..cols {
    let parse_one = parse[c]                 // chosen once per column
    for r in 0..rows {
        push(out[c], parse_one(text_at(index[r * cols + c])))
    }
}
```

## duckdb-131 — Stream through bounded buffers instead of loading whole inputs or outputs

### Generic form
Before:
```text
function hash_file(path):
    return hash_end(hash_add(hash_start(), read_whole_file(path)))   // needs all of it in memory
```
After:
```text
function hash_file(path):
    f = open_file(path)
    h = hash_start()
    loop:
        b = read_file(f, 65536)          // into the same buffer each time
        if len(b) == 0:
            break
        h = hash_add(h, b)
    close(f)
    return hash_end(h)
// 16 MB: 1.3x, and 64 KB of memory instead of 16 MB
```

## duckdb-132 — Decouple logical work units from physical I/O block size

### Generic form
Before:
```text
function merge_parts(threads, parts, file):
    for p in parts:                      // part: the unit of the algorithm, 64 MB
        file.read(p.at, p.size)          // the unit of the disk is the same
```
After:
```text
function merge_parts(threads, parts, file):
    for p in parts:
        for i in 0..p.size step BLOCK:   // small pieces: many threads read at the same time
            threads.start(read_piece, file, p.at + i, min(BLOCK, p.size - i))
BLOCK = 256 * 1024
// computed for 8 threads that merge 16 streams: 32 instead of 8,192 MB of buffers
// larger pieces for storage behind a network
```

## duckdb-133 — Morsel-driven parallelism: thread-local state, merge once

### Generic form
Before:
```text
run on every thread:
    for row in my rows:
        lock(m);  table[row.key] += row.value;  unlock(m)
```
After:
```text
run on every thread:
    local = empty table
    for row in my rows: local[row.key] += row.value
    lock(m);  merge local into table;  unlock(m)     // once per thread
// best with few groups
```

## duckdb-134 — Partition by key hash so every shared piece has exactly one owner

### Generic form
Before:
```text
parallel for i in 0..n {
    lock(table)
    table.add(key[i])
    unlock(table)
}
```
After:
```text
// P is a power of two, a few times the number of threads
parallel for t in 0..threads {
    for i in n * t / threads..n * (t + 1) / threads {
        let p = hash(key[i]) & (P - 1)
        push(part[t][p], key[i])        // no other thread writes part[t]
    }
}
parallel for p in 0..P {                // one owner for each set of keys
    for t in 0..threads {
        for k in part[t][p] {
            table[p].add(k)
        }
    }
}
```

## duckdb-136 — Skip locks the data model makes unnecessary

### Generic form
Before:
```text
function read_row(segment, i):
    lock(segment.mutex)
    x = segment.rows[i]
    unlock(segment.mutex)
    return x
```
After:
```text
function seal(segment):                      // once no writer will come back
    lock(segment.mutex)
    store_release(segment.sealed, 1)         // after the last write to rows
    unlock(segment.mutex)
function read_row(segment, i):
    if load_acquire(segment.sealed) == 1:
        return segment.rows[i]               // cannot change any more
    lock(segment.mutex)
    x = segment.rows[i]
    unlock(segment.mutex)
    return x
// 3x with one thread (3.8 ns -> 1.2 ns), 80x with eight readers of the same segment
// every path that writes rows must refuse a sealed segment
```

## duckdb-137 — Keep hot writes core-local: per-thread accumulators, per-CPU counters, padded lines

### Generic form
Before:
```text
parallel for y in 0..rows
    c = row_cost(y)
    atomic_add(total, c)
```
After:
```text
// padding of 128 bytes also covers processors that prefetch line pairs
parallel for w in 0..workers
    s = 0
    for y in rows * w / workers .. rows * (w + 1) / workers
        s += row_cost(y)
    partial[w].value = s                 // partial[] entries are 128 bytes apart
total = 0
for w in 0..workers: total += partial[w].value
```

## duckdb-138 — Publish to shared structures in batches, or sort first to coalesce lock acquisitions

### Generic form
Before:
```text
for row in my_rows:
    lock(m)
    shared.append(row)
    unlock(m)
```
After:
```text
local = []                                   // one per worker
for row in my_rows:
    local.append(row)
    if len(local) == 64:
        lock(m); shared.append_all(local); unlock(m)
        local.clear()
if len(local) > 0:                           // the final flush
    lock(m); shared.append_all(local); unlock(m)
// 5x on 1 thread, 44x on 4, 21x on 12
// rows of different workers interleave differently, and show up later
```

## duckdb-140 — Right-size parallelism to the data and the memory

### Generic form
Before:
```text
pool = thread_pool(all_cores)          // 128 on a large server
start(pool, build_tables)              // stops scaling near 12
run(pool, copy_sections)               // competes with it for cores
```
After:
```text
pool = thread_pool(min(all_cores, 32)) // measured program-wide knee
small = sub_pool(pool, clamp(pool.size * 3 / 8, 1, 12))
start(small, build_tables)
run(pool, copy_sections)               // keeps the other threads
```

## duckdb-141 — Preserve order under parallelism with batch indexes and a minimum in-flight watermark

### Generic form
Before:
```text
state = default_options()
for arg in arguments:
  if is_option(arg): update(state, arg)
  else: inputs.push(open_and_parse(arg, state))
```
After:
```text
state = default_options()
for (i, arg) in arguments:             // cheap serial pass
  if is_option(arg): update(state, arg)
  else: jobs.push(position = i, arg, copy(state))
parallel for job in jobs:              // archives may add more jobs
  my_results.push(job.position, open_and_parse(job.arg, job.state))
inputs = concatenate(all my_results)
sort(inputs) by position
```

## duckdb-142 — Hunt down the remaining serial phases

### Generic form
Before:
```text
job setup:
    for i in 0..n: prepare(i)        // others wait for this job
```
After:
```text
jobs = clamp(ceil(n / BATCH), 1, worker_count)
next = 0                             // atomic
start jobs times:
    loop:
        begin = next.fetch_add(BATCH, relaxed)
        if begin >= n: break
        for i in begin .. min(begin + BATCH, n): prepare(i)
// the following stage depends on all of these jobs
// requires prepare(i) to be independent of prepare(j)
```

## duckdb-144 — Make sequential-looking work splittable: search for split points, resync at boundaries

### Generic form
Before:
```text
for line in split_lines(data): total += parse(line)
```
After:
```text
function boundary(k):                        // start of the first record at or after k/T of the data
    p = len(data) * k / T
    if k == 0 or k == T: return p
    while p > 0 and p < len(data) and data[p - 1] != '\n': p += 1
    return p

parallel for k in 0..T:
    part[k] = sum of parse(line) for line in split_lines(data[boundary(k) .. boundary(k + 1)])
total = sum(part)
// 4 MB: 3.8x on 4 threads, 10x on 12
// a newline inside quotes breaks this: then find the quotes first, or fall back to one thread
```

## duckdb-145 — Replace locked ordered structures with a concurrent queue plus lazy invalidation

### Generic form
Before:
```text
function touch(cache, b):                    // at every use of a block
    lock(cache.mutex)
    list_move_to_front(cache.lru, b)
    unlock(cache.mutex)
function evict(cache):
    lock(cache.mutex)
    b = list_pop_back(cache.lru)             // none if empty
    unlock(cache.mutex)
    return b
```
After:
```text
function touch(cache, b):                    // b.version starts at 0
    v = atomic_add(b.version, 1) + 1
    queue_push(cache.queue, {block: b, version: v})      // a concurrent FIFO; old entries stay
function evict(cache):
    loop:
        e = queue_pop(cache.queue)           // oldest entry, none if empty
        if e == none:
            return none
        if load(e.block.version) == e.version:           // else it was used again since
            if compare_exchange(e.block.version, e.version, e.version + 1):
                return e.block               // no other thread can evict or keep it now
// 8 threads, with one queue per thread: 30x per touch (1 us -> 32 ns); one thread: 0.8x
// drop old entries now and then: blocks used again and again fill the queue
```

## duckdb-146 — Copy-on-write snapshots so maintenance does not block readers or writers

### Generic form
Before:
```text
function insert(t, key):
    lock_exclusive(t.mutex)              // readers wait, also for the long ones
    insert_in_place(t.root, key)
    unlock_exclusive(t.mutex)
```
After:
```text
function with_key(n, key):               // copies the path, shares everything else
    if n == none:
        return {key: key, left: none, right: none}
    if key < n.key:
        return {key: n.key, left: with_key(n.left, key), right: n.right}
    if key > n.key:
        return {key: n.key, left: n.left, right: with_key(n.right, key)}
    return n
function insert(t, key):
    lock(t.write_mutex)                  // writers only
    r = with_key(t.root, key)
    store(t.root, r)                     // readers that hold the old root keep a complete old tree
    unlock(t.write_mutex)
// simulated, 1,500 random schedules: readers never wait and never see half a change; counted,
// 1,000 keys: 14 nodes copied for each insert
// old nodes go when the last reader is done: reference counts or epochs
```

## duckdb-148 — Give each thread its own copy of internally locked or shared objects

### Generic form
Before:
```text
shared = new_generator(seed)                 // locks itself inside every call
function sample(thread, n):
    s = 0
    for i in 0..n:
        s += next_locked(shared)
    return s
```
After:
```text
function start_thread(thread, index):
    thread.generator = new_generator(mix(seed, index))    // a different stream for each thread
function sample(thread, n):
    s = 0
    for i in 0..n:
        s += next(thread.generator)          // no lock: nobody else can reach it
    return s
// 8 threads: 100-130x (195 ns -> 2 ns); one thread: 2.2-2.4x for the lock alone
// differs: other random numbers; they no longer depend on how the threads interleave
// the same for compiled patterns and formatters, but a heavy object times 100 threads is memory
```

## duckdb-149 — Cache- and NUMA-affine work assignment

### Generic form
Before:
```text
function next_block(q, worker):          // q.next: 0 at the start of each round
    i = fetch_add(q, "next", 1)
    if i >= length(q.blocks):
        return none
    return q.blocks[i]                   // most likely in the cache or the memory of another core
```
After:
```text
function next_block(q, worker):          // q.own[w]: the blocks that w had last time, or that lie in memory near it
    mine = q.own[worker]                 // each round starts with next = 0 and taken = false everywhere
    while mine.next < length(mine.blocks):
        b = mine.blocks[mine.next]
        mine.next += 1
        if swap(b, "taken", true) == false:      // atomic: the old value
            return b
    for d in 1..length(q.own):           // nothing left: help the others, or one slow worker holds up all
        blocks = q.own[(worker + d) % length(q.own)].blocks
        for i in length(blocks) - 1..=0 step -1:         // from the end, away from the owner
            if swap(blocks[i], "taken", true) == false:
                return blocks[i]
    return none
// measured with 12 threads on one processor with two L3 caches: 1.1 to 1.3x if all blocks take the same time, 0.93 to 1.2x if one thread owns the slow ones, 0.26 to 1.04x there without the help
// not tested: several sockets, where far memory is slower still
```

## duckdb-153 — Measure at runtime and adapt (explore / exploit)

### Generic form
Before:
```text
BLOCK = 256                                 // best on the developer's machine
function process(job): kernel(job, BLOCK)
```
After:
```text
function process(job)
    if best is set: kernel(job, best); return
    c = candidate[i]
    t = now(); kernel(job, c); cost[i].add(now() - t)
    i = next remaining candidate
    if a round is complete and rounds >= MIN
        lowest = minimum of cost[k].estimate()
        drop every k with estimate > 1.25 * lowest
        if rounds == MIN + MIN / 2 + 1: best = candidate with the lowest estimate
```

## duckdb-154 — Keep instrumentation always available but free when off; expose engine decisions

### Generic form
Before:
```text
function trace(log, on, name, values):   // the caller has built the values already
    line = name + ": " + join(values, ", ")
    if on:
        append(log, line)
function work(log, on, items):
    for x in items:
        trace(log, on, "item", [text(x.id), describe(x)])
```
After:
```text
function work(log, on, items):           // on: a plain read, no lock around it
    for x in items:
        if on:                           // no text and no list are made while it is off
            append(log, "item: " + text(x.id) + ", " + describe(x))
// timed while off: 280 to 370x faster with 1 point per request, 100 to 180x with 8; equal while on
// a switch read under a lock is 4 to 8x slower than this with 1 point, 2.5 to 2.8x with 8
```

## duckdb-155 — Prove fast paths equal the slow path

### Generic form
Before:
```text
function digits(x):                      // fast; right for all numbers that somebody has tried
    t = ((32 - leading_zeros(x | 1)) * 1233) >> 12
    return t + 1 - to_int(x < POWERS[t])
POWERS = [0, 10, 100, 1000, 10000, 100000, 1000000, 10000000, 100000000, 1000000000]
```
After:
```text
function digits(x):
    t = ((32 - leading_zeros(x | 1)) * 1233) >> 12
    r = t + 1 - to_int(x < POWERS[t])
    if DEBUG and r != digits_slow(x):
        fail("digits of " + x)
    return r
function digits_slow(x):
    n = 1
    while x >= 10:
        x = floor(x / 10)
        n += 1
    return n
function test_all():                     // all places where the result can change
    for p in POWERS:
        for x in [p - 1, p, p + 1]:
            if x >= 0 and digits(x) != digits_slow(x):
                fail("digits of " + x)
    for bit in 0..32:
        if digits(u32(1 << bit)) != digits_slow(u32(1 << bit)):
            fail("digits of bit " + bit)
POWERS = [0, 10, 100, 1000, 10000, 100000, 1000000, 10000000, 100000000, 1000000000]
DEBUG = false
// computed: these 61 inputs find each wrong entry of the table; nothing is left of it in the finished program
```
