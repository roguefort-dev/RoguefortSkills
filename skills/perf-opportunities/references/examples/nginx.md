# Before/after examples for nginx cards (35 cards)

Each `## <card id>` section holds one or more examples. A "Generic form" example is language-neutral pseudocode of the technique; the others are real changes, cut down to the lines that show the technique and distilled from the cited commits, not verbatim. Fetch one card's examples with:
awk '/^## nginx-NNN /{p=1;print;next} /^## /{p=0} p' nginx.md

## nginx-001 — Freeze known key sets into a read-only hash built once at startup

### Generic form
Before:
```text
for i in 0..K:
    if s == key[i]: return i
return none
```
After:
```text
// at startup: fill a fixed table from the known keys, never modified later
lookup(s):
    h = hash(s) mod size
    while table[h] is not empty:
        if table[h].key == s: return table[h].value
        h = (h + 1) mod size
    return none
```

## nginx-004 — Order a tree by a machine-word hash and compare the full key only on ties

### Generic form
Before:
```text
function goes_left(a, b):            // compares the long keys at every level
    return compare(a.key, b.key) < 0
```
After:
```text
function goes_left(a, b):            // hash is computed once and stored in the node
    if a.hash != b.hash: return a.hash < b.hash
    return compare(a.key, b.key) < 0           // equal hashes: the full key decides
// 1.8-1.9x
// the tree is no longer in key order, so ordered walks and range lookups are gone
```

## nginx-005 — Embed list links in the object so one node can sit in several structures

### curl 09b9fc9009 2013-08-02 · `lib/multi.c` · `curl_multi_add_handle`
Signal: a container allocates a separate tracking node for every object added to it, holding the list links and per-member state plus a pointer back to the object, although every object always gets exactly one such node.
Source: https://github.com/curl/curl/commit/09b9fc9009 (curl)
Before:
```c
struct Curl_one_easy {
  struct Curl_one_easy *next;
  struct Curl_one_easy *prev;
  struct SessionHandle *easy_handle;
  struct connectdata *easy_conn;
  CURLMstate state;
  /* ... */
};
struct Curl_multi {
  struct Curl_one_easy easy;  /* circular list sentinel */
  /* ... */
};

/* in curl_multi_add_handle(): */
easy = calloc(1, sizeof(struct Curl_one_easy));
if(!easy)
  return CURLM_OUT_OF_MEMORY;
easy->next = &multi->easy;
easy->prev = multi->easy.prev;
multi->easy.prev = easy;
easy->prev->next = easy;

/* in curl_multi_remove_handle(): */
free(easy);
```
After:
```c
struct SessionHandle {
  struct Curl_one_easy *next;
  struct Curl_one_easy *prev;
  struct SessionHandle *easy_handle;
  struct connectdata *easy_conn;
  CURLMstate mstate;
  /* ... rest of the handle ... */
};
#define Curl_one_easy SessionHandle
struct Curl_multi {
  struct Curl_one_easy *easyp;
  struct Curl_one_easy *easylp; /* last node */
  /* ... */
};

/* in curl_multi_add_handle(): */
easy = data;
easy->next = NULL;
if(multi->easyp) {
  struct Curl_one_easy *last = multi->easylp;
  last->next = easy;
  easy->prev = last;
  multi->easylp = easy;
}
else {
  easy->prev = NULL;
  multi->easylp = multi->easyp = easy;
}

/* in curl_multi_remove_handle(): no free */
```

## nginx-007 — Audit "startup only" code for quadratic algorithms: sort once, merge-sort lists

### Generic form
Before:
```text
function load(entries):
    out = []
    for e in entries: insert_after_equals(out, e)        // shifts everything behind it
    return out
```
After:
```text
function load(entries):
    out = []
    for e in entries: out.append(e)
    return stable_sort(out)                  // stable: equal entries keep their given order
// 26-33x for 16,384 entries, 3.4x for 512, 1.4-1.5x for 16
// also 3.3-5.1x for 512 entries that arrive in order
```

## nginx-008 — Compile prefix-matching rules into a search tree at configuration time

