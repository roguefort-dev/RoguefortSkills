# Before/after examples for nats cards (60 cards)

Each `## <card id>` section holds one or more examples. A "Generic form" example is language-neutral pseudocode of the technique; the others are real changes, cut down to the lines that show the technique and distilled from the cited commits, not verbatim. Fetch one card's examples with:
awk '/^## nats-NNN /{p=1;print;next} /^## /{p=0} p' nats.md

## nats-002 — Route events through an index of interested parties instead of scanning all of them

### Generic form
Before:
```text
for h in all_handlers:
    if h.accepts(problem):       # most refuse
        consider(h, problem)
```
After:
```text
on register(h): by_kind[h.kind].append(h)
for h in by_kind[problem.kind]:
    if h.accepts(problem):
        consider(h, problem)
```

## nats-006 — Keep per-segment key summaries and a global first/last-segment index to skip data

### Generic form
Before:
```text
for each segment, for each record from position from:
    if record.key == key: count += 1
```
After:
```text
// each segment keeps: key -> (count, first position, last position)
for each segment:
    if the segment ends before from: continue
    s = segment.summary[key];  if none: continue
    if s.last < from: continue
    if s.first >= from: count += s.count                 // no record is read
    else: scan only the records from .. s.last
```

## nats-007 — Intersect two indexes by walking them together

### Generic form
Before:
```text
function f(keys, patterns):          // keys: token lists; patterns: trie, '*' = any one token
    return [k for k in keys if match(patterns, k)]     // from the root for every key
function match(p, k):
    if length(k) == 0: return p.end
    if k[0] in p.child and match(p.child[k[0]], k[1:]): return true
    return '*' in p.child and match(p.child['*'], k[1:])
```
After:
```text
function walk(key, pats, path, out):   // key: node of a trie over the keys; pats: pattern nodes
    if key.end and any(p.end for p in pats): out.append(path)
    if any('*' in p.child for p in pats) or total(length(p.child) for p in pats) >= length(key.child):
        tokens = [t for t in key.child]
    else: tokens = {t for p in pats for t in p.child if t in key.child}
    for t in tokens:                       // only branches both sides have
        next = []
        for p in pats:
            if t in p.child: next.append(p.child[t])
            if '*' in p.child: next.append(p.child['*'])
        if next: walk(key.child[t], next, path + (t,), out)
// start with walk(key root, [pattern root], (), []); a key matching twice is reported once
// 100k keys: 50x with 10 patterns, 2x with 1000, slower (0.6x) with 50k patterns
```

## nats-008 — Use a radix tree for pattern queries over many similar keys

### Generic form
Before:
```text
function count_prefix(map, prefix):
    n = 0
    for k in map.keys():                     // every key, whatever the prefix
        if starts_with(k, prefix): n += 1
    return n
```
After:
```text
function count_prefix(index, prefix):        // index: the keys in order (a radix tree, or any ordered map)
    n = 0
    it = index.seek(prefix)
    while it.valid() and starts_with(it.key(), prefix):
        n += 1
        it.next()
    return n
// 22-24x when 1 key in 20 matches
// a query that matches nearly every key gains nothing from the order
```

## nats-010 — Hash set for O(1) removal, plus a lazily built flat array for bulk reads

### Generic form
Before:
```text
function publish(group, message):            // group.members: a hash set
    s = 0
    for m in group.members: s += send(m, message)    // walks the sparse table
    return s
function leave(group, m): group.members.delete(m)
```
After:
```text
function publish(group, message):
    if group.flat == null: group.flat = array_of(group.members)
    s = 0
    for m in group.flat: s += send(m, message)
    return s
function leave(group, m):
    group.members.delete(m)
    group.flat = null                        // built again by the next reader; joining does the same
// 5.9-10.7x with 64 reads between two changes
// 0.70x with one read per change
```

## nats-011 — Represent sparse integer sets as balanced trees of bitmaps, and skip runs with word operations

### Generic form
Before:
```text
function new(): return ordered_tree()    // one node entry per id
function add(tree, x): tree.insert(x)
function has(tree, x): return tree.has(x)
```
After:
```text
function new(): return ordered_map()     // window number -> 2048-bit bitmap
function add(m, x):
    w = x >> 11
    if w not in m: m[w] = array(32)        // 32 words of 64 bits
    m[w][(x >> 6) & 31] |= 1 << (x & 63)
function has(m, x):
    w = x >> 11
    return w in m and ((m[w][(x >> 6) & 31] >> (x & 63)) & 1) == 1
// 3.7x if half of the ids are present, 1.8x if 1 in 64; walks can skip whole zero or full words
// 0.45x with about one id per window: 256 bytes each
// without a need for order a hash set was 1.4-3.5x faster still
```

## nats-013 — Pick queue structures with O(1) ends and memory proportional to occupancy

### Generic form
Before:
```text
function relay(queue, items):                // queue: an array, oldest first
    out = []
    for x in items:
        queue.append(x)
        out.append(remove_first(queue))      // moves every other element down
    return out
```
After:
```text
function relay(ring, head, count, items):    // ring: a power of two in size, larger than count
    out = []
    for x in items:
        ring[(head + count) & (len(ring) - 1)] = x
        out.append(ring[head & (len(ring) - 1)])
        head += 1
    return out
// 41-47x with 4,096 items waiting, 3.4-3.5x with 4
```

## nats-014 — Pay for ordering only when the caller needs it, and sort with type-specialized code

### Generic form
Before:
```text
function f(table, needs_order):
    rows = [x for x in table]
    sort(rows, key = dynamic(rows))        // compare via callback on untyped values
    return rows if needs_order else sum(rows)
```
After:
```text
function f(table, needs_order):
    if not needs_order: return sum(table)      // walk in storage order
    rows = [x for x in table]
    sort(rows)                             // instance specialised for the element type
    return rows
// 9-17x from typed compares, far more from not sorting at all
// storage order may differ from run to run: never let it reach visible output
```

## nats-019 — Offer a cheap summary call next to the expensive full state

