# Before/after examples for zstd cards (111 cards)

Each `## <card id>` section holds one or more examples. A "Generic form" example is language-neutral pseudocode of the technique; the others are real changes, cut down to the lines that show the technique and distilled from the cited commits, not verbatim. Fetch one card's examples with:
awk '/^## zstd-NNN /{p=1;print;next} /^## /{p=0} p' zstd.md

## zstd-001 — Replace search with a single-probe hash index

### Generic form
Before:
```text
function parse(d, W):
    out = [];  i = 0
    while i < length(d):
        best = 0
        for p in max(0, i-W+1)..i:     // try the whole window
            m = match_length(d, p, i)
            if m > best: best = m;  at = p
        if best >= 4: out.append(("copy", i - at, best));  i += best
        else: out.append(("lit", d[i]));  i += 1
    return out
```
After:
```text
function parse(d, W):
    out = [];  i = 0;  table = array(SIZE, none)       // last position per hash slot
    while i + 4 <= length(d):
        h = hash4(d, i);  p = table[h];  table[h] = i
        m = match_length(d, p, i) if p is not none and i - p < W else 0    // verifies the hit
        if m >= 4: out.append(("copy", i - p, m));  i += m
        else: out.append(("lit", d[i]));  i += 1
    while i < length(d): out.append(("lit", d[i]));  i += 1
    return out
// thousands of times faster than the full scan; 16K of text came out 7% larger
// against chains 16 deep: 3.5-7x faster, 2-15% larger; use a larger table for larger inputs
```

## zstd-002 — Try the most recently successful answers before searching

### Generic form
Before:
```text
function f(d, i, last):              // choose (offset, length) at i; last: previous match offset
    (offset, m) = search(d, i)             // full search each time
    return (offset, m) if m >= 4 else none
```
After:
```text
function f(d, i, last):
    if last is not none and last <= i:
        m = match_length(d, i - last, i)   // one cheap compare
        if m >= 4: return (last, m)        // skip the search altogether
    (offset, m) = search(d, i)
    return (offset, m) if m >= 4 else none
// a repeated offset is also cheaper to encode: output 2-2.5% smaller on fixed-size records
// speed 1.25x on records with chains 128 deep, no gain with chains 16 deep or on text
// taking the first repeat may miss a longer match elsewhere; the decoder must track last alike
```

## zstd-003 — Stop searching when the answer is good enough

### Generic form
Before:
```text
for i in 0..n:
    best = none
    for j in 0..n:
        if done[j]: continue
        if best is none or score(item[j]) > score(item[best]):
            best = j
    done[best] = true
    output(item[best])
```
After:
```text
for i in 0..n:                       // item[0..i] is finished
    best = i
    for j in i..n:
        if score(item[j]) > score(item[best]): best = j
        if score(item[best]) >= GOOD_ENOUGH: break
    chosen = item[best]
    move item[i..best] up by one place
    item[i] = chosen
// same output when GOOD_ENOUGH is the maximum score;
// a lower value trades quality for speed
```

## zstd-005 — Delay commitment by one step and compare estimated gain

### Generic form
Before:
```text
function parse(s, out):
    i = 0
    while i < len(s):
        m = longest_match(s, i)          // {len, dist}; len is 0 if there is none
        if m.len >= MIN_LEN:
            append(out, m)               // the first that is long enough
            i += m.len
        else:
            append(out, literal(s[i]))
            i += 1
```
After:
```text
function parse(s, out):
    i = 0
    while i < len(s):
        m = longest_match(s, i)
        if m.len < MIN_LEN:
            append(out, literal(s[i]))
            i += 1
            continue
        while i + 1 < len(s):
            n = longest_match(s, i + 1)
            if n.len < MIN_LEN or gain(n) <= gain(m) + 4:
                break
            append(out, literal(s[i]))   // the later one is worth more than this literal costs
            i += 1
            m = n
        append(out, m)
        i += m.len
function gain(m):                        // a far distance costs more bits
    return m.len * 4 - floor_log2(m.dist)
// counted, generated text of 32 KB, bits: first match 105,754, one step later 103,534, shortest path
// (zstd-006) 99,807; searches 6,415, 10,641 and 32,768
```

## zstd-006 — Forward dynamic programming over approximate prices, pruned hard

### Generic form
Before:
```text
function parse(s, out):
    i = 0
    while i < len(s):
        m = longest_match(s, i)
        if m.len >= MIN_LEN:
            append(out, m)
            i += m.len
        else:
            append(out, literal(s[i]))
            i += 1
```
After:
```text
function parse(s, out):                  // for one block at a time: the arrays are as long as the block
    n = len(s)
    cost = filled(n + 1, INFINITY)
    from = filled(n + 1, none)           // the choice that leads here in the cheapest way
    cost[0] = 0
    for i in 0..n:
        relax(cost, from, i + 1, cost[i] + LITERAL_BITS, literal(s[i]))
        m = longest_match(s, i)
        for l in MIN_LEN..=m.len:        // a shorter piece of it can be better
            relax(cost, from, i + l, cost[i] + match_bits(l, m.dist), {len: l, dist: m.dist})
    i = n
    back = []
    while i > 0:
        append(back, from[i])
        i -= from[i].len                 // a literal has len 1
    extend(out, reversed(back))
function relax(cost, from, to, c, choice):
    if c < cost[to]:
        cost[to] = c
        from[to] = choice
// counted, generated text of 32 KB, bits: first match 105,754, one step later (zstd-005) 103,534,
// this 99,807; searches 6,415, 10,641 and 32,768: only where size counts more than time
// very long matches: take them at once and skip the positions inside
```

## zstd-007 — Fix the cost model instead of compensating with heuristics

### Generic form
Before:
```text
function parse(text, matches, code_bits):    // finds the cheapest mix of single characters and matches
    literal_price = filled(256, 8)       // wrong: characters are written with their code
    fudge = 2                            // a constant that hides it
    return cheapest_path(text, matches, literal_price, 20 - fudge)
```
After:
```text
function parse(text, matches, code_bits):    // code_bits[c]: none if characters are stored raw
    literal_price = filled(256, 8)
    if code_bits != none:
        literal_price = code_bits        // what the writer will really use
    return cheapest_path(text, matches, literal_price, 20)
// counted on 20,000 bytes of text: 7% smaller with coded characters, 12% with raw ones
// prices are estimates, so compare the sizes on several kinds of data before the constant goes
```

## zstd-008 — Bias the producer toward output that is cheap to consume

### Generic form
Before:
```text
for each plan in plans:
  cost = bytes(plan)
  if cost < best:
    best = cost;  chosen = plan
```
After:
```text
# by design, picks another plan among those of equal size
for each plan in plans:
  cost = 4 * bytes(plan) + steps(plan)     # one step weighs 1/4 byte
  if cost < best:
    best = cost;  chosen = plan
```

## zstd-009 — Hoist invariant cost terms and price incrementally

### Generic form
Before:
```text
for option in options
    for e in elements
        total[option] += cost[option][e] * power(2, weight[e])
```
After:
```text
for e in elements
    factor[e] = power(2, weight[e])
for option in options
    for e in elements
        total[option] += cost[option][e] * factor[e]
```

## zstd-010 — Start adaptive statistics from good priors, or from a throwaway first pass

### Generic form
Before:
```text
function new_model():
    return {count: filled(256, 1), total: 256}    // every byte is as likely as any other
function bits_for(m, c):
    b = 0 - log2(m.count[c] / m.total)
    m.count[c] += 2
    m.total += 2
    return b
```
After:
```text
function new_model(typical):             // typical: how often each byte occurs in such data
    s = sum(typical)
    m = {count: zeros(256), total: 0}
    for c in 0..256:
        m.count[c] = typical[c] / s * 64 + 0.05    // a small weight, so real data soon wins
        m.total += m.count[c]            // never 0: unknown bytes must stay possible
    return m
function bits_for(m, c):
    b = 0 - log2(m.count[c] / m.total)
    m.count[c] += 2
    m.total += 2
    return b
// counted: 100 bytes of text take 52 instead of 74 bytes, 1,000 take 11% less, 20,000 only 1% less
// reader and writer must start from the same counts
```

## zstd-011 — Bound search effort with data-driven parameter tables

### Generic form
Before:
```text
c = head[h]
while c != NONE:
    n = match_length(c, cur)
    if n > best: best = n; where = c
    c = prev[c]
```
After:
```text
cfg = LEVELS[level]                   # {good, nice, max_chain}
budget = cfg.max_chain
if previous_best >= cfg.good: budget = budget / 4
c = head[h]
while c != NONE and budget > 0:
    n = match_length(c, cur)
    if n > best:
        best = n; where = c
        if n >= cfg.nice: break
    c = prev[c]
    budget -= 1
# by design: may return a shorter match than the full search
```

## zstd-012 — Use several indexes at different key lengths

### Generic form
Before:
```text
node = head[hashShort(p)]              # walk one chain of short keys
while node valid and tries > 0:
  keepLongest(node)
  node = next[node];  tries = tries - 1
```
After:
```text
hit = longTable[hashLong(p)]           # 7-8 byte key: rare but long
if matches(hit, p): return hit
hit = shortTable[hashShort(p)]         # 4 byte key: frequent but short
if matches(hit, p):
  better = longTable[hashLong(p + 1)]  # one cheap look ahead
  return longer(hit, better)
return NONE
```

## zstd-013 — Estimate once, then partition proportionally

### Generic form
Before:
```text
function split(items, limit):                // ends of the groups; cost() looks at the whole list
    ends = []
    first = 0
    for i in 1..len(items):
        if cost(items[first..i + 1]) > limit:
            ends.append(i)
            first = i
    return ends
```
After:
```text
function split(items, limit):
    ends = []
    if len(items) == 0: return ends
    each = cost(items) / len(items)          // estimated once for the whole unit
    n = max(1, floor(limit / each))
    for i in n..len(items) step n: ends.append(i)
    return ends
// 315-350x for 2,000 symbols in groups of about 2,000 bits
// a group can exceed the limit where items are unlike: only for a soft target
```

## zstd-015 — Hash chains in a window-sized ring, inserted lazily

### Generic form
Before:
```text
function longest(d, i, W):           // longest earlier match at i, at least 4 bytes, window W
    best = 0
    for p in max(0, i-W+1)..i:         // every position in the window
        best = max(best, match_length(d, p, i))
    return best if best >= 4 else 0
```
After:
```text
function longest(d, i, head, next, W):         // W a power of two; call for i = 0, 1, 2 ..
    h = hash4(d, i);  p = head[h];  best = 3
    while p is not none and i - p < W:
        if i + best < length(d) and d[p+best] == d[i+best]:    // could beat the best
            best = max(best, match_length(d, p, i))
        q = next[p & (W-1)]
        if q is none or q >= p: break      // slot was reused by a newer position
        p = q
    next[i & (W-1)] = head[h];  head[h] = i    // overwrites position i - W for free
    return best if best >= 4 else 0
// needs i+4 <= length(d); cap the number of steps: runs and repeated records make long chains
// a parser that skips ahead inserts the skipped positions just before its next search
// 45x on repeated records, 440x on text, window 32K
```

## zstd-016 — Fixed-size bucket rows filtered by small fingerprints