### Generic form
Before:
```text
function route(rules, path):                 // the longest prefix that fits
    best = -1
    for i in 0..len(rules):
        if starts_with(path, rules[i]) and (best < 0 or len(rules[i]) > len(rules[best])): best = i
    return best
```
After:
```text
function route(sorted, parent, path):        // sorted once; parent: the longest other rule that is its prefix
    lo, hi = 0, len(sorted)
    while lo < hi:                           // the last rule that is not after the path
        m = (lo + hi) / 2
        if sorted[m] <= path: lo = m + 1
        else: hi = m
    i = lo - 1
    while i >= 0 and not starts_with(path, sorted[i]): i = parent[i]
    return i
// 30-32x for 872 prefixes; a tree with a node per path letter reached 82-86x
// only 1.0-1.6x for 10 prefixes
```

## nginx-009 — Longest-prefix match: radix tree, or a direct-index first level plus short range lists

### Generic form
Before:
```text
function f(rules, x):                // longest prefix that matches address x
    best = none;  longest = -1
    for r in rules:
        if x >> (BITS - r.len) == r.addr >> (BITS - r.len) and r.len > longest:
            best = r.value;  longest = r.len
    return best
```
After:
```text
// build: cut the address space where the winning rule changes; first[t] = index of the first
// range with top bits t (every t starts one, first[] has a final end entry);
// ranges = (lowest low part, value), ascending
function f(first, ranges, x):          // BITS = 32, LOW = 16 for IPv4
    i = first[x >> LOW];  end = first[(x >> LOW) + 1]
    low = x & ((1 << LOW) - 1)
    while i + 1 < end and ranges[i+1][0] <= low: i += 1    // usually zero or one step
    return ranges[i][1]
// 7x with 20 rules, 225x with 1000; costs 2^16 slots, rebuild on change
// if many ranges share one top part, binary-search between i and end
// a bit-by-bit trie updates in place: 12-16x with 1000 rules, but 0.6x with 20
```

## nginx-010 — Match hierarchical wildcards with per-label nested hashes, not regexes

### Generic form
Before:
```text
function f(suffixes, host):          // suffix "example.com" stands for *.example.com
    best = none;  longest = 0
    for i in 0..length(suffixes):      // or one regular expression per rule
        if host.endswith("." + suffixes[i]) and length(suffixes[i]) > longest:
            best = i;  longest = length(suffixes[i])
    return best
```
After:
```text
function f(root, host):                // e.child: hash from label to node; e.value: rule or none
    e = root;  best = none;  end = length(host)
    while true:
        start = host.rfind(".", 0, end) + 1        // last label not yet used
        label = host[start : end]
        if label not in e.child: return best
        e = e.child[label]
        if start == 0: return best         // * needs at least one more label on the left
        if e.value is not none: best = e.value     // deeper = more specific
        end = start - 1
// look exact names up in a plain hash first
// cost depends on the labels in the host, not on the number of rules
// 2x with 50 rules, 190x with 5000, slower with 5 (0.26x)
```

## nginx-014 — Search text by scanning for a cheap first signal, then confirming; skip ahead with shift tables

### Generic form
Before:
```text
state = 0
for each byte b at i:
    state = advance(state, b)              # state machine per byte
    if state == ACCEPT: report(i)
```
After:
```text
i = 0
loop:
    i = find_byte(buf, i, ANCHOR)          # vectorised scan
    if none: stop                          # ANCHOR = rarest byte of pattern
    if rest of pattern matches around i: report(i)
    i += 1
```

## nginx-015 — Use the order you already maintain to stop scanning early

### Generic form
Before:
```text
function find(queue, id):            // sorted by id, ascending
    for i in 0..len(queue):
        if queue[i] == id: return i
    return -1
```
After:
```text
function find(queue, id):
    for i in 0..len(queue):
        if queue[i] >= id:           // passed the place where it would be
            if queue[i] == id: return i
            return -1
    return -1
// 1.1-1.8x for ids spread evenly, half of them absent; 4.4-337x when the ids wanted are near the front
// for long arrays use binary search; this suits linked lists
```

## nginx-017 — Find an unknown limit by doubling until failure, then binary search

### Generic form
Before:
```text
q = max_quant
while estimate_bits(q) > budget and q < 127:
    q += 1
```
After:
```text
if estimate_bits(max_quant) <= budget: return max_quant
lo = max_quant; step = 1                 # lo always fails
while lo + step < 127 and estimate_bits(lo + step) > budget:
    lo += step; step *= 2
hi = min(lo + step, 127)
while hi - lo > 1:
    mid = (lo + hi) / 2
    if estimate_bits(mid) > budget: lo = mid else: hi = mid
return hi
```