### Generic form
Before:
```text
function stats():
    return {messages, bytes, per_subject: copy of the whole map}
if stats().messages > limit: ...
```
After:
```text
function summary(): return {messages, bytes}         // counters that are kept anyway
function details(): return {messages, bytes, per_subject: copy of the whole map}
if summary().messages > limit: ...
// 32-36x with 10 subjects, 8,000x and more with 10,000
// under a lock the difference also shortens the time that others wait
```

## nats-020 — Derive values arithmetically from invariants instead of tracking or scanning

### Generic form
Before:
```text
function count_between(ids, lo, hi):         // ids strictly ascending
    n = 0
    for x in ids:
        if x >= lo and x <= hi: n += 1
    return n
```
After:
```text
function count_between(ids, lo, hi):
    if len(ids) == 0: return 0
    first = ids[0]
    last = ids[len(ids) - 1]
    if last - first + 1 == len(ids):         // no gaps
        a = max(lo, first)
        b = min(hi, last)
        return b - a + 1 if a <= b else 0
    n = 0
    for x in ids:
        if x >= lo and x <= hi: n += 1
    return n
// 100-640x over a scan of 4,096 ids, 1.1-2.9x for 16; 1.7x (16) to 5.5x (4,096) over two binary searches
// with a single gap the shortcut is off: use binary search there, not the scan
```

## nats-021 — Use exact lookup when the pattern has no wildcard

### Generic form
Before:
```text
function find(subjects, filter):
    out = []
    for s in subjects:
        if match_tokens(filter, s): out.append(s)          // splits both strings at the dots
    return out
```
After:
```text
function find(subjects, index, filter):      // index: hash set of the same subjects
    if filter has no "*" and no ">":
        return [filter] if index.has(filter) else []
    out = []
    for s in subjects:
        if match_tokens(filter, s): out.append(s)
    return out
// literal filters: 6x with 8 subjects, about 950x with 1,000
// filters with a wildcard pay only the scan for one, a tie (1.0-1.06x)
```

## nats-024 — Provide existence and count queries that build no result set

### Generic form
Before:
```text
function has_match(items, q): return len(find_all(items, q)) > 0
function count_matches(items, q): return len(find_all(items, q))
```
After:
```text
function has_match(items, q):
    for x in items:
        if matches(x, q): return true
    return false
function count_matches(items, q):
    n = 0
    for x in items:
        if matches(x, q): n += 1
    return n
// 1,000 integers. exists: over 300x at 50% matches, 6x at 1%, still 1.7-2x when nothing matches
// count: 3.4-7.4x, 9-21x with AVX-512, because the loop without a list vectorises
```

## nats-026 — Iterate live entries, not positions, and remember where the last pass stopped

### Generic form
Before:
```text
function visit_live(live, values, visit):    // live: one bit per position
    for i in 0..len(values):
        if ((live[i / 64] >> (i % 64)) & 1) != 0: visit(values[i])
```
After:
```text
function visit_live(live, values, visit):    // bits at or past len(values) are zero
    for w in 0..len(live):
        bits = live[w]
        while bits != 0:
            i = w * 64 + count_trailing_zeros(bits)
            bits &= bits - 1                 // drops the lowest set bit
            visit(values[i])
// 65,536 positions: 49-54x with 1% live, 8-12x with 50% at random
// about a tie (0.94-1.2x) when all are live
```

## nats-036 — Perform bulk operations under one lock acquisition, suspending per-item cache upkeep

### Generic form
Before:
```text
function remove_all(table, ids):
    for id in ids:
        table.lock.acquire()
        table.subs.delete(id)
        forget_matches(table.cache, id)   // walks the derived cache for each id
        table.lock.release()
```
After:
```text
function remove_all(table, ids):
    table.lock.acquire()                  // very many ids: chunks of some thousand per hold
    table.cache.clear()                   // rebuilt by the next lookups that miss
    for id in ids: table.subs.delete(id)
    table.lock.release()
// cache of 1,024 results, table setup included in both: 9-10x for 256 ids, 1.15x for 4
// for a few ids patch the cache instead: an empty cache makes the next lookups slow
```

## nats-037 — Aggregate per-item notifications into one

### Generic form
Before:
```text
function remove_messages(store, sizes):
    for n in sizes:
        store.on_change(-1, -n)           // the listener takes its own lock for each message
```
After:
```text
function remove_messages(store, sizes):
    total = 0
    for n in sizes: total += n
    if len(sizes) > 0: store.on_change(-len(sizes), -total)
// 1,000 removals: 29-63x
// listeners no longer see single messages: say so in the contract
```

## nats-039 — Offer bulk read APIs and compute shared values once per batch

### Generic form
Before:
```text
function fetch(stream, first, n, out):
    for i in first..first + n:
        pending = count_after(stream, i)  // walks the block list for every message
        append(out, [read(stream, i), pending])
```
After:
```text
function fetch(stream, first, n, out):    // under one lock; n capped
    if n == 0: return
    pending = count_after(stream, first)
    for i in first..first + n:
        append(out, [read(stream, i), pending])
        pending -= 1
// 256 blocks to count: 53-70x for 100 messages, 3.8x for 4
// needs a count that falls by exactly one per message (no gaps, no filter)
```

## nats-040 — Sort work by destination so each unit is visited once

### Generic form
Before:
```text
function read_all(asks):                  // each ask: block, offset
    sum = 0
    for a in asks:
        if a[0] != loaded: load_block(a[0])      // jumps between blocks, loads them again and again
        sum += block[a[1]]
    return sum
```
After:
```text
function read_all(asks):
    sum = 0
    for a in sorted_by_block(asks):       // each block is loaded once
        if a[0] != loaded: load_block(a[0])
        sum += block[a[1]]
    return sum
// 1,000 reads in 64 blocks, a load unpacks 4 KB: 4.0-6.4x
// when a visit costs only an uncontended lock, the sort is dearer: 0.53-0.55x
```

## nats-046 — Encode monotonic integers as varint deltas from a base, at the precision needed

