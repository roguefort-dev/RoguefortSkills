# Before/after examples for nats cards (110 cards)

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

## nats-033 — Wait briefly while a batch is still growing, then flush

### Generic form
Before:
```text
function flush_loop(w):
    loop:
        wait_for_kick(w)
        write_pending(w)                 // often one small message that others follow at once
```
After:
```text
function flush_loop(w):
    loop:
        wait_for_kick(w)
        size = w.pending
        pause = FIRST                    // 2 us
        waited = 0
        while size < ENOUGH and waited < LONGEST:    // 16 KB, 64 us
            sleep(pause)
            waited += pause
            if w.pending == size:        // nothing more came
                break
            size = w.pending
            pause = pause * 2
        write_pending(w)
// simulated, bursts of 30: 127 instead of 716 calls; timed over TCP at 1,000,000 messages a second:
// 10x fewer calls than "send what is there" (aeron-028),
// but a median age of 88 instead of 21 us; at 100,000 a second 1.3 to 1.5x fewer calls, and 1 in
// 100 messages above 140 instead of 30 us
// needs a clock and a sleep that are fine enough for a few us
```

## nats-035 — Put a floor on how often event-driven background work runs

### Generic form
Before:
```text
function on_change(s):
    broadcast_state(s)                   // a thousand changes, a thousand times
```
After:
```text
function on_change(s):
    if s.scheduled:
        return
    wait = s.last + MIN_INTERVAL - now()
    if wait <= 0:
        send_state(s)
        return
    s.scheduled = true                   // so the last change is never left out
    schedule(send_state, s, now() + wait)
function send_state(s):
    s.scheduled = false                  // before the state is read
    s.last = now()
    broadcast_state(s)
// simulated: 93 instead of 2,434 broadcasts, the first at once, and the last change is out after at
// most one interval
// not for messages of which each one counts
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

## nats-038 — Write many records into the buffer, then flush once

### Generic form
Before:
```text
function mark_deleted(log, ids):
    for id in ids:
        append_record(log, id)
        flush(log)
```
After:
```text
function mark_deleted(log, ids):
    if len(ids) == 0:
        return
    for id in ids:
        append_record(log, id)           // starts a new segment, and flushes the full one, if needed
    flush(log)                           // only the last segment can have something left
// counted: 1 instead of 1,000 flushes; timed, records of 20 bytes to a file: one call for 64 KB
// instead of one for each is 300x faster, with 200 bytes 83x
// after a crash some of the marks are missing: harmless if the operation is done again at the start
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

## nats-042 — Multiplex many tiny entities into one container to amortize fixed overhead

### Generic form
Before:
```text
function put(disk, id, value):
    disk.write_file("session-" + id, value)
function find(disk, id):
    return disk.read_file("session-" + id)
```
After:
```text
function put(disk, id, value):           // disk.index: map, empty at the start; rebuilt from the log at start-up
    set(disk.index, id, disk.log_size())
    disk.append_record(id, value)
function find(disk, id):
    at = get(disk.index, id)
    if at == none:
        return none
    return disk.read_record(at)
// timed for 300 records of 100 bytes, written, read and removed: 56 to 156x faster than a file for each
// old values stay in the log until it is rewritten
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

## nats-047 — Keep binary payloads and machine-only fields out of text envelopes

### Generic form
Before:
```text
function pack(name, sequence, body):
    return to_json({name: name, sequence: sequence, body: to_base64(body)})
```
After:
```text
function pack(name, sequence, body):
    m = to_bytes(to_json({name: name, sequence: sequence}))
    out = array(4 + len(m) + len(body))
    put_u32(out, 0, len(m))
    copy_into(out, 4, m)
    copy_into(out, 4 + len(m), body)     // as it is
    return out
function unpack(p):
    if len(p) < 4 or get_u32(p, 0) > len(p) - 4:
        return none
    n = get_u32(p, 0)
    r = from_json(p[4..4 + n])
    r.body = p[4 + n..len(p)]            // a view into p
    return r
// counted, a body of 1,000 bytes: 1,032 instead of 1,373 bytes, and no text to scan for the body
```

## nats-048 — Serialize only the fields the reader needs

### Generic form
Before:
```text
function encode_group(clients):          // sent to every copy and stored in each of their logs
    return to_text(clients)              // with a signed token of 900 bytes that no receiver reads
```
After:
```text
function for_group(c):                   // the fields that the receivers use, in one place
    r = {account: c.account, service: c.service, cluster: c.cluster}
    if c.subject != "":
        r.subject = c.subject            // empty fields are left out; readers treat them as empty
    return r
function encode_group(clients):
    out = []
    for c in clients:
        append(out, for_group(c))
    return to_text(out)
// counted: 57 instead of 1,080 bytes for each client
// timed in JavaScript: writing 7x and reading 6.6x faster
// a later version may need a field that was dropped: give the format a version number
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

## nats-051 — Size node classes to the observed distribution, with the header in one cache line

### Generic form
Before:
```text
function new_node():
    return {count: 0, child: array(256, none)}   // 2 KB, for 3 children on average
```
After:
```text
function add_child(n, byte, c):          // returns the node that has to stand in the parent now
    if n.count == n.capacity:
        n = grow(n)                      // 4 -> 10 -> 16 -> 48 -> 256: many have 5 to 10
    if n.capacity == 256:
        n.child[byte] = c
    else:
        n.keys[n.count] = byte
        n.child[n.count] = c
    n.count += 1
    return n
function find_child(n, byte):
    if n.capacity == 256:
        return n.child[byte]
    for i in 0..n.count:                 // up to 16 with one vector compare
        if n.keys[i] == byte:
            return n.child[i]
    return none
// counted, mostly 1 to 10 children: 103 instead of 2,064 bytes for each node, 119 without the
// size of 10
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

## nats-067 — Give memory back: shrink containers and drop references held by long-lived objects

### Generic form
Before:
```text
function remove(m, key):
    remove_key(m.table, key)             // the table keeps the size of the worst day
