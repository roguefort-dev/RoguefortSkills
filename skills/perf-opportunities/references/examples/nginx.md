# Before/after examples for nginx cards (123 cards)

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

## nginx-002 — One intrusive balanced tree with a shared sentinel and a per-tree insert callback

### Generic form
Before:
```text
function insert(m, key, value):
    n = allocate(NODE)                   // a node beside each object, and one tree for each key type
    n.key = key
    n.value = value
    insert_node(m, n)
```
After:
```text
function insert_node(t, n):              // n is a part of the object; t.empty: one shared empty node
    n.left = t.empty
    n.right = t.empty
    n.parent = none
    if t.root == t.empty:
        t.root = n
    else:
        t.place(t.root, n, t.empty)      // the only part that knows the order; it sets n.parent
    rebalance(t, n)                      // reads n.left.color without a test for none
function place_by_time(p, n, empty):     // times that wrap around: compare the difference
    repeat:
        if signed32(n.key - p.key) < 0:
            if p.left == empty:
                p.left = n
                break
            p = p.left
        else:
            if p.right == empty:
                p.right = n
                break
            p = p.right
    n.parent = p
// counted: no memory for a node beside the object. Timed against an AVL tree without the empty
// node: random keys 1.1 to 1.3x faster to change, rising keys (timers) 1.2 to 1.7x slower from
// 10,000 entries on, find the same
```

## nginx-003 — Keep all deadlines ordered and sleep exactly until the earliest one

### Generic form
Before:
```text
function wait_time(conns, now):
    first = INF
    for c in conns:                          // looks at every connection on each pass
        first = min(first, c.deadline)
    return max(first - now, 0)
```
After:
```text
function wait_time(heap, now):               // min-heap (or tree) of deadlines
    if len(heap) == 0:
        return INF                           // nothing to wait for but input
    return max(heap[0].deadline - now, 0)
function expire(heap, now):
    while len(heap) > 0 and heap[0].deadline <= now:
        on_timeout(heap_pop(heap))
// next expiry plus one replacement: 12-37x for 1,000 timers, 670x or more for 100,000
// nothing for 10; if timers are reset all the time, set the new deadline only when the old one fires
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

### Generic form
Before:
```text
node_a = allocate_list_node(edge)
node_b = allocate_list_node(edge)
adjacency[edge.a].insert(node_a)
adjacency[edge.b].insert(node_b)
```
After:
```text
# key = (edge_id << 1) | side, NONE = -1
function link(edge_id, side, vertex):
    key = (edge_id << 1) | side
    old = head[vertex]
    edges[edge_id].link[side] = (previous = NONE, next = old)
    if old != NONE: edges[old >> 1].link[old & 1].previous = key
    head[vertex] = key
# walk the neighbours of a vertex
key = head[vertex]
while key != NONE:
    visit(edges[key >> 1], side = key & 1)
    key = edges[key >> 1].link[key & 1].next
```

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

## nginx-006 — Parse with an explicit state machine over the receive buffer, recording tokens as pointers

### Generic form
Before:
```text
function on_data(conn, piece):
    conn.buf += piece
    fields = parse_lines(conn.buf)           // from the first byte again; copies names and values
    if fields != null: handle(fields)        // null: the empty line has not arrived
```
After:
```text
// conn at the start of a message: buf = "", p = 0, start = 0, state = NAME, fields = []
function on_data(conn, piece):
    conn.buf += piece                        // positions, not pointers, survive a move of the buffer
    while conn.p < len(conn.buf):
        c = conn.buf[conn.p]
        if conn.state == NAME and c == "\n":
            if conn.p == conn.start: handle(conn.fields); return
            return fail(conn)
        if conn.state == NAME and c == ":":
            conn.colon = conn.p
            conn.state = VALUE
        else if conn.state == VALUE and c == "\n":
            conn.fields.append([conn.start, conn.colon, conn.p])
            conn.start = conn.p + 1
            conn.state = NAME
        conn.p += 1                          // each byte is looked at once
// 90-97x when 1.3 KB arrive in pieces of 16 bytes, 3.7-4.1x in one piece (no copies); limit len(conn.buf)
// bytes after the empty line belong to the next message: start it at conn.p + 1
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

## nginx-011 — Spread weighted picks evenly with smooth weighted round-robin

### Generic form
Before:
```text
// at = 0, left = peers[0].weight
function pick():                             // A A A A A B C: a burst for the heavy peer
    while left == 0:
        at = (at + 1) % len(peers)
        left = peers[at].weight
    left -= 1
    return peers[at]
```
After:
```text
function pick():                             // A A B A C A A for the weights 5, 1, 1; score = 0 at first
    total = 0
    best = null
    for p in peers:
        p.score += p.weight
        total += p.weight
        if best == null or p.score > best.score: best = p
    best.score -= total
    return best
// the same number of picks per peer after each round of total picks, without the bursts
// a pick costs 2-4x of the simple one for 3 peers, 30-50x for 50
// fixed weights: store the order of one round in an array, then 1.6-1.8x faster than the simple one
```

## nginx-012 — Pick the least-loaded backend using cheap counters and a moving average

### Generic form
Before:
```text
function pick():
    turn = (turn + 1) % len(peers)
    return peers[turn]                       // a slow peer gets as many requests as the others
```
After:
```text
function pick():                             // the caller does p.active -= 1 at the end, on errors too
    turn = (turn + 1) % len(peers)
    best = peers[turn]                       // equal ones are taken in turn
    for i in 1..len(peers):
        p = peers[(turn + i) % len(peers)]
        if p.active * best.weight < best.active * p.weight: best = p
    best.active += 1
    return best
// simulation, 10 peers, one 5 times slower and overloaded in rotation: its queue grows without end
// (mean 28,760, p99 518,800); fewest active: mean 89, p99 400; the better of 2 random ones: 137 and 1,112
// a pick takes 14 ns instead of 1 for 10 peers
```

## nginx-013 — Place keys with consistent hashing and a well-mixed hash, and bound the retries

### Generic form
Before:
```text
function server_for(key):
    return hash(key) % SERVERS               // one server more: almost every key moves
```
After:
```text
function build(servers):                     // again only when the servers change
    ring = []
    for s in servers:
        for i in 0..160: ring.append({at: hash(s.name + "#" + str(i)), server: s})
    sort_by_at(ring)
function server_for(key):
    i = first_at_least(ring, hash(key))      // binary search
    if i == len(ring): i = 0                 // around the end
    return ring[i].server
// from 10 to 11 servers 8% of the keys move instead of 90%; the loads are 9.1-11% instead of 10%
// a lookup takes 6 ns instead of 1. Hash, names and point count must be the same on all clients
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

## nginx-016 — Rate-limit per key in constant memory with a salted, periodically reset bitmap

### Generic form
Before:
```text
function seen_recently(key):                 // cleared every interval
    if table.has(key): return true
    table.set(key, true)                     // grows with every new key an attacker sends
    return false
```
After:
```text
// bits: 4 x 65,536 bits, 32 KB; every interval: clear bits, salt = random()
function seen_recently(key):
    h = hash64(key, salt)
    all = 1
    for j in 0..4:
        i = part_16(h, j) + j * 65536        // each 16-bit part of h indexes its own quarter
        all = all & (bits[i >> 5] >> (i & 31))
        bits[i >> 5] |= 1 << (i & 31)
    return (all & 1) == 1
// 2.5-2.9x for 500 keys, 6-7x for 20,000 against a general hash map, with fixed memory
// may say yes for a new key: by calculation 0.003% at 5,000 keys per interval, 0.5% at 20,000, 25% at 80,000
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

## nginx-018 — Accumulate small work into batches, bounded by a size threshold and a deadline

### Generic form
Before:
```text
function write_log(l, line):
    write(l.file, line)
```
After:
```text
function write_log(l, line):
    if len(l.buffer) + len(line) > SIZE:
        flush_log(l)
    if len(line) >= SIZE:
        write(l.file, line)              // after the flush, so the order stays
        return
    if len(l.buffer) == 0:
        l.flush_at = now() + LONGEST     // counts from the oldest line; the loop looks at it
    append_all(l.buffer, line)
function flush_log(l):                   // also at flush_at, before a rotation and at the end
    if len(l.buffer) > 0:
        write(l.file, l.buffer)
        l.buffer = []
// timed, writing to a file: a buffer of 64 KB is 300x faster with records of 20 bytes, 83x with
// 200, 3.2x with 9,000; writing large ones past the buffer gained nothing
// over TCP a deadline of 1 ms saves 80 to 90% of the sending work, and messages are 0.1 to 0.6 ms
// older
// a crash loses what is in the buffer
```

## nginx-019 — Defer handlers to the end of the loop iteration so many triggers become one call

### Generic form
Before:
```text
function on_input(conn, x):
    store_input(conn, x)
    handle(conn)                          // runs for each small piece
```
After:
```text
function on_input(conn, x):
    store_input(conn, x)
    if not conn.posted:
        conn.posted = true
        append(posted, conn)              // list of this loop iteration
function end_of_iteration():
    while len(posted) > 0:
        conn = pop_first(posted)
        conn.posted = false               // first, so the handler may post again
        handle(conn)
// 8 pieces per iteration: 4.1-4.9x; 1 piece: 1.05-1.09x
// a connection that is freed must be taken off the list first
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

## nginx-024 — Exit early when there is nothing to do; hoist invariant tests out of loops

### Generic form
Before:
```text
function method_index(names, m):
    k = -1
    for i in 0..len(names):
        if names[i] == m:
            k = i
    return k
```
After:
```text
function method_index(names, m):             // names are distinct, most frequent first
    for i in 0..len(names):
        if names[i] == m:
            return i
    return -1
// 3.7-4.3x when the first of 8 names matches, 1.0x when the last one does
```

## nginx-025 — Serve a view of data you already hold instead of copying, re-reading or regenerating it

### Generic form
Before:
```text
function range_response(body, start, end):
    part = array(end - start)
    copy(part, 0, body[start..end])
    return {data: part, first: 0, last: end - start}
```
After:
```text
function range_response(body, start, end):
    return {data: body, first: start, last: end}     // two offsets into the bytes already held
// 17x for 100 bytes, 700x or more for 32 KB: the cost no longer depends on the length
// the view keeps the whole body alive and must not outlive a change of it
```

## nginx-027 — Delay a big allocation until enough input has arrived, then size it to the input

### Generic form
Before:
```text
function start_body(c):
    c.z = make_compressor(15, 8)         // 256 KB, before a single byte has come
function on_body(c, b, last):
    send(c, compress(c.z, b, last))
```
After:
```text
function start_body(c):
    c.z = none
    c.early = []