### Generic form
Before:
```text
function encode(out, rows):                  // (sequence, time), both never decreasing
    for (seq, time) in rows:
        store64(out, seq); store64(out, time)
```
After:
```text
function put_varint(out, v):
    while v >= 128:
        out.append((v & 127) | 128)
        v = v >> 7
    out.append(v)
function encode(out, base_seq, base_time, rows):     // the bases go into the header
    for (seq, time) in rows:
        put_varint(out, seq - base_seq); put_varint(out, time - base_time)
        base_seq = seq; base_time = time
// 1,000 rows: 3,988 bytes instead of 16,000
// in memory the time goes up: encoding 0.22-0.24x, decoding 0.08-0.09x; no random access either
```

## nats-050 — Index by reference: keep handles, not payloads, in long-lived maps

### Generic form
Before:
```text
function on_deliver(waiting, m):             // waits for the acknowledgement
    put(waiting, m.id, copy(m))              // the payload too, although the store has it
function resend(waiting, store, id):
    return get(waiting, id)
```
After:
```text
function on_deliver(waiting, m):
    put(waiting, m.id, m.pos)                // 8 bytes
function resend(waiting, store, id):         // rare
    pos = get(waiting, id)
    if pos == none:
        return none
    return read_message(store, pos)          // none if the store has dropped it meanwhile
// 8 bytes per message in flight instead of the payload; a resend costs one read of the store
// no gain when most messages are sent again
```

## nats-052 — Lay out precomputed results the way the consumer iterates them

### Generic form
Before:
```text
function deliver(matches, message):
    groups = {}                              // built again for every message
    for s in matches:
        if s.queue == none:
            send(s, message)
        else:
            if not has(groups, s.queue):
                groups[s.queue] = []
            append(groups[s.queue], s)
    for q in keys(groups):
        send(pick(groups[q]), message)
```
After:
```text
function build_result(matches):              // once, when the subscriptions change; then cached
    r = {plain: [], queues: []}
    groups = {}
    for s in matches:
        if s.queue == none:
            append(r.plain, s)
        else:
            if not has(groups, s.queue):
                groups[s.queue] = []
                append(r.queues, groups[s.queue])
            append(groups[s.queue], s)
    return r                                 // sort plain by connection if sends share a lock
function deliver(r, message):
    for s in r.plain:
        send(s, message)
    for q in r.queues:
        send(pick(q), message)
// 65-71x per message for 32 plain subscribers and 4 groups of 8
```

## nats-053 — Prefer a simple fast encoding over a clever compact one

### Generic form
Before:
```text
function encode(ids):                        // sorted; differences in 7-bit groups
    out = []
    prev = 0
    for x in ids:
        d = x - prev
        prev = x
        while d > 127:
            append(out, (d & 127) | 128)
            d = d >>> 7
        append(out, d)
    return out
```
After:
```text
function encode(ids):                        // four bytes each, lowest first
    out = array(4 * len(ids))
    i = 0
    for x in ids:
        store32(out, i, x)
        i += 4
    return out
function id_at(bytes, i):                    // any entry, without decoding the ones before it
    return load32(bytes, 4 * i)
// 3.2-3.7x for encoding and decoding 10,000 ids, but 40 KB instead of 16 KB
// for slow links and cold archives the compact form can still be the better one
```

## nats-055 — Hand out views instead of copies, cap their capacity, and copy only what escapes

### Generic form
Before:
```text
function header(msg, key):
    from, to = find_value(msg, key)          // (-1, -1) when the key is absent
    if from < 0:
        return none
    return copy(msg[from..to])
```
After:
```text
function header(msg, key):
    from, to = find_value(msg, key)
    if from < 0:
        return none
    return {bytes: msg, start: from, len: to - from, cap: to - from}
    // cap == len: an append by the caller must copy instead of writing into msg
// 1.8x for a header of 90 bytes, where the search is half of the time
// callers that keep the value longer than msg must copy it
```

## nats-057 — Remove copies whose only purpose is to be copied again

### Generic form
Before:
```text
function frame(payload):
    p = copy(payload)                        // a private copy, to add the line end
    append_bytes(p, "\r\n")                  // may allocate and copy again
    out = buffer()
    append_bytes(out, "PUB x\r\n")
    append_bytes(out, p)                     // and copied once more
    return out
```
After:
```text
function frame(payload):
    out = buffer(len(payload) + 9)
    append_bytes(out, "PUB x\r\n")
    append_bytes(out, payload)
    append_bytes(out, "\r\n")
    return out
// 3x for 100 bytes, 4-5x for 10 KB
```

## nats-061 — Pool per-message objects, reset them completely, and return them on every path

### Generic form
Before:
```text
function on_message(raw, handler):
    m = {subject: none, data: none, reply: none}         // garbage a microsecond later
    parse(raw, m)
    if m.subject == none:
        return false
    handler(m)
    return true
```
After:
```text
function on_message(raw, handler, pool):     // pool: of this thread
    if len(pool) > 0:
        m = pop(pool)
    else:
        m = {subject: none, data: none, reply: none}
    parse(raw, m)
    ok = m.subject != none
    if ok:
        handler(m)                           // must not keep m or anything inside it
    m.subject = none                         // all fields: no old data, nothing kept alive
    m.data = none
    m.reply = none
    append(pool, m)                          // on the error path too
    return ok
// 10-12x for one object of 96 bytes, 15-30x for one with two buffers that keep their memory
// a handler that keeps m sees the next message in it: copy what has to live longer
```

## nats-062 — Size-classed buffer pools with exact-class discipline

### Generic form
Before:
```text
function get_block(size):
    return allocate(size)
function put_block(b):
    free(b)
```
After:
```text
CLASSES = [65536, 2097152, 8388608]
pools = [[], [], []]                         // at most 8 blocks each
function get_block(size):
    for c in 0..3:
        if size <= CLASSES[c]:
            if len(pools[c]) > 0:
                return pop(pools[c])
            return allocate(CLASSES[c])      // always the full class size
    return allocate(size)
function put_block(b):                       // nobody may still hold a view into b
    for c in 0..3:
        if capacity(b) == CLASSES[c] and len(pools[c]) < 8:
            append(pools[c], b)
            return
    free(b)                                  // odd sizes never enter a pool
// 3-4x for 64 KB blocks filled to 10%, 16x for 2 MB blocks (page faults)
```

## nats-063 — Recycle the buffer you just finished with