### Generic form
Before:
```text
c = head[bucket(key)]
while c != NONE:
    if verify(c, key): use(c)
    c = next[c]                 # dependent load per candidate
```
After:
```text
# row: up to R positions plus one tag byte for each
row = rows[bucket(key)]
mask = bits i in 0..row.count where row.tag[i] == tag(key)   # one vector compare
while mask != 0:
    i = countTrailingZeros(mask)
    mask = mask and (mask - 1)
    if verify(row.pos[i], key): use(row.pos[i])
# the row keeps only the newest R candidates
```

## zstd-017 — Binary search tree of suffixes with tracked common-prefix lengths

### Generic form
Before:
```text
function longest(d, i, W):           // longest earlier match at i, at least 4 bytes, window W
    best = 0
    for p in max(0, i-W+1)..i:         // every position in the window
        best = max(best, match_length(d, p, i))
    return best if best >= 4 else 0
```
After:
```text
function longest(d, i, head, kid, W):          // kid: 2W links; position p owns kid[2(p mod W)] and the next
    h = hash4(d, i);  p = head[h];  head[h] = i;  best = 0
    less = 2 * (i mod W);  more = less + 1     // links still to be filled in
    a = b = 0                          // prefix known equal to the smaller / larger neighbour
    while p is not none and i - p < W:
        m = min(a, b);  m += match_length(d, p+m, i+m);  best = max(best, m)
        k = 2 * (p mod W)
        if i + m == length(d):         // no byte left to compare: take over p's children
            kid[less] = kid[k];  kid[more] = kid[k+1]
            return best if best >= 4 else 0
        if d[p+m] < d[i+m]: kid[less] = p;  less = k + 1;  a = m;  p = kid[less]
        else: kid[more] = p;  more = k;  b = m;  p = kid[more]
    kid[less] = kid[more] = none
    return best if best >= 4 else 0
// search and insert in one descent; 3-18x over a hash chain on text, records, runs; 0.7x on random data
```

## zstd-018 — Predict this step's outcome from the previous position

### Generic form
Before:
```text
function text_smaller(text, c, p):       // the text ends with a value that occurs nowhere else
    n = 0
    while text[c + n] == text[p + n]:
        n += 1
    return text[c + n] < text[p + n]
function insert(t, p):                   // p becomes the root of the tree for its first two bytes
    c = take_root(t, p)                  // the old root; sets p as the new one
    low, high = [p, 0], [p, 1]           // where the next smaller and the next larger part is hung in
    while c != none:
        if text_smaller(t.text, c, p):
            t.child[low[0]][low[1]] = c
            low = [c, 1]
            c = t.child[c][1]
        else:
            t.child[high[0]][high[1]] = c
            high = [c, 0]
            c = t.child[c][0]
    t.child[low[0]][low[1]] = none
    t.child[high[0]][high[1]] = none
```
After:
```text
function text_smaller(text, c, p):
    n = 0
    while text[c + n] == text[p + n]:
        n += 1
    return text[c + n] < text[p + n]
function one_further(x):
    if x == none:
        return none
    return x + 1
function insert(t, p):                   // positions come in order: p - 1 was the last one
    c = take_root(t, p)
    low, high = [p, 0], [p, 1]
    guess = none                         // smaller than p - 1 with the same first byte, so one byte
    if p > 0:                            // further on it is smaller than p
        guess = one_further(t.child[p - 1][0])
    while c != none:
        if c == guess or text_smaller(t.text, c, p):
            if c == guess:
                guess = one_further(t.child[c - 1][1])
            t.child[low[0]][low[1]] = c
            low = [c, 1]
            c = t.child[c][1]
        else:
            t.child[high[0]][high[1]] = c
            high = [c, 0]
            c = t.child[c][0]
    t.child[low[0]][low[1]] = none
    t.child[high[0]][high[1]] = none
// timed with a guess for the larger side as well: 1.2x faster on text with long repeats
// no gain on words or random letters (0.97 to 1.01x)
```

## zstd-019 — Content-defined sampling with a cheap rolling hash for long-range repeats

### Generic form
Before:
```text
function repeats(d):                 // equal L-byte blocks anywhere in a very long input
    table = hash_map();  found = []
    for s in 0..length(d) - L + 1:
        h = hash_bytes(d[s : s+L])         // one table write per position
        if h in table and d[table[h] : table[h]+L] == d[s : s+L]: found.append((table[h], s))
        table[h] = s
    return found
```
After:
```text
function repeats(d):                   // MASK = 2^k - 1: index about one position in 2^k
    table = hash_map();  found = [];  r = 0
    for i in 0..length(d):
        r = ((r << 1) + GEAR[d[i]]) & ALL      // rolling hash; GEAR: 256 random 64-bit words
        s = i + 1 - L
        if s < 0 or ((r >> 40) & MASK) != 0: continue
        h = hash_bytes(d[s : s+L])         // strong hash only at sampled positions
        if h in table and d[table[h] : table[h]+L] == d[s : s+L]: found.append((table[h], s))
        table[h] = s
    return found
// the content decides which positions are sampled, so both copies choose the same ones
// extend each hit both ways, then continue behind it; repeats not much longer than 2^k can be missed
// 6-13x with L = 64, k = 7 and 4 KB repeats, all of them found
```

## zstd-020 — Approximate counting and coarse greedy selection for training

### Generic form
Before:
```text
function f(d):                       // how often does each K-byte string occur?
    keys = [d[i : i+K] for i in range(0, length(d)-K+1)]
    sort(keys)
    return lambda key: upper_bound(keys, as_key(key)) - lower_bound(keys, as_key(key))
```
After:
```text
function f(d):
    count = array(SIZE)                    // small enough for the cache
    for i in range(0, length(d)-K+1):
        count[hash_bytes(d[i : i+K]) mod SIZE] += 1
    return lambda key: count[hash_bytes(key) mod SIZE]
// never too low; too high when keys collide, so size it for the number of distinct keys
// 8-byte keys, 256K counters: 9-10x on 4 MB of text
// no gain on 16 KB, where clearing the table costs as much as sorting
```

## zstd-021 — Accelerate through barren regions

### Generic form
Before:
```text
function find_next(d, i, table):
    while i + 4 <= len(d):
        h = hash4(d, i)
        m = table[h]
        table[h] = i
        if m >= 0 and same4(d, m, i):
            return i
        i += 1                           // one by one through a megabyte of noise
    return none
```
After:
```text
function find_next(d, i, table):
    from = i                             // each search starts with small steps again
    while i + 4 <= len(d):
        h = hash4(d, i)
        m = table[h]
        table[h] = i                     // what is jumped over is not entered either
        if m >= 0 and same4(d, m, i):
            return i
        i += 1 + ((i - from) >> 6)
    return none
// counted, 60 KB of noise: 125x fewer lookups; in text with many repeats as many matches as before
// short repeats between long stretches of noise get lost: use a larger shift for higher levels
```

## zstd-022 — Bail out early when a cheap signal says the work won't pay

### Generic form
Before:
```text
function compress(block):                    // returns the block itself when it does not shrink
    counts = histogram(block)
    out = entropy_encode(block, counts)
    return out if len(out) + 128 < len(block) else block
```
After:
```text
function compress(block):
    counts = histogram(block)
    if max(counts) <= len(block) / 128 + 4: return block   // nearly flat: cannot win
    out = entropy_encode(block, counts)
    return out if len(out) + 128 < len(block) else block
// 16 KB blocks: 6.7-7x for random bytes, a tie (0.99-1.0x) for compressible ones
// the test looks at single bytes only: data with long repeats and flat counts needs another signal
```

## zstd-023 — Defer index maintenance until a query needs it

### Generic form
Before:
```text
function insert(t, bucket, v): t.rows[bucket].insert_sorted(v)
function lower_bound_in(t, bucket, v): return lower_bound(t.rows[bucket], v)
```
After:
```text
function insert(t, bucket, v): t.rows[bucket].append(v)
function lower_bound_in(t, bucket, v):
    if t.sorted[bucket] != len(t.rows[bucket]):            // number of entries at the last sort
        sort(t.rows[bucket])
        t.sorted[bucket] = len(t.rows[bucket])
    return lower_bound(t.rows[bucket], v)
// 1,024 buckets of about 32 entries: 2.2-2.4x when 0 or 16 buckets are queried after all inserts
// still 1.8x when each bucket is queried once
// loses (0.58x) with a lookup after every insert, because each lookup sorts again
```

## zstd-024 — Don't index what a long or repetitive match covers

### Generic form
Before:
```text
function insert_match(t, d, from, to):
    for i in from..to:                   // 100,000 zeros: 100,000 entries that say the same
        insert_position(t, d, i)
```
After:
```text
function insert_match(t, d, from, to):
    if to - from <= 384:
        for i in from..to:
            insert_position(t, d, i)
        return
    for i in from..from + 192:           // a sample at both ends, where matches can begin
        insert_position(t, d, i)
    for i in to - 192..to:
        insert_position(t, d, i)
// counted, a match of 100,000 bytes: 260x fewer entries
// a later match that begins in the middle is not found, or found late
```

## zstd-025 — Insert only a few representative positions after a hit

### Generic form
Before:
```text
// table: hash of the next 4 bytes -> position; a match of length n was found at pos
for p in pos + 1 .. pos + n:
    if p + 4 <= len(input): table[hash4(input, p)] = p       // index every skipped position
pos += n
```
After:
```text
end = pos + n
for p in [pos + 2, end - 2]:
    if p > pos and p + 4 <= len(input): table[hash4(input, p)] = p
pos = end
// 1.2x on text of words (output 0.4% smaller), 1.7x on input with long matches (output 3.4% smaller)
// the output is a different, equally valid compression; on other data it can be larger: measure the size
```

## zstd-026 — Index only the part of the reference data the index can hold

### Generic form
Before:
```text
for p in 0 ..= len(ref) - 4:                 // ref may be far larger than the table can remember
    table[hash4(ref, p)] = p                 // later positions overwrite earlier ones
```
After:
```text
keep = 8 * len(table)
start = max(0, len(ref) - keep)
for p in start ..= len(ref) - 4:             // empty when ref is shorter than 4 bytes
    table[hash4(ref, p)] = p
// 29-31x for a 1 MB reference and 4,096 slots; 85% of the slots end up identical
// not the same table: slots whose only entries lay before start stay empty, so a few old matches are lost
```

## zstd-027 — Reference or swap instead of copying

### Generic form
Before:
```text
function hand_over(producer, consumer):
    copy(consumer.buffer, 0, producer.buffer[0..producer.used])
    consumer.used = producer.used
    producer.used = 0
```
After:
```text
function hand_over(producer, consumer):      // both buffers have the same capacity
    b = consumer.buffer
    consumer.buffer = producer.buffer        // swap the two pointers
    producer.buffer = b
    consumer.used = producer.used
    producer.used = 0
// 3x for 256 bytes, 700x for 128 KB
// nobody else may hold a pointer to either buffer
```

## zstd-028 — Skip the secondary lookup when the primary already decided