function on_body(c, b, last):
    if c.z == none:
        append_bytes(c.early, b)
        if not last and len(c.early) < 8192:     // and no flush was asked for
            return                       // wait: perhaps this is all
        bits = 15
        level = 8
        if last:
            while bits > 9 and (1 << (bits - 1)) >= len(c.early) + 262:
                bits -= 1                // the window only has to hold the whole input
                level = max(level - 1, 1)
        c.z = make_compressor(bits, level)
        b = c.early
        c.early = []
    send(c, compress(c.z, b, last))
// simulated, bodies of 0-20 KB: 4.4x less compressor memory
// small pieces wait for the end or for 8 KB: a stream of events has to flush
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

## nginx-029 — Cap the work any single input can trigger, and degrade to the cheap path

### Generic form
Before:
```text
function serve_ranges(file, ranges):     // "0-,0-,0-, ..." a thousand times
    for r in ranges:
        send(file, r.from, r.to)
```
After:
```text
function serve_ranges(file, ranges):
    total = 0
    for r in ranges:
        total += r.to - r.from
    if len(ranges) > MAX_RANGES or total > file.size:
        send(file, 0, file.size)         // the plain answer is allowed and costs less
        return
    for r in ranges:
        send(file, r.from, r.to)
// counted: 1 instead of 1000 MB prepared for one hostile request, others are served as before
// the headers have to match what is sent; 1 MB is the size of the file
```

## nginx-030 — Drop work whose result nobody will consume

### Generic form
Before:
```text
function shut_down(loop):
    while loop.timers.count > 0:         // also those that only tidy up
        run_next_timer(loop)
function abort(conn):
    while len(conn.out) > 0:
        send(conn, pop_front(conn.out))
    send_end(conn)
```
After:
```text
function shut_down(loop):                // t.cancelable: set where the timer is made
    for t in copy_of(loop.timers.list):
        if t.cancelable:
            remove_timer(loop, t)
    while loop.timers.count > 0:
        run_next_timer(loop)
function abort(conn):
    release_all(conn.out)
    conn.out = []                        // a block that is half sent makes the end impossible: just close
    send_end(conn)
// counted: the end after 300 instead of 3,900 ms, and 0 instead of 30 blocks sent to a peer that
// gave up
// a timer that protects data, such as the last write of a log, is not cancelable
```

## nginx-031 — Stop repeating an expensive reaction to a failure that persists

### Generic form
Before:
```text
function write_log(l, line):
    if append_file(l.fd, line) == FAILED:
        report("cannot write the log")   // for each request, while the disk is full
```
After:
```text
function write_log(l, line, now):        // l.failed_at and l.told_at start at -INFINITY
    if now - l.failed_at < PAUSE:
        l.lost += 1                      // shows up in the metrics
        return
    if append_file(l.fd, line) == FAILED:
        l.failed_at = now
        l.lost += 1
        if now - l.told_at >= TELL_AGAIN:
            l.told_at = now
            report("cannot write the log")
// simulated, 1,000 lines/s on a full disk, PAUSE of 1 s: 1,000x fewer calls that must fail
// lines are lost for up to PAUSE after there is room again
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

## nginx-034 — Shrink the objects you allocate per request or connection

### Generic form
Before:
```text
function new_request(id):                // 376 bytes, cleared for each request
    return {id: id, keep_alive: 0, chunked: 0, closing: 0, port_text: "", ranges: zeros(24)}
function set_flag(r, name):
    r[name] = 1
function has_flag(r, name):
    return r[name] != 0
function add_range(r, k, x):
    r.ranges[k] = x
function range_at(r, k):
    return r.ranges[k]
```
After:
```text
BIT = {keep_alive: 1, chunked: 2, closing: 4}
function new_request(id):                // 24 bytes; the port is worked out where it is printed
    return {id: id, flags: 0, ranges: none}
function set_flag(r, name):
    r.flags = r.flags | BIT[name]
function has_flag(r, name):
    return (r.flags & BIT[name]) != 0
function add_range(r, k, x):
    if r.ranges == none:                 // few requests ask for ranges
        r.ranges = zeros(24)
    r.ranges[k] = x
function range_at(r, k):
    if r.ranges == none:
        return 0
    return r.ranges[k]
// timed with 2% that use ranges: made 3.2x faster and read 1.2 to 1.3x faster with 100,000 of them
// 100 requests: made 1.2 to 1.3x faster, read 0.9 to 1.05x, ranges 0.5 to 0.85x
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

## nginx-040 — Use length-counted string slices and end-pointer-returning writers

### Generic form
Before:
```text
function join_all(buffer, parts):            // text ends at the first 0 byte
    buffer[0] = 0
    for p in parts:
        end = 0
        while buffer[end] != 0:              // looks for the end again for each part
            end += 1
        copy(buffer, end, p)
        buffer[end + len(p)] = 0
```
After:
```text
function put(buffer, at, p):
    copy(buffer, at, p)
    return at + len(p)                       // the writer reports where it stopped
function join_all(buffer, parts):
    at = 0
    for p in parts:
        at = put(buffer, at, p)
    buffer[at] = 0                           // only for an outside API that needs it
// 39-42x for 40 parts of 5 to 25 bytes; grows with the length of the result
```

## nginx-041 — Align exactly as much as the data needs

### Generic form
Before:
```text
function take(a, n):                     // a.at and a.end: the free part of the block
    n = round_up(n, 16)                  // names and paths too
    if a.end - a.at < n:
        return take_from_new_block(a, n)
    p = a.at
    a.at += n
    return p
```
After:
```text
function take(a, n):                     // for records with pointers and numbers
    p = round_up(a.at, WORD)
    if p + n > a.end:                    // not a.end - p < n: p can be past the end
        return take_from_new_block(a, n)
    a.at = p + n
    return p
function take_bytes(a, n):               // for text: any address will do
    if a.end - a.at < n:
        return take_from_new_block(a, n)
    p = a.at
    a.at += n
    return p
// counted, 7 of 10 requests are texts up to 30 bytes: 21% less memory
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

## nginx-044 — Intern identical values: keep one copy and share the pointer

### Generic form
Before:
```text
function add_rule(rules, pattern, headers):
    append(rules, {pattern: pattern, headers: copy(headers)})        // often the same list
```
After:
```text
pool = map()                                 // only while the configuration is read
function intern(headers):
    key = as_key(headers)                    // equal content gives an equal key
    h = get(pool, key)
    if h == none:
        h = copy(headers)                    // never changed after this
        put(pool, key, h)
    return h
function add_rule(rules, pattern, headers):
    append(rules, {pattern: pattern, headers: intern(headers)})
// one list per distinct content; making the key costs time once, at start
// not worth it if nearly all lists differ
```

## nginx-045 — Audit the per-connection memory of library defaults

### Generic form
Before:
```text
function open_connection(c):
    c.packer = new_deflater({})          // window of 32 KB, level 8: 256 KB for each connection
function write_packed(c, text):
    return deflate(c.packer, text)
```
After:
```text
function open_connection(c):
    c.packer = none                      // most connections never pack anything
function write_packed(c, text):
    if c.packer == none:
        c.packer = new_deflater({window_bits: 12, memory_level: 5})    // 32 KB
    return deflate(c.packer, text)
// counted by zlib's formula: 256 KB with the defaults, 32 KB with these settings, 3 KB with the least
// counted on 20,000 bytes of text: 10% more output with these settings, 85% more with the least
// measure what your library really holds, and check that no client needs what you turn off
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

## nginx-049 — Recycle I/O buffers through free and busy lists tagged by owner

### Generic form
Before:
```text
function send_chunk(conn, data):
    b = allocate(4096)
    copy_into(b, 0, data)
    write_async(conn, b)                     // freed when it has been sent
function on_sent(conn, b):
    free(b)
```
After:
```text
function send_chunk(conn, data, me):         // conn.free and conn.busy: lists, at first empty
    if len(conn.free) > 0:
        b = pop(conn.free)
    else if len(conn.busy) < 4:
        b = {owner: me, bytes: allocate(4096)}
    else:
        return false                         // all in flight: stop producing until on_sent
    copy_into(b.bytes, 0, data)
    append(conn.busy, b)
    write_async(conn, b)
    return true
function on_sent(conn, b, me):
    remove_item(conn.busy, b)
    if b.owner == me:                        // others may pass their buffers through us
        append(conn.free, b)
// 1.3-1.6x per 4 KB buffer, copy included, and at most 4 buffers per connection
// differs: send_chunk can refuse; the producer goes on in on_sent
```

## nginx-050 — Hold no buffers while a connection is idle: allocate on the first byte, free on idle

### Generic form
Before:
```text
function on_accept(c):
    c.buffer = allocate(16384)           // kept while the client is silent for a minute
```
After:
```text
function on_readable(c):
    if c.buffer == none:
        c.buffer = take_from_pool(c.wanted)       // c.wanted: 1,024 at first
    n = read(c, c.buffer)                // -1: nothing there, 0: closed
    if n == 0:
        close_connection(c)
        return
    if n > 0:
        handle_input(c, n)
        c.wanted = min(max(c.wanted, n), 16384)
    if not has_partial_request(c):
        give_to_pool(c.buffer)           // idle again: socket and timer are enough
        c.buffer = none
function close_connection(c):
    if c.buffer != none:
        give_to_pool(c.buffer)
        c.buffer = none
    close(c)
// simulated, 2,000 connections, 10% wait for the rest of a request: at most 0.2 instead of 32.8 MB
// of buffers
```

## nginx-051 — Preallocate fixed object tables with an intrusive free list, and reclaim idle entries under pressure

### Generic form
Before:
```text
allocate():
    for i in 0..capacity:
        if not used[i]: used[i] = true; return i
    return FULL
release(i): used[i] = false
```
After:
```text
// at start: next(i) = i + 1 for all i, head = 0
allocate():
    if head == capacity: return FULL
    i = head
    head = next(i)              // stored in the free element
    return i
release(i):
    next(i) = head
    head = i
// may return a different free element than the scan
```

## nginx-052 — Manage fixed shared regions with a size-class slab allocator that coalesces free pages