### Generic form
Before:
```text
function flush(conn):
    write(conn.socket, conn.pending)
    conn.pending = []                        // grows from nothing again before the next flush
```
After:
```text
function flush(conn):                        // conn.spare: starts as an empty buffer
    full = conn.pending
    conn.pending = conn.spare                // new data goes here while the write runs
    write(conn.socket, full)
    if capacity(full) <= MAX_KEPT:
        clear(full)
        conn.spare = full
    else:
        conn.spare = []                      // do not pin the memory of a burst
// 7x for 1 KB per flush, 1.6x for 100 KB; write must be finished with the bytes when it returns
```

## nats-065 — Allocate only on the path that needs it

### Generic form
Before:
```text
function clean_topic(topic):
    out = []                                 // allocates although nearly nothing needs a change
    for c in topic:
        if c == SPACE:
            append(out, UNDERSCORE)
        else:
            append(out, c)
    return out
```
After:
```text
function clean_topic(topic):
    for i in 0..len(topic):
        if topic[i] == SPACE:
            out = clone(topic)               // only from here on
            for j in i..len(out):
                if out[j] == SPACE:
                    out[j] = UNDERSCORE
            return out
    return topic                             // the input itself: callers must not modify it
// 5-6x with 5% of 200 topics changed
```

### Opus e17ca256 2014-01-07 · `silk/decode_frame.c` · `silk_decode_frame`
Signal: a stack or heap scratch allocation at the top of a function whose only uses sit inside one conditional branch.
Source: https://github.com/xiph/opus/commit/e17ca256 (BSD-3-Clause)
Before:
```c
VARDECL( opus_int16, pulses );
SAVE_STACK;
L = psDec->frame_length;
ALLOC( psDecCtrl, 1, silk_decoder_control );
ALLOC( pulses, (L + SHELL_CODEC_FRAME_LENGTH - 1) &
               ~(SHELL_CODEC_FRAME_LENGTH - 1), opus_int16 );
if( lostFlag == FLAG_DECODE_NORMAL || /* ... */ )
{
   /* ... uses pulses ... */
} else {
   /* PLC: pulses unused */
}
```
After:
```c
SAVE_STACK;
L = psDec->frame_length;
ALLOC( psDecCtrl, 1, silk_decoder_control );
if( lostFlag == FLAG_DECODE_NORMAL || /* ... */ )
{
   VARDECL( opus_int16, pulses );
   ALLOC( pulses, (L + SHELL_CODEC_FRAME_LENGTH - 1) &
                  ~(SHELL_CODEC_FRAME_LENGTH - 1), opus_int16 );
   /* ... uses pulses ... */
} else {
   /* PLC */
}
```

### Opus 219ff79a 2025-12-17 · `silk/fixed/encode_frame_FIX.c` · `silk_LBRR_encode_FIX`
Signal: a function that allocates a large temporary struct at its top, then uses it only inside an if-block guarded by a feature flag or threshold that is often false.
Source: https://github.com/xiph/opus/commit/219ff79a (BSD-3-Clause)
Before:
```c
VARDECL(silk_nsq_state, sNSQ_LBRR);
SAVE_STACK;

ALLOC(sNSQ_LBRR, 1, silk_nsq_state);
if( psEnc->sCmn.LBRR_enabled && psEnc->sCmn.speech_activity_Q8 > SILK_FIX_CONST( LBRR_SPEECH_ACTIVITY_THRES, 8 ) ) {
    psEnc->sCmn.LBRR_flags[ psEnc->sCmn.nFramesEncoded ] = 1;
    /* Copy noise shaping quantizer state and quantization indices from regular encoding */
    silk_memcpy( sNSQ_LBRR, &psEnc->sCmn.sNSQ, sizeof( silk_nsq_state ) );
    /* ... */
}
RESTORE_STACK;
```
After:
```c
VARDECL(silk_nsq_state, sNSQ_LBRR);
SAVE_STACK;

if( psEnc->sCmn.LBRR_enabled && psEnc->sCmn.speech_activity_Q8 > SILK_FIX_CONST( LBRR_SPEECH_ACTIVITY_THRES, 8 ) ) {
    ALLOC(sNSQ_LBRR, 1, silk_nsq_state);

    psEnc->sCmn.LBRR_flags[ psEnc->sCmn.nFramesEncoded ] = 1;
    /* Copy noise shaping quantizer state and quantization indices from regular encoding */
    silk_memcpy( sNSQ_LBRR, &psEnc->sCmn.sNSQ, sizeof( silk_nsq_state ) );
    /* ... */
}
RESTORE_STACK;
```

## nats-071 — Private per-thread caches invalidated by a global generation counter

### Generic form
Before:
```text
function find(key):
    read_lock(rw)                            // an atomic write to one shared word, for each lookup
    v = table.get(key)
    read_unlock(rw)
    return v
function change(key, value):
    write_lock(rw)
    table.set(key, value)
    write_unlock(rw)
```
After:
```text
// generation = atomic(1); mine: a map per thread; seen: per thread, 0 at first
function find(key):
    now = generation.load(acquire)           // before the table is read
    if now != seen:
        mine.clear()
        seen = now
    if mine.has(key): return mine.get(key)
    read_lock(rw)
    v = table.get(key)
    read_unlock(rw)
    mine.set(key, v)                         // "absent" is kept too; bound the size
    return v
function change(key, value):
    write_lock(rw)
    table.set(key, value)
    write_unlock(rw)
    generation.fetch_add(1, release)         // after the change, never before it
// no changes: 3.7-4.7x with 4 threads, 4.5-7.8x with 12, 1.0-1.1x with one
// a change every 200 lookups: 0.6-0.7x with one thread, 2.2-2.7x with 4
```

## nats-072 — Know when a cache does not pay: skip negatives, opt out under churn, drop unbounded memos

### Generic form
Before:
```text
function lookup(key):
    if cache.has(key): return cache.get(key)
    v = search(key)                          // null when absent
    cache.set(key, v)                        // random absent keys push out the useful entries
    return v
```
After:
```text
function lookup(key):
    if cache.has(key): return cache.get(key)
    v = search(key)
    if v != null: cache.set(key, v)          // only what is likely to be asked again
    return v
// 2.3x with 80% random absent keys, 1,024 entries; no cache at all was better still: 3.1x (a binary search in 65,536)
// 0.46x when the same 200 absent keys come back: then keep the negatives
```