```
After:
```text
function remove(m, key):                 // m.peak: most entries since the table was made
    remove_key(m.table, key)
    n = len(m.table)
    if n == 0:
        m.table = none                   // made again with the next entry
        m.peak = 0
    else if m.peak > 1024 and n * 8 < m.peak:
        t = new_table(n * 2)
        copy_entries(t, m.table)
        m.table = t
        m.peak = n
function add(m, key, value):
    if m.table == none:
        m.table = new_table(8)
    set_key(m.table, key, value)
    m.peak = max(m.peak, len(m.table))
// counted, after a peak of 16,384 places: nothing held once it is empty again, 2746 entries
// copied in 60,000 steps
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

## nats-074 — Expire idle caches by last access, and keep small metadata longer than bulk data

### Generic form
Before:
```text
function on_timer(block):                // armed when the block was loaded
    block.data = none                    // also if it was read a moment ago
    block.summary = none                 // to know the counts again, the whole block is read
```
After:
```text
function read(block, i):
    block.used = now()                   // a store, no new timer for each access
    if block.data == none:
        block.data = load_block(block)
        arm_timer(block, DATA_LIFE)
    return block.data[i]
function on_timer(block):
    idle = now() - block.used
    if idle < DATA_LIFE and block.data != none:
        arm_timer(block, DATA_LIFE - idle)    // used since: look again when it could be due
        return
    block.data = none
    if idle < SUMMARY_LIFE:              // small, and enough for counts and deletes
        arm_timer(block, SUMMARY_LIFE - idle)
    else:
        block.summary = none
// simulated, bursts of reads and a look at the counts now and then: 10 instead of 110 loads of the
// block
// arm one timer when a block without one is loaded; a life that is too short loads again and again,
// one that is too long holds the memory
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

## nats-079 — Unify the write buffer with the read cache, and keep it after flush only if read recently

### Generic form
Before:
```text
function append(log, record):
    append_all(log.unwritten, record)    // one copy to be written
    append_all(log.read_cache, record)   // and one to be read
function read(log, offset):
    return log.read_cache[offset]
function flush(log):
    write_file(log.file, log.unwritten)
    log.unwritten = []
```
After:
```text
function append(log, record):            // log.cache holds the whole segment that is being filled
    append_all(log.cache, record)
function read(log, offset):
    log.last_read = now()
    return log.cache[offset]
function flush(log):
    write_file(log.file, slice(log.cache, log.flushed, len(log.cache)))
    log.flushed = len(log.cache)
function close_segment(log):
    flush(log)
    if now() - log.last_read > RECENT:
        recycle(log.cache)               // nobody follows the end
        log.cache = none                 // a later read loads it from the file
// counted: 100 instead of 200 copies for 100 records, and half of the memory
// the bytes behind log.flushed must not be recycled; with several threads readers need the lock or
// a published length
```

## nats-080 — Strong while hot, weak when idle: let the GC reclaim cold caches

### Generic form
Before:
```text
function release_block(block):
    block.data = none                    // memory was free, and the next reader loads it again
```
After:
```text
function release_block(block):           // no writes pending, no active reader
    block.weak = weak_reference(block.data)
    block.data = none                    // from now on the collector may take it
function get_data(block):
    if block.data == none and block.weak != none:
        block.data = target_of(block.weak)    // none if it was collected
    if block.data == none:
        block.data = load_block(block)
    block.weak = none
    return block.data
// counted, 1,000 short uses, a collection after every 50: 20 instead of 1000 loads
// only with a collecting runtime, which decides alone when the memory comes back; unwritten data
// needs the strong reference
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

## nats-082 — Prefetch the next block for sequential readers

### Generic form
Before:
```text
function read(r, i):
    b = floor(i / PER_BLOCK)
    if not is_loaded(r.cache, b):
        load_now(r.cache, b)             // the reader waits at the start of each block
    return record_at(r.cache, i)
```
After:
```text
function read(r, i):
    b = floor(i / PER_BLOCK)
    if not is_loaded(r.cache, b):
        load_now(r.cache, b)             // also waits for a load that is under way
    sequential = i == r.last + 1
    r.last = i
    if sequential and i % PER_BLOCK == PER_BLOCK - AHEAD and b + 1 < r.blocks:
        load_in_background(r.cache, b + 1)    // asked for once per block; nothing if loaded
    return record_at(r.cache, i)
// simulated, a load takes as long as 10 records: 10 instead of 100 steps of waiting for 10 blocks
// choose AHEAD so that the rest of the block lasts longer than a load; readers that jump ask for
// nothing in vain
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

## nats-085 — Pick a fast codec and level, and compress only when it pays

### Generic form
Before:
```text
function pack(body):
    return {packed: true, data: compress(body, BEST)}
```
After:
```text
function pack(body, peer):
    if not peer.can_unpack or len(body) < 256:
        return {packed: false, data: body}
    c = compress(body, FAST)
    if len(c) >= len(body):              // pictures, encrypted data
        return {packed: false, data: body}
    return {packed: true, data: c}