### Generic form
Before:
```text
function allocate(z, n):                 // z.free: list of [start, size] sorted by start
    for k in 0..length(z.free):
        f = z.free[k]
        if f[1] >= n:
            z.free[k] = [f[0] + n, f[1] - n]
            return f[0]                  // walks over all small holes at the front
    return none
```
After:
```text
function allocate(z, n):                 // z.page: 4096 bytes each; up to half a page in slots
    if n > 2048:
        return find_run(z, (n + 4095) >> 12)
    c = max(3, 32 - leading_zeros(n - 1))    // slots of 8, 16, .. 2048 bytes
    if length(z.part[c]) == 0:
        p = find_run(z, 1)
        if p == none:
            return none
        z.page[p >> 12] = {class: c, used: filled(4096 >> c, false), count: 0}
        append(z.part[c], p >> 12)       // pages of the class that have a free slot
    k = z.part[c][length(z.part[c]) - 1]
    g = z.page[k]
    s = first_free(g.used)               // in practice the lowest 0 of a bitmap
    g.used[s] = true
    g.count += 1
    if g.count == length(g.used):
        remove_last(z.part[c])
    return (k << 12) + (s << c)
function find_run(z, pages):             // z.runs: number of the first page -> length, neighbours merged
    for k, n in z.runs:
        if n >= pages:
            remove(z.runs, k)
            if n > pages:
                set(z.runs, k + pages, n - pages)
            return k << 12
    return none
// timed against first fit: 2 to 2.6x faster with 100 living blocks up to 255 bytes, 16 to 22x with 3,000,
// 90 to 150x with 50,000 against taking any hole that fits; with sizes up to 64 KB 0.65 to 0.67x and 5.1 to 5.5x (runs of pages are searched)
// took 1.1 to 3.3x the memory that was asked for
```

## nginx-053 — Keep the I/O path heap-free with bounded on-stack scatter/gather arrays

### Generic form
Before:
```text
function send_chain(socket, chain):
    list = []                            // grows on the heap
    for b in chain:
        append(list, {base: b.at, size: b.size})
    return write_vector(socket, list)
```
After:
```text
function send_chain(socket, chain):      // vec: 64 entries on the stack
    total = 0
    at = 0
    while at < len(chain):
        n = 0
        want = 0
        while at < len(chain) and n < 64:
            b = chain[at]
            if n > 0 and vec[n - 1].base + vec[n - 1].size == b.at:
                vec[n - 1].size += b.size        // neighbours need one entry
            else if b.size > 0:
                vec[n] = {base: b.at, size: b.size}
                n += 1
            want += b.size
            at += 1
        if n == 0:
            break
        sent = write_vector(socket, vec, n)      // an error counts as 0 here
        total += sent
        if sent < want:
            break                        // the socket is full: go on from chain and total later
    return total
// counted, chains of up to 200 pieces, half of them neighbours: no heap memory, at most 4 calls
// of 64 entries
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

## nginx-055 — Match the arena to the data's lifetime; use throwaway scratch pools for transient work

### Generic form
Before:
```text
function build_config(c, text):          // c.pool lives as long as the connection
    parts = parse(c.pool, text)          // lists that nobody needs afterwards
    return join(c.pool, parts)
```
After:
```text
function build_config(c, text):
    tmp = create_arena()
    parts = parse(tmp, text)
    r = join(c.pool, parts)              // the result must not point into tmp: join copies the text
    destroy_arena(tmp)                   // also on the way out after an error
    return r
// counted, lists of 4 short words: 11x less memory held for the life of the connection
```

## nginx-056 — Cap how long a long-lived arena can live

### Generic form
Before:
```text
function after_request(c):
    keep_open(c)                         // for days, and c.pool grows a little with each request
```
After:
```text
function after_request(c, now):
    c.requests += 1
    if c.requests >= MAX_REQUESTS or now - c.opened >= MAX_AGE:
        close_when_sent(c)               // says so in the answer, so that the client opens a new one
    else:
        keep_open(c)
// simulated, 100 bytes left in the pool by each request, closed after 1,000: at most 99.9 KB
// instead of 500 KB after 5,000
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

## nginx-059 — Describe data with descriptors and copy only when a consumer requires it

### Generic form
Before:
```text
function run_stages(stages, bytes):
    for s in stages:
        bytes = copy_of(bytes)           // each stage works on a buffer of its own
        s.run(bytes)
    return bytes
```
After:
```text
function run_stages(stages, bytes):
    d = {bytes: bytes, own: false}       // a descriptor: where the bytes are, may they be changed
    for s in stages:
        if s.changes(d.bytes) and not d.own:
            d.bytes = copy_of(d.bytes)
            d.own = true
        s.run(d.bytes)
    return d.bytes                       // may be the input itself: do not change it later
// timed with 4 stages, a change in 1 of 10 messages: 12 to 20x faster with 100 bytes,
// 21 to 23x with 4 KB, 39 to 46x with 64 KB
```

## nginx-060 — Split and refcount buffers instead of giving every small write a fresh buffer

### Generic form
Before:
```text
function store_write(state, bytes):
    b = array(4096)                          // stays alive until the write is acknowledged
    copy(b, 0, bytes)
    return {buffer: b, first: 0, last: len(bytes)}
```
After:
```text
function store_write(state, bytes):          // state.current = none at the start; len(bytes) <= 4096
    c = state.current
    if c == none or c.used + len(bytes) > 4096:
        c = {data: array(4096), used: 0, references: 0}      // the state's own hold ends here
        state.current = c
    first = c.used
    copy(c.data, first, bytes)
    c.used += len(bytes)
    c.references += 1
    return {buffer: c.data, first: first, last: c.used, owner: c}
function release(state, slice):
    slice.owner.references -= 1
    if slice.owner.references == 0 and slice.owner != state.current:
        free(slice.owner)
// 140-145x for 200 writes of 30 bytes in flight; 2 buffers instead of 200
// when the current buffer is replaced with no references left, free it there
// one small slice that is kept holds the whole buffer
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

## nginx-062 — Size once for the known bound and reuse, instead of growing or reallocating

### Generic form
Before:
```text
out = empty array
for x in merge_distinct(a, b):
    append x to out                 // grows and copies on the way
```
After:
```text
out = empty array with capacity a.count + b.count
for x in merge_distinct(a, b):
    append x to out                 // never grows
```

## nginx-063 — Size buffers for the common case and to the consumer's units

### Generic form
Before:
```text
function read_header(c):
    c.buffer = allocate(32768)           // the longest header that is allowed
```
After:
```text
function on_buffer_full(c):              // the first buffer has 1 KB; c.token: start of the open token
    if c.large_used == MAX_LARGE:
        return "header too large"
    keep = c.end - c.token               // only the piece that is cut in two has to move
    if keep >= LARGE:
        return "header too large"
    b = allocate(LARGE)                  // the old one stays: finished tokens point into it
    c.large_used += 1
    copy_into(b, 0, c.buffer[c.token..c.end])
    c.buffer = b
    c.token = 0
    c.end = keep
    return "read on"
// counted, 97% of the headers below 1 KB: 1.5 instead of 32 KB for each request
```

## nginx-064 — Bound per-connection buffering and spill the overflow to disk

### Generic form
Before:
```text
function on_data(p, data):
    append(p.queue, data)                // a slow client: all of it in memory
```
After:
```text
function on_data(p, data):               // at most KEEP pieces in memory
    if p.file_end > p.file_sent or len(p.queue) == KEEP:
        write_file(p.file, p.file_end, data)     // the order stays: queue, then file, then queue again
        p.file_end += len(data)
        if p.file_end - p.file_sent > MAX_FILE:
            p.stop_reading = true        // start again when the client has caught up
    else:
        append(p.queue, data)
function next_piece(p):
    if len(p.queue) > 0:
        return pop_front(p.queue)
    n = min(PIECE, p.file_end - p.file_sent)
    if n == 0:
        return none
    d = read_file(p.file, p.file_sent, n)
    p.file_sent += n
    if p.file_end - p.file_sent <= MAX_FILE / 2:
        p.stop_reading = false
    return d
// simulated, 500 random runs with KEEP 4: at most 4 pieces in memory, all bytes in order
```

## nginx-065 — Give a third-party library one preallocated block for its internal mallocs

### Generic form
Before:
```text
function compress(data, level):
    s = lib_init(level, malloc, free)        // five separate allocations inside
    r = lib_run(s, data)
    lib_end(s)
    return r
```
After:
```text
function compress(data, level):
    size = lib_memory_needed(level) + 5 * 16 // the formula from its manual, plus rounding
    arena = {base: malloc(size), size: size, used: 0}
    alloc = bind(arena_alloc, arena)
    s = lib_init(level, alloc, arena_free)
    r = lib_run(s, data)
    lib_end(s)
    free(arena.base)
    return r
function arena_alloc(arena, n):
    n = (n + 15) & ~15
    if arena.used + n > arena.size:
        return malloc(n)                     // another library version may need more
    arena.used += n
    return arena.base + arena.used - n
function arena_free(p):                      // must free the blocks that came from malloc
    free_if_outside(p)
// 4.5x for 5 blocks of 233 KB together, 6x for small ones; the work itself is not included
```

## nginx-067 — Remove redundant allocations and cap allocation triggered by untrusted input

### Generic form
Before:
```text
function on_ping(c, data):
    append(c.out, make_frame(PONG, data))        // a peer that never reads can ask for any number
```
After:
```text
function on_ping(c, data):               // c.control: answers that are not sent yet
    if c.control >= MAX_CONTROL:
        close_connection(c, "too many control frames")
        return
    c.control += 1
    f = none
    if len(c.free_control) > 0:
        f = pop(c.free_control)
    append(c.out, fill_frame(f, PONG, data))     // makes a new one if f is none
function on_control_sent(c, f):
    c.control -= 1
    append(c.free_control, f)
// counted: 1,000 pings that are read need 1 frame instead of 1,000; a peer that does not read is
// stopped after 100
```

## nginx-068 — Read the clock once per tick and keep preformatted time strings

### Generic form
Before:
```text
function log_line(msg):
    out.append(format_date(now_seconds()) + " " + msg)      // calendar arithmetic and 10 pieces of text
```
After:
```text
// shown_second = -1, shown_text = "" at first
function log_line(msg):
    t = now_seconds()                        // or the time taken once per event-loop turn
    if t != shown_second:
        shown_text = format_date(t)
        shown_second = t
    out.append(shown_text + " " + msg)
// 8.7x for 1,000 lines per second of clock time, 0.99x when the second changes with every line
// shared between threads: publish text and second together, or a reader pairs an old text with a new second
```

## nginx-069 — Compile configuration into flat executable arrays at startup

### Generic form
Before:
```text
function render(format, vars):               // "$remote [$time] $status"
    out = ""
    i = 0
    while i < len(format):
        if format[i] == "$":
            j = i + 1
            while j < len(format) and is_letter(format[j]): j += 1
            out += vars[index_of_name(format[i + 1..j])]      // name search for each line
            i = j
        else:
            out += format[i]
            i += 1
    return out
```
After:
```text
// at load time the same scan runs once and leaves: ops = [{text: null, var: 0}, {text: " [", var: -1}, ...]
function render(ops, vars):
    out = ""
    for op in ops:
        if op.var >= 0: out += vars[op.var]
        else: out += op.text
    return out