## nats-073 — Evict before inserting, evict minimally, recycle the evicted entry, and let one pruner run

### Generic form
Before:
```text
function put(key, value):
    cache.set(key, {value: value, slot: 0})
    if len(cache) > CAP:
        for k in any_keys(cache, floor(CAP / 2)): cache.delete(k)   // may even drop the new key
```
After:
```text
// keys: array of CAP slots, all null at first; hand = 0
function put(key, value):                    // key is not in the cache
    old = keys[hand]
    if old != null: cache.delete(old)        // make room first, exactly one
    keys[hand] = key                         // the slot is used again, no allocation
    cache.set(key, {value: value, slot: hand})
    hand = (hand + 1) % CAP
// 1.7-1.8x when a miss costs 200 hash rounds and the keys just exceed the cache, 1.15x for cheap misses
// 1.0-1.1x when the keys are 4 times the cache. Other victims than before, same answers
```

## nats-075 — Make caches scan-resistant, without evicting what is about to be reloaded

### Generic form
Before:
```text
function read(cursor, pos):
    b = floor(pos / BLOCK)
    if not cache.has(b): cache.set(b, load(b))   // evicts the least recently used block
    return cache.get(b)[pos % BLOCK]
```
After:
```text
function read(cursor, pos):                  // cursor.block = -1 at first
    b = floor(pos / BLOCK)
    if b == cursor.block + 1 and cursor.block >= 0 and cursor.block != write_block:
        cache.delete(cursor.block)           // a forward scan has left it for good
    cursor.block = b
    if not cache.has(b): cache.set(b, load(b))
    return cache.get(b)[pos % BLOCK]
// 1.8-2.0x for all readers together: 60 hot blocks and one scan in a cache of 64; 1.0x without a scan
// a second reader just behind the first must load every block again: do not drop blocks others still read
```

## nats-078 — Pre-split patterns at configuration time; split each input once

### Generic form
Before:
```text
function matching(patterns, key):            // "orders.*.eu.>"
    out = []
    for p in patterns:
        if match(split(p.text, '.'), split(key, '.')): out.append(p)
    return out
```
After:
```text
function add_pattern(patterns, text):
    patterns.append({text, tokens: split(text, '.')})
function matching(patterns, key):
    parts = split_into(stack array of 32, key, '.')        // longer keys need a heap fallback
    out = []
    for p in patterns:
        if match(p.tokens, parts): out.append(p)
    return out
// 19-20x with 64 patterns, 5-6x with one; half of the gain with one is the missing allocations
```

## nats-081 — Cache policy decisions per session

### Generic form
Before:
```text
function may_send(session, subject):
    for p in session.allowed:
        if matches(p, subject): return true  // splits and compares both, for every message
    return false
```
After:
```text
function may_send(session, subject):
    if session.checked.has(subject): return session.checked.get(subject)
    ok = false
    for p in session.allowed:
        if matches(p, subject): ok = true
    if len(session.checked) >= 128: session.checked.clear()
    session.checked.set(subject, ok)
    return ok
// 2.5x for 2 patterns and 16 subjects in use; 1.5x when 160 subjects overflow the 128 places
// 0.6x (2 patterns) and 0.85x (20) when no subject repeats. Clear it at once when permissions change
```

## nats-084 — Replace general-purpose machinery with specialized code on hot paths

### Generic form
Before:
```text
function order_id(subject):                  // "orders.eu.1234.created"
    parts = split(subject, ".")              // four new texts
    return parse_integer(parts[2])
```
After:
```text
function order_id(subject):                  // the third part must be there and hold digits only
    i = 0
    dots = 0
    while dots < 2:
        if subject[i] == ".": dots += 1
        i += 1
    n = 0
    while i < len(subject) and subject[i] != ".":
        n = n * 10 + (code(subject[i]) - code("0"))
        i += 1
    return n
// 22x. Without the promise about the input the loop needs checks for its end, for non-digits and for overflow
```

## nats-089 — Choose hash functions by key shape and purpose; use a fast keyed hash for integrity

### Generic form
Before:
```text
function hash(key):                          // FNV-1a: one multiplication per byte
    h = OFFSET
    for c in key:
        h = (h ^ c) * PRIME
    return h
```
After:
```text
function hash(key):
    n = len(key)
    if n <= 8:                               // short keys: no setup, no tail to copy
        h = OFFSET
        for c in key:
            h = (h ^ c) * PRIME
        return h
    h = n
    i = 0
    while i + 8 <= n:
        h = fold((h ^ load64(key, i)) * K)   // fold(x) = x ^ (x >> 32)
        i += 8
    return fold((h ^ load_last_bytes(key, i)) * K)
// eight bytes at a time: 1.4x for 20 bytes, 5.4x for 1,000, but only 0.5-0.6x for 4 to 8 bytes
// differs: other hash values, so not for hashes that are stored; keys from attackers need a secret seed
```

## nats-092 — Optimistic accounting: add first, check after, undo on the rare overflow

### Generic form
Before:
```text
function reserve(used, n, limit):            // used: an atomic counter
    old = used.load()
    repeat:
        if old + n > limit: return false
        ok, old = used.compare_exchange(old, old + n)
        if ok: return true
```
After:
```text
function reserve(used, n, limit):
    if used.fetch_add(n) + n > limit:        // rare: take it back
        used.fetch_sub(n)
        return false
    return true
// 1.21-1.25x for one thread; 1.0x for a counter that is not shared
// 0.12x when the limit is always exceeded; another thread may be refused while the excess is counted
```

## nats-094 — Drop modulo and random draws from selection loops when they are not needed

### Generic form
Before:
```text
function f(items, start, count):     // items is not empty
    out = []
    n = length(items)
    for i in 0..count:
        out.append(items[(start + i) mod n])
    return out
```
After:
```text
function f(items, start, count):     // items is not empty
    out = []
    n = length(items)
    i = start mod n                  // one division, before the loop
    for k in 0..count:
        out.append(items[i])
        i += 1
        if i == n: i = 0
    return out
// 1.3-1.8x
```