// timed with zlib level 1 instead of 9, 30% of the bodies cannot be compressed: 2.0x faster for
// 2% more bytes, and nothing ever grows
```

## nats-086 — Avoid per-call language overhead (deferred cleanup) on tiny fast-path functions

### Generic form
Before:
```text
function read_count(c):
    lock(c.mutex)
    later(unlock, c.mutex)               // a list of calls that run when the function ends
    return c.count
```
After:
```text
function read_count(c):
    lock(c.mutex)
    n = c.count
    unlock(c.mutex)                      // nothing between the two can fail or return
    return n
// timed: 1.5 instead of 28 ns with a list of delayed calls, 1.06x in a function of 1,000 steps
// no gain where the compiler knows the clean-up (destructors, simple defer); keep it with several exits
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

## nats-095 — Match the compressor's internal parallelism to the stream

### Generic form
Before:
```text
function flush_stream(z):
    for block in z.blocks:
        start_helper(z.helpers, block)   // wakes a thread even for 200 bytes
    out = wait_for_all(z.helpers)
    z.blocks = []
    return out
```
After:
```text
function flush_stream(z):
    out = []
    if length(z.blocks) <= 2:            // blocks of 64 KB: small messages are flushed one by one
        for block in z.blocks:
            append(out, compress(block))
    else:
        for block in z.blocks:
            start_helper(z.helpers, block)
        out = wait_for_all(z.helpers)
    z.blocks = []
    return out
// timed with 4 helpers: 5x faster in the calling thread up to 4 KB, 1 to 1.3x at 64 KB, but 2x slower
// at 1 MB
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

## nats-109 — Funnel contended work into one worker; split only genuinely independent stages

### Generic form
Before:
```text
function source_loop(source, log):       // one thread for each source
    repeat:
        x = source.next()                // waits
        if x == none:
            return
        lock(log)                        // all of them meet here
        log.append(x)
        unlock(log)
```
After:
```text
function log_loop(sources, log, signal): // one thread; the sources only fill their lists
    repeat:
        open = 0
        for s in sources:
            for x in s.take_all():
                log.append(x)
            if not s.closed or s.has_items():
                open += 1
        if open == 0:
            return
        wait_for(signal)                 // set by a source after it added items or closed
// timed with 8 sources: 5.5 to 8.4x faster; through a channel, item by item, 3.4 to 4.7x
// one slow append delays all sources: only right if they share the log anyway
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

## nats-114 — Choose a concurrent map or a locked map by mutation pattern, not by reflex

### Generic form
Before:
```text
function get(t, key):
    lock_shared(t.lock)                  // readers do not exclude each other, but share its counter
    v = t.table[key]
    unlock_shared(t.lock)
    return v
```
After:
```text
function part_of(t, key):
    return t.parts[hash(key) % len(t.parts)]     // 64 parts, each on cache lines of its own
function get(t, key):
    p = part_of(t, key)
    lock(p.mutex)
    v = p.table[key]
    unlock(p.mutex)
    return v
function remove_if(t, test):             // sweeps are simple: one part after the other
    for p in t.parts:
        lock(p.mutex)
        for key in keys_of(p.table):
            if test(key):
                remove_key(p.table, key)
        unlock(p.mutex)
// timed with 8 threads: 9 to 15 instead of 55 to 85 ns for a table with a read-write lock, also
// with 1 write in 10,000; 17 to 24 instead of 160 to 220 ns if every second step writes. One
// thread alone: up to 25% slower
```

## nats-117 — Single-writer ownership of a socket, with an in-progress flag and yield instead of spin

### Generic form
Before:
```text
function send(c, data):
    lock(c.mutex)
    append(c.out, data)
    write_socket(c, take_all(c.out))     // all senders wait while the socket is slow
    unlock(c.mutex)
```
After:
```text
function send(c, data):
    lock(c.mutex)
    append(c.out, data)
    unlock(c.mutex)
    signal(c.wake)
function writer(c):                      // the only one that ever writes to this socket
    lock(c.mutex)
    repeat:
        while len(c.out) == 0 and not c.closed:
            wait(c.wake, c.mutex)
        if len(c.out) == 0:
            break                        // closed, and everything is sent
        list = take_all(c.out)
        unlock(c.mutex)
        write_socket(c, list)            // others add to c.out in the meantime
        lock(c.mutex)
    unlock(c.mutex)
    close_socket(c)
// simulated, 1,500 random schedules of 3 senders: all sent, in the order of each sender, and no
// sender waits for a write to the socket
// limit c.out: a slow peer must not take all the memory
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

## nats-123 — Scope interest propagation to the peers that can actually use it

### Generic form
Before:
```text
function on_subscribe(hub, from, subject):
    for c in hub.clients:                // everybody, to find the few leaves
        if c.is_leaf and c != from:
            c.send(subject)
```
After:
```text
function on_subscribe(hub, from, subject):
    if subject.is_local:                 // internal wiring: nobody else can use it
        return
    for c in hub.leaves:                 // a list of its own, kept when leaves come and go
        if c != from and not (from.is_isolated and c.is_isolated):
            c.send(subject)
// counted for 1,000 clients and 20 isolated leaves: 20 instead of 1,000 entries visited, no message instead of 19
// isolated leaves no longer reach each other: the operator must choose that
```

## nats-124 — Bound in-flight bytes for catch-up and snapshot transfer, per stream and server-wide

### Generic form
Before:
```text
function start(s):                       // s.at and s.flying start at 0
    send_next(s)
function on_ack(s, n):                   // one chunk per round trip
    send_next(s)