### Generic form
Before:
```text
function find_match(recent, dictionary, data, i):
    c = recent[key(data, i)]                 // small table, in cache
    if c != none and matches(data, c, i):
        return c
    d = dictionary[key(data, i)]             // large table, usually a cache miss
    if d != none and dictionary_matches(d, data, i):
        return d
    return none
```
After:
```text
function find_match(recent, dictionary, data, i):
    c = recent[key(data, i)]
    if c != none:
        if matches(data, c, i):
            return c
        return none                          // a wrong candidate counts as the answer
    d = dictionary[key(data, i)]
    if d != none and dictionary_matches(d, data, i):
        return d
    return none
// 2.3-4.5x on mostly random data with a 4 MB dictionary
// differs: misses the dictionary matches behind a wrong candidate, so the output can get larger
```

## zstd-029 — Decide partitions from cheap fingerprints, with effort tiers

### Generic form
Before:
```text
# fixed blocks, whatever the data looks like
if items_in_block == 16384: end_block()
```
After:
```text
# by design block boundaries now follow the data
if is_literal: kind = ((value >> 5) & 6) | (value & 1)
else: kind = 8 + (length >= 9)
recent[kind] += 1
num_recent += 1
if num_recent >= 512 and block_size >= MIN_SIZE:
    if differs(recent, since_start): end_block()
    else: merge recent into since_start and clear it
```

## zstd-030 — Gate a speculative optimization on accumulated proof that it pays

### Generic form
Before:
```text
function encode_all(blocks, out):
    for b in blocks:
        append(out, try_split(b))            // tries many partitions, keeps the smallest result
```
After:
```text
function encode_all(blocks, out):
    credit = 0
    for b in blocks:
        if credit > 3:
            r = try_split(b)
        else:
            r = encode_plain(b)
        if len(r) < len(b):
            credit += len(b) - len(r)        // splitting may cost a few bytes, now we can afford them
        else:
            credit -= 1
        append(out, r)
// 4.6x on random blocks at the same size; 1.0x on compressible ones
// differs: the first block is never split, which cost 970 of 128 KB in a 32-block test
```

## zstd-031 — Read answers from data you already have

### Generic form
Before:
```text
has_zero = false
for v in data:
    count[v] += 1
    if v == 0: has_zero = true               // one more test per element
```
After:
```text
for v in data:
    count[v] += 1
has_zero = count[0] > 0                      // the histogram already knows
// 1.6x, 1.1x with wide vector instructions
// only for facts the summary holds exactly; a sampled or saturating histogram cannot answer this
```

## zstd-032 — Skip derived work that low-effort modes don't benefit from

### Generic form
Before:
```text
function compress(data, level):
    candidates = find_candidates(data)
    add_recent_offsets(data, candidates) // a second search through the same data
    return encode(data, candidates, level)
```
After:
```text
function compress(data, level, search_recent):   // "auto", true or false
    candidates = find_candidates(data)
    if search_recent == "auto":
        search_recent = level >= 10      // below that the gain in size is not worth the time
    if search_recent:
        add_recent_offsets(data, candidates)
    return encode(data, candidates, level)
// reported by zstd: a quarter less time in this layer at low levels
```

### Opus c4a95d16 2012-07-27 · `celt/celt.c` · `celt_encode_with_ec`
Signal: an extra full-size transform or analysis pass computed for every qualifying frame regardless of a speed/quality knob that the codec already exposes.
Source: https://github.com/xiph/opus/commit/c4a95d16 (BSD-3-Clause)
Before:
```c
ALLOC(bandLogE2, C*st->mode->nbEBands, opus_val16);
if (shortBlocks)
{
   VARDECL(celt_sig, freq2);
   ALLOC(freq2, CC*N, celt_sig);
   compute_mdcts(st->mode, 0, in, freq2, CC, LM);
   /* ... band energies into bandLogE2 ... */
}
```
After:
```c
ALLOC(bandLogE2, C*st->mode->nbEBands, opus_val16);
if (shortBlocks && st->complexity>=8)
{
   VARDECL(celt_sig, freq2);
   ALLOC(freq2, CC*N, celt_sig);
   compute_mdcts(st->mode, 0, in, freq2, CC, LM);
   /* ... band energies into bandLogE2 ... */
}
```

### Opus 8d43b185 2023-10-18 · `silk/PLC.c` · `silk_PLC_conceal`
Signal: An expensive optional processing stage that always runs regardless of a caller-configurable quality/complexity level.
Source: https://github.com/xiph/opus/commit/8d43b185 (BSD-3-Clause)
Before:
```c
if ( lpcnet != NULL && psDec->sPLC.fs_kHz == 16 ) {
    for( k = 0; k < psDec->nb_subfr; k += 2 ) {
        lpcnet_plc_conceal( lpcnet, frame + k * psDec->subfr_length );
    }
    for( i = 0; i < psDec->frame_length; i++ ) {
        sLPC_Q14_ptr[ MAX_LPC_ORDER + i ] = (int)floor(.5 + frame[ i ] * (float)(1 << 24) / prevGain_Q10[ 1 ] );
    }
}
```
After:
```c
if ( lpcnet != NULL && psDec->sPLC.fs_kHz == 16 ) {
    int run_deep_plc = psDec->sPLC.enable_deep_plc || lpcnet->fec_fill_pos != 0;
    if( run_deep_plc ) {
        for( k = 0; k < psDec->nb_subfr; k += 2 ) {
            lpcnet_plc_conceal( lpcnet, frame + k * psDec->subfr_length );
        }
        for( i = 0; i < psDec->frame_length; i++ ) {
            sLPC_Q14_ptr[ MAX_LPC_ORDER + i ] = (int)floor(.5 + frame[ i ] * (float)(1 << 24) / prevGain_Q10[ 1 ] );
        }
    } else {
        for( k = 0; k < psDec->nb_subfr; k += 2 ) {
            lpcnet_plc_update( lpcnet, frame + k * psDec->subfr_length );
        }
    }
}
/* decoder: st->DecControl.enable_deep_plc = st->complexity >= 5; */
```

## zstd-034 — Continue forward instead of restarting

### Generic form
Before:
```text
function read_at(d, pos):                    // blocks of 16 KB, decoded byte by byte
    restart(d, pos / 16384)                  // d.next = first position of the block
    while d.next <= pos: decode_next(d)
    return d.last
```
After:
```text
function read_at(d, pos):
    if d.block != pos / 16384 or pos + 1 < d.next: restart(d, pos / 16384)
    while d.next <= pos: decode_next(d)      // decodes and drops the gap
    return d.last
// reads that move forward by 0 to 200 bytes: 50x
// nothing to gain at random positions (0.8x measured); with an index inside the block, cap the gap
```

## zstd-035 — Map huge read-only inputs instead of reading them

### Generic form
Before:
```text
function load_dictionary(path):
    data = allocate(file_size(path))     // 4 GB, although the job looks at a few places only
    read_all(path, data)
    return data
```
After:
```text
function load_dictionary(path, budget):
    n = file_size(path)
    if n <= budget:                      // small: reading costs less than mapping
        data = allocate(n)
        read_all(path, data)
        return data
    return map_file(path, read_only)     // pages are loaded when touched, and dropped when memory
                                         // gets short: they can be read again from the file
// timed, 1% of the pages of a cached file are used: mapping it is 10-42x faster than reading all of
// it
// a file that gets shorter while it is mapped makes later reads fail
```

## zstd-036 — Seek over zero runs instead of writing them

### Generic form
Before:
```text
function write_block(f, b):
    append_file(f, b)                    // gigabytes of zeros, also in an image that is nearly empty
```
After:
```text
function write_block(f, b):              // a regular file, new and empty; f.skip starts at 0
    n = 0
    while n < len(b) and b[n] == 0:      // in real code a word or a vector at a time
        n += 1
    if n == len(b):
        f.skip += n
        return
    if f.skip > 0:
        seek_forward(f, f.skip)          // leaves a hole that takes no space
        f.skip = 0
    append_file(f, b)
function finish(f):
    if f.skip > 0:                       // a hole at the end does not make the file longer
        seek_forward(f, f.skip - 1)
        append_file(f, [0])
        f.skip = 0
// counted, 9 of 10 blocks are empty: 13x fewer bytes written
// pipes cannot seek; when an existing file is overwritten, the old bytes would show through
```

## zstd-038 — Turn short-period overlapping copies into wide copies with a fix-up table

### Generic form
Before:
```text
for k in 0..len:                  # byte by byte when period < 8
  dst[o + k] = dst[o + k - period]
```
After:
```text
ADD = [0, 1, 2, 1, 0, 4, 4, 4];  SUB = [0, 0, 0, -1, -4, 1, 2, 3]
s = o - period;  end = o + len     # period >= 1, 8 spare bytes after end
if period < 8:
  for k in 0..4: dst[o + k] = dst[s + k]
  s = s + ADD[period];  copy4(dst, o + 4, dst, s)
  s = s - SUB[period]              # same phase, now >= 8 behind
else:
  copy8(dst, o, dst, s);  s = s + 8
o = o + 8
while o < end:
  copy8(dst, o, dst, s);  o = o + 8;  s = s + 8
# pays most for periods 1, 2, 4, 8; for long runs of
# periods 3, 5, 6, 7 doubling the written span is faster
```

## zstd-039 — Spend heavily on one-time builds of structures reused many times

### Generic form
Before:
```text
function build(keys):                     // chains: cheap to build, each probe jumps through memory
    t = new_chained_table(1024)           // 4,096 keys: 4 per chain
    for k in keys: t.add(k)
    return t
```
After:
```text
function build(keys):                     // for a table that many jobs will search
    n = len(keys)                         // a power of two; one bucket per key
    start = zeros(n + 1)
    for k in keys: start[bucket(k, n) + 1] += 1
    for b in 0..n: start[b + 1] += start[b]
    at = start[0..n]; packed = zeros(n)
    for k in keys:
        b = bucket(k, n); packed[at[b]] = k; at[b] += 1
    return [start, packed]
function count(t, k):                     // reads one short run of neighbours
    b = bucket(k, len(t[1])); c = 0
    for i in t[0][b]..t[0][b + 1]:
        if t[1][i] == k: c += 1
    return c
// 4,096 keys, build included: 2.0-2.2x with 10,000 lookups, 0.34-0.43x with 1 to 100
```

## zstd-040 — Reuse precomputed state only while the job is small relative to it

### Generic form
Before:
```text
function compress_with(d, data):
    return run(d.tables, data)           // tables made for small inputs, also for 100 MB
```
After:
```text
function compress_with(d, data):         // d.tables: made once from the dictionary
    if len(data) <= SMALL or len(data) <= RATIO * len(d.text):
        return run(d.tables, data)       // building tables would cost more than the job
    t = build_tables(d.text, params_for(len(data) + len(d.text)))
    return run(t, data)
// timed, a job of 1 KB: 0.009 ms without a dictionary, 0.107 ms if the tables of a dictionary of
// 110 KB are built for it; what larger tables gain for large inputs was not measured
```

## zstd-041 — Refresh statistic-derived constants once per batch

### Generic form
Before:
```text
for s in symbols:
    price += log2(total) - log2(count[s])      // two logarithms per item
    count[s] += 1; total += 1
```
After:
```text
function add_prices(symbols, count, total):    // every count at least 1, total their sum
    price = 0; cost = []
    for (i, s) in indexed(symbols):
        if i % 128 == 0:                       // derived values once per batch
            for (k, n) in indexed(count): cost[k] = log2(total) - log2(n)
        price += cost[s]
        count[s] += 1; total += 1              // raw counts stay exact
    return price
// 8 kinds of symbols: 4.9x
// prices lag by up to 128 items: only for estimates, and smaller batches while counts are low
```