## nats-100 — Match the lock mode to the real access, in both directions

### Generic form
Before:
```text
lock(m)
r = compute(table)                           // reads only
unlock(m)
```
After:
```text
lock_shared(rw)
r = compute(table)
unlock_shared(rw)
// read of 2,000 items (0.7 us): 1.0x on 1 thread, 4.4x on 4, 13x on 12
// read of one item: 0.92x on 1 thread, 3x on 4, 1.15x on 12: the lock word itself is contended
// nothing may be written under the shared lock, not even a cached result
```

## nats-104 — Bound concurrent blocking syscalls with a semaphore, sized for the device

### Generic form
Before:
```text
for path in paths in parallel:
    data = read_file(path)             // may exceed the handle limit
    process(data)
```
After:
```text
permits = semaphore with LIMIT slots
for path in paths in parallel:
    acquire(permits)
    data = read_file(path)
    release(permits)                   // also on failure
    process(data)                      // not limited
```

## nats-105 — Batch-drain queue: mutex plus slice (or list) plus a 1-slot signal, instead of channels

### Generic form
Before:
```text
// producer
lock(m); queue.push(x); unlock(m)
notify(cond)                                 // for every item
// consumer
lock(m)
while queue is empty: wait(cond, m)
x = queue.pop(); unlock(m)
handle(x)
```
After:
```text
// producer
lock(m); queue.push(x); first = (len(queue) == 1); unlock(m)
if first: notify(cond)                       // only when it goes from empty to not empty
// the one consumer
lock(m)
while queue is empty: wait(cond, m)
swap(queue, batch); unlock(m)
for x in batch: handle(x)
batch.clear()
// one producer, one consumer: notifying less 1.2-1.8x for the producer, swapping 1.7-2.8x in all
// needs a consumer that always takes everything; with several consumers one can sleep on
```

## nats-108 — Long-lived bounded worker pools over a queue instead of a goroutine per request

### Generic form
Before:
```text
function on_request(server, request):
    if server.running >= MAX_RUNNING:
        drop(request)
        return
    server.running += 1
    start_thread(handle, request)            // lowers server.running when it ends
```
After:
```text
function start(server):
    for i in 0..WORKERS:
        start_thread(worker, server)
function on_request(server, request):
    if len(server.queue) >= MAX_QUEUED:      // still a limit, but it absorbs bursts
        drop(request)
        return
    append(server.queue, request)
    wake_one(server)
function worker(server):
    loop:
        request = wait_pop_front(server.queue)       // sleeps while the queue is empty
        if request == none:                  // the server closes
            return
        handle(request)
// 68 us -> 0.6 us per request with operating system threads; lightweight threads start in under 1 us
// WORKERS: number of cores, more if the requests block; lock the queue as usual
```

## nats-110 — Run small work inline; hand off past a size, count or time budget

### Generic form
Before:
```text
process(items):
    for item in items:
        pool.submit(handle, item)
    pool.wait_all()
```
After:
```text
process(items):
    if estimated_cost(items) <= HANDOFF_COST:
        for item in items: handle(item)  # no queue, no wake-up
        return
    for item in items:
        pool.submit(handle, item)
    pool.wait_all()
```

## nats-111 — Non-blocking sends on control channels, with buffers sized to real bursts

### Generic form
Before:
```text
function notify(ch, x):
    lock(ch.mutex)
    while len(ch.items) == ch.capacity:
        wait(ch.not_full, ch.mutex)          // a stuck receiver now stops this thread too
    append(ch.items, x)
    signal(ch.not_empty)
    unlock(ch.mutex)
```
After:
```text
function notify(ch, x):                      // only for signals that may be lost or repeated
    lock(ch.mutex)
    sent = len(ch.items) < ch.capacity       // capacity: the largest normal burst
    if sent:
        append(ch.items, x)
        signal(ch.not_empty)
    else:
        ch.dropped += 1                      // report it now and then
    unlock(ch.mutex)
    return sent
// no gain in speed: the sender can no longer be blocked by a stuck receiver
// not for data: a dropped item is gone
```

## nats-120 — With several workers on one queue, pop one item at a time

### Generic form
Before:
```text
fn worker() {
  loop {
    let finished = load(source_done)   // read before looking at the cache
    let item = take_cached()           // NONE when the shared cache is empty
    if item == NONE && finished { return }
    if item != NONE {
      process(item)
    } else if try_lock(source_lock) {
      refill_cache(BATCH)              // sets source_done after the last item
      unlock(source_lock)
    } else {
      yield_cpu()                      // spins for as long as the source is slow
    }
  }
}
```
After:
```text
fn worker() {
  loop {
    lock(source_lock)                  // waits without using CPU time
    let item = next_from_source()      // NONE at the end, and on every later call
    unlock(source_lock)
    if item == NONE { return }
    process(item)                      // outside the lock
  }
}
```

## nats-122 — Reference-counted interest aggregation: propagate only 0↔1 transitions

### Generic form
Before:
```text
function subscribe(key): send_to_peers("+", key)
function unsubscribe(key): send_to_peers("-", key)       // each local change goes over the network
```
After:
```text
// users: a counter per key, 0 when absent
function subscribe(key):
    users.set(key, (users.get(key) or 0) + 1)
    if users.get(key) == 1: send_to_peers("+", key)      // the first one
function unsubscribe(key):                   // only after a matching subscribe
    n = users.get(key) - 1
    if n == 0:
        users.delete(key)
        send_to_peers("-", key)              // the last one
    else: users.set(key, n)
// 20,000 changes on 50 keys: 1,489 messages instead of 20,000; 9-11x less time to format them
// count and send under the same lock, or "+" and "-" can overtake each other. Send all keys on a new link
```

## nats-126 — Replicate ranges, not per-item records, and jump gaps instead of materializing them