function send_next(s):
    if s.at < len(s.data):
        n = min(CHUNK, len(s.data) - s.at)
        send_chunk(s, view(s.data, s.at, s.at + n))
        s.at += n
```
After:
```text
function start(s):
    fill(s)
function on_ack(s, n):                   // n: exactly the bytes that this ack stands for
    s.flying -= n
    s.all.flying -= n                    // s.all: the total of all transfers
    fill(s)
function fill(s):                        // also call it for the others when s.all goes down
    while s.at < len(s.data):
        n = min(CHUNK, len(s.data) - s.at)
        if s.flying > 0 and (s.flying + n > WINDOW or s.all.flying + n > TOTAL):
            return                       // one chunk is always allowed, or it never ends
        send_chunk(s, view(s.data, s.at, s.at + n))
        s.at += n
        s.flying += n
        s.all.flying += n
// simulated, 4 MB in chunks of 64 KB, 20 ms round trip, 1 MB window: 15x sooner
// a window above bandwidth x round trip gains nothing and pushes live traffic aside
// a transfer that is given up must take its bytes out of s.all.flying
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

## nats-129 — Keep doomed or redundant work out of the consensus log

### Generic form
Before:
```text
function delete_message(s, id):
    propose({op: "delete", id: id})      // a round trip and a sync on every copy, only to find
                                         // that there is nothing to delete
```
After:
```text
function delete_message(s, id):
    if id > s.applied_last:              // this copy may be behind: only the log can tell
        propose({op: "delete", id: id})
        return "sent"
    if not s.messages[id]:               // ids are never used twice, so this stays true
        return "no such message"
    propose({op: "delete", id: id})
    return "sent"
function apply(s, e):                    // checks again: two of them may be under way
    if e.op == "delete" and s.messages[e.id]:
        remove_key(s.messages, e.id)
// simulated, 1,000 requests to delete 50 messages: 412 instead of 1000 entries in the log, same
// result
```

## nats-130 — Do derived work only on the replica that consumes it

### Generic form
Before:
```text
function on_assignment(node, group):
    group.account = fetch_account(group.name)    // a question to another server
    group.filter = compile_filter(group.config)
```
After:
```text
function on_assignment(node, group):
    group.account = none
    group.filter = none
function on_becoming_leader(node, group):        // or prepare it in the background after the election
    prepare(group)
function on_config_change(node, group):
    group.account = none
    group.filter = none
    if group.leader == node.id:
        prepare(group)
function prepare(group):
    if group.account == none:
        group.account = fetch_account(group.name)
        group.filter = compile_filter(group.config)
// counted for 1,000 groups on 9 machines, 3 copies each: 1,000 instead of 9,000 questions
// a new leader starts a little later
```

## nats-131 — Write snapshots asynchronously off the apply loop

### Generic form
Before:
```text
function on_snapshot_due(s):
    write_file(s, serialize(s.state))    // the loop that applies entries stands still
    drop_log_up_to(s, s.applied)
```
After:
```text
function on_snapshot_due(s):
    if s.writing:                        // the last one is not finished
        return
    s.writing = true
    copy = freeze(s.state)               // cheap: shares what does not change
    in_background(write_snapshot, s, copy, s.applied)
function write_snapshot(s, copy, applied):
    if write_file(s, serialize(copy)):   // with sync and rename
        drop_log_up_to(s, applied)       // not s.applied: that has moved on
    s.writing = false
// simulated under 1,500 random schedules: at every moment snapshot and log give the full state, and
// only one snapshot is written at a time
// the loop pays for freeze only; it needs a state whose parts can be shared, or a copy that is
// quick enough
```

## nats-132 — Optimistic forwarding that switches to interest-only mode

### Generic form
Before:
```text
function publish(link, topic, msg):      // the far side throws most of it away
    send(link, {topic: topic, msg: msg})
```
After:
```text
function publish(link, topic, msg):      // link.wanted: none at first; link.refused starts empty
    if link.wanted != none:
        if has(link.wanted, topic):
            send(link, {topic: topic, msg: msg})
        return
    if not has(link.refused, topic):     // when in doubt, send
        send(link, {topic: topic, msg: msg})
function on_refused(link, topic):        // the far side has nobody for it
    if link.wanted != none:
        return
    add(link.refused, topic)
    if len(link.refused) > LIMIT and not link.switching:
        link.switching = true            // ask only once
        ask_for_interest(link)
function on_interest(link, topics):      // everything that the far side wants
    link.wanted = topics
    link.switching = false
    clear(link.refused)
function on_subscribed(link, topic):     // the far side tells about each change
    if link.wanted != none:
        add(link.wanted, topic)
    else:
        remove(link.refused, topic)      // also when it was never refused
function on_unsubscribed(link, topic):
    if link.wanted != none:
        remove(link.wanted, topic)
// simulated, 1,000 topics of which 20 are wanted: 30x fewer messages, about 100 refused topics kept
// a new subscriber misses what is published until on_subscribed arrives
```

## nats-133 — One wildcard reply inbox instead of per-request interest

### Generic form
Before:
```text
function request(c, subject, data, on_reply):
    box = "inbox." + random_text(22)
    subscribe(c, box, on_reply)          // each server on the way learns it and forgets it
    publish(c, subject, box, data)
function on_message(c, subject, data):
    h = get(c.handlers, subject)
    unsubscribe(c, subject)
    h(data)
```
After:
```text
function connect(c):                     // c.waiting starts empty, c.next at 0
    c.prefix = "inbox." + random_text(22) + "."
    subscribe(c, c.prefix + "*", none)   // once
function request(c, subject, data, on_reply):
    c.next += 1
    token = to_text(c.next)
    put(c.waiting, token, on_reply)
    publish(c, subject, c.prefix + token, data)
function on_message(c, subject, data):
    token = view(subject, len(c.prefix), len(subject))
    h = get(c.waiting, token)
    if h == none:
        return                           // late: it was given up, or a second reply
    remove(c.waiting, token)
    h(data)
// counted: 2 changes of interest per request -> 1 per connection
// needs a timeout that removes the token, or lost replies fill c.waiting
```