## zstd-042 — Run imprecise housekeeping once per unrolled iteration

### Generic form
Before:
```text
function scan(v):
    mark = 0; step = 1; acc = 0
    for i in 0..len(v):
        acc += work(v[i])
        if i > mark + 256: step += 1; mark = i      // checked for every item
    return [acc, step]
```
After:
```text
function scan(v):
    mark = 0; step = 1; acc = 0; i = 0
    while i + 2 <= len(v):
        acc += work(v[i]); acc += work(v[i + 1])
        if i > mark + 256: step += 1; mark = i      // once per pair: at most one item late
        i += 2
    if i < len(v): acc += work(v[i])
    return [acc, step]
// a few cycles of work per item: 1.4-1.8x
// only for checks that may come late; bounds stay checked for each item
```

## zstd-043 — Coalesce adjacent I/O steps into one call

### Generic form
Before:
```text
function read_blocks(f):
    out = []
    head = read(f, HEAD)
    while size_in(head) > 0:             // the last header says 0
        append(out, read(f, size_in(head)))
        head = read(f, HEAD)             // two calls for each block
    return out
```
After:
```text
function read_blocks(f):
    out = []
    n = size_in(read(f, HEAD))
    while n > 0:
        b = read(f, n + HEAD)            // the block and the header after it, which always exists
        append(out, slice(b, 0, n))
        n = size_in(slice(b, n, n + HEAD))
    return out
// counted, 99 blocks: 100 instead of 199 calls; timed, a call for a small piece costs about 1.4 us
// if the reads go through a buffer already nothing is gained; a stream may end without a last
// header only by mistake: treat it as an error
```

## zstd-044 — Store compact offsets from a movable base instead of pointers

### Generic form
Before:
```text
fn add(slot, pos) { table[slot] = address_of(pos) }       // 8 bytes; null means empty
fn find(slot, pos) {                      // the last position with this slot, if it is near
    let p = table[slot]
    return p != null && pos - position_of(p) < WINDOW ? position_of(p) : -1
}
```
After:
```text
let bias = WINDOW                         // an entry is position + bias in 4 bytes; all start as 0
fn add(slot, pos) {                       // positions never fall; WINDOW is far below LIMIT
    if pos + bias >= LIMIT {
        let down = pos + bias - WINDOW    // rare: move all entries down in one plain loop
        for i in 0..table.length { table[i] = max(table[i] - down, 0) }
        bias -= down
    }
    table[slot] = pos + bias
}
fn find(slot, pos) {
    let e = table[slot]                   // an empty entry is always too far away
    return pos + bias - e < WINDOW ? e - bias : -1
}
```

## zstd-045 — Store values at the narrowest width, and patch rare outliers out of band

### Generic form
Before:
```text
function total(lengths):             // bytes; 255 means the real value follows in the next 2 bytes
    s = 0; i = 0
    while i < len(lengths):
        if lengths[i] == 255:        // an escape test for every element
            s += lengths[i + 1] | (lengths[i + 2] << 8)
            i += 3
        else:
            s += lengths[i]
            i += 1
    return s
```
After:
```text
function total(b):                   // 16-bit values; at most one per block needed more
    s = 0
    for x in b.low: s += x           // no test, vectorises
    if b.long_at != -1: s += 65536   // the value at long_at is low[long_at] + 65536
    return s
// 3.4-9.2x for the sum; the narrower storage by itself was a tie (about 1.0x) in cache
// start a new block when a second long value appears
```

## zstd-047 — Keep a small fingerprint next to each entry so false candidates die without a second load

### Generic form
Before:
```text
function find(t, key):               // open addressing; empty entries have ref -1 and at least one exists
    i = hash(key) & t.mask
    while t.entry[i].ref != -1:
        if same(t.keys[t.entry[i].ref], key): return t.entry[i].ref      // a cache miss per candidate
        i = (i + 1) & t.mask
    return -1
```
After:
```text
function find(t, key):               // each entry also holds the top 32 bits of the 64-bit hash
    h = hash(key)
    i = h & t.mask; tag = h >> 32
    while t.entry[i].ref != -1:
        if t.entry[i].tag == tag and same(t.keys[t.entry[i].ref], key): return t.entry[i].ref
        i = (i + 1) & t.mask
    return -1
// 43-byte keys, table half full: 1.3x for hits and 1.55x for misses at 300,000 keys, 1.1x at 1,000
```

## zstd-048 — Align hot tables and rows to cache lines

### Generic form
Before:
```text
rows = allocate(64 * n)                      // any address: a row can lie across two cache lines
function sum(i): return sum_of_bytes(rows + 64 * i)
```
After:
```text
rows = allocate_aligned(64 * n, 64)          // row i is exactly one cache line
function sum(i): return sum_of_bytes(rows + 64 * i)
// random rows, wide vectors: 1.17-1.18x for 1 MB and 16 MB, 1.0x for 16 KB
// 1.0x when the row is read byte by byte: the work hides the second line
```

## zstd-049 — Fixed-size buckets used as rings with an in-band head

### Generic form
Before:
```text
function insert(bucket, x):          // newest first; the oldest falls off the end
    i = len(bucket) - 1
    while i > 0:
        bucket[i] = bucket[i - 1]
        i -= 1
    bucket[0] = x
function newest(bucket, k): return bucket[k]
```
After:
```text
function insert(bucket, x):          // slot 0 holds the cursor, the other slots are a ring
    n = len(bucket) - 1
    bucket[0] = (bucket[0] + n - 1) % n        // or a mask when n is a power of two
    bucket[1 + bucket[0]] = x
function newest(bucket, k):          // k is 0..n
    n = len(bucket) - 1
    return bucket[1 + ((bucket[0] + k) % n)]
// 4.6x with 64 slots, 12x with 256; mixed at 16 (0.7-2.3x), where a vector shift is as cheap
```

## zstd-050 — Give read-mostly data its own lookup-optimised layout

### Generic form
Before:
```text
function find(t, key):               // chains: next[] links entries scattered in insertion order
    i = t.head[hash(key) & t.mask]
    while i != -1:
        if t.key[i] == key: return t.value[i]
        i = t.next[i]
    return none
```
After:
```text
function find(t, key):               // built once: entries sorted by bucket, start[b]..start[b + 1]
    b = hash(key) & t.mask
    from = t.start[b]; end = t.start[b + 1]
    for i in from..end:
        if t.key[i] == key: return t.value[i]
    return none
// 1.25-1.3x with 2,000 entries, 2x with 1 million
// any insertion means a rebuild
```

## zstd-051 — Group state by lifetime so it can be cloned or shared as a block

### Generic form
Before:
```text
struct Tables: a, tmp1, b, c, tmp2, d
save(dst, src):
  copy(dst.a, src.a)
  copy(dst.b, src.b)
  copy(dst.c, src.c)
  copy(dst.d, src.d)
```
After:
```text
struct Tables: a, b, c, d, tmp1, tmp2
save(dst, src):
  copy_bytes(dst, src, offset_of(Tables.tmp1))
  // tmp1 and tmp2 are never read from a saved copy
```

## zstd-052 — Map several buffers into one monotonic index space

### Generic form
Before:
```text
function byte_at(dict, window, in_dict, i):  // both regions count from 0
    if in_dict:
        if i < dict.lowest:
            return none
        return dict.data[i]
    if i < window.lowest or i >= len(window.data):
        return none
    return window.data[i]
```
After:
```text
function byte_at(dict, window, i):           // the window's indices continue after the dictionary's
    if i < dict.lowest:
        return none                          // one test for "too old", whatever the region
    if i < len(dict.data):
        return dict.data[i]
    return window.data[i - len(dict.data)]
// 1.5x for candidates from both regions in random order; the tables need no region flag either
// window.lowest is 0 here: slide the window by raising one common lower limit, and rebase before overflow
```

## zstd-053 — Power-of-two circular tables indexed by mask, grown on demand

### Generic form
Before:
```text
function get(t, id): return t.slot[id % t.size]          // size is known only at run time
```
After:
```text
function get(t, id): return t.slot[id & (t.size - 1)]
function grow(t):                    // when the live range first..next fills the table
    old = t.slot; mask = t.size - 1
    t.size = t.size * 2
    t.slot = array(t.size, 0)
    for id in t.first..t.next: t.slot[id & (t.size - 1)] = old[id & mask]
// 3-4.4x over the division, 1.2-2.1x over compare-and-wrap
// the size must be a power of two, which can waste almost half the memory of a large table
```

## zstd-054 — One grow-only workspace per context, carved into all its tables

### Generic form
Before:
```text
function begin(ctx, a, b, c):        // sizes in bytes; three allocations and frees for each job
    free(ctx.x); free(ctx.y); free(ctx.z)
    ctx.x = allocate(a); ctx.y = allocate(b); ctx.z = allocate(c)
```
After:
```text
function begin(ctx, a, b, c):        // ctx starts as {base: none, cap: 0}
    a = (a + 63) & ~63; b = (b + 63) & ~63     // keep each table aligned
    if a + b + c > ctx.cap:
        if ctx.base != none: free(ctx.base)
        ctx.cap = a + b + c
        ctx.base = allocate(ctx.cap)
    ctx.x = ctx.base; ctx.y = ctx.x + a; ctx.z = ctx.y + b
// 4x for small jobs, over 300x for large ones, where fresh memory is mapped each time
// tables hold data from the last job: clear what must start at zero; the peak size stays allocated
```

## zstd-055 — Size tables and buffers to the actual input, not the configured maximum

### Generic form
Before:
```text
blockSize = requested                       # for example 4 MB
buffer = allocate(blockSize)
```
After:
```text
blockSize = 65536                           # smallest standard size
while blockSize < requested and blockSize < inputSize:
  blockSize = blockSize * 4
buffer = allocate(blockSize)                # still holds the input,
                                            # or reaches the request
```

## zstd-056 — Make reuse cheap: invalidate by moving markers, not by clearing memory

### Generic form
Before:
```text
at start of each job:
    zero(table)                               // cost follows table size
is_set(i): return table[i] != 0
```
After:
```text
at start of each job:
    current += 1                              // older marks become stale
set(i):    table[i] = current
is_set(i): return table[i] == current
when current wraps around: zero(table) once
```

## zstd-057 — Keep construction minimal; initialise only what will be read

### Generic form
Before:
```text
function make_state():
    s = malloc(size_of_state())
    zero_all(s)                              // includes the 16 KB table
    return s
function build_table(s, entries):
    copy(s.table, 0, entries)
    s.n = len(entries)
```
After:
```text
function make_state():
    s = malloc(size_of_state())
    s.n = 0                                  // only what is read before it is written
    return s
function build_table(s, entries):            // always runs before a lookup; lookups stay below s.n
    copy(s.table, 0, entries)
    s.n = len(entries)
// create, build and free: 2.0-2.3x with 16 entries, 1.3-1.5x when all 4,096 are written
// prove it with a memory sanitizer: a missed field is read as garbage
```

## zstd-058 — Bypass internal staging buffers when the caller's buffers are good enough