## nginx-020 — Carry progress across calls instead of restarting from the beginning

### Generic form
Before:
```text
on_more_data(buffer):
  i = 0
  while i < buffer.length:
    if is_terminator(buffer[i]): return i
    i += 1
  return NOT_FOUND            # next call rescans everything
```
After:
```text
on_more_data(buffer):
  i = state.scanned
  while i < buffer.length:
    if is_terminator(buffer[i]): state.scanned = 0; return i
    i += 1
  state.scanned = i
  return NOT_FOUND
```

## nginx-022 — Amortize cleanup: expire a few entries per operation, and only when space is needed

### Generic form
Before:
```text
function insert(q, now, e):                  // entries live for q.ttl
    remove every x of q with x.time + q.ttl <= now         // looks at all entries
    q.append({time: now, e})
```
After:
```text
function insert(q, now, e):                  // q is in time order: the oldest is at the front
    for i in 0..2:                           // two per insert: a backlog shrinks
        if len(q) > 0 and q.front().time + q.ttl <= now: q.pop_front()
        else: break
    q.append({time: now, e})
// 8-14x with 64 live entries, 570-670x with 4,096
// readers must check the age themselves: expired entries can remain, and all do when inserts stop
```

## nginx-028 — Ignore small deadline changes: re-arm a timer only when it moves past a tolerance

### Generic form
Before:
```text
function on_activity(t, conn, now, timeout):               // ordered set of (deadline, connection)
    d = now + timeout
    t.remove((conn.deadline, conn))
    t.insert((d, conn))
    conn.deadline = d
```
After:
```text
function on_activity(t, conn, now, timeout):
    d = now + timeout
    if d >= conn.deadline and d - conn.deadline < 300: return    // milliseconds
    t.remove((conn.deadline, conn))
    t.insert((d, conn))
    conn.deadline = d
// 100 timers: 3.9-4.1x when a connection is active about every 100 ms, 1.3x at 1 s, a tie when gaps are far longer
// a connection may time out up to 300 ms early
```

## nginx-032 — Do not recompute what another layer already computes

### Generic form
Before:
```text
data = library.decode(block)               # hashes data inside
digest = hash(digest, data)                # and hashed again here
```
After:
```text
data = library.decode(block, skipDigest)   # the caller owns the digest
digest = hash(digest, data)
```

## nginx-033 — Overwrite an existing entry instead of tombstoning it and appending a new one

### Generic form
Before:
```text
function set(list, key, value):
    for e in list:
        if e.live and e.key == key: e.live = false
    list.append({key, value, live: true})
```
After:
```text
function set(list, key, value):              // at most one live entry per key
    for e in list:
        if e.live and e.key == key:
            e.value = value
            return
    list.append({key, value, live: true})
// replaces followed by 4 walks: 2-2.2x (8 replaces) and 7-8x (64) on a list of 8, 1.5-3.2x on a list of 64
// the entry keeps its old place in the order, and a reader that holds the entry sees the new value
```

## nginx-038 — Key on compact binary forms, not text, and store only what the index does not already hold

### Generic form
Before:
```text
function limit_for(ip): return limits.get(format_ip(ip))     // key "192.168.10.24"
```
After:
```text
function limit_for(ip): return limits.get(ip)                // key: the 32-bit address itself
// 15-17x when the text was made for the lookup, 1.8-1.9x when it was already there
// normalise first: one address must not have two binary forms (IPv4 inside IPv6)
```

## nginx-039 — Use the free low bits of aligned pointers as tags

### Generic form
Before:
```text
struct Leaf
    data[...]
    next: pointer; prev: pointer
    count: u16; mode: u8              // plus padding
```
After:
```text
struct Leaf aligned to 512            // low 9 bits of its address are zero
    data[...]                         // gains the space of count, mode, padding
    next_tagged: next | mode
    prev_tagged: prev | count         // count < 512
count = prev_tagged & 511
prev  = prev_tagged & ~511
```

## nginx-042 — Store append-only collections as chunked arrays (an unrolled list)