## nats-134 — Initial peer sync: one bulk snapshot, chunked under the peer's budget, before any deltas

### Generic form
Before:
```text
function on_peer(s, peer):
    for c in s.clients:                  // under the lock of the server
        for x in c.interests:
            send(peer, x)                // 100,000 small messages
```
After:
```text
function on_peer(s, peer):
    lock(s.mutex)
    peer.held = []                       // changes from now on are collected, in order
    list = copy_of(s.interests)          // as they are at this point
    unlock(s.mutex)
    part = []
    bytes = 0
    for x in list:
        if bytes + len(x) > MAX_PENDING / 2 and len(part) > 0:
            send_and_wait(peer, join(part))       // must not count as a slow peer
            part = []
            bytes = 0
        append(part, x)
        bytes += len(x)
    if len(part) > 0:
        send_and_wait(peer, join(part))
    lock(s.mutex)
    for d in peer.held:
        send(peer, d)
    peer.held = none
    unlock(s.mutex)
function on_change(s, d):                // the caller holds s.mutex and has changed s.interests
    for p in s.peers:
        if p.held != none:
            append(p.held, d)
        else:
            send(p, d)
// simulated, 1,500 random schedules: the peer always ends with the same set, although changes
// arrive during the transfer; 100,000 entries of 40 bytes need 8 messages of 512 KB instead of
// 100,000
```

## nats-135 — Collapse remote fan-out to one send per peer link

### Generic form
Before:
```text
function deliver_remote(msg, subs):      // subs: matching subscriptions on other servers
    for s in subs:
        send(s.link, {msg: msg, queue: s.queue})     // the same bytes again on the same link
```
After:
```text
function deliver_remote(msg, subs, scratch):     // scratch: a list that is used again
    clear(scratch)
    for s in subs:
        i = 0
        while i < len(scratch) and scratch[i].link != s.link:
            i += 1                       // a handful of links: no map needed
        if i == len(scratch):
            append(scratch, {link: s.link, plain: false, queues: []})
        if s.queue == none:
            scratch[i].plain = true
        else if not contains(scratch[i].queues, s.queue):
            append(scratch[i].queues, s.queue)
    for t in scratch:
        send(t.link, {msg: msg, plain: t.plain, queues: t.queues})
// counted, 60 subscriptions behind 4 links: 14x fewer messages between the servers
// the far side fans out: to each plain subscriber, and to one member of each queue in the list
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

## nats-138 — Lock-free proposal fast path, gated by an atomic term and closed by back-pressure

### Generic form
Before:
```text
function propose(r, term, e):
    lock(r.mutex)                        // held for as long as the log writes to the disk
    ok = r.term == term
    if ok:
        append(r.log, {term: term, e: e})
    unlock(r.mutex)
    return ok
```
After:
```text
function propose(r, term, e):            // r.open: the term that is open for this, or 0
    if load(r.open) == term:
        // push_locked: returns the new length and wakes the log's own loop
        if push_locked(r.inbox, {term: term, e: e}) > MAX_WAITING:
            compare_exchange(r.open, term, 0)    // too much waits: the next ones have to queue
        return true
    lock(r.mutex)
    ok = r.term == term
    if ok:
        drain(r)                         // those who came earlier go first
        append(r.log, {term: term, e: e})
    unlock(r.mutex)
    return ok
function drain(r):                       // with r.mutex held; also called by the log's own loop
    for p in take_all_locked(r.inbox):
        if p.term == r.term:             // the term may have ended between the test and the push
            append(r.log, p)
    store(r.open, r.term)
function new_term(r, term):              // with r.mutex held
    store(r.open, 0)
    r.term = term
    drain(r)                             // drops what is left of the old term
// a lock that is held 200 us at a time for the disk: a caller waits 0.03 us instead of 90 us
// "true" means taken, not stored: the caller learns from the commit whether it got through
```

## nats-139 — Scale reads across replicas, admitting a replica only once it is current

### Generic form
Before:
```text
function read_key(g, key):               // the leader answers everything
    return ask(g.leader, key)
```
After:
```text
function on_applied(g, f):               // after each batch that follower f has applied
    if g.committed - f.applied <= MAX_LAG:
        if not contains(g.readers, f):
            append(g.readers, f)
    else if contains(g.readers, f):
        remove_value(g.readers, f)       // fell behind: no reads until it has caught up
function read_key(g, key, must_be_new):  // g.readers starts with the leader only; g.next at 0
    if must_be_new:
        return ask(g.leader, key)        // read what you have just written
    g.next = (g.next + 1) % len(g.readers)
    return ask(g.readers[g.next], key)
// simulated, 3 replicas and 10% strict reads: the leader answers 40% of the reads instead of all
// a follower may be up to MAX_LAG entries behind, and more if it stops applying: expire it by time
```

## nats-140 — Answer cheap negative cases at the point of entry from replicated metadata

### Generic form
Before:
```text
function on_request(s, r):
    return forward_to_leader(r)          // also for names that nobody has ever created