### Generic form
Before:
```text
while input.remaining > 0:
    n = min(input.remaining, STAGE)
    copy(stage, input.take(n), n)
    copy(output, stage, n)
```
After:
```text
if input.remaining >= STAGE and output.space >= input.remaining:
    n = input.remaining
    copy(output, input.take(n), n)    # one copy
while input.remaining > 0:
    n = min(input.remaining, STAGE)
    copy(stage, input.take(n), n)
    copy(output, stage, n)
```

## zstd-059 — Move large temporaries off the stack into caller-supplied scratch

### Generic form
Before:
```text
function count_kinds(src):
    count = zeros(4096)                  // a large array in the frame of a small function
    kinds = 0
    for x in src:
        if count[x] == 0:
            kinds += 1
        count[x] += 1
    return kinds
```
After:
```text
function scratch_size():                 // the caller asks once and keeps the memory
    return 4096
function count_kinds(src, scratch):      // scratch: all 0 at the start and again at the end
    if length(scratch) < scratch_size():
        fail("scratch is too small")
    kinds = 0
    for x in src:
        if scratch[x] == 0:
            kinds += 1
        scratch[x] += 1
    for x in src:                        // only what was used
        scratch[x] = 0
    return kinds
// timed with 20 bytes of input: the exact size instead of 4x or 16x too much 3.7 to 3.8x and 14 to 15x faster,
// clearing only what was used another 4.5 to 4.9x; with 2,000 bytes that clearing loses (0.7 to 0.8x)
// memory of the caller by itself gains no time over the stack (0.94 to 1.01x), but the stack stays small
```

### CMSIS-DSP e45dc7c2 2021-11-15 · `Source/MatrixFunctions/arm_mat_mult_opt_q31.c` · `arm_mat_mult_opt_q31`
Signal: a function that declares a variable-length local array sized from its input dimensions to hold an intermediate copy of the data.
Source: https://github.com/ARM-software/CMSIS-DSP/commit/e45dc7c2 (Apache-2.0)
Before:
```c
arm_status arm_mat_mult_q31(
    const arm_matrix_instance_q31 * pSrcA,
    const arm_matrix_instance_q31 * pSrcB,
    arm_matrix_instance_q31 * pDst)
{
    q31_t  State[numRowsB * numColsB * 1];
    q31_t *pSrcBT = State;
    /* ... */
    arm_mat_trans_q31(pSrcB, &BT);
    /* ... 2x2 blocked multiply ... */
}
```
After:
```c
arm_status arm_mat_mult_opt_q31(
  const arm_matrix_instance_q31 * pSrcA,
  const arm_matrix_instance_q31 * pSrcB,
        arm_matrix_instance_q31 * pDst,
        q31_t *pState)
{
    q31_t *pSrcBT = pState;
    /* ... */
    arm_mat_trans_q31(pSrcB, &BT);
    /* ... 2x2 blocked multiply ... */
}
```

## zstd-060 — Offer a caller-provided memory mode with exact size estimators

### Generic form
Before:
```text
function compress(data, level):
    c = {table: allocate(TABLE[level]), out: allocate(len(data) * 2)}    // may fail half way
    return run_compressor(c, data)
```
After:
```text
function context_size(level, max_input): // exact: the same formula that place() goes through
    return round_up(HEADER, 64) + round_up(TABLE[level], 64) + round_up(max_input + 32, 64)
function place(memory, size, level, max_input):
    if memory % 64 != 0 or size < context_size(level, max_input):
        return none                      // never allocates, never grows
    at = memory + round_up(HEADER, 64)
    c = {table: at, window: 0, end: 0}
    at += round_up(TABLE[level], 64)
    c.window = at
    c.end = at + round_up(max_input + 32, 64)
    return c
// counted, level 2 with inputs up to 1,000 bytes: 66,240 bytes, known before the start, and no
// allocation
```

## zstd-061 — Borrow memory that is temporarily dead as scratch

### Generic form
Before:
```text
side = array(n)                       # only alive during this call
low = decode_low(input, side)         # also fills side
high = decode_high(input, side)
for i in 0..n:
    out[2 * i] = low[i] + high[i]
    out[2 * i + 1] = low[i] - high[i]
```
After:
```text
side = view(out, n, n)                # second half of out
low = decode_low(input, side)
high = decode_high(input, side)       # last read of side
for i in 0..n:                        # first write to out
    out[2 * i] = low[i] + high[i]
    out[2 * i + 1] = low[i] - high[i]
```

## zstd-064 — Pool buffers in one size class, sized for steady-state concurrency

### Generic form
Before:
```text
function get_buffer(pool, n):
    b = pop_any(pool)                        // none if empty
    if b != none and b.size >= n:
        return b                             // 8 MB for a request of 1 KB
    if b != none:
        free(b)                              // and too small ones are thrown away
    return allocate(n)
```
After:
```text
function get_buffer(pool, n):                // jobs that run at once: size pool.max for that
    b = none
    if len(pool.items) > 0:
        b = pop(pool.items)
        if b.size < n or floor(b.size / 8) > n:
            free(b)                          // too small, or a waste: the pool adapts
            b = none
    if b == none:
        b = allocate(n)
    return b
function put_buffer(pool, b):
    if len(pool.items) < pool.max:
        append(pool.items, b)
    else:
        free(b)
// memory in the pool stays within 8 times what the jobs ask for
// sizes that jump up and down make it free and allocate all the time: use one size class then
```

## zstd-065 — Prepare shared state once, then reference it or snapshot-copy it per job

### Generic form
Before:
```text
# always layered: own table first, then the shared one
for k in 0..n:
  v = own[slot[k]]
  if v == NONE: v = shared[slot[k]]
  use(v)
  own[slot[k]] = k
```
After:
```text
if n >= div(slots, 8):
  copy(own, 0, shared, 0, slots)      # once
  for k in 0..n:
    use(own[slot[k]])                 # one probe, no branch
    own[slot[k]] = k
else:
  for k in 0..n:
    v = own[slot[k]]
    if v == NONE: v = shared[slot[k]]
    use(v)
    own[slot[k]] = k
```

## zstd-067 — Fold everything derived from a lookup into the table entry itself

### Generic form
Before:
```text
code  = decode_prefix_code()
run   = run_table[code]
level = level_table[code]
if code is escape: ...
```
After:
```text
entry = packed_table[peek_bits(N)]     # {level, run, length} in 4 bytes
skip_bits(entry.length)
run = entry.run; level = entry.level   # escape encoded as a sentinel run
```

## zstd-069 — Ship a pre-trained shared context for small messages

### Generic form
Before:
```text
function pack(message):
    return compress(message)             // too short to contain its own repetitions
function unpack(data):
    return decompress(data)
```
After:
```text
function pack(d, message):               // d: made once from samples, the same on both sides
    return d.id, compress_with(d.prepared_for_packing, message)
function unpack(dictionaries, id, data):
    d = dictionaries[id]                 // old ones are kept as long as such data exists
    if d == none:
        return none
    return decompress_with(d.prepared_for_unpacking, data)
// timed, messages of 231 bytes and 8 KB of samples as the dictionary: zstd 3.6 instead of 1.15
// times smaller, deflate 4.6 instead of 1.2
// packing took 24 instead of 7 us, since node prepares the dictionary again for each call;
// unpacking the same 6 us
// batches of 10 messages do as well without a dictionary, batches of 100 are 6.8 times smaller
```

## zstd-071 — Cache only the derived data, not the whole object that produced it

### Generic form
Before:
```text
function prepare(dictionary):
    c = new_context()                    // with buffers for a whole compression
    read_dictionary(c, dictionary)
    return c                             // one for each of 10,000 dictionaries
```
After:
```text
function prepare(dictionary):
    c = shared_context()                 // only to build with; it is used again
    read_dictionary(c, dictionary)
    return {tables: copy(c.tables), text: dictionary, id: c.id}    // what a reader looks at
// counted for an example with 128 KB of tables and 1 MB of working buffers: 10,000 dictionaries
// take 1.3 instead of 11.5 GB
```

## zstd-072 — Track validity per cached component, not with one global flag

### Generic form
Before:
```text
onResize():
  framebuffers.clear()
  renderPasses.clear()
```
After:
```text
onResize():
  framebuffers.clear()     // refer to old images
onShutdown():
  framebuffers.clear()
  renderPasses.clear()
```

## zstd-076 — Dispatch through a switch of direct calls, not a function-pointer table

### Generic form
Before:
```text
table = [run_a, run_b, run_c]
function call(kind, args):
    return table[kind](args)           # indirect, never inlined
```
After:
```text
function call(kind, args):
    switch kind:                       # small closed set
        case A: return run_a(args)     # direct calls
        case B: return run_b(args)
        case C: return run_c(args)
# measure both: a pointer to a fixed target can be just as fast
```

## zstd-079 — Record errors and check once after the loop

### Generic form
Before:
```text
function valid(xs, limit):
    for x in xs:
        if x >= limit: return false  // one exit edge per element
    return true
```
After:
```text
function valid(xs, limit):
    bad = false
    for x in xs:
        bad = bad | (x >= limit)     // no exit, so the loop vectorises
    return not bad
// 8-18x on valid input, 1.1-1.8x where each step also does a table lookup and a store
// slower (0.2-0.6x) if an error comes early; work after the error must be harmless
```

## zstd-081 — Choose a branch or a conditional move by how predictable the condition is, and pin the instruction

### Generic form
Before:
```text
// a compiler may turn this into a branch around the load
if code == 0:
    value = next
else:
    value = ring[slot]
```
After:
```text
candidate = ring[slot]               // always safe to load
barrier(candidate)                   // value is now in a register
value = select(code == 0, next, candidate)
// verify in the disassembly: conditional move, no jump
```

## zstd-084 — Compare and count in machine words; find the first difference with count-trailing-zeros

### Generic form
Before:
```text
k = 0
while k < n and a[i + k] == b[j + k]:
  k = k + 1
return k
```
After:
```text
k = 0                                      # little-endian loads
while k + 8 <= n:
  diff = load8(a, i + k) ^ load8(b, j + k)
  if diff != 0: return k + (countTrailingZeros(diff) >> 3)
  k = k + 8
while k < n and a[i + k] == b[j + k]:
  k = k + 1
return k
```

## zstd-085 — Use bit-manipulation instructions where they win, and plain shifts where they do not

### Generic form
Before:
```text
function field(word, bits):                  // bits: 0..31
    return u32(word & MASK[bits])            // MASK[b] = 2^b - 1, loaded from memory
```
After:
```text
function field(word, bits):
    return keep_low_bits(word, bits)         // one instruction where the CPU has it
// or, on any CPU: word & ((1 << bits) - 1), with bits below the word width
// random widths: the instruction gives 1.08-1.48x over the table, the shift 0.69x with old shift
// instructions and 4.2x when the compiler can vectorise it. Time all three with your compiler
```

## zstd-087 — Put a compile-time constant in front of rare-path conditions

### Generic form
Before:
```text
if packet.type == ENCRYPTED and FEATURE_ENCRYPTION_ENABLED:
    decrypt(packet)                       # reference kept, test executed
```
After:
```text
if FEATURE_ENCRYPTION_ENABLED and packet.type == ENCRYPTED:
    decrypt(packet)                       # vanishes when the feature is off
```

## zstd-092 — Choose the unaligned-load idiom per compiler