### Generic form
Before:
```text
function push(l, x):                 // one allocated node per element
    node = {value: x, next: none}
    if l.last == none: l.head = node
    else: l.last.next = node
    l.last = node
```
After:
```text
function push(l, x):                 // chunks of 32 elements, linked
    if l.last == none or l.last.n == 32:
        c = {n: 0, item: array(32, 0), next: none}
        if l.last == none: l.head = c
        else: l.last.next = c
        l.last = c
    l.last.item[l.last.n] = x
    l.last.n += 1
// against one node per element: 9-15x to append, 2.6-12x to iterate
// against a doubling array: 3.6x at 20 items, but 0.6x at 1,000 and 0.3-1.0x to iterate
// what chunks still offer there: elements never move and no large copy happens
```

## nginx-043 — Make direct-indexed tables sparse: null for empty buckets, sentinel-terminated rows

### Generic form
Before:
```text
function find(table, k):             // each slot: {rows, n}
    b = table[k >> 16]
    low = k & 0xFFFF
    for i in 0..b.n:
        if low >= b.rows[i].start and low <= b.rows[i].last: return b.rows[i].value
    return 0
```
After:
```text
function find(table, k):             // each slot: rows, or none; every list ends with a row of value 0
    rows = table[k >> 16]
    if rows == none: return 0
    low = k & 0xFFFF; i = 0
    while rows[i].value != 0:
        if low >= rows[i].start and low <= rows[i].last: return rows[i].value
        i += 1
    return 0
// 1.3-1.6x for random keys over a large table, half the first-level memory; 1.0-1.1x for a few hot keys
// 0 must never be a real value
```

## nginx-047 — Keep a cursor past exhausted arena blocks

### Generic form
Before:
```text
function alloc(pool, n):             // n fits in an empty block; tries every block from the first
    for i in 0..len(pool.blocks):
        b = pool.blocks[i]
        if b.cap - b.used >= n: return take(b, n)
    return take(add_block(pool), n)
```
After:
```text
function alloc(pool, n):             // pool.current starts at 0; each block has failed = 0
    for i in pool.current..len(pool.blocks):
        b = pool.blocks[i]
        if b.cap - b.used >= n: return take(b, n)
        b.failed += 1
        if b.failed > 4 and i == pool.current: pool.current = i + 1      // retired
    return take(add_block(pool), n)
// 40-66x at 20,000 allocations; the gain grows with the number of full blocks
// the space left in a retired block is lost until the pool is freed
```

## nginx-048 — Return small churned objects to a free list inside the arena

### Generic form
Before:
```text
acquire():
  return heap_alloc(RECORD)

release(r):
  heap_free(r)
```
After:
```text
acquire():
  if free_head != NONE:
    r = free_head; free_head = r.link    // link reuses a dead field
    return r                             // contents are stale
  return arena.emplace_back()

release(r):
  r.link = free_head; free_head = r

finish():
  arena.destroy()
```

## nginx-054 — Put bounded data on the stack, inline, or in static storage

### Generic form
Before:
```text
sizes = allocate(count * element_size)   # count is at most 256
parse(sizes)
free(sizes)
data = builder.close_and_copy_out()      # allocate + copy even for 20 bytes
```
After:
```text
sizes = fixed array of 256 on the stack
parse(sizes)
data = builder.view_internal()           # points into builder's own buffer
use(data)
builder.release()
```

## nginx-057 — Reuse freed bookkeeping slots with a bounded scan

### Generic form
Before:
```text
function track(p): slots.append(p)
function release(p):
    i = last index with slots[i] == p
    free(p)
    slots[i] = NONE                          // the slot is lost until the arena goes
```
After:
```text
function track(p):
    n = len(slots)
    for i in 1..=min(4, n):                  // look at the newest four only
        if slots[n - i] == NONE:
            slots[n - i] = p
            return
    slots.append(p)
function release(p):
    i = last index with slots[i] == p
    free(p)
    slots[i] = NONE
// 4,000 random operations, 2 to 4 blocks alive: 4 slots instead of 2,001, and 1.06-1.14x
// 50 to 100 alive: 1,918 instead of 2,032 and 0.95x, because most holes lie outside the window
```

## nginx-058 — Exploit the bump pointer: reset instead of rebuild, grow in place when you are last