```
After:
```text
function on_request(s, r):
    if s.is_leader:
        return handle(s, r)
    if s.catalogue[r.name] == none and now() - s.last_contact < 1000:
        if r.retried:                    // it may have been created a moment ago
            return "not found"
        r.retried = true
        run_after(50, on_request, s, r)
        return "later"
    return forward_to_leader(r)
// counted: requests for unknown names never reach the leader; one for a name that was created a
// moment ago still does
```

## nats-143 — Snapshot on clean shutdown so the next start skips log replay

### Generic form
Before:
```text
function stop(l):
    sync(l.log)
    close(l.log)                         // the next start replays all of it
```
After:
```text
function stop(l):                        // no more writes come in at this point
    sync(l.log)                          // first: the snapshot may not get finished
    if l.last > l.snapshot_at:           // something is newer than the last snapshot
        tmp = l.snapshot_path + ".tmp"
        write_whole_file(tmp, {at: l.last, state: copy_of(l.state)})
        sync_path(tmp)
        rename_file(tmp, l.snapshot_path)        // never half of one
        l.snapshot_at = l.last
    close(l.log)
// simulated: nothing to replay instead of 450 records (with a snapshot after every 1,000)
// after a crash the log is still needed; skip it if the system allows little time to stop
```

## nats-144 — Resync on reconnect events instead of waiting out backoff

### Generic form
Before:
```text
function retry_later(f):                 // 1, 2, 4 ... 64 s
    f.wait = min(f.wait * 2, 64000)
    set_timer(f, f.wait)                 // the link is back after 3 s, and nobody cares
```
After:
```text
function retry_later(f):
    f.wait = min(f.wait * 2, 64000)
    set_timer(f, f.wait)
function on_link_up(f):                  // the event says that a try is worth it now
    f.wait = 1000
    set_timer(f, random_real() * 200)    // replaces the other timer; not all at the same moment
// simulated, outages of 1-120 s: goes on 0.1 s after the link is back instead of 23 s
// a link that comes and goes all the time: do not reset f.wait more than once a minute
```

## nats-145 — Start the election immediately when a new group is created

### Generic form
Before:
```text
function start_group(node, group):
    group.start_election_after(random_between(4000, 9000))       // milliseconds
```
After:
```text
function start_group(node, group, is_new):
    if is_new and node.id == smallest(group.members):    // exactly one of them, or they stand in each other's way
        group.start_election_after(100)
    else:
        group.start_election_after(random_between(4000, 9000))
// simulated for groups of 3: a leader after 100 instead of 5,250 ms on average
```

## nats-146 — Converge state to break catch-up livelocks

### Generic form
Before:
```text
function on_append(node, m):             // from the leader: index and term of the entry before
    if m.index == node.index and m.term == node.term:
        accept(node, m)
    else:
        node.ask_for_catch_up()          // the log is complete, only the terms differ: asks for ever
```
After:
```text
function on_append(node, m):
    if m.index == node.index and m.term != node.term:
        if node.log_term(m.index) == m.term:     // the log agrees with the leader, our field was stale
            node.term = m.term
    if m.index == node.index and m.term == node.term:
        accept(node, m)
    else:
        node.ask_for_catch_up()
// simulated: accepted at once instead of a request for every message
// never take over a term that the log does not confirm
```

## nats-149 — Per-segment locks and no lock held across disk I/O

### Generic form
Before:
```text
function read_record(st, seq):
    lock(st.mutex)                       // all writers and readers wait for this disk read
    s = find_segment(st, seq)
    b = none
    if s != none and has(s.index, seq):
        b = read_file_at(s.file, get(s.index, seq))
    unlock(st.mutex)
    return b
```
After:
```text
function read_record(st, seq):
    loop:
        lock(st.mutex)
        s = find_segment(st, seq)
        if s == none or not has(s.index, seq):
            unlock(st.mutex)
            return none
        version = s.version              // goes up when the segment is rewritten or deleted
        file = s.file
        at = get(s.index, seq)
        unlock(st.mutex)
        b = read_file_at(file, at)       // no lock; the bytes may be of another record by now
        lock(st.mutex)
        same = s.version == version
        unlock(st.mutex)
        if same:
            return b
// simulated, 1 ms per read and 4 readers: an append no longer waits; before, 2.5 ms on average
// a writer changes the version under the lock and before it touches the file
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

## nats-158 — Size segments from the cost of whole-segment operations

### Generic form
Before:
```text
SEGMENT = 512 * 1024 * 1024
function segment_size(limit):            // limit: how much the log keeps, 0 = everything
    return SEGMENT
```
After:
```text
SMALLEST, LARGEST = 32 * 1024, 8 * 1024 * 1024
function segment_size(limit):            // whole segments are deleted, loaded, encrypted and rewritten
    if limit == 0:
        return LARGEST
    s = ceil(limit / 4 / 4096) * 4096    // a quarter: at most a quarter more than wanted is kept
    return min(max(s, SMALLEST), LARGEST)
// computed for a log that keeps 1 MB: at most 1.25 instead of 512 MB on the disk
// small segments mean many files: measure again when caches or compression change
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

## nats-163 — Open file descriptors lazily and close idle ones

### Generic form
Before:
```text
function open_store(st):
    for s in st.segments:
        s.fd = open_file(s.path)         // thousands of them, most never used
```
After:
```text
function get_fd(s, now):                 // s.fd starts as none
    if s.fd == none:
        s.fd = open_file(s.path)
    s.used_at = now
    return s.fd