// 1.45x for a log line with 7 of 7 known variables; names searched in a longer list gain more
// a changed format must be compiled again before use
```

## nginx-070 — Memoize derived values on the request object, with an explicit opt-out for volatile ones

### Generic form
Before:
```text
function handle(req, filters):
    for f in filters:
        f.use(parse_cookie(req.headers, "session"))        // parsed again by each filter
```
After:
```text
// at load time each name gets a slot number: SESSION = slot_of("session")
function get(req, slot):
    s = req.slots[slot]                      // {valid: false, value: null} at the start of a request
    if s.valid: return s.value
    v = compute[slot](req)
    if not volatile[slot]:
        s.value = v
        s.valid = true
    return v
function handle(req, filters):
    for f in filters: f.use(get(req, SESSION))
// 5.7x for 6 uses in a request, 0.94-0.97x for one use
// a value that a rewrite can change must be marked volatile
```

## nginx-071 — Share a cache index across worker processes in shared memory, and serialize outside the lock

### Generic form
Before:
```text
function find_session(own, key):         // own: the cache of this process only
    lock(own.lock)
    s = own.map[key]
    if s != none:
        s = decode(s)                    // slow, and all others wait
    unlock(own.lock)
    return s
function keep_session(own, key, s):
    lock(own.lock)
    own.map[key] = encode(s)
    unlock(own.lock)
```
After:
```text
function find_session(shared, key):      // shared: in memory that all processes see
    lock(shared.lock)
    b = shared.map[key]
    if b != none:
        b = copy_bytes(b)                // a short copy: the entry may be freed afterwards
    unlock(shared.lock)
    if b == none:
        return none
    return decode(b)
function keep_session(shared, key, s):
    b = encode(s)
    lock(shared.lock)
    shared.map[key] = b
    unlock(shared.lock)
// counted, 8 processes, 500 clients: 88 instead of 36% of the sessions found
// timed, decoding 0.35 us outside the lock: 5x with 4 threads, 2.3x with 12, no gain with 1
// with a single process leave out the lock; an entry that a crashed process left half written must
// not be believed
```

### curl 0efcb57623 2003-09-11 · `lib/multi.c` · `curl_multi_perform`
Signal: each client attached to a shared coordinator chooses its lookup cache lazily at connect time, with a per-client switch that can send it to a different cache instead of the coordinator's shared one.
Source: https://github.com/curl/curl/commit/0efcb57623 (curl)
Before:
```c
CURLM *curl_multi_init(void)
{
  multi = malloc(sizeof(struct Curl_multi));
  /* ... no host cache yet ... */
  return multi;
}

/* in curl_multi_perform(), per easy handle: */
case CURLM_STATE_CONNECT:
  if(Curl_global_host_cache_use(easy->easy_handle)) {
    easy->easy_handle->hostcache = Curl_global_host_cache_get();
  }
  else {
    if(multi->hostcache == NULL)
      multi->hostcache = Curl_hash_alloc(7, Curl_freednsinfo);
    easy->easy_handle->hostcache = multi->hostcache;
  }
  easy->result = Curl_connect(easy->easy_handle, &easy->easy_conn, &async);
```
After:
```c
CURLM *curl_multi_init(void)
{
  multi = malloc(sizeof(struct Curl_multi));
  /* ... */
  multi->hostcache = Curl_hash_alloc(7, Curl_freednsinfo);
  return multi;
}

CURLMcode curl_multi_add_handle(CURLM *multi_handle, CURL *easy_handle)
{
  /* ... */
  /* for multi interface connections, we share DNS cache automatically */
  easy->easy_handle->hostcache = multi->hostcache;
}

/* in curl_multi_perform(): */
case CURLM_STATE_CONNECT:
  easy->result = Curl_connect(easy->easy_handle, &easy->easy_conn, &async);
```

### curl cd43c92685 2025-01-12 · `lib/transfer.c` · `Curl_pretransfer`
Signal: each independent request creates and destroys its own small private handshake/session cache when no explicit sharing is configured, so sibling requests run by the same coordinator never benefit from each other's entries.
Source: https://github.com/curl/curl/commit/cd43c92685 (curl)
Before:
```c
/* Curl_pretransfer(), per transfer */
if(!data->state.ssl_scache) {
  /* no cache set via a share: create one just for this transfer */
  result = Curl_ssl_scache_create(3, 2, &data->state.ssl_scache);
  if(result)
    return result;
}

/* Curl_ssl_close_all(), per transfer */
if(data->state.ssl_scache && !CURL_SHARE_ssl_scache(data)) {
  Curl_ssl_scache_destroy(data->state.ssl_scache);
  data->state.ssl_scache = NULL;
}
```
After:
```c
/* Curl_multi_handle(), once per multi handle */
if(Curl_ssl_scache_create(sesssize /* 25, or 3 for easy */, 2,
                          &multi->ssl_scache))
  goto error;

/* Curl_pretransfer(), per transfer */
if(!data->state.ssl_scache)
  /* no cache set via a share: use the multi one */
  data->state.ssl_scache = data->multi->ssl_scache;
```

## nginx-073 — Serve stale and refresh in the background

### Generic form
Before:
```text
function get(c, key):
    e = c.map[key]
    if e == none or e.expires <= now():
        e = {value: fetch(key), expires: now() + TTL}    // the client waits, or gets the failure
        c.map[key] = e
    return e.value
```
After:
```text
function get(c, key):
    e = c.map[key]
    if e == none or e.expires + MAX_STALE <= now():
        e = {value: fetch(key), expires: now() + TTL, busy: false}
        c.map[key] = e
        return e.value
    if e.expires <= now() and not e.busy:
        e.busy = true                    // one refresh, off the path of the request
        in_background(refresh, c, key, e)
    return e.value
function refresh(c, key, e):
    v = fetch(key)
    if v != none:                        // the origin is down: go on with the old value
        e.value = v
        e.expires = now() + TTL
    e.busy = false
// timed, 8 threads, value good for 20 ms, a fetch takes 2 ms: 8 instead of 248 waits, 12% more
// answers; the oldest value was 23 ms old
// the refresh has to be a single one as well; without a limit on the age an origin that is down is
// never noticed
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

## nginx-075 — Cache open descriptors and file metadata

### Generic form
Before:
```text
function serve(path):
    f = open_file(path)
    s = status_of(f)
    r = answer(f, s)
    close_file(f)
    return r
```
After:
```text
function serve(c, path):
    e = c.files[path]
    if e != none and now() - e.checked >= VALID:
        s = status_by_name(path)         // no open; compare what identifies the content
        if s == none or s.id != e.status.id or s.time != e.status.time or s.size != e.status.size:
            release(e.file)              // closed when the last reader is done too
            remove_key(c.files, path)
            e = none
        else:
            e.checked = now()
    if e == none:
        f = open_file(path)
        e = {file: f, status: status_of(f), checked: now()}
        c.files[path] = e
    return answer(e.file, e.status)
// timed, 200 files, 3,000 requests: 2x when checked again after 100 requests, 6x after 1,000, 15x
// without a check
// up to VALID the old content is served, and a deleted file keeps its space; keep the number of
// open files under a limit
```

## nginx-076 — Revalidate cheaply instead of refetching or reparsing

### Generic form
Before:
```text
function load(c, path):
    e = c.map[path]
    if e == none or e.expires <= now():
        e = {parsed: parse(read_file(path)), expires: now() + VALID}
        c.map[path] = e
    return e.parsed
```
After:
```text
function load(c, path):                  // over the network: a conditional request
    e = c.map[path]
    if e != none and e.expires > now():
        return e.parsed
    s = status_by_name(path)             // taken before reading, so a later change is noticed
    old = e != none and s.time < e.read_at - GRAIN    // else a change may bear the same time
    if old and s.time == e.time and s.size == e.size and s.id == e.id:
        e.expires = now() + VALID        // unchanged: only the date is new
        return e.parsed
    e = {time: s.time, size: s.size, id: s.id, read_at: now(), expires: now() + VALID}
    e.parsed = parse(read_file(path))
    c.map[path] = e
    return e.parsed
// timed, files of 3 to 7 KB: comparing time and size takes 2.6x less than reading and parsing;
// counted: 10 instead of 400 parses for 10 changes
// the time of a file is coarse: a file changed just before it was read is read again at the next
// check
```

## nginx-077 — Run cache maintenance in a background process with watermarks and a time budget

### Generic form
Before:
```text
function insert(c, key, value):          // on the path of a request
    for e in all_entries(c):
        if e.expires <= now():
            delete_entry(c, e)
    while c.size + value.size > c.limit:
        delete_entry(c, c.tail)
    add_entry(c, key, value)
```
After:
```text
function insert(c, key, value):
    add_entry(c, key, value)
    while c.size > c.limit + SLACK and c.tail != none:    // only if the helper cannot keep up
        delete_entry(c, c.tail)
function helper_slice(c):                // in a thread or process of its own; returns how long to sleep
    start = now()
    for n in 0..MAX_ITEMS:
        if now() - start >= MAX_TIME:
            return PAUSE                 // let the others have the disk and the lock
        e = first_to_expire(c)
        if e != none and e.expires <= now():
            delete_entry(c, e)
        else if c.size > c.low and c.tail != none:    // below the limit, so inserts find room
            delete_entry(c, c.tail)
        else if e == none:
            return IDLE
        else:
            return min(IDLE, e.expires - now())
    return PAUSE
// simulated: the dearest insert takes 0 instead of 366 steps
// keep the entries in order of expiry; an entry larger than the whole cache should not be let in
```

## nginx-078 — Start serving cold and rebuild the index in the background from metadata only

### Generic form
Before:
```text
function start(c):
    for name in list_files(c.dir):
        add_to_index(c, name, read_header(name))    // no request is served before this ends
    serve(c)
function find(c, key):
    return c.index[key]
```
After:
```text
function start(c):
    c.cold = true
    in_background(load_index, c)
    serve(c)
function find(c, key):
    e = c.index[key]
    if e == none and c.cold and file_exists(name_of(c.dir, key)):
        e = add_to_index(c, name_of(c.dir, key))    // must accept that the loader was faster
    return e
function load_index(c):
    n = 0
    for name in list_files(c.dir):       // name and size only, the content is not read
        add_to_index(c, name)
        n += 1
        if n % PER_ROUND == 0:
            pause()
    c.cold = false                       // before this the size is not known: nothing is evicted
// counted: the first request is served after 0 instead of 1,000 files read; every file is found,
// also before the loader has got to it
// until the loader is done a miss costs a look at the disk, and the cache can be larger than its
// limit
```

## nginx-079 — Compile and optimize patterns once, at configuration time