### Generic form
Before:
```text
word = value of (4-byte pointer) p       # undefined or slow on some targets
# ... repeated all over the code
```
After:
```text
function read4(p):
  if ACCESS == 0: return block copy of 4 bytes from p     # portable default
  if ACCESS == 1: return field of a packed structure at p
  if ACCESS == 2: return direct load at p                 # last resort
ACCESS = best known for (compiler, target), can be overridden
```

## zstd-098 — Vectorize array-of-struct narrowing with a vector overflow check and a scalar fallback

### Generic form
Before:
```text
function narrow(src, out):                // records offset, literals, match, unused: 32 bits each
    long = -1                             // out: 32 + 16 + 16 bits
    for i in 0..len(src):
        s = src[i]
        if s[1] > 65535 or s[2] - 3 > 65535: long = i
        out[i] = [s[0] + 3, s[1] & 65535, (s[2] - 3) & 65535]
    return long                           // where a value did not fit
```
After:
```text
function narrow(src, out):                // len(src) even; literals and match below 2^31
    long = -1
    for i in 0..len(src) step 2:
        v = add(join(src[i], src[i + 1]), [3, 0, -3, 0, 3, 0, -3, 0])      // one 32-byte register
        if v[1] > 65535 or v[2] > 65535 or v[5] > 65535 or v[6] > 65535:    // one compare and mask
            r = narrow_scalar(src, i, out)                 // rare
            if r >= 0: long = r
        else:                                              // one byte shuffle, one 16-byte store
            out[i] = [v[0], v[1], v[2]]; out[i + 1] = [v[4], v[5], v[6]]
    return long
// 16 to 1,027 records: 2.0-2.8x; with one long value among them 1.45-2.8x
// tied to the exact layout of both records: check it at compile time
```

## zstd-100 — Count histograms in narrow vector lanes, widen periodically, and process the dense value range first

### Generic form
Before:
```text
function histogram(a, hist):              // hist: 256 zeros
    for x in a: hist[x] += 1              // the same counter again and again waits for its last store
```
After:
```text
function histogram(a, hist):              // most bytes expected in 0..8
    i = 0; dense = 0
    while i + 16 <= len(a):
        n = min(255, floor((len(a) - i) / 16))             // byte lanes hold up to 255
        for v in 0..8:
            c = fill(16, 0)
            for k in 0..n: c = add(c, equal(load(a, i + 16 * k, 16), fill(16, v)))     // equal: 1 or 0
            hist[v] += sum_lanes(c); dense += sum_lanes(c)     // widen before the lanes overflow
        i += 16 * n
    while i < len(a):
        if a[i] < 8: hist[a[i]] += 1; dense += 1
        i += 1
    if dense < len(a):                                     // only when larger bytes occur
        for x in a:
            if x >= 8: hist[x] += 1
// bytes all in 0..8: 2.9-4.1x, 6-8x in a native build; measured with 32-byte lanes; one value only: 2.2-3.6x
// bytes over 0..256: 0.66-0.78x, the second pass comes on top
```

## zstd-102 — Block auto-vectorization where it makes the loop slower

### Generic form
Before:
```text
# whole library at the highest level
copyLoop: unrolled + vectorised + preamble checks
          # typical trip count: 1 or 2
```
After:
```text
# only the functions with short loops, only on the affected target
if target == affected and compiler == affected:
  copyLoop, decode: optimisation level 2
# everything else keeps the highest level
```

## zstd-103 — Fixed-size copies: explicit vector moves where memcpy lowers badly, scalar moves where a register is wide enough

### Generic form
Before:
```text
function copy16(d, i, s, j):
    for k in 0..16: d[i + k] = s[j + k]   // or a call to the library copy
```
After:
```text
function copy16(d, i, s, j):
    store(d, i, load(s, j, 16))           // one register; for 8 bytes a plain 64-bit register
// 10-18x over bytes one by one, 5-11x over a real call to the library copy
// most compilers already turn a copy of constant size into this: look before you write it by hand
```

## zstd-105 — Keep several loop iterations in flight: hash ahead, probe two positions, pipeline the stages

### Generic form
Before:
```text
function count_repeats(d, table):            // table: large; hash, load, compare, then the next one
    n, i = 0, 0
    while i < len(d):
        if table[hash(d[i])] == d[i]:
            n += 1
            i += 4
        else: i += 1
    return n
```
After:
```text
function count_repeats(d, table):            // table: one slot more than hash() can return
    n, i = 0, 0
    if len(d) == 0: return 0
    found = table[hash(d[0])]
    while i < len(d):
        ahead = if i + 1 < len(d) then table[hash(d[i + 1])] else 0   // under way before the test
        if found == d[i]:
            n += 1
            i += 4
            if i < len(d): found = table[hash(d[i])]
        else:
            i += 1
            found = ahead
    return n
// 8.0-8.5x with a table of 16 MB and hardly any hit
// frequent hits waste the load made ahead; a table in the first cache level has nothing to hide
```

## zstd-106 — Decode ahead into a small ring and prefetch each item's far memory before executing it

### Generic form
Before:
```text
function run(items, window):         // each item leads to a far, unpredictable address
    state = START;  out = []
    for item in items:
        state = next_address(state, item)
        out.append(use(window[state]))         // likely a cache miss
    return out
```
After:
```text
AHEAD = 16                           // power of two
function run(items, window):
    ring = array(AHEAD);  state = START;  out = [];  n = length(items)
    for i in 0..n + AHEAD:
        if i >= AHEAD and i - AHEAD < n:
            out.append(use(window[ring[i & (AHEAD - 1)]]))     // the oldest: loaded by now
        if i < n:
            state = next_address(state, items[i])
            ring[i & (AHEAD - 1)] = state
            prefetch(address_of(window, state))
    return out
// 1.3-1.5x with a 128 MB window
// slower (0.85-0.9x) when the window fits in cache: choose by window size
```

## zstd-108 — Detect cold shared state and warm only what the next work will touch

### Generic form
Before:
```text
function decode_job(d, job):             // d.last: the dictionary of the job before
    return decode(job, job.dictionary)   // the first reads of a new dictionary all miss the cache
```
After:
```text
function decode_job(d, job):
    if job.dictionary != d.last:
        d.last = job.dictionary
        if job.steps > 16:               // a short job reads too little of the table
            prefetch(job.dictionary.table, 0, length(job.dictionary.table))
        near = min(length(job.dictionary.body), job.steps * 64)
        prefetch(job.dictionary.body, length(job.dictionary.body) - near, near)
    return decode(job, job.dictionary)
// timed, 2,000 dictionaries in random order: 1.35 to 1.4x faster for jobs of 40 and 1,000 steps, but
// 0.9x for jobs of 4 steps
// without the test a dictionary that stays in use costs 1.1 to 1.4x
```

## zstd-109 — Prefetch per cache line, at the right cache level, and far enough ahead

### Generic form
Before:
```text
function warm(buf, p, n):
    for i in 0..n:
        prefetch(address_of(buf, p + i))       // 64 requests for the same line
```
After:
```text
LINE = 64
function warm(buf, p, n):            // n >= 1
    first = p - (address_of(buf, p) mod LINE)  // start of the line that holds byte p
    for q in first..p + n step LINE:
        prefetch(address_of(buf, q))
// 1.1x on 256-byte blocks scattered over 256 MB, 2-3x when closer to the CPU
// but no prefetch at all was as fast there (0.94-1.11x), and on a sequential scan:
// keep it only where a measurement shows a gain
```

## zstd-110 — Split a mixed token stream into homogeneous sub-streams, each with its own model

### Generic form
Before:
```text
compressed = compress(interleaved_vertices)
```
After:
```text
header.position_bytes = write(compress(all positions))
header.tangent_bytes  = write(compress(all tangents))
header.color_bytes    = write(compress(all colors))
header.uv_bytes       = write(compress(all uvs))
```

## zstd-112 — Reuse the previous unit's coding table when it is still valid and still cheap

### Generic form
Before:
```text
function table_for(block):
    return build_table(histogram(block))              // and its header is written each time
```
After:
```text
last = null                                           // table of the previous block, code length per symbol
function table_for(block):                            // returns the table and whether it is new
    h = histogram(block)
    if last != null:
        size = 0; valid = true
        for s in 0..256:
            if h[s] > 0 and last[s] == 0: valid = false        // it cannot code this symbol
            size += h[s] * last[s]
        if valid and size <= estimate(h) + HEADER_BITS: return [last, false]
    last = build_table(h)
    return [last, true]
// 256-byte blocks: 7.0-7.7x; 16 KB blocks: 0.95-0.97x in time, the header is still saved
// estimate must be much cheaper than build_table, or leave the size test out for small blocks
```

## zstd-113 — Encode one long serial bitstream as several independently decodable streams

### Generic form
Before:
```text
// one bitstream: each code length decides where the next code starts
for i in 0..n:
    e = table[peek(stream, MAX_BITS)]
    out[i] = e.symbol;  skip(stream, e.bits)
```
After:
```text
// encoder splits the input into 4 parts, one bitstream each, and stores the sizes
q = n / 4                               // the 4th part also takes n mod 4
for i in 0..q:
    for s in 0..4:                      // 4 independent chains overlap
        e = table[peek(stream[s], MAX_BITS)]
        out[s*q + i] = e.symbol;  skip(stream[s], e.bits)
decode the rest of part 4 from stream[3]
// refill once per several symbols when the bit word is wide enough
```

## zstd-114 — Design the bit reader around a wide container, plain shift-and-mask and a cheap refill

### Generic form
Before:
```text
read(n):                       # n <= 16
    if count < n:              # refill test on every read
        cache |= next_16_bits() << (16 - count)
        count += 16
    value = top n bits of cache
    cache <<= n; count -= n
    return value
```
After:
```text
refill():                      # once per 3 reads of <= 16 bits
    ptr += used / 8; used = used mod 8
    if ptr + 8 <= end: word = load_be64(ptr)
read(n):                       # n >= 1, no test
    value = (word << used) >> (64 - n)
    used += n
    return value
loop: a = read(n1); b = read(n2); c = read(n3); refill()
```

## zstd-115 — Pack each code into one word and write through independent accumulators

### Generic form
Before:
```text
for s in symbols:
    v = code[s]; n = length[s]             # two loads
    word = load_be32(out + pos / 8)        # read-modify-write
    word |= v << (32 - n - pos mod 8)
    store_be32(out + pos / 8, word)
    pos += n
```
After:
```text
# entry = value << 8 | length; codes <= 12 bits
for s0, s1, s2, s3 in symbols by 4:
    e0..e3 = entry[s0..s3]
    a = (acc << len(e0) | val(e0)) << len(e1) | val(e1)
    b = val(e2) << len(e3) | val(e3)       # independent chain
    acc = a << (len(e2) + len(e3)) | b
    bits += len(e0) + len(e1) + len(e2) + len(e3)
    store_be64(out, acc aligned to top)    # always, needs 8 bytes slack
    out += bits / 8; bits = bits mod 8
```

## zstd-116 — Use table-driven ANS with per-symbol transforms precomputed at table build