function each_minute(st, now):           // no read or write is under way
    for s in st.segments:
        if s.fd != none and now - s.used_at >= IDLE:
            close(s.fd)
            s.fd = none
// simulated, 1,000 segments, reads mostly near the tail: at most 57 open instead of 1,000
// IDLE too short and a busy segment is opened again and again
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

## nats-168 — Make frame trailers free

### Generic form
Before:
```text
function send_message(conn, head, body):
    write(conn, join(head, body, "\r\n"))    // a copy of the body for two bytes
```
After:
```text
function send_message(conn, head, body):
    append(conn.parts, head)
    append(conn.parts, body)             // must not change until it is sent
    append(conn.parts, LINE_END)         // always the same two bytes, never copied
    conn.size += len(head) + len(body) + 2
    if conn.size >= ENOUGH:
        flush_parts(conn)                // one call for all parts; also at the end of a round
// counted, 50 messages: 0 instead of 23,666 bytes copied, 6 instead of 50 calls
// for bodies below about 1 KB copying all into one buffer is as fast; a call takes a limited number
// of parts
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

## nats-172 — Inline flushing of other connections: budgeted, then abandoned

### Generic form
Before:
```text
function deliver(sender, receivers, message):
    for r in receivers:
        r.queue(message)
        r.flush()                        // blocks while the receiver's socket is full
```
After:
```text
function deliver(sender, receivers, message):
    budget = 500                         // microseconds, for all receivers together
    for r in receivers:
        r.queue(message)
        if budget > 0 and not r.is_slow:
            budget -= r.flush_within(budget)     // returns the time used; what is left stays queued
            if r.has_queued():
                r.is_slow = true         // cleared by its own writer when the queue is empty
                r.wake_writer()
        else:
            r.wake_writer()
// simulated with one of 10 receivers blocked for 10 ms: the sender loses 0.5 ms once instead of 10 ms each time
// NATS gave up flushing for others in the end: waking the writer always is simpler
```

## nats-173 — Bound per-connection pending bytes and write time

### Generic form
Before:
```text
function queue_message(c, b):            // a client that no longer reads: memory grows for ever
    append(c.out, b)
    wake_writer(c)
```
After:
```text
function queue_message(c, b, now):       // c.pending and c.stuck_at start at 0 and INFINITY
    c.pending += len(b)
    if c.pending > c.limit:
        c.pending -= len(b)
        if c.is_server:
            return false                 // a link between servers: keep it, let the caller wait
        close_connection(c, "slow consumer")
        return false
    if c.pending == len(b):
        c.stuck_at = now                 // from here on something is waiting
    append(c.out, b)
    wake_writer(c)
    return true
function on_written(c, n, now):          // n: bytes that the socket has taken
    c.pending -= n
    if c.pending == 0:
        c.stuck_at = INFINITY
    else if n > 0:
        c.stuck_at = now                 // it goes on, if slowly
function each_second(c, now):
    if now - c.stuck_at >= WRITE_LIMIT and not c.is_server:
        close_connection(c, "write takes too long")
// simulated, 1 of 100 clients stops reading: 0.1 MB is kept for it and not all that is sent
// too low a limit throws out clients that only have a short pause
```

## nats-174 — Stall fast producers briefly in proportion to receiver backlog

### Generic form
Before:
```text
function publish(p, msg):
    for r in p.receivers:
        if r.pending + len(msg) > r.limit:
            drop_receiver(r)             // a short burst is enough
        else:
            queue_message(r, msg)
```
After:
```text
function publish(p, msg):                // p.stalled: set to 0 for each read from the producer
    for r in p.receivers:
        fill = r.pending / r.limit
        if fill > 0.5 and p.stalled < MAX_STALL:         // 10 ms in all
            ms = min(2 + (fill - 0.5) * 6, MAX_STALL - p.stalled)
            wait_for_room(r, ms)         // ends early when r has caught up
            p.stalled += ms
        if r.pending + len(msg) > r.limit:
            drop_receiver(r)
        else:
            queue_message(r, msg)
// simulated, bursts at twice the speed of the receivers: none of 40 lost instead of all, 1.7x the time
// everything else on the producer's connection waits as well: keep the total small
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

## nats-177 — Deliver a just-stored message from memory to caught-up consumers

### Generic form
Before:
```text
function on_publish(s, msg):
    store_message(s, msg)
    for c in s.consumers:
        wake(c)                          // each of them reads it back from the store
```
After:
```text
function on_publish(s, msg):             // c.next: number of the message that it needs next
    store_message(s, msg)                // sets msg.seq
    for c in s.consumers:
        if c.next == msg.seq and has_room(c):
            deliver(c, msg)              // it is still in memory
            c.next += 1
        else:
            wake(c)                      // behind: it goes through the store, in order
// simulated, consumers keep up 95% of the time: 21x fewer reads from the store
// both ways must use the same lock on c, or a message comes twice or in the wrong order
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

## nats-179 — Bound per-consumer in-flight state with a modest default

### Generic form
Before:
```text
function subscribe(c):
    c.limit = none                       // a client that stops confirming makes the map grow
```
After:
```text
function subscribe(c, options):          // c.open: id -> message, sent and not confirmed
    c.limit = options.limit or 1000
function deliver_next(c):
    while len(c.open) < c.limit:
        m = next_message(c)
        if m == none:
            return
        c.open[m.id] = m
        send(c, m)
function on_confirm(c, id):
    remove_key(c.open, id)               // no error if it is confirmed twice
    deliver_next(c)