### Generic form
Before:
```text
function route(uri, rules):
    for r in rules:
        if run(compile(r.pattern), uri):     // compiled again for each request
            return r.target
    return none
```
After:
```text
function load(rules):                        // at configuration time; errors show up here too
    for r in rules:
        r.program = compile(r.pattern)
function route(uri, rules):
    for r in rules:
        if run(r.program, uri):
            return r.target
    return none
// 8x for a glob of 14 characters; a real regular expression costs far more to compile
```

## nginx-080 — Constant-fold configuration: take a fast path when a value has no variables

### Generic form
Before:
```text
function value_of(ops, vars):
    n = 0
    for op in ops: n += length_of(op, vars)
    out = buffer(n)
    for op in ops: out.append(text_of(op, vars))
    return joined(out)
```
After:
```text
// at load time: setting.literal = the text when no op reads a variable, else null
function value_of(setting, vars):
    if setting.literal != null: return setting.literal
    return run_ops(setting.ops, vars)        // the general loop, as before
// 31-46x for a value without variables, where the general path allocates 24 bytes
// callers must not modify the result: it is shared now
```

## nginx-081 — Build heavyweight artifacts once and share them across scopes

### Generic form
Before:
```text
function read_config(scopes):
    for s in scopes:
        s.tls = build_context(s.settings)    // a full copy per scope
```
After:
```text
function read_config(scopes):            // each scope stands behind its parent
    built = {}
    for s in scopes:
        if s.settings == none and s.parent != none:
            s.tls = s.parent.tls             // nothing of its own: take the parent's
            continue
        key = key_of(s.settings)             // from all settings that go into the context
        if built[key] == none:
            built[key] = build_context(s.settings)
        s.tls = built[key]                   // shared, so nobody may change it later
// counted, 1,000 scopes: 4 instead of 1,000 contexts built
// the before version builds from settings that were already merged with the parent's
```

## nginx-082 — Reuse expensive library contexts instead of creating one per operation

### Generic form
Before:
```text
function seal(conn, packet):
    ctx = cipher_new(conn.key)               // allocates and expands the key each time
    out = cipher_run(ctx, packet.nonce, packet.data)
    cipher_free(ctx)
    return out
```
After:
```text
function set_key(conn, key):                 // at the start, and at every key change
    if conn.ctx != none:
        cipher_free(conn.ctx)
    conn.ctx = cipher_new(key)
function seal(conn, packet):
    return cipher_run(conn.ctx, packet.nonce, packet.data)    // the nonce resets the state
// 3.4-4x for packets of 16 bytes, 1.8x or more for 64, 1.1-1.9x for 512
// one context per thread or connection: it is not safe to share while in use
```

## nginx-083 — Hoist per-connection results out of the per-request path

### Generic form
Before:
```text
function on_request(conn, req):
    req.server = get(servers_by_address, conn.local_address)
    handle(req)
```
After:
```text
function on_connect(conn):
    conn.default_server = get(servers_by_address, conn.local_address)
function on_request(conn, req):
    req.server = conn.default_server         // every kept-alive request reuses it
    handle(req)
// 13 ns -> 0.2 ns per request; the choice by Host header still belongs to the request
// a reload must not free the server while connections point to it
```

## nginx-084 — Cache a built structure as a relocatable binary snapshot

### Generic form
Before:
```text
function load_ranges(text):
    list = []
    for line in split_lines(text):
        append(list, parse_range(line))
    return build_sorted(list)
```
After:
```text
function save_ranges(ranges, text):          // written after a full parse
    return {magic: MAGIC, version: 3, source: stamp(text), crc: checksum(ranges), body: copy(ranges)}
function load_ranges(text, image):
    if image != none and image.magic == MAGIC and image.version == 3:
        if image.source == stamp(text) and image.crc == checksum(image.body):
            return relocate(image.body)      // one read; offsets become pointers
    list = []
    for line in split_lines(text):
        append(list, parse_range(line))
    return build_sorted(list)
// 33-58x for 20,000 address ranges, checksum included
// the image depends on word size, byte order and layout: put them into the version check
```

## nginx-085 — Move constants to compile time and read-only memory

### Generic form
Before:
```text
function find_encoding(headers):
    return headers.find("accept-encoding", hash("accept-encoding"))      // hashed on each call
```
After:
```text
constant ENCODING_HASH = hash("accept-encoding")         // computed by the compiler
function find_encoding(headers):
    return headers.find("accept-encoding", ENCODING_HASH)
// 11-24x for the hash of 15 bytes, 4 ns saved per call; some compilers fold short literals by themselves
// both must use the same function and the same seed: impossible with a seed chosen at start-up
```

## nginx-086 — Honor authoritative TTLs and rotate cached multi-answers

### Generic form
Before:
```text
function resolve(c, name):
    e = c.map[name]
    if e == none or e.expires <= now():
        e = {list: ask(name).addresses, expires: now() + FIXED}
        c.map[name] = e
    return e.list[0]                     // everyone goes to the same one
```
After:
```text
function resolve(c, name):
    e = c.map[name]
    if e == none or e.expires <= now():
        a = ask(name)                    // a.life: what the source itself says
        e = {list: a.addresses, expires: now() + a.life}
        c.map[name] = e
    n = len(e.list)
    if n == 0:
        return none
    return e.list[random_below(n)]       // of a list to try in order: start here and wrap around
// counted, 4 addresses: the busiest gets 26 instead of 100% of the uses, and a change is seen after
// at most 60 instead of 300 s
// put a lower limit on lives of zero
```

## nginx-087 — Key content variants with a secondary hash and confirm the full key on a match

### Generic form
Before:
```text
function find(c, request):
    e = c.map[hash_of(request.key)]
    if e == none:
        return none
    if e.varies_by != none:
        return none                      // answers that depend on a header are not cached
    return e.body
```
After:
```text
function find(c, request):
    e = c.map[hash_of(request.key)]
    if e == none or e.key != request.key:    // two keys can have the same hash
        return none
    if e.varies_by == none:
        return e.body
    v = normalize(request.headers[e.varies_by])    // "gzip, br" and "br,gzip" are one variant
    if e.variant == v:
        return e.body
    e = c.map[hash_of([request.key, v])]
    if e == none or e.key != request.key or e.variant != v:
        return none                      // the caller fetches and stores it under this second key
    return e.body
// counted, 30 pages in 4 variants and a hash with clashes: 76 instead of 0% answered from the
// cache, never a wrong one
// limit the variants of a key, clients choose them
```

## nginx-088 — Cache huge objects as fixed-size slices

### Generic form
Before:
```text
function read_range(c, url, from, to):
    whole = c.map[url]
    if whole == none:
        whole = fetch(url, 0, size_of(url))    // all of it, for a few seconds of a film
        c.map[url] = whole
    return slice(whole, from, to)
```
After:
```text
function read_range(c, url, from, to):   // from..to; empty if from >= to
    out = []
    i = floor(from / PIECE)
    while i * PIECE < to:
        key = url + "#" + i
        p = c.map[key]
        if p == none or p.version != version_of(url):    // never mix pieces of two versions
            p = {data: fetch(url, i * PIECE, min((i + 1) * PIECE, size_of(url)))}
            p.version = version_of(url)
            c.map[key] = p
        extend(out, slice(p.data, max(from - i * PIECE, 0), min(to - i * PIECE, PIECE)))
        i += 1
    return out
// counted, 50 reads of 300 bytes in the first fifth of 100,000: 12,500 instead of 100,000 bytes
// fetched
// every piece is a request and an entry of its own: pieces of a megabyte, and only for objects that
// are much larger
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

## nginx-092 — Help the compiler: hoist repeated loads into locals and delete work that cannot change the result

### Generic form
Before:
```text
function process(r, src, dst):
    for i in 0..len(src):
        dst[i] = (src[i] + r.conn.log.level) & 255   // three loads: the store may have changed them
        r.conn.offset += 1
```
After:
```text
function process(r, src, dst):
    c = r.conn
    level = c.log.level
    for i in 0..len(src):
        dst[i] = (src[i] + level) & 255
    c.offset += len(src)
// 2-3.5x for 16 bytes, 30-56x for 4 KB, because the loop can then be vectorised
// wrong if something called in the loop replaces r.conn or changes the level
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

## nginx-098 — Detect the real cache-line size and align hot data to it

### Generic form
Before:
```text
CACHE_PAD = 64                   // everywhere
```
After:
```text
if target in (x86_64, aarch64, powerpc64):
    CACHE_PAD = 128              // x86_64: 64-byte lines are fetched in pairs
else if target in (arm32, mips, sparc, hexagon):
    CACHE_PAD = 32
else if target == m68k:
    CACHE_PAD = 16
else if target == s390x:
    CACHE_PAD = 256
else:
    CACHE_PAD = 64
```

## nginx-099 — Prefer idioms that compile to fewer instructions

### Generic form
Before:
```text
function lower(dst, src, n):
    i = as_int32(0)
    while i < n:                             // signed 32-bit index, compared with n
        c = src[i]
        if c >= 65 and c <= 90: c = c | 32
        dst[i] = c
        i += 1
```
After:
```text
function lower(dst, src, n):                 // n: unsigned, native word size
    i = 0
    while n != 0:                            // the decrement sets the zero flag
        c = src[i]
        if c >= 65 and c <= 90: c = c | 32
        dst[i] = c
        i += 1
        n -= 1
// a current compiler makes the same loop of both: 0.84-1.09x
// it can still help on a compiler or CPU that does not rewrite the induction variable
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

## nginx-104 — Let a saturated worker stop competing for new work

### Generic form
Before:
```text
function turn(w):
    accept_new(w)                        // also with 95% of its places taken, until it fails
    handle_events(w)
```
After:
```text
function turn(w):                        // w.pause: turns without accepting
    if w.pause > 0:
        w.pause -= 1
        stop_listening(w)                // the others get the new ones
    else:
        listen_again(w)
        if accept_new(w) == "out of files":
            stop_listening(w)
            w.listen_at = now() + 500    // not again at once: it would spin
        used = w.places - w.free
        w.pause = max(0, used - floor(w.places * 7 / 8))
    handle_events(w)
// simulated, 2 processes, one of them nearly full at the start: 0 instead of 894 attempts without
// a free place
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

## nginx-107 — Read-mostly sharing: single-word reader/writer lock, then per-item locks for mutation