### Generic form
Before:
```text
function skip_to(log, last, next):           // sequences last+1..next-1 do not exist
    for s in last + 1..next:
        append(log, {kind: "skip", sequence: s})     // each one replicated and applied
function apply(state, r):
    state.last = r.sequence
```
After:
```text
function skip_to(log, last, next):
    if next - last > 1:
        append(log, {kind: "skip_range", first: last + 1, count: next - last - 1})
function apply(state, r):
    state.last = r.first + r.count - 1
// 100-320x for a gap of 10,000, only encoding and decoding counted
// every replica must know the new record: use it once all of them have announced support
```

## nats-128 — Maintain consensus bookkeeping incrementally instead of querying or rescanning the log

### Generic form
Before:
```text
function log_size(log):
    n = 0
    for e in log.entries: n += e.bytes       // the whole log, on every tick
    return n
function append(log, e): log.entries.append(e)
function drop_last(log): log.entries.pop()
```
After:
```text
function log_size(log): return log.bytes
function append(log, e):
    log.entries.append(e)
    log.bytes += e.bytes
function drop_last(log):                     // len(log.entries) > 0
    e = log.entries.pop()
    log.bytes -= e.bytes
// one check per append: 12-20x with 100 entries, 43-66x with 10,000, first count included
// every path that changes the log must adjust the counter; compare with a full count in debug builds
```

## nats-136 — Refill the pipeline at half-window, not on every returned credit

### Generic form
Before:
```text
function on_credit(s, n):                // n: messages that the receiver has handled
    s.flying -= n
    while s.flying < s.window and has_next(s):
        send_batch(s, [take_next(s)])    // each credit brings out one small message
        s.flying += 1
```
After:
```text
function on_credit(s, n):                // s.flying starts at 0; call it once with n = 0
    s.flying -= n
    if s.flying > floor(s.window / 2):
        return                           // enough on the way: wait for more room
    batch = []
    while s.flying < s.window and has_next(s):
        append(batch, take_next(s))
        s.flying += 1
    if len(batch) > 0:
        send_batch(s, batch)
// counted, window of 32: 17x fewer batches
// half of the window has to cover a round trip, or the receiver runs dry
```

## nats-137 — During log replay, skip superseded work and apply only the net result

### Generic form
Before:
```text
function replay(log):                        // {kind, name, config}
    objects = {}
    for r in log:
        if r.kind == "delete":
            if has(objects, r.name):
                tear_down(objects[r.name])
                remove(objects, r.name)
        else:
            objects[r.name] = build(r.config)        // built even if the next record deletes it
    return objects
```
After:
```text
function replay(log):
    final = {}                               // name -> last config, none if deleted
    for r in log:
        if r.kind == "delete":
            final[r.name] = none
        else:
            final[r.name] = r.config
    objects = {}
    for name in keys(final):
        if final[name] != none:
            objects[name] = build(final[name])
    return objects
// 5.9-6.7x for 5,000 records about 200 objects
// valid when each record holds the full configuration; nothing may read objects during the replay
```

## nats-151 — Validated metadata checkpoints so recovery is O(tail), not O(data)

### Generic form
Before:
```text
function recover(log):                       // records: {data, chain}, chain covers all before it
    s = {count: 0, chain: 0}
    for r in log:
        if next_chain(s.chain, r.data) != r.chain:
            return s
        s = {count: s.count + 1, chain: r.chain}
    return s
```
After:
```text
function recover(log, checkpoint):           // {count, chain}, written now and then; {0, 0} if absent
    s = {count: 0, chain: 0}
    n = checkpoint.count
    if n > 0 and n <= len(log) and log[n - 1].chain == checkpoint.chain:
        s = {count: n, chain: checkpoint.chain}      // it belongs to this log: only the tail is left
    for i in s.count..len(log):
        if next_chain(s.chain, log[i].data) != log[i].chain:
            return s
        s = {count: s.count + 1, chain: log[i].chain}
    return s
// 197x for 20,000 records of which 100 are newer than the checkpoint
// differs: damage in front of the checkpoint is no longer found at start
```

## nats-155 — Delete by dropping whole segments; touch only the boundary segment

### Generic form
Before:
```text
function drop_before(store, seq):
    for s in store.first..seq: store.records.delete(s)   // one by one
```
After:
```text
// store.segments: {first, last, records}, oldest first; the last one is still written to
function drop_before(store, seq):
    while len(store.segments) > 1 and store.segments[0].last < seq:
        store.count -= len(store.segments[0].records)
        remove_file(store.segments.pop_front())          // one operation for the whole segment
    s = store.segments[0]
    while len(s.records) > 0 and s.first < seq:
        s.records.pop_front()
        s.first += 1
        store.count -= 1
// 95,300 of 100,000 records: 1.8 ms from an ordered map, 2 us from segments of 1,000, in memory
// numbers without gaps here; with gaps compare the number of each record
```

## nats-156 — Compact a segment by utilization threshold, and remember futile attempts

### Generic form
Before:
```text
function after_delete(seg):
    rewrite_live(seg)                    // copies the whole segment for one deleted record
```
After:
```text
function after_delete(seg):              // seg.futile_at starts at -1; not for the open segment
    if seg.live_bytes * 2 > seg.raw_bytes:
        return
    if seg.deletes == seg.futile_at:
        return                           // nothing has changed since the last useless try
    before = seg.raw_bytes
    rewrite_live(seg)                    // to a new file, then rename; sets raw_bytes
    if seg.raw_bytes == before:
        seg.futile_at = seg.deletes      // seg.deletes: goes up with each delete
// simulated, 99 deletes in a segment of 100: 50x fewer bytes copied
// up to half of each segment is dead space
```

## nats-159 — Represent deletions and sequence gaps as metadata, not records

### Generic form
Before:
```text
function read_all(store):
    for s in store.first..store.next:
        r = store.get(s)                     // a record or a marker for "deleted", for each number
        if not r.deleted: emit(r)
```
After:
```text
// store.gaps: [from, to) ranges of deleted numbers, sorted and merged; no markers are stored
function read_all(store):
    s = store.first
    for g in store.gaps:
        for i in s..g.from: emit(store.get(i))
        s = g.to                             // jumps over any number of deletions
    for i in s..store.next: emit(store.get(i))
// 88-120x for half of 200,000 numbers deleted in runs of 100, 32-46x when every second one is
// (against a hash map of markers). Deleting from the front only moves store.first
// many separate deletions make many ranges: keep them searchable
```