### Generic form
Before:
```text
function encode(symbols, bits_of, out):
    for s in symbols:                    // whole bits: a symbol of 90% still costs 1 bit
        put_bits(out, bits_of[s].code, bits_of[s].length)
```
After:
```text
function build(norm, L):                 // norm: counts that sum to L = 2^k; spread: any fixed order
    spread = spread_symbols(norm, L)
    next = norm[0..len(norm)]
    t = {decode: [], encode: [], L: L}
    for s in 0..len(norm):
        append(t.encode, [])
    for x in 0..L:
        s = spread[x]
        n = next[s]
        next[s] += 1
        b = highest_bit(L) - highest_bit(n)
        append(t.decode, {symbol: s, bits: b, base: (n << b) - L})
        append(t.encode[s], x)           // the state for the number n = norm[s] + position
    return t
function encode(t, norm, symbols, out):  // from the last symbol to the first
    x = t.L                              // states are kept as L..2L
    for i in 0..len(symbols) backwards:
        s = symbols[i]
        b = highest_bit(x) - highest_bit(norm[s])
        if (x >> b) < norm[s]:
            b -= 1                       // so that norm[s] <= x >> b < 2 * norm[s]
        put_bits(out, x & ((1 << b) - 1), b)
        x = t.L + t.encode[s][(x >> b) - norm[s]]
    return x                             // the decoder starts with it and reads the bits backwards
function decode(t, x, count, in_bits):
    out = []
    for i in 0..count:                   // one table entry for each symbol
        e = t.decode[x - t.L]
        append(out, e.symbol)
        x = t.L + e.base + get_bits(in_bits, e.bits)
    return out
// counted, 100,000 symbols, the most frequent one 90%: 0.646 instead of 1.179 bits for each
// symbol with whole-bit codes; the limit is 0.643
```

## zstd-117 — Code wide-range integers as an entropy-coded bucket plus raw extra bits

### Generic form
Before:
```text
function put(out, x):                     // 7 bits per byte, a loop with an unpredictable end
    while x > 127:
        append(out, (x & 127) | 128); x = x >> 7
    append(out, x)
```
After:
```text
function split(x):                        // returns code, extra bits, how many
    if x < 16: return [x, 0, 0]           // exact while small
    h = 31 - clz(x)
    return [12 + h, x - (1 << h), h]      // log-spaced; the code goes to the entropy coder
function join(code, extra):               // extra: read_bits(BITS[code])
    return BASE[code] + extra             // BASE: 0..16, then 16, 32, 64, ...
// splitting: 1.14-1.22x faster than writing 7-bit groups; the gain is in size, where codes are skewed
// the bucket limits are part of the format and cannot be changed later
```

## zstd-118 — Make headers size-dependent, imply what can be derived, and compress table descriptions

### Generic form
Before:
```text
function put_header(out, kind, size):    // size: 0 to 2^20 - 1
    append(out, kind)
    append(out, size & 255)
    append(out, (size >> 8) & 255)
    append(out, size >> 16)
```
After:
```text
function put_header(out, kind, size):    // kind: 0 to 3; the lowest 2 bits hold it, the next 2 the form
    if size < 16:
        append(out, kind | (size << 4))                  // 1 byte: form 0
    else if size < 16 + 4096:
        v = size - 16                    // starts where the shorter form ends: no value twice
        append(out, kind | (1 << 2) | ((v & 15) << 4))
        append(out, v >> 4)
    else:
        v = size - 16 - 4096
        append(out, kind | (2 << 2) | ((v & 15) << 4))
        append(out, (v >> 4) & 255)
        append(out, v >> 12)
// counted, sizes with most of them small: 1.6 bytes for each header instead of 4
// the reader must check that a size fits what follows, and refuse form 3
```

## zstd-119 — Count symbols into several private sub-tables and merge in a fixed-length pass

### Generic form
Before:
```text
for b in bytes: count[b] += 1      // repeats wait on the same counter
```
After:
```text
c = 4 tables of 256 zeros
for each group of 4 bytes b0..b3:
    c[0][b0] += 1;  c[1][b1] += 1
    c[2][b2] += 1;  c[3][b3] += 1
for b in the last 0..3 bytes: c[0][b] += 1
for i in 0..256: count[i] = c[0][i] + c[1][i] + c[2][i] + c[3][i]
// one table wins under about 1 KB; on newer cores measure on real data
```

## zstd-120 — Look up all codes first, then fetch extra bits, skipping zero-length reads

### Generic form
Before:
```text
function read_record(codes, bits):        // three fields: code, table, extra bits, one after the other
    a = BASE[codes[0]] + bits.read(NBITS[codes[0]])
    b = BASE[codes[1]] + bits.read(NBITS[codes[1]])
    c = BASE[codes[2]] + bits.read(NBITS[codes[2]])
    return [a, b, c]
```
After:
```text
function read_record(codes, bits):
    a = BASE[codes[0]]; na = NBITS[codes[0]]      // six independent loads first
    b = BASE[codes[1]]; nb = NBITS[codes[1]]
    c = BASE[codes[2]]; nc = NBITS[codes[2]]
    if na > 0: a += bits.read(na)         // reads depend on each other: only the needed ones
    if nb > 0: b += bits.read(nb)
    if nc > 0: c += bits.read(nc)
    return [a, b, c]
// 5% of the fields with extra bits: 1.9-2.1x; 50% at random: 1.24-1.5x
```

## zstd-121 — Size the coding table to the input, and search table depth for minimum total size

### Generic form
Before:
```text
function table_bits(counts):
    return 11                            // 2,048 table entries, also for 40 symbols
```
After:
```text
function table_bits(counts, total):      // total: number of symbols
    used = 0
    for c in counts:
        if c > 0:
            used += 1
    low = max(5, highest_bit(max(used, 2) - 1) + 1)
    high = max(low, min(11, highest_bit(max(total, 2) - 1) - 1))
    best = high
    best_size = none
    for bits in low..=high:              // each step costs one estimate, not a compression
        size = header_size(counts, bits) + payload_size(counts, bits)
        if best_size == none or size < best_size:
            best = bits
            best_size = size
    return best
// counted with exact code lengths and a simple model of the header, 40 to 3,000 symbols: 0.1%
// fewer bits than with a limit of 11, and decoding tables of 395 instead of 2,048 entries on
// average
```

## zstd-122 — Build length-limited prefix codes by repaying a Kraft debt, and sort symbols with buckets

### Generic form
Before:
```text
while live nodes > 1:
    a, b = two smallest live weights       # full scan each time
    replace them with node(a.weight + b.weight)
depth of each leaf = code length
```
After:
```text
leaves = sort symbols by count             # buckets, or any fast sort
merged = empty queue                       # fills in increasing order
repeat n - 1 times:
    a = pop smaller of leaves.front, merged.front
    b = pop smaller of leaves.front, merged.front
    parent[a] = parent[b] = new node
    merged.push(a.weight + b.weight)
for node from root down: depth[node] = depth[parent[node]] + 1
if any depth > LIMIT: cap it, then lengthen the
    cheapest codes until the Kraft sum fits
```

## zstd-123 — Build decode tables with fixed-length, branch-free fills

### Generic form
Before:
```text
function fill(counts, size):
    table = array(size, 0)
    at = 0
    for s in 0..len(counts):
        for i in 0..counts[s]:               // an inner loop of unpredictable length
            table[at] = s
            at += 1
    return table
```
After:
```text
function fill(counts, size):
    table = array(size + 8, 0)               // room for the last store to overrun
    at = 0
    for s in 0..len(counts):
        for k in 0..counts[s] step 8:
            for i in 0..8: table[at + k + i] = s     // one store of eight entries
        at += counts[s]                      // the next symbol overwrites the excess
    return table[0..size]
// 1.19-1.28x for 2,048 entries of 2 bytes, for short and for long counts
```

## zstd-124 — Parse table headers with bit tricks and bulk operations, not bit-by-bit loops

### Generic form
Before:
```text
function skipped(bits):                      // 2-bit flags: 3 means "three more, and another flag"
    n = 0
    while (bits & 3) == 3:
        n += 3
        bits = bits >>> 2
    return n + (bits & 3)
```
After:
```text
function skipped(bits):                      // bits: 32, unsigned
    k = trailing_zeros(~bits | 0x80000000) >> 1       // whole flags of value 3, counted at once
    return 3 * k + ((bits >>> (2 * k)) & 3)
// 3.1x for 0 to 11 repeats, 21x where the compiler can vectorise it
// 0.65x when there never is a repeat, unless vectorised (4.1x)
```

## zstd-125 — Pick between a small single-symbol and a large multi-symbol decode table with a calibrated cost model

### Generic form
Before:
```text
function decode(block, code):                // always one symbol per lookup
    t = build_single(code)
    return decode_single(block, t)
```
After:
```text
function decode(block, code):
    // costs measured beforehand, per table built and per symbol decoded
    single = BUILD_1 + block.count * STEP_1
    double = BUILD_2 + block.count * STEP_2 * (1 - code.share_of_pairs / 2)
    if double < single: return decode_double(block, build_double(code))
    return decode_single(block, build_single(code))
// two symbols per lookup, table included: 1.7x for 60,000 symbols of about 2 bits
// 0.43x for 500 symbols, 0.95-0.97x for 60,000 symbols of 7 bits: that is why the choice must be made
```

## zstd-126 — Split oversize bit-fields across a refill only on the rare path, and compile the path out where it cannot occur

### Generic form
Before:
```text
function put_bits(w, v, n):              // w.acc holds up to 32 bits; n: 0 to 31
    if n > 16:                           // tested for every field, on every machine
        put_part(w, v & 0xffff, 16)
        put_part(w, v >> 16, n - 16)
    else:
        put_part(w, v, n)
```
After:
```text
function put_offset(w, v, n):            // only this field can be longer than the space that is left
    if ACC_BITS == 32 and n > 32 - 7:    // a constant: with 64 bits the compiler drops all of this
        low = n - 16
        put_part(w, v & ((1 << low) - 1), low)
        flush_bytes(w)                   // leaves at most 7 bits
        put_part(w, v >> low, 16)
    else:
        put_part(w, v, n)                // at most 7 + 25 bits
    flush_bytes(w)
function put_part(w, v, n):              // the caller knows that there is room
    w.acc = w.acc | (v << w.used)
    w.used += n
// counted, offsets of up to 28 bits: 9.2% of them take the long way with 32 bits, none with 64
// test it on purpose: ordinary data rarely gets there
```

## zstd-127 — Parallelise by cutting work into self-contained units whose outputs simply concatenate

### Generic form
Before:
```text
stream = header()
stream += compress(data, finish = true)
stream += checksum(data)
```
After:
```text
n = max(1, ceil(size / SHARD))         // empty input: one empty shard
parallel for i in 0..n:
  piece = data[i * SHARD..min((i + 1) * SHARD, size)]
  part[i] = compress(piece, end_at_byte_boundary, finish = (i == n - 1))
  check[i] = checksum(piece)
total = check[0]
for i in 1..n:
  total = combine(total, check[i], length of piece i)
stream = header() + concatenate(part) + total
// decompresses to the same data; the compressed bytes differ
```

## zstd-128 — Create more jobs than threads, with a size cap tied to how far each job looks back

### Generic form
Before:
```text
thread t handles n*t/T .. n*(t+1)/T   // one slow slice delays the join
```
After:
```text
chunk = max(1, n / (T * 8))
run on every thread:
    loop:
        a = atomic_add(next, chunk)  // returns the old value
        if a >= n: break
        for i in a .. min(a + chunk, n): f(i)
join
```