### Generic form
Before:
```text
function next_peer(group):
    lock(group.mutex)                        // one lock for reading the list and for all peers
    best = group.peers[0]
    for p in group.peers:
        if p.active < best.active:
            best = p
    best.active += 1
    unlock(group.mutex)
    return best
```
After:
```text
function read_lock_word(g):                  // g.word: 0 free, -1 writer, n readers
    loop:
        n = load(g.word)
        if n >= 0:
            if compare_exchange(g.word, n, n + 1):
                return
        cpu_pause()
function write_lock_word(g):                 // to add or remove peers; unlock: store 0, release
    while not compare_exchange(g.word, 0, -1):
        cpu_pause()
function next_peer(group):
    read_lock_word(group)
    best = group.peers[0]
    for p in group.peers:
        if load(p.active) < load(best.active):           // may be old by a moment
            best = p
    atomic_add(best.active, 1)               // or a small lock per peer for several fields
    atomic_sub(group.word, 1)
    return best
// 8 threads: 5-8x for 256 peers, 0.9-3.4x for 8; one thread: 0.8-1.1x
// differs: two threads may pick the same peer; writers can starve while readers keep coming
```

## nginx-111 — Keep readers lock-free: publish snapshots, and synchronise only when state must change

### Generic form
Before:
```text
function read_config(shared):
    lock_shared(shared.lock)                 // readers write to the lock: its line moves around
    c = shared.config
    unlock_shared(shared.lock)
    return c
function publish(shared, config):
    lock_exclusive(shared.lock)
    shared.config = config
    unlock_exclusive(shared.lock)
```
After:
```text
function read_config(shared):
    return load_acquire(shared.current)      // what it points to is never changed again
function publish(shared, config):            // one writer; config is complete
    old = atomic_exchange(shared.current, config)    // with release order
    if old != none:
        retire(old)                          // free it only when no reader can still use it
// 8 readers: 500x (283 ns -> 0.5 ns); one reader: 15x (3.4 ns -> 0.2 ns)
// retire is the hard part: epochs, hazard pointers, or keep all versions when changes are rare
```

## nginx-114 — Tag handles with a generation bit to detect stale events cheaply

### Generic form
Before:
```text
function on_event(slots, ev):                // ev.handle: slot number
    s = slots[ev.handle]
    handle(s)                                // the slot may belong to a newer connection by now
```
After:
```text
function open_slot(slots, i):                // generation starts at 0 and stays with the slot
    s = slots[i]
    s.generation = (s.generation + 1) % 65536
    s.open = true
    return (s.generation * 65536) + i        // the handle that events carry
function on_event(slots, ev):
    s = slots[ev.handle % 65536]
    if not s.open or s.generation != floor(ev.handle / 65536):
        return false                         // meant for a former owner of the slot
    handle(s)
    return true
// no cost measured for the check; one more store when a slot is opened
// a slot reused 65,536 times while an event waits would fool it
```

## nginx-116 — Register interest once, and let batching and teardown absorb the rest

### Generic form
Before:
```text
function on_readable(poller, c):
    append_bytes(c.out, reply_to(try_read(c.fd)))
    poller_set(poller, c.fd, WRITE)      // a system call
function on_writable(poller, c):
    drop_front(c.out, try_send(c.fd, c.out))
    if len(c.out) == 0:
        poller_set(poller, c.fd, READ)   // and another one, for each message
```
After:
```text
function open_conn(poller, c):           // c.readable and c.writable start as false
    poller_add(poller, c.fd, READ | WRITE | EDGE)    // once: reports changes only
function on_event(c, bits):
    c.readable = c.readable or (bits & READ) != 0
    c.writable = c.writable or (bits & WRITE) != 0
    loop:
        if len(c.out) > 0:
            if not c.writable:
                return
            n = try_send(c.fd, c.out)
            if n == WOULD_BLOCK:
                c.writable = false       // only now: no event will come before this
                return
            drop_front(c.out, n)
        else:
            if not c.readable:
                return
            b = try_read(c.fd)
            if b == WOULD_BLOCK:
                c.readable = false
                return
            if len(b) == 0:              // the end of the stream
                close_conn(c)
                return
            append_bytes(c.out, reply_to(b))
// counted for one small message besides the wait: 4 calls -> 3; 1.1x fewer when the peer is slow
// stop before "would block" and the connection hangs: an edge comes only once
```

## nginx-117 — Let readiness hints decide how many reads to make

### Generic form
Before:
```text
function on_readable(c):
    loop:
        b = try_read(c.fd, SIZE)
        if b == WOULD_BLOCK:
            return
        take(c, b)
        if len(b) == 0:
            return                       // a whole call to learn that the peer has closed
```
After:
```text
function on_readable(c, ev):             // ev: from a poller that reports size and end
    left = ev.pending                    // bytes that were waiting when the event was made
    while left > 0:
        b = try_read(c.fd, SIZE)
        if b == WOULD_BLOCK:
            return
        take(c, b)
        if len(b) == 0:
            return
        left -= len(b)
    if ev.ended and left == 0:
        take(c, [])                      // no read needed to find the end
// counted: 1.6x fewer read calls than reading until "would block"
// needs kqueue or an equal hint; asking for the size with an extra call costs more than it saves
```

## nginx-118 — Bound the work one connection gets per loop turn, and yield without sleeping

### Generic form
Before:
```text
function on_writable(c):
    while len(c.file) > 0:               // a fast peer keeps the loop here for the whole file
        n = try_send(c.fd, c.file)
        if n == WOULD_BLOCK:
            return
        drop_front(c.file, n)
```
After:
```text
function on_writable(c, later):
    room = TURN_BYTES                    // e.g. 2 MB: what one connection may move per turn
    while len(c.file) > 0:
        if room == 0:
            append(later, c)             // not a timer: that would sleep for 1-4 ms
            return
        n = try_send(c.fd, view(c.file, 0, min(room, len(c.file))))
        if n == WOULD_BLOCK:
            return                       // the poller reports it when there is room again
        drop_front(c.file, n)
        room -= n
function turn(poller, later):
    now = copy_of(later)
    clear(later)
    if len(now) > 0:
        timeout = 0                      // work is waiting: only look, do not sleep
    else:
        timeout = NEXT_TIMER
    for c in poll_writable(poller, timeout):
        if not contains(now, c):
            on_writable(c, later)
    for c in now:
        on_writable(c, later)
// simulated, a 300 KB file next to small ones: longest turn 300 KB -> 31 KB with a budget of 16 KB
// total work stays the same; a very small budget costs more system calls
```

## nginx-120 — Detect a capability once, fall back fast, and retry transient failures only a bounded number of times

### Generic form
Before:
```text
function send_file(out, f, at, n):
    r = kernel_copy(out, f, at, n)       // on an old kernel it fails, again and again
    if r >= 0:
        return r
    return copy_by_hand(out, f, at, n)
```
After:
```text
fast_ok = true                           // one per process and per kind of file
function send_file(out, f, at, n):
    for attempt in 0..3:
        if not fast_ok:
            break
        r = kernel_copy(out, f, at, n)
        if r >= 0:
            return r
        if r == NOT_SUPPORTED:
            fast_ok = false              // this will not change: never ask again
        else if r != BUSY:
            return r                     // a real error: the slow way would hit it as well
    return copy_by_hand(out, f, at, n)
// counted on a system without the call: 100 useless calls in 100 sends -> 1
// wrong if the ability can appear later: then ask again now and then
```

## nginx-121 — Use the one syscall that does exactly what you need

### Generic form
Before:
```text
function facts(fs, name):
    f = open(fs, name)                   // three calls and a handle, two of them for one number
    if f == none:
        return none
    size = size_of(fs, f)
    time = time_of(fs, f)
    close(fs, f)
    return [size, time]
```
After:
```text
function facts(fs, name):
    s = stat(fs, name)                   // one call, all fields, no handle
    if s == none:
        return none
    return [s.size, s.time]
// timed on Windows: 1.8 to 2.6x faster than a call for each fact; the same as opening the file and asking once
// facts of all files of a folder came with its list: 77 to 105x faster
```

## nginx-123 — Batch many datagrams into one send, but only when the queue is deep enough

### Generic form
Before:
```text
function send_all_packets(fd, packets):
    for p in packets:
        send(fd, p)                      // a system call and a trip through the stack for each
```
After:
```text
function send_all_packets(fd, packets):
    i = 0
    while i < len(packets):
        size = len(packets[i])
        n = 1                            // a run of equal packets; a shorter one may end it
        while i + n < len(packets) and n < 64 and (n + 1) * size <= 65000:
            if len(packets[i + n]) > size or len(packets[i + n - 1]) < size:
                break
            n += 1
        if n >= 4:
            send_split(fd, join(view(packets, i, i + n)), size)      // the kernel cuts it up
        else:
            for k in i..i + n:
                send(fd, packets[k])
        i += n
// counted, runs of about 10 equal packets: 6x fewer system calls
// the kernel sends the burst at once: pacing has to limit n
```

## nginx-124 — Stream data through instead of store-and-forward, and skip the file when there is nothing to store

### Generic form
Before:
```text
function forward(client, backend):
    f = open_temporary_file()            // also for requests without a body
    while client.has_more():
        f.write(client.read())
    backend.send(f.read_all())
```
After:
```text
function forward(client, backend, buffered):
    if not client.has_more():
        backend.send([])
        return
    if not buffered:
        while client.has_more():
            backend.send(client.read())  // reads on when the backend has taken it
        return
    f = open_temporary_file()
    while client.has_more():
        f.write(client.read())
    backend.send(f.read_all())
// simulated for an upload of 10 seconds: the backend gets the first byte after 0.1 instead of 10 seconds, no file
// keep the buffer for slow clients of a server with few connections, and to ask another server after an error
```

## nginx-125 — Reuse connections instead of paying a handshake per request

### Generic form
Before:
```text
function finish_request(pool, c, now):
    close(c.fd)                          // the next one pays for a new handshake
```
After:
```text
function finish_request(pool, c, now):   // pool.idle: the one unused for longest comes first
    c.requests += 1
    if not c.reusable or c.requests >= MAX_REQUESTS or now - c.opened >= MAX_AGE:
        close(c.fd)
        return
    if len(pool.idle) == pool.limit:
        close(pop_front(pool.idle).fd)
    append(pool.idle, c)                 // watch it: close it when the peer does
function get_connection(pool, key, now):
    for i in 0..len(pool.idle):
        c = pool.idle[len(pool.idle) - 1 - i]    // the newest first
        if c.key == key:
            remove(pool.idle, c)
            return c
    return connect_new(key, now)         // a request on an old one may have to be sent again
// simulated, 3 hosts and 4 places: 3.9x fewer connections
```

## nginx-126 — Skip or shorten handshakes: Fast Open, 0-RTT, resumable sessions

### Generic form
Before:
```text
function open(net, host):
    net.trip("SYN")
    net.trip("client hello, server hello")
    return net.trip("request")
```
After:
```text
function open(net, host, request, tickets):      // tickets: from earlier connections, by host
    t = get(tickets, host)
    first = none
    if t != none and request.can_be_repeated:
        first = request.data             // early data: may arrive twice
    if t != none and t.fast_open:
        answer = net.trip("SYN + cookie + hello", first)
    else:
        net.trip("SYN")
        answer = net.trip("hello", first)
    set(tickets, host, net.new_ticket()) // use each ticket once
    if answer == none:                   // no early data, or it was refused
        answer = net.trip("request", request.data)
    return answer
// counted: 2 instead of 3 round trips for a known server, 1 with fast open; servers must share and change ticket keys
```