## nats-161 — Narrow store accessors that read only what the caller needs

### Generic form
Before:
```text
function subjects(store, from, to):
    out = []
    for i in from..to:
        m = load_message(store, i)           // copies subject, header and payload
        if m != none:
            append(out, m.subject)
    return out
```
After:
```text
function subjects(store, from, to):
    out = []
    for i in from..to:
        s = subject_of(store, i)             // reads the index or the cached block, copies no payload
        if s != none:
            append(out, s)
    return out
// 340-480x for messages with a payload of 1 KB
// few accessors only: each must behave the same in every kind of store
```

## nats-166 — Skip over announced payloads and bulk-copy them

### Generic form
Before:
```text
in payload state, for each byte:
    append byte to payload
    if length(payload) == announced: next state
```
After:
```text
in payload state:
    n = min(announced - length(payload), bytes left in input)
    append n input bytes with one copy
    i += n
    if length(payload) == announced: next state
// when the announced length is 0, skip the payload state
```

## nats-170 — Dedicated writer per connection draining a buffer chain with writev

### Generic form
Before:
```text
function send_message(c, data):          // called by many threads
    lock(c.mutex)
    write_all(c.fd, data)                // a system call under the lock; may block for long
    unlock(c.mutex)
```
After:
```text
function send_message(c, data):          // c.out starts empty; data must not change any more
    lock(c.mutex)
    append(c.out, data)
    if len(c.out) == 1:
        signal(c.wake)
    unlock(c.mutex)
function writer(c):                      // one thread per connection
    lock(c.mutex)
    loop:
        while len(c.out) == 0 and not c.closing:
            wait(c.wake, c.mutex)
        if len(c.out) == 0:
            break                        // closing, and everything has been sent
        batch = c.out
        c.out = []
        unlock(c.mutex)
        write_list_all(c.fd, batch)      // one system call for many messages
        lock(c.mutex)
    unlock(c.mutex)
// simulated with 3 busy senders: 2.8x fewer system calls, and none of them under the lock
// limit the bytes in c.out, or a slow reader fills the memory
```

## nats-175 — Queue-group member selection without shared state

### Generic form
Before:
```text
function deliver(matches, msg):
    groups = new_map()                   // built and thrown away for each message
    for m in matches:
        if m.group == none:
            send_to(m, msg)
        else:
            if not has(groups, m.group):
                put(groups, m.group, [])
            append(get(groups, m.group), m)
    for g in values(groups):
        send_to(g[shared_random() % len(g)], msg)
```
After:
```text
function split_matches(matches):         // once, when the match result goes into the cache
    plain = []
    groups = new_map()
    for m in matches:
        if m.group == none:
            append(plain, m)
        else:
            if not has(groups, m.group):
                put(groups, m.group, [])
            append(get(groups, m.group), m)
    return {plain: plain, groups: values(groups)}
function deliver(x, msg):
    for m in x.plain:
        send_to(m, msg)
    for g in x.groups:
        i = 0
        if len(g) > 1:
            i = random_below(len(g))     // a generator that belongs to this thread
        send_to(g[i], msg)
// 40 receivers, 20 of them in 4 groups: 36-62x (0.41 us -> 0.01 us per message)
// the split goes stale with each new or closed subscription, as the cached match does
```

## nats-176 — Order fan-out by receiver for locality

### Generic form
Before:
```text
function deliver(matches, msg):          // matches: from a cache, in the order of subscription
    for m in matches:
        lock(m.conn.mutex)               // the same connection again and again, but not in a row
        append(m.conn.out, [m.id, msg])
        unlock(m.conn.mutex)
```
After:
```text
function order_matches(matches):         // once, when the result goes into the cache
    return sort_by(matches, conn_id)
function deliver(matches, msg):
    i = 0
    while i < len(matches):
        c = matches[i].conn
        lock(c.mutex)                    // once per connection
        while i < len(matches) and matches[i].conn == c:
            append(c.out, [matches[i].id, msg])
            i += 1
        unlock(c.mutex)
// 8 per connection: 1.8x with 100 connections, 2.0-2.2x with 20,000 (sorted beforehand)
// sorting costs as much as one delivery: only worth it if the order is kept
```

## nats-178 — Wake only the consumers that can use the new message

### Generic form
Before:
```text
function on_stored(s, msg):
    for c in s.consumers:                // all of them look, one can use it
        wake(c)
```
After:
```text
function add_consumer(s, c):             // s.by_subject: subject -> consumers; c.signalled: 0
    if not has(s.by_subject, c.subject):
        put(s.by_subject, c.subject, [])
    append(get(s.by_subject, c.subject), c)
function on_stored(s, msg):
    list = get(s.by_subject, msg.subject)    // patterns need a tree of subjects
    if list == none:
        return
    for c in list:
        if exchange(c.signalled, 1) == 0:
            wake(c)                      // one signal at most waits for each
function on_wake(c):                     // the consumer
    store_ordered(c.signalled, 0)        // before it looks, or a message gets stuck
    read_all_new(c)
// simulated, 3 consumers on 3 subjects: 3.2x fewer wake-ups
```

## nats-184 — Redelivery: wake at the real deadline, drop entries that can never succeed

### Generic form
Before:
```text
function on_check(c, now):               // every BASE ms, although nothing may be due for hours
    for p in values(c.pending):
        if now - p.sent_at >= wait_time(c, p.tries):
            send_again(c, p)
    set_timer(c, BASE)
```
After:
```text
function on_check(c, now):
    first = none
    for p in values(c.pending):
        if not message_exists(c, p.id):
            remove(c.pending, p.id)      // can never succeed: count it, and tell somebody
            continue
        due = p.sent_at + wait_time(c, p.tries)
        if now >= due:
            send_again(c, p)             // sets sent_at to now and adds 1 to tries
            due = now + wait_time(c, p.tries)
        if first == none or due < first:
            first = due
    if first != none:                    // set it as well when something new is sent
        set_timer(c, first - now)
// simulated: 1,999 timer runs -> 17
```