### Generic form
Before:
```text
function serve(requests):
    for r in requests:
        pool = create_pool()         // allocates its blocks again each time
        handle(pool, r)
        destroy_pool(pool)
```
After:
```text
function serve(requests):
    pool = create_pool()
    for r in requests:
        handle(pool, r)
        for b in pool.blocks: b.used = 0       // keep the blocks, rewind them
        pool.current = 0
    destroy_pool(pool)
// 117-127x for the pool management itself
// every pointer into the pool is dead after the rewind; one huge request keeps its blocks
```

## nginx-061 — Extend the previous buffer or descriptor instead of adding a new one

### Generic form
Before:
```text
function add(chain, at, n):          // one allocated descriptor for every piece
    chain.append({at: at, len: n})
```
After:
```text
function add(chain, at, n):
    if len(chain) > 0:
        last = chain[len(chain) - 1]
        if last.at + last.len == at:           // directly after the previous piece
            last.len += n
            return
    chain.append({at: at, len: n})
// 42x for 2,000 adjoining pieces, and one descriptor instead of 2,000 for the later write
// check any limit on the length of one descriptor, and that both pieces share one owner
```

## nginx-074 — Admit entries only after repeated use, and keep useless entries out

### Generic form
Before:
```text
function get(c, key):
    e = c.lookup(key)
    if e is present: return e
    v = fetch(key)
    c.insert(key, v)                         // evicts something
    return v
```
After:
```text
function get(c, key):
    e = c.lookup(key)
    if e is present: return e
    v = fetch(key)
    slot = hash(key) & 0xFFFF
    if c.seen[slot] == 0: c.seen[slot] = 1   // first sighting: remember it, do not store it
    else: c.insert(key, v)
    return v
// 256 entries, 200 hot keys, 60% of the requests for one-time keys: fetches fall from 16,248 to 12,672, 1.3x
// loses (0.68x) without one-time keys: each hot key is fetched twice (400 instead of 200)
// clear seen now and then: once most slots are set, everything is admitted (4,096 slots gained 1.05x)
```

## nginx-089 — Put the common case first, and measure what "common" really is

### Generic form
Before:
```text
loop:
    code = decode()
    if code == ESCAPE: read long form
    else if code == END: break
    else: normal run/level
    if position > limit: error               # every symbol
```
After:
```text
# coefficients are stored at position & MASK, so a bad run stays inside the block
loop:
    code = decode()
    if code is normal:                       # tested first, falls through
        normal run/level
    else if code == END: break
    else: read long form                     # escape last
after loop: if position > limit: error     # once
```

## nginx-090 — Work a machine word at a time instead of a byte at a time

### Generic form
Before:
```text
function put(out, state, code, bits):          // most significant bit first; out starts zeroed
    for i in reversed(0..=bits - 1):
        out[state.pos >> 3] |= ((code >> i) & 1) << (7 - (state.pos & 7))
        state.pos += 1
```
After:
```text
// state: acc (unsigned 64-bit), free = 64, at = 0; code < 2^bits, 1 <= bits <= 32
function put(out, state, code, bits):
    if bits < state.free:
        state.acc = u64(state.acc << bits) | code
        state.free -= bits
        return
    rest = bits - state.free         // bits that do not fit
    high = 0 if state.free == 64 else u64(state.acc << state.free)
    store_be64(out, state.at, high | (code >> rest))
    state.at += 8
    state.acc = code                 // its already written high bits are shifted out later
    state.free = 64 - rest
// 12-19x; flushing a byte at a time from the same accumulator gave 5-6.5x
// at the end, shift acc left by free and write the bytes in use
```

## nginx-093 — Scan read-only until the first change, and write only from there

### Generic form
Before:
```text
function to_lower(s):                // appends byte by byte, even if nothing changes
    out = []
    for c in s: out.append(c + 32 if c >= 65 and c <= 90 else c)
    return out
```
After:
```text
function to_lower(s):
    i = 0
    while i < length(s) and (s[i] < 65 or s[i] > 90): i += 1   // read only
    if i == length(s): return s                // unchanged: no copy at all
    out = list(s[0..i])
    for k in i..length(s): out.append(s[k] + 32 if s[k] >= 65 and s[k] <= 90 else s[k])
    return out
// 1.8-2.5x when little or nothing changes
// a vectorised loop that rewrites every byte into a sized buffer was 7-21x faster than this scan,
// so scan by words or vectors
```

## nginx-095 — Write primitives specialised to your data (ASCII, short lengths, binary keys)