## nginx-127 — Control segment boundaries: cork while composing, push at the message end

### Generic form
Before:
```text
function respond(c, head, parts):
    send(c, head)                        // each of them leaves as a small packet of its own
    for p in parts:
        send(c, p)
```
After:
```text
function respond(c, head, parts):
    set_option(c, CORK, true)            // hold back what does not fill a packet
    send(c, head)
    for p in parts:
        send(c, p)
    set_option(c, CORK, false)           // the rest goes out now
// simulated, a header and 10 parts of 200-3,000 bytes: 1.4x fewer packets, for 2 more calls
// all pieces at hand: one gathering write is better; forgotten corks hold data back for 200 ms
```

## nginx-128 — Multiplex many requests over one connection

### Generic form
Before:
```text
function fetch_all(host, paths):
    for p in paths:
        c = connect(host)                // a connection and its handshake for each request
        send(c, p)
```
After:
```text
function fetch_all(c, paths, on_done):   // one connection; c.streams: id -> state; c.next: 1
    for p in paths:
        s = {id: c.next, data: "", done: on_done}
        c.next += 2
        c.streams[s.id] = s
        send(c, {id: s.id, open: p})
function on_frame(c, f):                 // frames of all streams arrive mixed
    s = c.streams[f.id]
    if s == none:
        return                           // was cancelled
    s.data = s.data + f.data
    send(c, {id: f.id, credit: len(f.data)})     // gives back room for this stream; in practice
    if f.last:                                   // collect a few of these
        remove_key(c.streams, f.id)
        s.done(s)
// counted, 3 requests at the same time: 1 instead of 3 connections and handshakes; the answers may
// come in any order
// a lost packet holds up all streams of the connection
```

## nginx-129 — Pack several protocol messages into one packet

### Generic form
Before:
```text
function flush_frames(c):
    for f in c.frames:
        send_packet(c, [f])              // header, padding and a system call for each of them
    clear(c.frames)
```
After:
```text
function flush_frames(c):                // at the end of the turn: what is there now, no waiting
    packet = []
    size = HEADER
    for f in c.frames:
        if len(packet) > 0 and size + len(f) > c.max_packet:
            send_packet(c, packet)
            packet = []
            size = HEADER
        append(packet, f)                // each f fits into a packet of its own
        size += len(f)
    if len(packet) > 0:
        send_packet(c, packet)
    clear(c.frames)
// counted, 8 frames of 20-400 bytes per turn: 3.4x fewer packets
// whatever makes frames must run before the flush, or its frame needs the next packet
```

### curl ead2b2d4f6 2023-02-08 · `lib/http2.c` · `send_callback`
Signal: a send callback that writes every small protocol frame handed to it straight to the socket as its own write, producing many tiny packets in a row
Source: https://github.com/curl/curl/commit/ead2b2d4f6 (curl)
Before:
```c
static ssize_t send_callback(nghttp2_session *h2, const uint8_t *buf,
                             size_t blen, int flags, void *userp)
{
  struct Curl_cfilter *cf = userp;
  ssize_t written;
  CURLcode result = CURLE_OK;

  written = Curl_conn_cf_send(cf->next, data, buf, blen, &result);
  if(result == CURLE_AGAIN)
    return NGHTTP2_ERR_WOULDBLOCK;
  /* ... */
  return written;
}

static int h2_session_send(struct Curl_cfilter *cf, struct Curl_easy *data)
{
  /* ... */
  return nghttp2_session_send(ctx->h2);
}
```
After:
```c
/* in init: we want to aggregate small frames, SETTINGS, PRIO, UPDATES */
Curl_dyn_init(&ctx->outbuf, 4*1024);

static ssize_t send_callback(nghttp2_session *h2, const uint8_t *buf,
                             size_t blen, int flags, void *userp)
{
  struct Curl_cfilter *cf = userp;
  struct cf_h2_ctx *ctx = cf->ctx;
  size_t buflen = Curl_dyn_len(&ctx->outbuf);

  if(blen < 1024 && (buflen + blen + 1 < ctx->outbuf.toobig)) {
    result = Curl_dyn_addn(&ctx->outbuf, buf, blen);
    /* ... */
    return blen;
  }
  if(buflen) {
    /* not adding, flush buffer */
    result = flush_output(cf, data);
    if(result == CURLE_AGAIN)
      return NGHTTP2_ERR_WOULDBLOCK;
  }
  written = Curl_conn_cf_send(cf->next, data, buf, blen, &result);
  /* ... */
}

static CURLcode h2_session_send(struct Curl_cfilter *cf, struct Curl_easy *data)
{
  /* ... */
  rv = nghttp2_session_send(ctx->h2);
  /* ... */
  return flush_output(cf, data);
}
```

## nginx-131 — Grant flow-control credit ahead of need, and size windows from the bandwidth-delay product

### Generic form
Before:
```text
function on_consumed(s, n):              // s.granted: the window starts at 0
    if s.granted == s.received:          // the sender has been standing still for a while
        s.granted = s.received + CHUNK
        send_window(s, s.granted)
```
After:
```text
function open_stream(s):
    s.window = min(s.bandwidth * s.rtt * 2, MAX_WINDOW)
    s.granted = s.window                 // with the first message: no round trip to ask for it
    send_window(s, s.granted)
function on_consumed(s, n):              // s.consumed starts at 0
    s.consumed += n
    want = s.consumed + s.window
    if want - s.granted >= s.window / 2: // half of it is used up: long before the sender stops
        s.granted = want
        send_window(s, want)
// simulated, 10 MB, 1 Gbit/s, 40 ms round trip, chunks of 64 KB: 52x sooner
// the window is memory that one client can claim: bound it per connection, not only per stream
```

## nginx-132 — Keep the congestion window honest, and probe for bigger packets

### Generic form
Before:
```text
function send_all(c):
    while length(c.queue) > 0:
        p = c.queue.shift()
        c.socket.send(p)                 // may refuse: then p is gone until a timeout
        c.in_flight += p.size
```
After:
```text
function send_all(c):
    while length(c.queue) > 0:
        p = c.queue[0]
        if c.in_flight + p.size > c.window:
            return                       // go on when answers have arrived
        if not c.socket.send(p):
            c.wait_until_writable()      // p stays in the queue and does not count
            return
        c.queue.shift()
        c.in_flight += p.size
// simulated for a socket that takes 10 of 50 packets: none lost instead of 40 that each wait for a timeout
```

## nginx-133 — Wake the server only for connections that have something to say

### Generic form
Before:
```text
function listen(address):
    s = open_listener(address)
    s.listen(128)
    return s
function on_connection(c):
    c.wait_for_data()                    // back to the loop: most have sent nothing yet
```
After:
```text
function listen(address):                // for protocols in which the client speaks first
    s = open_listener(address)
    s.set("defer accept", 1)             // seconds: wake the program when data has arrived
    s.listen(1024)                       // the system may allow less
    return s
function on_connection(c):
    data = c.read()                      // is here already
    if data == none:
        c.close()                        // connected and silent
        return
    c.handle(data)
// counted for 1,000 connections: 1,000 instead of 2,000 wake-ups of the server
```

## nginx-134 — Shed idle connections gradually under pressure, and back off on exhaustion

### Generic form
Before:
```text
function on_new_client(s):
    if s.free == 0:
        return refuse()                  // while hundreds of idle ones keep their place
    return take_slot(s)
```
After:
```text
function on_new_client(s):               // s.idle: unused for longest first
    if s.free < floor(s.total / 16):     // begin before it is too late
        n = min(max(floor(len(s.idle) / 8), 1), 32, len(s.idle))
        for i in 0..n:                   // a few at a time, not all of them at once
            close_idle(s, pop_front(s.idle))     // gives its slot back
    if s.free == 0:
        return refuse()
    return take_slot(s)
// simulated, 1,000 clients that stay idle, 64 places: 936 refused -> none
// a client whose connection was closed has to connect again
```

## nginx-135 — Pace output by delaying writes, with a full-speed burst first

### Generic form
Before:
```text
function on_writable(c, now):            // RATE in bytes per ms
    send(c, take_bytes(c, RATE))
    set_timer(c, 1)                      // one tiny write per ms, from the first byte on
```
After:
```text
function on_writable(c, now):            // c.start: time of the first byte; c.sent starts at 0
    ahead = c.sent + PIECE - BURST - (RATE * (now - c.start))    // BURST: at full speed
    if ahead > 0:
        set_timer(c, ceil(ahead / RATE))     // exactly until a whole piece may go
        return
    b = take_bytes(c, PIECE)
    c.sent += len(b)
    send(c, b)                           // calls on_writable again when there is room
// counted, 50 KB at 10 bytes per ms: 5,000 writes -> 13
// smooth only down to PIECE: BURST has to be at least as large
```

## nginx-136 — Rate-limit requests with a true leaky bucket: delay first, reject without charging

### Generic form
Before:
```text
function allow(client, now):                 // at most RATE requests in any window of one second
    while len(client.times) > 0 and client.times[0] + 1000 <= now: client.times.pop_front()
    if len(client.times) >= RATE: return false
    client.times.append(now)                 // up to RATE times per client
    return true
```
After:
```text
// client: {excess: 0, last: 0}; times in ms, excess in thousandths of a request; now never runs backwards
function allow(client, now):
    e = max(0, client.excess - (now - client.last) * RATE) + 1000
    if e > (BURST + 1) * 1000: return false  // nothing is stored: refused requests cost the client nothing
    client.excess = e
    client.last = now
    return true
// 2.0-2.2x for a rate of 100 per second; two numbers per client instead of up to 100
// not the same rule: RATE on average with up to BURST at once, not a strict count per window
// limit now - last before the product, or it can overflow after a long pause
```

## nginx-137 — Compress protocol metadata, but only when it wins

### Generic form
Before:
```text
function write_header(out, name, value):
    write_text(out, name)                // "accept-encoding: gzip, br", in each request
    write_text(out, value)
```
After:
```text
function write_header(out, t, name, value, secret):  // t: the same table at both ends
    k = t.find(name, value)
    if k != none and not secret:
        write_number(out, INDEXED, k)    // one or two bytes
        return
    write_number(out, LITERAL, t.find_name(name) or 0)     // numbers start at 1; 0: name follows
    if t.find_name(name) == none:
        write_string(out, name)
    write_string(out, value)
    if not secret:                       // guesses of an attacker must not shrink the message
        t.add(name, value)               // the reader adds the same entry
function write_string(out, s):
    h = huffman(s)
    if len(h) < len(s):
        write_packed(out, h)
    else:
        write_text(out, s)               // never longer than the text itself
// counted with an average code length, 300 requests with 5 fields: 32 instead of 152 bytes per
// request
```