## zstd-130 — Let each parallel unit read a tail of its predecessor as context

### Generic form
Before:
```text
function compress_chunk(data, first, last):
    return compress(view(data, first, last), [])         // knows nothing of the chunk before
```
After:
```text
function compress_chunk(data, first, last):              // chunks run in parallel
    start = max(0, first - OVERLAP)          // the input of the chunk before, read only
    return compress(view(data, first, last), view(data, start, first))
// counted with a small matcher on text: 9% smaller for chunks of 1,000 bytes, 2% for 10,000
// costs the time to index OVERLAP bytes per chunk; the decoder needs the chunk before
```

## zstd-131 — Acquire per-job resources inside the worker, release them early, and pool uniform buffers

### Generic form
Before:
```text
enqueue(data):
  h = pool.acquire()         // blocks when empty
  queue.push(() -> work(h, data); commit(h))
```
After:
```text
enqueue(data):
  queue.push(() ->
    h = pool.acquire()
    work(h, data); commit(h))
```

## zstd-133 — Hand data between stages by reference: one shared ring, pointer swaps, mask-indexed job tables

### Generic form
Before:
```text
function submit(p, data):                // data: buffer that the caller fills again
    job = {number: p.next, input: copy_of(data)}
    set(p.jobs, p.next, job)
    p.next += 1
function result_of(p, n):
    return get(p.jobs, n)
```
After:
```text
JOBS = 16                                // a power of two
function submit(p, data):                // returns an empty buffer for the full one
    at = p.next & (JOBS - 1)
    if p.next - p.done == JOBS:          // the oldest is still in use: the caller must wait
        return none
    old = p.jobs[at].input
    p.jobs[at] = {number: p.next, input: data}
    p.next += 1
    return old
function result_of(p, n):
    return p.jobs[n & (JOBS - 1)]
// timed with 256 KB in each item: 1.1 to 1.5x faster than a queue with new buffers; with 128 bytes no
// clear difference (0.94 to 1.04x), with 200 items in a burst it is too short (1.01 to 1.04x of one thread)
```

## zstd-134 — Run order-dependent steps incrementally, in workers, ordered by ticket

### Generic form
Before:
```text
function finish(chunks):                     // coordinator, after all workers are done
    h = SEED
    for c in chunks:
        h = checksum(h, c)                   // a second pass over data that left the cache
    return h
```
After:
```text
function on_chunk(s, i, data):               // worker i, while data is in its cache
    lock(s.mutex)
    while s.turn != i:                       // s.turn starts at 0, s.h at SEED
        wait(s.changed, s.mutex)
    unlock(s.mutex)
    s.h = checksum(s.h, data)                // only the owner of the turn gets here
    lock(s.mutex)
    s.turn = i + 1                           // also when this chunk failed, or the rest hangs
    broadcast(s.changed)
    unlock(s.mutex)
// no gain per byte for a hash that is slower than memory; the coordinator gets rid of the whole pass
// waiting for a turn blocks the worker: keep the checksum much shorter than the job
```

## zstd-135 — Isolate the serial stage as its own producer and run it before each job's private setup

### Generic form
Before:
```text
loop
    batch = analyse(next_inputs())
    run_workers(batch)                 // idle during analyse
```
After:
```text
queue = bounded_queue(capacity)
analysis thread, higher priority:
    for inputs in all_inputs: queue.push(analyse(inputs))     // blocks when full
    queue.close()
main thread:
    while (batch = queue.pop()) exists: run_workers(batch)    // blocks when empty
```

## zstd-138 — Start sooner and publish results as they become ready

### Generic form
Before:
```text
function run_all(jobs, out):
    for j in jobs:
        start(j)
    for j in jobs:
        wait_done(j)
    for j in jobs:                           // the first byte leaves after the last job
        append(out, j.result)
```
After:
```text
function on_done(s, i, result, out):         // s.results: none for each job; s.next starts at 0
    lock(s.mutex)
    s.results[i] = result
    while s.next < len(s.results) and s.results[s.next] != none:
        append(out, s.results[s.next])       // everything that is complete up to here
        s.results[s.next] = none
        s.next += 1
    unlock(s.mutex)
// the first output leaves when job 0 is done, not when all are; the total time stays the same
// one slow early job still holds back everything behind it
```

## zstd-140 — Adapt work intensity to pipeline back-pressure, with hysteresis

### Generic form
Before:
```text
function choose_level(s):
    return s.level                           // too slow on a fast network, too weak on a slow one
```
After:
```text
function choose_level(s):                    // after each job; s.votes and s.pause start at 0
    if s.output_waiting and not s.input_waiting:         // output is the bottleneck: spare time
        s.votes = max(s.votes, 0) + 1
    else if s.input_full and not s.output_waiting:       // we are the bottleneck
        s.votes = min(s.votes, 0) - 1
    else:
        s.votes = 0
    if s.pause > 0:
        s.pause -= 1
    else if abs(s.votes) >= 3:               // three times in a row, not one spike
        step = 1
        if s.votes < 0:
            step = -1
        s.level = max(s.lowest, min(s.highest, s.level + step))
        s.votes = 0
        s.pause = 8                          // let the change take effect
    return s.level
// no gain when one level fits the machine and the network; adapts within 3 jobs otherwise
// the output now depends on timing: offer it as an option
```

## zstd-141 — Cut parallel jobs at content-defined boundaries so output stays synchronisable

### Generic form
Before:
```text
function cuts(data):
    out = []
    for p in 0..len(data) step JOB_SIZE:     // one inserted byte moves every later cut
        append(out, min(p + JOB_SIZE, len(data)))
    return out
```
After:
```text
function cuts(data):                         // MASK: 2^k - 1, for a mean distance of 2^k
    out = []
    first = 0
    h = 0                                    // depends on the last 32 bytes only
    for i in 0..len(data):
        h = ((h << 1) + MIX[data[i]]) & 0xffffffff
        n = i + 1 - first
        if (n >= MIN_JOB and (h & MASK) == 0) or n == MAX_JOB:
            append(out, i + 1)
            first = i + 1
    if first < len(data):
        append(out, len(data))
    return out
// counted after inserting 1 byte in 200,000: 99.7% of the jobs unchanged instead of 0.3%
// costs 1.1-1.3 ns per byte, and jobs of unequal size balance worse
```

## zstd-142 — Run independent parameter trials on a pool, and prune the grid to the ranges that win

### Generic form
Before:
```text
function best_setting(data):
    best = none
    for k in 16..2048 step 16:
        for d in [6, 8, 10, 12, 14, 16]:
            r = trial(data, k, d)
            if best == none or r.size < best.size:
                best = r
    return best
```
After:
```text
function best_setting(pool, data):
    trials = []
    for k in 48..2048 step 16:           // ranges that never won on real data are left out
        for d in [6, 8]:
            append(trials, [k, d])
    best = {r: none, at: 0}
    pool.each(pool.size, length(trials), i => attempt(data, trials[i], i, best))
    return best.r
function attempt(data, t, i, best):
    r = trial(data, t[0], t[1])          // each trial needs memory of its own
    lock(best)
    if best.r == none or r.size < best.r.size or (r.size == best.r.size and i < best.at):
        best.r, best.at = r, i           // equal sizes: the first one, whatever order the threads have
    unlock(best)
// timed: 4.3 to 6.6x faster on 8 threads, 8 to 14x if half of the trials are left out as well
// a pruned range can hide the best setting for unusual data: keep a switch for the full search
```

## zstd-143 — Benchmark the exact scenario, phase by phase, with timing that fits its scale

### Generic form
Before:
```text
calls = 0
start = clock()
while clock() - start < TARGET:       # clock read every 100 calls
    repeat 100 times: work()
    calls += 100
report (clock() - start) / calls
```
After:
```text
count = conservative first guess
best = infinity
for round in 0..ROUNDS:
    start = clock()
    repeat count times: sink += work()
    elapsed = clock() - start
    if elapsed == 0:                   # below timer resolution
        count = count * 100; redo this round
    best = min(best, elapsed / count)
    count = ceiling(TARGET / best)     # clamp to the integer range
report best; use sink
```

## zstd-144 — Treat code layout as a variable: align hot loops and compare across many layouts

### Generic form
Before:
```text
emit_symbol:                          // address depends on code above
    ...
    jump_if_more emit_symbol
```
After:
```text
align 16
emit_symbol:                          // starts at a fetch boundary
    ...
    jump_if_more emit_symbol
```

## zstd-147 — Feed profile-guided optimisation with a representative built-in workload

### Generic form
Before:
```text
fn release(source) {
  let probe = compile(source, ["-O3", "-fprofile-generate"])
  run(probe, ["short", "one-mode"])                  // the other mode counts as cold
  return compile(source, ["-O3", "-fprofile-use"])
}
```
After:
```text
fn release(source) {
  let probe = compile(source, ["-O3", "-fprofile-generate"])
  for mode in ALL_MODES { run(probe, ["long", mode]) }
  return compile(source, ["-O3", "-fprofile-use"])
}
```

## zstd-149 — Instrument waits and progress so both humans and control loops can see the bottleneck

### Generic form
Before:
```text
function report(items, seconds):
    return [items / seconds]             // says nothing about how it was reached
```
After:
```text
// batches is counted once per group by the receiver; items >= batches >= 1
function report(items, batches, seconds):
    return [items / seconds, items / batches, 1 - batches / items]
```

## zstd-152 — Keep expensive invariant checks at loop boundaries, not inside the loop

### Generic form
Before:
```text
function insert_all(t, items):
    for i in items:
        check_whole_table(t)             // reads all of it: debug builds become useless
        insert_one(t, i)
```
After:
```text
function insert_all(t, items):
    check_whole_table(t)
    for i in items:
        insert_one(t, i)                 // cheap checks may stay in here
    check_whole_table(t)
// counted, 1,000 items into a table of 4,096: 500x fewer entries read
// an error is found later: switch the check inside the loop on again to find the place
```

## zstd-153 — Provide compile-time switches that keep exactly one implementation of each multi-variant function

### Generic form
Before:
```text
function decode(b):
    if length(b) < 64:                   // all variants and their tables are in the program
        return decode_small(b)
    if length(b) < 4096:
        return decode_medium(b)
    return decode_large(b)
```
After:
```text
FORCED = build_option("DECODER")         // a constant: "small", "medium", "large" or none
function decode(b):                      // the compiler drops the variants that cannot be reached
    if FORCED == "small" or (FORCED == none and length(b) < 64):
        return decode_small(b)
    if FORCED == "medium" or (FORCED == none and length(b) < 4096):
        return decode_medium(b)
    return decode_large(b)
// counted: 17 KB less for two variants with tables of 8 KB each
// every variant must be able to handle every input; test each setting of the switch
```

## zstd-154 — Bundle every size-reducing knob into one minimal-size build profile

### Generic form
Before:
```text
forceInline helper(...)
unrolled tail, separate medium-length path, prefetching
# building for size still emits all of it
```
After:
```text
SIZE_LEVEL = user setting, else 1 if compiler optimizes for size, else 0

if SIZE_LEVEL == 0:
    forceInline helper(...); unrolled medium path; prefetch
else:
    plain helper(...); looped medium path; no prefetch
if NO_STREAMING:
    omit the incremental interface
```