### Generic form
Before:
```text
for c in text:
  if not lib_is_alnum(c) and c != '_':     // "C" locale
    out.push(BACKSLASH)
  out.push(c)
```
After:
```text
for c in text:
  if (c < 'a' or c > 'z') and (c < 'A' or c > 'Z')
     and (c < '0' or c > '9') and c != '_':
    out.push(BACKSLASH)
  out.push(c)
```

## nginx-096 — Remove branches with bit tricks and conditional selects

### Generic form
Before:
```text
function find(node, key):            // walks to the last node on the key's path
    last = none
    while node is not none:
        last = node
        if key < node.key: node = node.left
        else: node = node.right
    return last
```
After:
```text
function find(node, key):            // the two children are stored as child[0], child[1]
    last = none
    while node is not none:
        last = node
        node = node.child[to_integer(key >= node.key)]         // index, no branch
    return last
// 3.9x at 1000 nodes, 2.2x at 1M, for unpredictable keys
// slower (0.5-0.75x) when the same paths repeat, because every load then waits for the compare
```

## nginx-097 — Pick the lookup-table size by cache footprint and input length

### Generic form
Before:
```text
// BIG = 256 entries of 32 bits, 16 cache lines
function crc32(BIG, data):
    c = 0xFFFFFFFF
    for b in data: c = BIG[(c xor b) & 255] xor (c >> 8)
    return c xor 0xFFFFFFFF
```
After:
```text
// SMALL = [the 16 remainders of a 4-bit step], 64 bytes aligned to one cache line
function crc32(SMALL, BIG, data, big_is_cold):
    if length(data) > 16 or not big_is_cold: return crc32_big(BIG, data)
    c = 0xFFFFFFFF
    for b in data:
        c = c xor b
        c = SMALL[c & 15] xor (c >> 4)         // two short steps per byte
        c = SMALL[c & 15] xor (c >> 4)
    return c xor 0xFFFFFFFF
// 1.17x on 16 bytes with both tables evicted
// from 64 bytes up it only tied or lost, and with warm tables ran at 0.53x
```

## nginx-100 — Use integer fixed-point instead of floating point in hot shared state

### Generic form
Before:
```text
function admitted(gaps_ms, rate, burst):     // rate in requests per second
    excess = 0.0
    n = 0
    for gap in gaps_ms:
        e = max(excess - rate * gap / 1000.0 + 1.0, 0.0)
        if e <= burst:
            excess = e
            n += 1
    return n
```
After:
```text
function admitted(gaps_ms, rate, burst):     // rate and burst are integers: thousandths of a request
    excess = 0
    n = 0
    for gap in gaps_ms:
        e = max(excess - floor(rate * gap / 1000) + 1000, 0)    // rate * gap must not overflow
        if e <= burst:
            excess = e
            n += 1
    return n
// 1.9-3.3x in 64-bit integers
// the fraction dropped by each division can change a decision that is exactly at the limit
```

## nginx-101 — Use a fast keyed hash, not a CSPRNG, for non-secret unique IDs

### Generic form
Before:
```text
function next_id(gen):
    return random_bytes_secure(8)            // a cipher block, or a call to the system
```
After:
```text
function next_id(gen):
    gen.counter += 1
    return keyed_hash(gen.key, gen.counter)  // key: drawn once from the secure source
// 10.9x, or 39x with wide vectors, against one cipher block per id
// a secure generator that spends each block on 8 ids is 7.8-8.2x: enough where ids must stay secret
```

## nginx-106 — Spin briefly with test-and-test-and-set and exponential pause, then sleep in the kernel

### Generic form
Before:
```text
while flag.exchange(1, acquire) == 1:        // each try takes the cache line from the holder
    pass
critical_section()
flag.store(0, release)
```
After:
```text
pauses = 1
loop:
    if flag.load(relaxed) == 0 and flag.exchange(1, acquire) == 0: break
    if pauses <= 64:
        repeat pauses times: cpu_pause()
        pauses *= 2
    else:
        yield_thread()                       // or sleep in the kernel until the holder wakes us
critical_section()
flag.store(0, release)
// 1.0x on 1 thread, 2.5-2.9x on 4, 1.6-2.9x on 12
// a kernel sleep needs a waiters flag, so that unlock knows whom to wake
```