## nginx-139 — Close connections without destroying data or inviting wasted uploads

### Generic form
Before:
```text
function finish(c, answer):
    send(c, answer)
    close(c)                             // unread input: the system answers with a reset, and the
                                         // client may lose the answer
```
After:
```text
function finish(c, answer):
    send(c, answer)
    if c.input_done:                     // all of the request was read
        close(c)
        return
    shut_down_sending(c)                 // the client sees the end of the answer
    c.linger_until = now() + 5000
    c.linger_bytes = 1 << 20
    c.on_readable = drain
    arm_timer(c, 5000)                   // closes c when it fires
function drain(c):
    repeat:
        n = read_and_drop(c)             // none: nothing there now, 0: closed by the client
        if n == none and now() < c.linger_until:
            return
        c.linger_bytes -= n or 0
        if n == none or n == 0 or c.linger_bytes <= 0:
            cancel_timer(c)
            close(c)
            return
// simulated: every connection is closed once, after the client closes, after 1 MB, or after 5 s; no
// reset while the client still reads
```

## nginx-140 — Credit a peer's health at the earliest reliable signal

### Generic form
Before:
```text
function on_connected(peer):
    peer.active += 1
function on_closed(peer, ok):
    peer.active -= 1
    if ok:
        peer.failures = 0                // after hours, for a long connection
```
After:
```text
function on_connected(peer, protocol):
    peer.active += 1                     // for limits and for "fewest connections"
    if protocol.long_lived:
        peer.failures = 0                // it answers again: that is what we wanted to know
function on_closed(peer, ok):
    peer.active -= 1
    if ok:
        peer.failures = 0
// simulated for connections of 1 hour: a server that is back gets all its load at once instead of after 1 hour
// a connection does not prove that the application works: count its errors as well
```

## nginx-141 — Publish files atomically by writing a temp file next to the target and renaming

### Generic form
Before:
```text
function publish_file(path, data):
    lock(path)                           // each reader must take the lock as well
    write_whole_file(path, data)
    unlock(path)
function read_published(path):
    lock(path)
    b = read_whole_file(path)
    unlock(path)
    return b
```
After:
```text
function publish_file(path, data):
    tmp = path + ".tmp" + to_text(next_number())     // same folder: a rename across disks fails
    write_whole_file(tmp, data)
    sync_path(tmp)                       // only if it must survive a crash; then the folder too
    rename_file(tmp, path)
function read_published(path):
    return read_whole_file(path)         // the old file or the new one, never half of each
// readers take no lock at all and never wait for a writer
// open once and read to the end: two opens can give two versions; delete old .tmp files at start
```

## nginx-142 — Carry warm state across reloads and binary upgrades instead of rebuilding cold

### Generic form
Before:
```text
function reload(old, config):
    next = {caches: new_map(), keys: make_keys(), addresses: new_map()}
    for name in config.caches:
        set(next.caches, name, make_cache(name)) // empty: the next minutes are slow
    return next
```
After:
```text
function reload(old, config):
    next = {caches: new_map(), keys: none, addresses: old.addresses}
    for name in config.caches:
        c = get(old.caches, name)
        if c != none and c.size == config.sizes[name] and c.layout == LAYOUT:
            set(next.caches, name, c)    // still fits
        else:
            set(next.caches, name, make_cache(name))
    next.keys = old.keys                 // clients can resume their sessions
    if old.keys == none:
        next.keys = make_keys()
    return next
function on_old_generation_gone(old, next):
    for name, c in old.caches:
        if get(next.caches, name) != c:
            c.free()                     // or memory grows with each reload
LAYOUT = 3
// counted for 3 caches of which one changes: 1 instead of 3 start empty
```

## nginx-143 — Batch durable writes, bound their staleness with a timer, and compress them

### Generic form
Before:
```text
function log_line(l, line):
    write_file(l.fd, line)               // one system call per request
```
After:
```text
function log_line(l, line, now):         // l.buf starts empty; l.flush_at at INFINITY
    if len(l.buf) + len(line) > SIZE:
        flush_log(l)
    if len(line) > SIZE:
        write_file(l.fd, line)           // does not fit at all
        return
    if len(l.buf) == 0:
        l.flush_at = now + MAX_WAIT      // counts from the first line in the buffer
    append_bytes(l.buf, line)
function on_timer(l, now):               // the loop wakes at l.flush_at at the latest
    if now >= l.flush_at:
        flush_log(l)
function flush_log(l):                   // also on exit and before the file is changed
    if len(l.buf) > 0:
        write_file(l.fd, l.buf)
        clear(l.buf)
    l.flush_at = INFINITY
// lines of 100 bytes and a buffer of 64 KB: 29x less time per line on NTFS (2.3 us -> 0.08 us)
// a crash loses up to MAX_WAIT of lines: not for records that have to be safe
```

## nginx-144 — Generate unique temp names from one shared atomic counter, with a random jump on collision

### Generic form
Before:
```text
function make_temp(w, dir):              // w: this process, w.n starts at 0 in each of them
    loop:
        w.n += 1
        f = create_new_file(dir + "/" + to_text(w.n))
        if f != EXISTS:
            return f                     // else another process was here first
```
After:
```text
function make_temp(shared, dir):         // shared.n: one counter in shared memory
    step = 1
    loop:
        n = atomic_add(shared.n, step) + step    // atomic_add returns the old value
        f = create_new_file(dir + "/" + to_text(n))
        if f != EXISTS:
            return f
        step = 1 + random(10000)         // files from an earlier run: jump out of the crowd
// simulated, 8 processes: 8 tries per file -> 1; 18 -> 1 with 5,000 old files in the way
// names that can be guessed: only in a private folder, and always "create, fail if it exists"
```

## nginx-148 — Expose the right per-request and per-resource metrics as cheap, loggable values

### Generic form
Before:
```text
function finish(request):
    request.log.write(request.path + " 200")     // why was it slow? nobody can say
```
After:
```text
VALUES = {
    path: r => r.path,
    cache: r => r.cache_result,          // "hit", "miss", "old": one word is set where it is decided
    wait: r => r.first_byte - r.asked,
    round_trip: r => r.socket.info().round_trip}         // a call to the system: only if somebody wants it
function finish(request, format):        // format: chosen by the operator
    out = []
    for name in format:
        append(out, name + "=" + VALUES[name](request))
    request.log.write(join(out, " "))
// counted: a value that is not in the format costs nothing, its call to the system included
```

## nginx-149 — Keep diagnostics from becoming the bottleneck

### Generic form
Before:
```text
test_triangle(t):
    scoped_timer("test_triangle")      // costs as much as the test
    return exact_test(t)
test_mesh(m):
    for t in m: test_triangle(t)
```
After:
```text
test_triangle(t):
    return exact_test(t)
test_mesh(m):
    scoped_timer("test_mesh")          // one timer for the whole loop
    for t in m: test_triangle(t)
```

### curl 31a1af5ebb 2011-08-17 · `lib/memdebug.c` · `curl_domalloc`
Signal: a debug allocation wrapper that unconditionally fills every allocated and every freed block with a byte pattern via memset
Source: https://github.com/curl/curl/commit/31a1af5ebb (curl)
Before:
```c
mem = (Curl_cmalloc)(size);
if(mem) {
  /* fill memory with junk */
  memset(mem->mem, 0xA5, wantedsize);
  mem->size = wantedsize;
}
/* ... in curl_dofree ... */
memset(mem->mem, 0x13, mem->size);
(Curl_cfree)(mem);
```
After:
```c
#ifdef CURL_MT_MALLOC_FILL
#  define mt_malloc_fill(buf,len) memset((buf), CURL_MT_MALLOC_FILL, (len))
#else
#  define mt_malloc_fill(buf,len)
#endif
#ifdef CURL_MT_FREE_FILL
#  define mt_free_fill(buf,len) memset((buf), CURL_MT_FREE_FILL, (len))
#else
#  define mt_free_fill(buf,len)
#endif

mem = (Curl_cmalloc)(size);
if(mem) {
  mt_malloc_fill(mem->mem, wantedsize);
  mem->size = wantedsize;
}
/* ... in curl_dofree ... */
mt_free_fill(mem->mem, mem->size);
(Curl_cfree)(mem);
```

### curl 06e16167d6 2025-11-28 · `lib/memdebug.c` · `curl_dbg_log`
Signal: a trace logger that formats each line into a local buffer and writes it to a file immediately, one write call per logged event
Source: https://github.com/curl/curl/commit/06e16167d6 (curl)
Before:
```c
void curl_dbg_log(const char *format, ...)
{
  char buf[1024];
  int nchars;
  va_list ap;
  /* ... */
  va_start(ap, format);
  nchars = curl_mvsnprintf(buf, sizeof(buf), format, ap);
  va_end(ap);
  /* ... clamp ... */
  if(nchars > 0)
    fwrite(buf, 1, (size_t)nchars, curl_dbg_logfile);
}
```
After:
```c
#define KEEPSIZE 10000
static char membuf[KEEPSIZE];
static size_t memwidx = 0; /* write index */

void curl_dbg_log(const char *format, ...)
{
  char buf[1024];
  size_t nchars;
  va_list ap;
  /* ... */
  va_start(ap, format);
  nchars = curl_mvsnprintf(buf, sizeof(buf), format, ap);
  va_end(ap);
  /* ... clamp ... */
  if(nchars > 0) {
    if(KEEPSIZE - nchars < memwidx) {
      fwrite(membuf, 1, memwidx, curl_dbg_logfile);
      fflush(curl_dbg_logfile);
      memwidx = 0;
    }
    memcpy(&membuf[memwidx], buf, nchars);
    memwidx += nchars;
  }
}
/* at exit: if(memwidx) fwrite(membuf, 1, memwidx, curl_dbg_logfile); */
```

## nginx-150 — Shed load from a cheap, sampled resource metric

### Generic form
Before:
```text
function on_request(r):
    if read_memory_use() > LIMIT:        // a system call, or a file to parse, for each request
        reject(r)
        return
    serve(r)
```
After:
```text
function on_request(s, r):               // s.checked starts as none
    t = cached_seconds()                 // set once in each round of the event loop
    if s.checked != t:
        s.checked = t
        s.over = read_memory_use() > LIMIT
    if s.over:
        reject(r)                        // a small ready answer
        return
    serve(r)
// counted, 20,000 requests per second: 1 reading instead of 20,000
// a burst within one second can go over the limit: leave some room
```