// counted, 3,000 messages, a client that stops: at most 1,000 instead of 3,000 kept as open; all
// arrive once it confirms
// a long path needs more: messages per second times the round trip
```

## nats-183 — A lightweight direct path for hot simple reads

### Generic form
Before:
```text
function get_message(cluster, key):
    r = ask(cluster.leader, {op: "get", key: key})       // through the queue for all commands
    return parse(r).data                 // data inside JSON, coded as text
```
After:
```text
function get_message(cluster, key, any): // any: a number to spread the load
    ready = filter(cluster.members, m => m.behind <= 100)        // the leader is always among them
    r = ready[any % length(ready)].read_direct(key)      // own address, no queue
    return r.data                        // plain bytes; number and time are in the header
// computed for 3 members: a third of the reads for each instead of all for the leader, 25 % fewer bytes than base64
// an answer can be a little old: for those who must see their last write, ask the leader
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

## nats-186 — Compress links and responses only when the link or requester pays for it

### Generic form
Before:
```text
function set_up_link(l):
    l.level = BEST                       // on a fast local link this only costs time
```
After:
```text
function on_pong(l, rtt):                // l.rtt starts at the first value
    l.rtt = l.rtt * 0.8 + rtt * 0.2
    level = NONE
    if l.rtt >= 10:                      // ms
        level = FAST
    if l.rtt >= 50:
        level = BETTER
    if l.rtt >= 100:
        level = BEST
    if level != l.level and l.peer_can_unpack:
        send_marker(l, level)            // from the next byte on; the other side must know
        l.level = level
// computed with a fast codec, 400 MB/s and 2.5x smaller: 2.3x sooner at 100 Mbit/s, 0.3x at 10 Gbit/s
// the round trip only stands in for the speed: a slow line nearby is judged wrong
```

## nats-187 — Skip the network stack for in-process clients

### Generic form
Before:
```text
function open_client(server, options):
    return connect(server.address)       // each message goes through the system twice
```
After:
```text
function open_client(server, options):
    if server.in_this_process and not options.force_network:
        a, b = make_pipe()               // two queues in memory, same interface as a socket
        accept_client(server, b)
        return a
    return connect(server.address)
// timed, a request with its answer: 0.4 us through queues between two threads instead of 22 us
// through a local socket
// a plain call into the server needs 0.01 us: use it when both may run on one thread
```

## nats-188 — Split monitoring data into static, sampled and live parts

### Generic form
Before:
```text
function get_status(s):
    return {name: s.name, version: s.version, cpu: measure_cpu(),
        memory: read_memory_use(), clients: s.clients}
```
After:
```text
function start(s):
    s.fixed = {name: s.name, version: s.version}         // never changes
    sample(s)
function sample(s):                      // by a timer, e.g. every second
    store(s.cpu, measure_cpu())
    store(s.memory, read_memory_use())
    store(s.sampled_at, now())
function get_status(s):
    return {fixed: s.fixed, cpu: load(s.cpu), memory: load(s.memory),
        sampled_at: load(s.sampled_at), clients: load(s.clients)}
// counted, 50 questions per second: 50x fewer measurements, and an answer never waits for one
```

## nats-189 — Bounded diagnostic history in a ring with its own lock

### Generic form
Before:
```text
function on_closed(s, info):
    lock(s.mutex)
    append(s.closed, copy_of(info))      // grows for ever, under the lock of the whole server
    unlock(s.mutex)
```
After:
```text
function on_closed(s, info):             // info is not changed any more: no copy
    lock(s.closed.mutex)                 // a lock of its own
    s.closed.ring[s.closed.total % N] = info
    s.closed.total += 1
    unlock(s.closed.mutex)
function last_closed(s):                 // oldest first
    out = []
    lock(s.closed.mutex)
    for k in max(0, s.closed.total - N)..s.closed.total:
        append(out, s.closed.ring[k % N])
    unlock(s.closed.mutex)
    return out
// counted: N entries, however many there were; total also tells how many are missing
```

## nats-190 — Make periodic telemetry cheap: gate on interest, ramp, cap rate, isolate

### Generic form
Before:
```text
function on_timer(server, now):          // every second
    server.send("status", make_report(server))   // also if nobody listens
```
After:
```text
function on_start(server, now):
    server.pause = 1                     // seconds; often at first, when others want to know who is there
    server.next = now + server.pause
function on_timer(server, now):
    if now < server.next:
        return
    server.pause = min(server.pause * 4, 30)
    server.next = now + server.pause
    if server.has_listeners("status"):   // here or behind another server
        server.send("status", make_report(server))
// counted for one hour: 122 instead of 3,600 reports, none if nobody listens
```

## nats-191 — Rate-limit and deduplicate hot-path logging; guard trace formatting

### Generic form
Before:
```text
function on_slow_consumer(c):
    write_log(text("slow consumer $", c.name))       // thousands per second, just when there is no time
```
After:
```text
function on_slow_consumer(l, c, t):      // l.seen: map from place to {last, left_out}
    log_limited(l, "slow consumer", c, t)
function log_limited(l, place, c, t):    // place: a constant, not the finished text
    e = l.seen[place]
    if e == none:
        e = {last: 0 - INTERVAL, left_out: 0}
        l.seen[place] = e
    if t - e.last < INTERVAL:
        e.left_out += 1
        return                           // no text was built
    write_log(text("$ $, $ more since the last one", place, c.name, e.left_out))
    e.last = t
    e.left_out = 0
// counted, 1,000 per second for 1 minute, INTERVAL 1 s: 60 lines instead of 60,000
// what comes after the last line is only reported with the next one: print the rest from a timer
```
