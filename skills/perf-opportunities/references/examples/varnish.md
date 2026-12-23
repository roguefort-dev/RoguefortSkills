# Before/after examples for varnish cards (98 cards)

Each `## <card id>` section holds one or more examples. A "Generic form" example is language-neutral pseudocode of the technique; the others are real changes, cut down to the lines that show the technique and distilled from the cited commits, not verbatim. Fetch one card's examples with:
awk '/^## varnish-NNN /{p=1;print;next} /^## /{p=0} p' varnish.md

## varnish-002 — Crit-bit (radix) tree over fixed-length keys for read-mostly lookup

### Generic form
Before:
```text
function find(e, key):               // binary tree of fixed-length keys, e.g. digests
    while e is not none:
        if key == e.key: return e.value    // full key comparison at every node
        e = e.left if key < e.key else e.right
    return none
```
After:
```text
function find(e, key):                 // e: root, not none; inner nodes: bit number, two children
    while not e.leaf:
        side = (key[e.bit >> 3] >> (7 - (e.bit & 7))) & 1
        e = e.child[side]                  // one bit test per node, no key loaded
    return e.value if e.key == key else none       // skipped bits: compare once at the leaf
// insert: find a leaf, take the first differing bit, link a new node above the first node
// on the path that tests a later bit
// 2.2-3x over a randomly built binary tree, 1.0-2.8x over a B-tree
// keeps key order; for exact lookups only, a hash table was 2-12x faster from 100 keys
```

## varnish-004 — Match the hash function to the threat model and the table

### Generic form
Before:
```text
// low bits of the product depend only on low bits of the key
hash(key) = wrapping_mul(key, ODD_CONSTANT)
```
After:
```text
// different hash values by design; lookups give the same result
hash(key):
    p = full_width_product(key xor SEED, ODD_CONSTANT)
    return high_half(p) xor low_half(p)
```

## varnish-005 — Indexed binary heap for deadlines, with in-place re-keying

### Generic form
Before:
```text
function rekey(order, id, t):        // order: sorted (deadline, id)
    for k in 0..length(order):
        if order[k][1] == id: order.pop(k);  break
    order.insert(lower_bound(order, (t, id)), (t, id))
```
After:
```text
function rekey(h, id, t):              // h.at: heap of ids; h.pos[id]: index in h.at, or none
    h.key[id] = t
    if h.pos[id] is none: h.pos[id] = length(h.at);  h.at.append(id)
    i = h.pos[id]
    while i > 0 and t < h.key[h.at[(i-1) div 2]]: i = put(h, i, h.at[(i-1) div 2], (i-1) div 2)
    while 2*i+1 < length(h.at):
        c = 2*i+1
        if c+1 < length(h.at) and h.key[h.at[c+1]] < h.key[h.at[c]]: c += 1
        if t <= h.key[h.at[c]]: break
        i = put(h, i, h.at[c], c)
    h.at[i] = id;  h.pos[id] = i
function put(h, i, id, hole):          // move id into slot i, record it, return the new hole
    h.at[i] = id;  h.pos[id] = i
    return hole
// 3-10x over a tree for re-arming; a timer wheel was 2-6x faster still where a fixed tick will do
```

## varnish-006 — Lay out an implicit tree so each walk touches few pages

### Generic form
Before:
```text
// root at 1; every step down lands far away in the array
fn parent(i) { return i >> 1 }
fn children(i) { return [2 * i, 2 * i + 1] }
```
After:
```text
// PAGE: entries in a page, a power of two >= 8; the array starts at a page; root at 1, 0 unused
fn parent(i) {
  let at = i & (PAGE - 1), page = i - at
  if i < PAGE || at > 3 { return page + (at >> 1) } // in the same page
  if at > 1 { return i - 2 } // each later page begins with two pairs in line
  let v = (i >> LOG_PAGE) - 1 // page above: one of its lower half of places
  return (v + (v & ~((PAGE >> 1) - 1))) | (PAGE >> 1)
}
fn children(i) { // one child for the first two places of a later page
  let at = i & (PAGE - 1), page = i - at
  if i >= PAGE && at < 2 { return [i + 2] }
  if at < (PAGE >> 1) { return [i + at, i + at + 1] }
  let first = (((page >> 1) | (at & ((PAGE >> 1) - 1))) + 1) << LOG_PAGE
  return [first, first + 1]
}
```

## varnish-012 — Normalize large rule sets, then match by binary search over a sorted table

### Generic form
Before:
```text
function f(rules, x):                // is x inside any rule [s, e)?
    for (s, e) in rules:
        if s <= x and x < e: return true
    return false
```
After:
```text
function build(rules):                 // once per rule set
    sort(rules);  start = [];  end = []
    for (s, e) in rules:
        if end and s <= end[-1]: end[-1] = max(end[-1], e)    // contained or adjacent
        else: start.append(s);  end.append(e)
    return (start, end)
function f(built, x):
    (start, end) = built
    k = upper_bound(start, x) - 1
    return k >= 0 and x < end[k]
// answers whether, not which: the matching rule can no longer be named
// 3-5x at 4-16 rules, 10x at 100
```

## varnish-013 — Build a temporary index only for a bulk phase

### Generic form
Before:
```text
function load(list, keys):                   // ordered linked list
    for k in keys:
        n = list.first
        while n != null and n.key < k: n = n.next        // from the start for each key
        handle(k, n)
```
After:
```text
function load(list, keys):
    index = sorted_map()                     // lives only as long as this phase
    n = list.first
    i = 0
    while n != null:
        if i % 16 == 0: index.set(n.key, n)
        n = n.next
        i += 1
    for k in keys:
        n = index.last_at_most(k)            // only a place to start from
        if n == null: n = list.first
        while n != null and n.key < k: n = n.next
        handle(k, n)
// 5,000 entries: 190-205x for 2,000 keys, 9x for 5; one key gains nothing: the index takes a full pass
// nodes added meanwhile do no harm; a removed node must leave the index too
```

## varnish-014 — Two indexes for two access patterns

### Generic form
Before:
```text
function hit(counts, id): counts[id] += 1
function top(counts, n):                     // after every change, for a live display
    return first_n(sort_descending(entries(counts)), n)       // entries: [count, id]
```
After:
```text
function hit(counts, ordered, id):           // counts: found by id; ordered: kept by count
    ordered.remove([counts[id], id])         // out before the key changes, then in again
    counts[id] += 1
    ordered.insert([counts[id], id])
function top(ordered, n): return ordered.last(n)      // highest count first
// 22-27x when the top 10 of 2,000 keys is read after every change
// 0.41-0.45x when it is read once per 256 changes: then sort when asked
```

## varnish-018 — Order linear lists so scans hit usable entries first

### Generic form
Before:
```text
function find(list, key):            // busy entries are mixed in, often in front
    for e in list:
        if e.ready and e.key == key: return e
    return none
```
After:
```text
function finish(list, e):            // called when e becomes ready; until then it sits at the tail
    e.ready = true
    move_to_front(list, e)
function find(list, key):
    for e in list:
        if not e.ready: return none  // only busy entries from here on
        if e.key == key: return e
    return none
// half the entries busy and in front before: 1.6-1.9x with 16 entries, 15-22x with 400
// new entries must be added at the tail; with several ready entries of one key the most recent wins
```

## varnish-021 — Decide relevance at the first record; don't collect what you'll discard

### Generic form
Before:
```text
groups = map()
for r in stream:
    groups[r.id].append(r)                   // copies the records of every group
    if r.is_last:
        g = groups.remove(r.id)
        if wanted(g[0].type): output(g)
```
After:
```text
groups = map()                               // holds only the groups that are kept
for r in stream:
    if r.is_first and wanted(r.type): groups[r.id] = []
    g = groups.find(r.id)
    if g is none: continue                   // dropped at its first record
    g.append(r)
    if r.is_last: output(groups.remove(r.id))
// 8.5-8.9x with 5% of the groups kept
// needs the deciding field in the first record of each group; gains shrink as more groups are kept
```

## varnish-023 — Skip writes that don't change state; track change coarsely

### Generic form
Before:
```text
function set_header(headers, name, value):
    i = find(headers, name)                  // -1 if absent
    if i >= 0:
        remove_at(headers, i)
    append(headers, {name: name, value: make_string(value)})
```
After:
```text
function set_header(headers, name, value):
    i = find(headers, name)
    if i >= 0:
        if headers[i].value == value:
            return                           // already as wanted
        remove_at(headers, i)
    append(headers, {name: name, value: make_string(value)})
// 6.5x when the value is already set, 1.0x when it differs
// differs: an unchanged header keeps its place in the list
```

## varnish-025 — Lazy invalidation: append a rule with a generation, test on access

### Generic form
Before:
```text
function add_rule(c, rule):                  // tests every object at once
    for o in c.objects:
        if o.alive and rule.matches(o): o.alive = false
function get(c, i): return c.objects[i].alive
```
After:
```text
function add_rule(c, rule): c.rules.append(rule)
function get(c, i):                          // o.checked = number of rules already tested
    o = c.objects[i]
    while o.alive and o.checked < len(c.rules):
        if c.rules[o.checked].matches(o): o.alive = false
        o.checked += 1
    return o.alive
// 4,096 objects, 32 rules: 4.4-4.5x with 64 reads per rule
// loses (0.45-0.5x) with 4,096 reads per rule, where almost every object is tested anyway
// a new object starts with checked = len(rules); drop rules that all objects have passed
```

## varnish-027 — Short-circuit once the outcome is decided

### Generic form
Before:
```text
function run(stages, x):
    failed = false
    for s in stages:                         // eight stages
        x = s.apply(x)
        if s.is_error(x): failed = true
    return error if failed else x
```
After:
```text
function run(stages, x):
    for s in stages:
        x = s.apply(x)
        if s.is_error(x): return error       // release resources in the caller, not in a later stage
    return x
// error found by the first of 8 cheap stages: 15x when every input fails, 1.8-1.9x at 50%, a tie at 0%
```

## varnish-029 — Set up eagerly for the overwhelmingly likely next step

### Generic form
Before:
```text
function read_reply(conn):
    r = parse(conn)
    if r.has_body:
        if conn.buffer == none:          // nearly every reply has one
            conn.buffer = take_buffer()
            conn.reader = new_reader(conn.buffer)
        fill(conn.reader, conn)
    return r
```
After:
```text
function open(conn):
    conn.buffer = take_buffer()          // together with the rest: one step, no test later
    conn.reader = new_reader(conn.buffer)
function read_reply(conn):
    r = parse(conn)
    if r.has_body:
        fill(conn.reader, conn)
    return r
// counted: a test less for each of 5,000 replies, for 0 of 1,000 buffers that would not have been
// needed
// tiny per reply; the gain is the simpler path. When the next step is less certain than about nine
// in ten, wait for it
```

## varnish-030 — Delete checks, features and optimizations that no longer pay

### Generic form
Before:
```text
parallel for v in nodes:
  if done[v]:
    next[v] = digest[v]
    continue
  next[v] = combine(digest, edges[v])
  if next[v] == digest[v]:            // extra read and compare
    done[v] = true
```
After:
```text
parallel for v in nodes:
  // for a done node this recomputes the same value
  next[v] = combine(digest, edges[v])
```

## varnish-031 — Buffer records per thread or transaction, flush to the shared ring in one batch

### Generic form
Before:
```text
function log_record(ring, rec):
    ring.lock.acquire()
    ring.write(rec)                       // reserve, copy and publish for each record
    ring.lock.release()
```
After:
```text
function log_record(ring, mine, rec):     // mine: private buffer of this transaction
    if len(mine) + len(rec) > MINE_MAX: flush(ring, mine)
    extend(mine, rec)
function flush(ring, mine):               // at the end, before a long wait, on an abnormal exit
    if len(mine) == 0: return
    ring.lock.acquire()
    ring.write(mine)                      // one reservation for the batch
    ring.lock.release()
    clear(mine)
// 20 records of 40 bytes, one thread: 2.2-2.4x; 4 threads flushing without pause: 1.07-1.10x
// readers see records late, and a crash loses the buffer
```

## varnish-034 — Move from item-at-a-time push to batched, non-blocking pull

### Generic form
Before:
```text
function send_body(store, obj, socket):
    for part in obj.parts:                   // one lock and one indirect call per part
        lock(store)
        e = part
        unlock(store)
        if socket.write(e) != 0:             // may block with the part in use
            return
```
After:
```text
function send_body(store, obj, socket):
    at = 0
    loop:
        lock(store)
        batch = parts_from(obj, at, 16)      // up to 16 parts, each one leased
        unlock(store)
        if len(batch) == 0:
            return
        failed = socket.write_many(batch) != 0
        return_leases(store, batch)          // together, and soon
        if failed:
            return
        at += len(batch)
// 4-5x for walking 64 parts, without the cost of the writes
// when parts are still missing, return "try again" and notify instead of blocking
```

## varnish-036 — Process large sets in bounded batches with a resumable bookmark

### Generic form
Before:
```text
function send_expired(list, room):
    out = []
    for e in list.items:
        if len(out) == room:
            return ERROR                 // the scratch space is too small for this one
        append(out, e)
    send(out)
    return OK
```
After:
```text
function send_expired(list, room):       // room >= 1
    mark = none
    while true:
        out = []
        lock(list.lock)
        e = first_of(list)
        if mark != none:
            e = next_of(list, mark)
            drop_reference(mark)
        while e != none and len(out) < room:
            append(out, e)
            mark = e
            e = next_of(list, e)
        if len(out) > 0:
            add_reference(mark)          // stays in the list until we come back
        unlock(list.lock)
        if len(out) == 0:
            return OK
        send(out)                        // without the lock
// simulated under 800 random schedules with others that add and remove: every entry that stays is
// sent once, for any size of the scratch space; before, more than room entries were an error
// entries added behind the mark are included; a long list of removed ones cannot pile up, only one
// mark is held
```

## varnish-037 — Drain the backlog before re-checking expensive status

### Generic form
Before:
```text
function worker(queue):
    while is_healthy():                      // a clock read or a system call before every item
        x = take(queue)
        if x == none:
            wait(queue)
        else:
            run(x)
```
After:
```text
function worker(queue):
    while is_healthy():
        done = 0
        x = take(queue)
        while x != none and not interrupted():       // interrupted: one load of a flag
            run(x)
            done += 1
            x = none
            if done < 1000:                  // even an endless backlog lets the check run
                x = take(queue)
        if x != none:
            put_back(queue, x)               // interrupted: work is left, so do not sleep
        else if done == 0:
            wait(queue)
// 19x for 64 tiny items when the check is one clock read (24 ns)
```

## varnish-038 — Split hot bookkeeping fields away from the bulky object

### Generic form
Before:
```text
function expired(objects, order, now):         // 512-byte objects, 8 bytes of each are needed
    n = 0
    for i in order:
        if objects[i].expires <= now: n += 1
    return n
```
After:
```text
function expired(handles, order, now):         // 16-byte handles {expires, object}, kept in one array
    n = 0
    for i in order:
        if handles[i].expires <= now: n += 1   // the object is touched only when it is really removed
    return n
// random order: 1.7-2.1x with 1,000 objects, 19-20x with 200,000
// each use of the object through its handle costs one more load
```

## varnish-041 — Keep phase-specific state out of long-lived structs

### Generic form
Before:
```text
function new_connection(id):             // 240 bytes, kept for as long as the client stays
    return {id: id, idle_since: 0, hash: zeros(24), fetch: zeros(16)}
function hash_request(c, text):
    for i in 0..24:
        c.hash[i] = 0
    hash_into(c.hash, text)
    return hash_end(c.hash)
```
After:
```text
function new_connection(id):             // 16 bytes
    return {id: id, idle_since: 0, fetch: none}    // fetch is made when a fetch starts
function hash_request(c, text):
    h = zeros(24)                        // lives on the stack, only during this phase
    hash_into(h, text)
    return hash_end(h)
// timed: hashing 3.9 to 6.2x faster, going through 100,000 connections 2.6 to 9.3x; with 100 of them
// 0.9 to 4.4x
// not for state that must survive a wait for more input
```

## varnish-043 — Pack booleans into bit-fields, and partition flag words by the lock that guards them

### Generic form
Before:
```text
function set_flag(o, name):                  // one byte or word per flag; two locks guard them
    o[name] = true
```
After:
```text
CACHED = 1                                   // o.cache_flags: only under the cache lock
DYING = 2
SENT = 1                                     // o.conn_flags: only under the connection lock
CLOSED = 2
function set_cache_flag(o, bit):             // reads and writes the whole word
    o.cache_flags = o.cache_flags | bit      // so a word must never have two locks
function set_conn_flag(o, bit):
    o.conn_flags = o.conn_flags | bit
function is_idle(o):                         // several flags in one test
    return (o.conn_flags & (SENT | CLOSED)) == 0
// 8 flags in 1 byte or 32 in a word instead of one each; several are tested at once
// a set needs a load as well, and is never atomic: that is why each lock has its own word
```

## varnish-044 — Keep a presence bitmap for optional attributes

### Generic form
Before:
```text
function has_attr(o, k):             // walks the attribute list stored with the body
    for a in o.body.attrs:
        if a.kind == k: return true
    return false
```
After:
```text
function set_attr(o, k, v):
    o.body.attrs.append({kind: k, value: v})
    o.present = o.present | (1 << k)           // kinds are 0..=31
function has_attr(o, k): return ((o.present >> k) & 1) != 0
// 5-14x; the body is not touched at all
// every path that adds or removes an attribute must update the bitmap
```

## varnish-046 — Store optional fields as small offsets into the owner's arena

### Generic form
Before:
```text
function new_session(arena):             // arena: the session's own block of memory
    return {arena: arena, client: none, remote: none, server: none}    // 8 bytes for each pointer
function set_address(s, name, address):
    s[name] = arena_add(s.arena, address)
function address_of(s, name):
    return s[name]
```
After:
```text
function new_session(arena):
    return {arena: arena, client: 0, remote: 0, server: 0}    // 2 bytes each, 0 means absent
function set_address(s, name, address):
    place = arena_place(s.arena, address)    // starts at 1
    if place > 65535:
        fail("the block of a session must stay below 64 KB")
    s[name] = place
function share_address(s, name, other):      // equal until something changes one of them
    s[name] = s[other]
function address_of(s, name):
    if s[name] == 0:
        return none
    return arena_at(s.arena, s[name])
// timed: an object with 24 optional fields shrinks from 192 to 52-99 bytes while at most half are set;
// one read is 1.1 to 1.6x faster with few fields set, 0.6 to 0.9x with many
// when all are set the places only add to the values: 147 bytes and slower
```

## varnish-047 — Serialize stored records into one flat blob and read fields straight from it

### Generic form
Before:
```text
// headers: a list of (name string, value string), 32 allocations for 16 headers
function load(obj): return deep_copy(obj.headers)
```
After:
```text
// one block: length, name, length, value, length, name, ...; lengths are 16 bits
function load(obj): return copy(obj.block)   // or just a view of it
function find(block, name):
    i = 0
    while i < len(block):
        n = load16(block, i); v = load16(block, i + 2 + n)
        value = i + 4 + n
        if block[i + 2..i + 2 + n] == name: return view(block, value, v)
        i = value + v
    return NONE
// 38-39x for a copy of 16 headers; finding one runs at 0.73x of the list
// replacing a value means building a new block; check the lengths when the block comes from a file
```

## varnish-048 — Encode rules as flat, persistable byte programs with embedded precompiled code

### Generic form
Before:
```text
function matches(rule, object):              // linked tests: {field, value, next}
    t = rule
    while t != none:
        if object[t.field] != t.value:
            return false
        t = t.next
    return true
```
After:
```text
function matches(program, at, object):       // [length, field, size, bytes.., field, size, bytes..]
    end = at + program[at]
    p = at + 1
    while p < end:
        size = program[p + 1]
        if not same(object[program[p]], program[p + 2..p + 2 + size]):
            return false
        p += 2 + size
    return true
// loading 200 stored rules: 27-46 us for the linked form, 0.1 us for one copy of the bytes
// matching itself ran at 0.94-0.98x
// compiled code inside the rule needs a version stamp of the library that made it
```

## varnish-049 — Store the length with constant strings

### Generic form
Before:
```text
copy(out, o, word, 0, measure(word))
o = o + measure(word)
copy(out, o, sep, 0, measure(sep))
o = o + measure(sep)
```
After:
```text
n = wordLen[id];  m = sepLen            # measured once at start-up
copy(out, o, word, 0, n)
o = o + n
copy(out, o, sep, 0, m)
o = o + m
```

## varnish-051 — Point at one shared immutable descriptor instead of copying per instance

### Generic form
Before:
```text
make_handle(registry, id):
    return handle{descriptor: copy(registry.descriptors[id])}    // copies every field

name_of(handle):
    return handle.descriptor.name
```
After:
```text
// precondition: descriptors outlive the handles and do not move
make_handle(registry, id):
    return handle{descriptor: address_of(registry.descriptors[id])}

name_of(handle):
    return handle.descriptor->name
```

## varnish-052 — Don't write statistics into read-mostly cached data

### Generic form
Before:
```text
function lookup(cache, key):
    obj = find(cache, key)
    if obj != none:
        atomic_add(obj.hits, 1)              // writes to a cache line that every thread reads
    return obj
```
After:
```text
// each thread has its own: pending = map(), lookups = 0
function lookup(cache, key, thread):
    obj = find(cache, key)
    if obj != none:                          // obj must stay alive until the flush
        put(thread.pending, obj, get_or(thread.pending, obj, 0) + 1)
        thread.lookups += 1
        if thread.lookups == 4096:
            flush_hits(thread)
    return obj
function flush_hits(thread):                 // also when a thread goes idle or ends
    for obj, n in thread.pending:
        atomic_add(obj.hits, n)
    clear(thread.pending)
    thread.lookups = 0
// 8 threads on 64 objects: 30x (154 ns -> 5 ns); one thread: 2-2.7x, with an array for pending
// the counts lag by up to 4,096 lookups per thread; without a use for them, drop them
```

## varnish-054 — Reserve the rest of the arena, write in place, commit the actual length

### Generic form
Before:
```text
function build(arena, parts):        // parts: byte strings of unknown total length
    n = 0
    for p in parts: n += len(p)      // a first pass only to learn the size
    if n > len(arena.data) - arena.at: return none
    at = arena.at
    arena.at += n
    for p in parts:
        copy(arena.data, at, p, 0, len(p))
        at += len(p)
    return at - n
```
After:
```text
function build(arena, parts):        // write straight into the free space, commit at the end
    at = arena.at
    for p in parts:
        if len(p) > len(arena.data) - at: return none        // nothing was committed
        copy(arena.data, at, p, 0, len(p))
        at += len(p)
    start = arena.at
    arena.at = at                    // exactly the bytes written
    return start
// 1.2x for short strings; more when the first pass is itself expensive (formatting)
// nothing else may allocate from the arena until the commit
```

## varnish-055 — Snapshot and roll back the arena around bounded scopes

### Generic form
Before:
```text
function attempt(parts):             // every temporary is allocated and freed on its own
    tmp = []
    for p in parts: tmp.append(allocate(len(p)))
    r = work(tmp)
    for t in tmp: free(t)
    return r
```
After:
```text
function attempt(arena, parts):      // assumes the arena has room for all parts
    mark = arena.at
    tmp = []
    for p in parts:
        tmp.append(arena.at)
        arena.at += len(p)
    r = work(tmp)
    arena.at = mark                  // frees everything at once, also on failure
    return r
// 53-60x for the allocation work of a scope with many small temporaries
// a result that points into the scope must be copied out before the rollback
```

## varnish-062 — Build in throwaway scratch, then copy once into exact-size long-lived storage

### Generic form
Before:
```text
function escape(s):
    out = []                                 // grows by doubling and keeps its slack
    for c in s:
        if c == '"': out.append('\\')
        out.append(c)
    return out                               // stored for a long time
```
After:
```text
scratch = []                                 // one per thread, keeps its capacity
function escape(s):
    scratch.clear()
    for c in s:
        if c == '"': scratch.append('\\')
        scratch.append(c)
    return copy_exact(scratch)               // one allocation of the final size
// 2.6-3.4x for 30 bytes, 1.3-1.7x for 1,000, 1.03x for 50,000; the result has no slack
// one huge input leaves a huge scratch buffer: release it above a limit
```

## varnish-064 — For unknown-length data, allocate in capped chunks and trim only when the slack is worth it

### Generic form
Before:
```text
function receive(source):
    body = []
    while (piece = source.next()) != END:
        body.extend(piece)                   // doubling copies all that has arrived
    return body
```
After:
```text
function receive(source):
    chunks = []; size = 4096
    while (piece = source.next()) != END:
        while len(piece) > 0:
            if chunks is empty or last(chunks) is full:
                chunks.append(new chunk with room for size)
                size = min(size * 2, 65536)
            n = min(len(piece), room left in last(chunks))
            last(chunks).extend(piece[0..n])
            piece = piece[n..len(piece)]
    if chunks is not empty and room left in last(chunks) > 1024: trim(last(chunks))
    return chunks
// 1.5-1.9x for 20,000 bytes, 1.1-2.5x for 1,000,000; the result is a list of chunks
// 0.57x for 500 bytes: the first chunk is too large and gets trimmed
```

## varnish-065 — Recycle objects through LIFO pools with a background guard and a per-thread spare

### Generic form
Before:
```text
function get(p):
    return allocate(p.size)
function put(p, o):
    free_memory(o)
```
After:
```text
function get(t, p):                      // t.spare: one object for this thread
    o = t.spare
    if o != none:
        t.spare = none
        return o
    lock(p.mutex)
    o = pop(p.list)                      // the last one that was put back; none if empty
    unlock(p.mutex)
    if o == none:
        o = allocate(p.size)
    return o
function put(t, p, o):
    if t.spare == none:
        t.spare = o
        return
    lock(p.mutex)
    append(p.list, o)
    unlock(p.mutex)
function guard(p):                       // a thread of its own, some times a second
    if try_lock(p.mutex):                // the others go first
        if len(p.list) > p.keep:
            give_back(pop_front(p.list))         // the one that was unused for longest
        unlock(p.mutex)
// simulated, 3,000 random schedules of 3 threads and the guard: no object used twice; 5.6
// allocations for about 22 uses
```

## varnish-068 — Small bounded scratch goes on the stack; large buffers do not

### Generic form
Before:
```text
function log_line(fields):
    buf = allocate(256)
    n = format_line(buf, fields)
    write_log(buf, n)
    free(buf)
```
After:
```text
function log_line(fields):
    buf = stack_bytes(256)                   // fixed and small: no call, already in cache
    n = format_line(buf, fields)
    write_log(buf, n)
// 4.5-8x for the buffer alone (26 ns -> 3-6 ns)
// only for sizes fixed at build time and small: every thread reserves the deepest stack
```

### curl ce945bd2f0 2004-06-30 · `lib/cookie.c` · `Curl_cookie_init`
Signal: a function declares a multi-kilobyte line buffer as a local stack array to read a file line by line.
Source: https://github.com/curl/curl/commit/ce945bd2f0 (curl)
Before:
```c
char line[MAX_COOKIE_LINE];          /* 5000 bytes on the stack */
/* ... */
if(fp) {
  char *lineptr;
  bool headerline;
  while(fgets(line, MAX_COOKIE_LINE, fp)) {
    if(checkprefix("Set-Cookie:", line)) {
      lineptr = &line[11];
      headerline = TRUE;
    }
    else {
      lineptr = line;
      headerline = FALSE;
    }
    while(*lineptr && isspace((int)*lineptr))
      lineptr++;
    Curl_cookie_add(data, c, headerline, lineptr, NULL, NULL);
  }
}
```
After:
```c
if(fp) {
  char *lineptr;
  bool headerline;
  char *line = (char *)malloc(MAX_COOKIE_LINE);
  if(line) {
    while(fgets(line, MAX_COOKIE_LINE, fp)) {
      if(checkprefix("Set-Cookie:", line)) {
        lineptr = &line[11];
        headerline = TRUE;
      }
      else {
        lineptr = line;
        headerline = FALSE;
      }
      while(*lineptr && isspace((int)*lineptr))
        lineptr++;
      Curl_cookie_add(data, c, headerline, lineptr, NULL, NULL);
    }
    free(line);
  }
}
```

## varnish-071 — Bucket free extents by size and coalesce neighbours

### Generic form
Before:
```text
function take_extent(store, pages):          // store.free: one list in address order
    for i in 0..len(store.free):
        if store.free[i].pages >= pages:
            return remove_at(store.free, i)
    return none
```
After:
```text
function add_extent(store, e):               // buckets[k]: extents of k pages, the last: LAST or more
    append(store.buckets[min(e.pages, LAST)], e)
function take_extent(store, pages):          // pages >= 1
    for k in min(pages, LAST)..=LAST:
        b = store.buckets[k]
        for i in reverse(0..len(b)):         // below LAST the first one always fits
            if b[i].pages >= pages:
                return remove_at(b, i)
    return none
// 127-138x when only the 1,990th extent of the list fits, 0.6-0.8x when one of the first does
// on free, join neighbours first and file the joined extent under its new size
```

## varnish-072 — Round arena and storage allocations to natural alignment

### Generic form
Before:
```text
function take(a, n):
    if a.end - a.at < n:
        return none
    p = a.at                             // after a text of 13 bytes the next record starts at 13
    a.at += n
    return p
```
After:
```text
function take(a, n):                     // a.at is always a multiple of 8, a.end too
    n = (n + 7) & ~7                     // check n against the largest size before, for overflow
    if a.end - a.at < n:
        return none
    p = a.at
    a.at += n
    return p
// counted, records between texts of 1 to 40 bytes: no 8-byte field crosses a cache line instead
// of 11%, 3.5 bytes lost for each text
```

## varnish-074 — Evict only when allocation fails, inside the allocator, under a per-operation budget

### Generic form
Before:
```text
function make_room(c, n):                // called before each allocation, with a guess
    while c.used + n > c.limit:
        delete_entry(c, c.tail)
```
After:
```text
function allocate_for(c, task, n):
    p = try_allocate(c.store, n)         // only the store knows whether it fits
    while p == none and task.budget > 0:
        task.budget -= 1                 // one request must not throw out half of the cache
        e = oldest_unused(c.store)       // of this store; one in use would free nothing now
        if e == none:
            break
        delete_entry(c, e)
        p = try_allocate(c.store, n)
    return p                             // none: the caller sends the answer without keeping it
// simulated: never more than 5 entries thrown out for one request, none of them in use, and 1% of
// the objects not kept
// the budget belongs to the whole request and not to a single allocation; evicted memory may be in
// pieces that are too small
```

## varnish-075 — Cache the decision not to cache

### Generic form
Before:
```text
function get(c, key):
    e = c.map[key]                       // these tests happen under the lock of the entry
    if e != none and e.busy:
        wait_for(e)                      // in line, although the answer will not serve them
        return get(c, key)
    if e != none:
        return e.value
    return fetch_and_keep(c, key)
```
After:
```text
function get(c, key):
    e = c.map[key]                       // these tests happen under the lock of the entry
    if e != none and e.private_until > now():
        return fetch(key)                // straight on, all at the same time
    if e != none and e.busy:
        wait_for(e)
        return get(c, key)
    if e != none and e.value != none:
        return e.value
    return fetch_and_keep(c, key)
function kept(c, key, r):                // called by fetch_and_keep with the answer
    if r.may_be_shared:
        c.map[key] = {value: r, busy: false, private_until: 0}
    else:
        c.map[key] = {value: none, busy: false, private_until: now() + MARK}    // a few bytes
// timed, 8 threads, a fetch takes 2 ms: 7.5x more answers, longest wait 5 instead of 390 to 610 ms
// the marker needs an end: afterwards the answer may be one that can be shared
```

## varnish-076 — Briefly cache failures so a queue of waiters drains at once

### Generic form
Before:
```text
function get(c, key):
    while true:
        e = c.map[key]
        if e != none and not e.busy:
            return e.value
        if e == none:
            c.map[key] = {busy: true}
            v = fetch(key)
            if v == none:
                remove_key(c.map, key)   // the next one in line waits for the timeout again
                return none
            c.map[key] = {busy: false, value: v}
            return v
        wait_for(e)
```
After:
```text
function get(c, key):
    while true:
        e = c.map[key]
        if e != none and not e.busy and e.until > now():
            return e.value               // none: known to have failed just now
        if e == none or not e.busy:
            c.map[key] = {busy: true}
            v = fetch(key)
            until = FOREVER
            if v == none:
                until = now() + 1000     // a second: it lets the line go and spares the origin
            c.map[key] = {busy: false, value: v, until: until}
            return v
        wait_for(e)
// timed, 8 threads at a failing origin that takes 2 ms to say so: 28 instead of 225 fetches,
// longest wait 2.6 instead of 380 to 520 ms
// keep it short, or the failure outlives its cause
```

## varnish-078 — Route short-lived and uncacheable objects to a separate cheap store

### Generic form
Before:
```text
function store_for(c, object):
    return c.main                        // answers for one client push out what many ask for
```
After:
```text
function store_for(c, object):
    if not object.may_be_shared or object.life < SHORT:
        return c.transient               // plain memory, given back at the end; watch its size
    return c.main
function allocate_body(c, object, n):
    p = allocate(store_for(c, object), n)
    if p == none and object.may_be_shared:
        object.life = min(object.life, SHORT)    // the main store is full: keep it for a moment
        p = allocate(c.transient, n)
    return p
// simulated, half of the answers for one client only: 10 instead of 451 misses per 1,000 for the
// shared ones
// the transient store has no eviction: count its bytes and refuse at a limit
```

## varnish-079 — Free single-consumer storage as soon as it has been delivered

### Generic form
Before:
```text
function deliver(client, body):
    for part in body.parts:
        send(client, part)
    release_all(body)                    // the whole body was in memory until the slow end
```
After:
```text
function deliver(client, body):
    if body.shared:                      // others read it, or will
        for part in body.parts:
            send(client, part)
        drop_reference(body)
        return
    while len(body.parts) > 0:
        send(client, body.parts[0])      // returns when the data is copied or really sent
        release(pop_front(body.parts))
// counted, a body of 100 parts to a slow client: 51 instead of 100 parts held on average
// a client that asks for the rest once more, or an error page that repeats the body, is impossible
// then
```

## varnish-080 — Expire superseded versions the moment a replacement lands

### Generic form
Before:
```text
function insert(c, key, object):
    c.map[key] = add_first(c.map[key], object)    // the old one stays until its time is over
```
After:
```text
function insert(c, key, object):         // called when the new object is complete
    old = object.replaces                // the one whose refresh brought this one, or none
    c.map[key] = add_first(c.map[key], object)
    if old != none and not old.dead:
        old.dead = true
        remove(c.map[key], old)          // no new readers
        drop_reference(old)              // the memory is free when the last reader is done
// simulated, objects refreshed after 50 and kept for 500 steps: 20 instead of 136 in memory on
// average
// not before the new object is complete and can be used, or an interrupted fetch leaves nothing
```

## varnish-081 — Skip cache bookkeeping for objects that can never use it

### Generic form
Before:
```text
function finish_fetch(c, o):
    lock(c.lock)
    add_to_order(c, o)
    add_to_expiry(c, o)
    register_rules(c, o)
    wake_waiters(o)
    unlock(c.lock)
```
After:
```text
function finish_fetch(c, o):
    if o.private:                        // one client, never found by a lookup
        return                           // nobody waits, nothing to expire or to evict
    lock(c.lock)
    add_to_order(c, o)
    add_to_expiry(c, o)
    register_rules(c, o)
    wake_waiters(o)
    unlock(c.lock)
function release(c, o):                  // must take the same decision
    if not o.private:
        lock(c.lock)
        remove_from_order(c, o)
        remove_from_expiry(c, o)
        unlock(c.lock)
    free_object(o)
// counted, 60% private: 421 instead of 1,000 times the shared lock is taken when objects are
// finished
// the flag must not change during the life of the object, or it stays in a list for ever
```

## varnish-082 — Compute derived values once and keep them on the owning object

### Generic form
Before:
```text
function handle(req):
    if req.method == "GET" or req.method == "HEAD": lookup(req)
    if req.method == "GET" or req.method == "HEAD" or req.method == "OPTIONS": skip_body(req)
```
After:
```text
// GET = 1, HEAD = 2, POST = 4, OPTIONS = 8; 0 for anything else
function set_method(req, text):              // the only place that writes the method
    req.method = text
    req.method_bit = bit_of(text)
function handle(req):
    if (req.method_bit & (GET | HEAD)) != 0: lookup(req)
    if (req.method_bit & (GET | HEAD | OPTIONS)) != 0: skip_body(req)
// 0.6-0.8x for 1 to 8 tests per request: comparing 3 to 7 bytes costs less than classifying them
// it pays for values that are slow to derive: long names, parsed numbers, digests
```

## varnish-083 — Pre-serialize each cached variant's match key, and build the request's key once per lookup

### Generic form
Before:
```text
function find_variant(variants, request):    // each variant lists (header name, value)
    for v in variants:
        if every (name, value) of v.headers has request.header(name) == value: return v
    return none
```
After:
```text
function key_of(names, source):
    k = []
    for n in names:
        x = source.header(n)
        if x is present: k.append(byte(len(x))); k.append(x)         // values up to 254 bytes
        else: k.append(byte(255))
    return k
function find_variant(variants, request):    // v.key was built when v was stored; all use the same names
    if len(variants) == 0: return none
    k = key_of(variants[0].names, request)
    for v in variants:
        if v.key == k: return v
    return none
// match found in the last of 8 variants: 2.8x; a tie (0.97-1.0x) with one variant
```

## varnish-084 — Cache a direct pointer and validate it with a generation number

### Generic form
Before:
```text
function value_of(table, slots, h):          // h = {id}
    return slots[table.get(h.id)].value
```
After:
```text
function value_of(table, slots, h):          // h = {id, slot, generation}
    if slots[h.slot].generation != h.generation:
        h.slot = table.get(h.id)             // the owner may be gone: handle "absent" here
        h.generation = slots[h.slot].generation
    return slots[h.slot].value
// 4,096 slots: 4.5x when the slots are not reused, 1.1x when half of the handles are stale
// every reuse of a slot must raise its generation, and slot memory must stay readable
```

## varnish-085 — Back the cache with a large mmap'd file and steer the kernel's paging

### Generic form
Before:
```text
function read_value(page_no, offset, length):
    frame = pool.find(page_no)
    if frame is none:
        frame = pool.evict_one()
        read_file(file, page_no * PAGE, frame.bytes, PAGE)
        pool.bind(page_no, frame)
    result = allocate(length)
    copy(result, frame.bytes + offset, length)
    return result
```
After:
```text
// once, at open:
base = map_file(file, READ_ONLY, SHARED)

// The view stays valid only while the caller's snapshot is open.
// Before returned a private copy; after returns a view of the same bytes.
function read_value(page_no, offset, length):
    return view(base + page_no * PAGE + offset, length)
```

## varnish-087 — Keep each object in one store, and spread objects across stores without a central lock

### Generic form
Before:
```text
function store_for(all, size):
    lock(all.mutex)                      // each allocation asks for the emptiest one
    s = emptiest(all.stores)
    unlock(all.mutex)
    return s
```
After:
```text
function new_object(all, o, size):
    k = fetch_add(all.next, 1)           // no lock; the order need not be exact
    n = len(all.stores)
    for i in 0..n:                       // the turn does not look at free space, so try them all
        s = all.stores[(k + i) % n]
        o.head = allocate_in(s, size)
        if o.head != none:
            o.store = s
            return true
    return false
function add_part(o, size):
    return allocate_in(o.store, size)    // next to the rest: one device to read from
// counted, 4 stores, one of them full: the objects go to the others (100, 75, 0, 125), without a
// lock
```

## varnish-089 — Compile the policy language to native code instead of interpreting it

### Generic form
Before:
```text
function evaluate(e, r):                 // walks the tree of the rule for each request
    if e.op == "and":
        return evaluate(e.a, r) and evaluate(e.b, r)
    if e.op == "or":
        return evaluate(e.a, r) or evaluate(e.b, r)
    if e.op == "is":
        return r[e.field] == e.value
    return r[e.field] < e.value
```
After:
```text
function source(e):                      // text of a function; names and values are quoted
    if e.op == "and" or e.op == "or":
        return "(" + source(e.a) + WORD[e.op] + source(e.b) + ")"
    return "(r[" + quote(e.field) + "]" + WORD[e.op] + quote(e.value) + ")"
function load_rule(e):                   // once; keep the old rule in use until this is ready
    return compile("r", "return " + source(e))
// timed in JavaScript, rules with up to 64 conditions: 7.0x faster for each request; compiling
// one takes about 5 us, so not for rules that run once
```

## varnish-090 — Do at compile time everything that does not depend on the request

### Generic form
Before:
```text
function handle(rules, r):
    for rule in rules:
        if lower(rule.host) == lower(r.host) and contains(rule.kinds, r.kind):
            return parse_size(rule.limit)        // the same answer for each request
    return DEFAULT
```
After:
```text
function prepare(rules):                 // when the configuration is loaded
    t = {}
    for rule in rules:
        for kind in rule.kinds:
            k = lower(rule.host) + "/" + kind
            if t[k] == none:             // the first rule wins, as before
                t[k] = parse_size(rule.limit)
    return t
function handle(t, r):
    v = t[lower(r.host) + "/" + r.kind]
    if v == none:
        return DEFAULT
    return v
// timed in JavaScript, 20 rules: 4x faster for each request
```

## varnish-091 — Generate only the code a program actually needs, and convert types at the point of use

### Generic form
Before:
```text
function count_hits(rules, rows, log):
    n = 0
    for r in rows:
        hit = matches(rules, r)
        text = "row " + number_text(r.id) + " gives " + number_text(hit)    // made for every row
        if log != none:
            write(log, text)
        n += hit
    return n
```
After:
```text
function count_hits(rules, rows, log):
    n = 0
    for r in rows:
        hit = matches(rules, r)
        if log != none:                  // text is made only where it is used
            write(log, "row " + number_text(r.id) + " gives " + number_text(hit))
        n += hit
    return n
// timed in JavaScript with logging off: 4.3 instead of 34 ns for each row
// leaving the test out of the generated code as well gained nothing more
```

## varnish-092 — Budget the compiler's own time: data tables for huge inputs, no optimization for run-once code

### Generic form
Before:
```text
function make_matcher(rules):            // rules: sorted numbers
    code = nested_tests(rules)           // one test in the source for every rule
    return compile(code)                 // the compiler's time grows with each of them
```
After:
```text
function find_rule(rules, x):
    a, b = 0, length(rules)
    while a < b:
        m = (a + b) >> 1
        if rules[m] < x:
            a = m + 1
        else:
            b = m
    if a < length(rules) and rules[a] == x:
        return a
    return -1
function make_matcher(rules):
    if length(rules) <= 50:              // few rules, used often: code is worth its time
        return compile(nested_tests(rules))
    return make_search(find_rule, rules)    // data and one small function
// timed in JavaScript: ready after 1 to 15 us instead of 0.13 to 17 ms for 100 to 10,000 rules
// one look-up took 6 to 22 instead of 4.5 to 12 ns up to 1,000 rules, but was 5x faster with 10,000
```

## varnish-093 — Compile regular expressions once, natively, and only for the answer you need

### Generic form
Before:
```text
function is_static(path):
    return match(make_regex(PATTERN), path) != none      // compiles, and collects groups
```
After:
```text
function load_config(c):
    c.static = make_regex(PATTERN_WITHOUT_GROUPS)        // an error in it shows up here
function is_static(c, path):
    return test(c.static, path)          // yes or no
// timed in JavaScript, which already remembers compiled patterns: 3.7x faster; more where each
// call really compiles
```

## varnish-094 — Don't run printf machinery when nothing needs formatting

### Generic form
Before:
```text
function log(out, format, args):
    format_into(out, format, args)   // walks the format even if nothing needs converting
```
After:
```text
function log(out, format, args):
    if format == "%s": out.extend(args[0])
    else if not contains(format, "%"): out.extend(format)
    else: format_into(out, format, args)
// 2-2.9x with short literal texts
// a format known at compile time should call the plain append directly
```

## varnish-095 — Format and convert numbers and dates with integer arithmetic and tables

### Generic form
Before:
```text
function append_time(out, us):       // microseconds since the epoch, unsigned 64-bit
    append_formatted(out, "%.6f", us / 1000000.0)
```
After:
```text
// PAIR = "000102...9899"
function append_time(out, us):
    append_number(out, us div 1000000)         // integer to digits, no format string
    f = us mod 1000000
    out.append(46)                   // '.'
    for part in [f div 10000, (f div 100) mod 100, f mod 100]:
        out.extend(PAIR[2 * part .. 2 * part + 2])
// 5.4-6.1x; integer formatting with "%u.%06u" gave 1.9-2.1x
// also exact beyond 2^53, where a 64-bit float is not
```

## varnish-096 — Turn strings and enums into small integers, bits or pointers, then dispatch by table

### Generic form
Before:
```text
function cacheable(method):          // compares text on every test
    return method == "GET" or method == "HEAD" or method == "DELETE"
```
After:
```text
GET = 1;  HEAD = 2;  POST = 4;  DELETE = 8;  OTHER_METHOD = 16
function classify(method):           // once, when the request is parsed or changed
    if method == "GET": return GET
    if method == "HEAD": return HEAD
    if method == "POST": return POST
    if method == "DELETE": return DELETE
    return OTHER_METHOD
function cacheable(bit):
    return (bit & (GET | HEAD | DELETE)) != 0
// 3-19x per test, not counting the one classification
```

## varnish-098 — Make time cheap: one numeric representation, few clock reads, the fastest clock source

### Generic form
Before:
```text
function count_expired(deadlines, now):      // entries and now are {sec, nsec}
    n = 0
    for d in deadlines:
        s = now.sec - d.sec
        ns = now.nsec - d.nsec
        if ns < 0:
            ns += 1000000000
            s -= 1
        if s > 5 or (s == 5 and ns > 0): n += 1
    return n
```
After:
```text
function count_expired(deadlines, now):      // one 64-bit count of nanoseconds each
    n = 0
    for d in deadlines:
        if now - d > 5000000000: n += 1
    return n
// 2.5-3.6x for comparing 1,000 deadlines, and half the memory
// use an integer: a double at today's epoch resolves only about 0.2 microseconds
```

## varnish-100 — Make expensive checking switchable; keep only cheap asserts always on

### Generic form
Before:
```text
for i in 0..count:
    assert(index_is_valid(item[i]))         # active in every build with assertions
    process(item[i])
assert(whole_structure_is_consistent())
```
After:
```text
# build option VALIDATE: off by default, on in a test configuration
for i in 0..count:
    validate(index_is_valid(item[i]))       # compiled only with VALIDATE
    process(item[i])
if VALIDATE: check_whole_structure()
assert(count <= capacity)                   # cheap, stays in assertion builds
```

## varnish-103 — Split one hot lock into many: stripes, shards and per-purpose locks

### Generic form
Before:
```text
function increment(table, key):
    lock(table.mutex)                        // every key waits for every other key
    put(table.items, key, get_or(table.items, key, 0) + 1)
    unlock(table.mutex)
```
After:
```text
// table.stripes: 64 of {mutex, items}, each on cache lines of its own
function increment(table, key):
    s = table.stripes[hash(key) & 63]
    lock(s.mutex)
    put(s.items, key, get_or(s.items, key, 0) + 1)
    unlock(s.mutex)
function total(table):                       // whole-table work visits the stripes in order
    n = 0
    for s in table.stripes:
        lock(s.mutex)
        n += len(s.items)
        unlock(s.mutex)
    return n                                 // not a snapshot: other stripes may have changed
// 8 threads: 12-14x (1.6 us -> 0.12 us); one thread: 1.0-1.06x
// one hot key still queues on one stripe; use other hash bits than the map inside does
```

## varnish-108 — Accept approximate answers to stay off the lock: trylock-or-skip, rate-limited updates

### Generic form
Before:
```text
on hit(e):
    unlink(e); push_front(list, e)       // four pointer writes per hit
on evict():
    return pop_back(list)
```
After:
```text
on hit(e):
    if now - e.last_move > WINDOW and try_lock(list):
        e.last_move = now
        unlink(e); push_front(list, e)
        unlock(list)
on evict():
    return pop_back(list)
// the gain is avoided lock traffic; single-threaded it is no faster
```

## varnish-109 — Lease from the global, serve locally: per-thread cached references and ID blocks

### Generic form
Before:
```text
function next_id():
    return global_id.fetch_add(1, relaxed)
```
After:
```text
thread_local id = 0, end = 0
function next_id():
    if id == end:
        id = global_id.fetch_add(1024, relaxed)
        end = id + 1024
    id += 1
    return id - 1
// 7x on 1 thread, 46-67x on 4, 145-164x on 12
// unique, but not in order of time across threads; a thread that ends leaves a gap
```

## varnish-111 — Thread pool: reuse the hottest idle thread, grow from observed demand, back off at the limit

### Generic form
Before:
```text
idle = queue
sleep():  idle.pushBack(me); block()
submit(): w = idle.popFront(); wake(w)     # coldest thread
```
After:
```text
idle = stack
sleep():  idle.push(me); block()
submit(): w = idle.pop(); wake(w)          # warmest thread
# which worker runs a task differs, the results do not
```

## varnish-112 — Priority classes with reserved threads, so dependent work cannot deadlock the pool

### Generic form
Before:
```text
function take_task(pool):                    // an idle worker; pool.queues[0] is urgent
    for q in pool.queues:
        if len(q) > 0:
            return pop_front(q)              // may take the last thread for a new request
    return none
```
After:
```text
function take_task(pool):                    // pool.idle: idle threads, this one included
    for p in 0..len(pool.queues):            // class p leaves p * pool.reserve threads idle
        if pool.idle <= p * pool.reserve:
            return none                      // kept for work that running tasks wait for
        if len(pool.queues[p]) > 0:
            pool.idle -= 1                   // add 1 again when the task ends
            return pop_front(pool.queues[p])
    return none                              // take the urgent class for all that others wait for
// simulated, 4 threads, 8 tasks that each need a fetch: deadlock -> all 8 done
// the reserve stands idle in quiet times
```

## varnish-113 — Shed new work early, protect cheap in-flight work, and cap thread-monopolizing tasks

### Generic form
Before:
```text
function on_request(pool, r):
    append(pool.queue, r)                    // under overload, every request times out
```
After:
```text
function on_request(pool, r):                // max_queue: from the configured thread maximum
    if r.is_new and len(pool.queue) >= pool.max_queue:
        pool.dropped += 1                    // count it, or the overload stays unseen
        refuse(r)                            // cheap: no thread, no queue
        return false
    if r.is_new:
        append(pool.queue, r)
    else:
        push_front(pool.queue, r)            // work that is under way ends first
    return true
// simulated at twice the capacity: 67 of 1,000 served requests in time -> all 1,000
// no gain below the limit; too low a max_queue refuses bursts that would have been served
```

## varnish-114 — Hand work straight to a parked thread, or run it yourself; chain tasks without stack growth

### Generic form
Before:
```text
function submit(pool, task):
    lock(pool.mutex)
    append(pool.queue, task)                 // a node, and any thread that looks may take it
    signal(pool.changed)
    unlock(pool.mutex)
```
After:
```text
function submit(pool, task):                 // returns false if the caller ran it itself
    lock(pool.mutex)
    w = none
    if len(pool.idle) > 0:
        w = pop(pool.idle)                   // the last one to go idle: its caches are warm
    unlock(pool.mutex)
    if w == none:
        run_chain(task)                      // not on a thread that accepts connections
        return false
    w.task = task                            // copied into the worker: no allocation
    sem_post(w.sem)
    return true
function run_chain(task):                    // a task returns the next one, or none
    while task != none:
        task = task.run()                    // no recursion, however long the chain gets
function worker(pool, w):
    loop:
        lock(pool.mutex)
        append(pool.idle, w)
        unlock(pool.mutex)
        sem_wait(w.sem)                      // a post before this line is not lost
        if w.task == none:
            return                           // the stop signal
        run_chain(w.task)
        w.task = none
// not timed: it saves a node per task, and the wakeups that find nothing; the wake itself remains
// when no worker is idle, the caller is busy until its own task ends
```

## varnish-115 — Keep serial threads thin: push every movable step to the parallel workers

### Generic form
Before:
```text
for item in items:               // order dependent
  records[item] = parse(stream)
  masks[item]   = build_masks(records[item])
parallel for item in items:
  render(records[item], masks[item])
```
After:
```text
for item in items:
  records[item] = parse(stream)
parallel for item in items:
  masks[item] = build_masks(records[item])
  render(records[item], masks[item])
```

## varnish-117 — Reference counts instead of global tracking lists, with cheap add-ref and an opt-out for immortal objects

### Generic form
Before:
```text
function acquire(world, obj):
    lock(world.mutex)                        // one lock for all objects
    put(world.active, obj, get_or(world.active, obj, 0) + 1)
    unlock(world.mutex)
function release(world, obj):
    lock(world.mutex)
    n = get(world.active, obj) - 1
    put(world.active, obj, n)
    if n == 0:
        remove(world.active, obj)
    unlock(world.mutex)
    if n == 0:
        destroy(obj)
```
After:
```text
function acquire(obj):                       // the caller already holds a reference
    if not obj.immortal:
        atomic_add(obj.refs, 1)
function release(obj):
    if obj.immortal:                         // lives as long as the program
        return
    if atomic_add(obj.refs, -1) == 1:        // returns the old value: this was the last one
        destroy(obj)
// 17-22x with 8 threads on 64 objects (1.2 us -> 0.07 us), 6-7x with one
// a new object starts with refs = 1; to find one in a table, the table must hold a reference
// thousands of threads on one object still fight for its counter
```

## varnish-118 — Read shared structures without the lock: optimistic reads, pinned boundaries, deferred reclamation

### Generic form
Before:
```text
function find(t, key):
    lock(t.lock)
    o = t.search(key)
    if o != none:
        o.users += 1
    unlock(t.lock)
    return o
```
After:
```text
function find(t, key):                   // o.users: 1 for the tree itself, 0 when it is on its way out
    o = t.search(key)                    // without the lock: nodes are filled before they are linked, and freed late
    if o != none and add_unless_zero(o, "users"):        // atomic
        return o
    lock(t.lock)                         // not there, or the tree is changing: look again
    o = t.search(key)
    if o != none and not add_unless_zero(o, "users"):
        o = none
    unlock(t.lock)
    return o
function release(t, o):
    if fetch_add(o, "users", -1) == 1:   // the old value: this was the last user
        lock(t.lock)
        t.unlink(o)
        append(t.cooling, {node: o, since: now()})
        unlock(t.lock)
function sweep(t):                       // called now and then with the lock held
    while length(t.cooling) > 0 and now() - t.cooling[0].since > LONGEST_SEARCH:
        t.cooling.shift().node.free()
// counted for 10,000 lookups of which 1 % find nothing: 100 instead of 10,000 times the lock
// a time is only safe if no search can take longer: otherwise count the readers in epochs
```

## varnish-119 — Measure lock contention cheaply before optimizing it

### Generic form
Before:
```text
function lock_counted(m):
    start = clock()
    lock(m)
    m.waited += clock() - start          // two readings of the clock for every use
```
After:
```text
function lock_counted(m):
    if try_lock(m):                      // free nearly always: nothing else to do
        return
    m.busy += 1                          // atomic, in the line of this lock
    start = clock()
    lock(m)
    m.waited += clock() - start
// timed with 1 thread: 8 to 11x faster than timing every use, 0.64 to 0.77x of a lock without any count
// with 4 threads 0.67 to 1.76x of the plain lock: trying first can change who waits
```

## varnish-123 — A background pre-evaluator keeps lazily checked work short, and bounds it when it falls behind

### Generic form
Before:
```text
function lookup(c, key):                 // c.rules: "remove all that ..."; o.tested: how many of them o has passed
    o = get(c.items, key)
    if o == none:
        return none
    for i in o.tested..length(c.rules):  // an object that nobody asks for keeps all newer rules alive
        if c.rules[i].hits(o):
            remove(c.items, key)
            return none
    o.tested = length(c.rules)
    return o
```
After:
```text
function passes(c, o):                   // each rule holds the objects that were last tested when it was the newest
    for i in o.rule + 1 - c.first..length(c.rules):
        if c.rules[i].hits(o):
            return false
    return true
function move(c, o, ok):                 // c.first: the number of c.rules[0], which hits nothing at the start
    remove(c.rules[o.rule - c.first].objects, o)
    if ok:
        o.rule = c.first + length(c.rules) - 1
        add(c.rules[length(c.rules) - 1].objects, o)
    else:
        remove(c.items, o.key)
function lookup(c, key):
    o = get(c.items, key)
    if o == none:
        return none
    move(c, o, passes(c, o))
    return get(c.items, key)
function sweep(c, budget):               // a background thread, some objects at a time
    while length(c.rules) > 1 and (budget > 0 or length(c.rules[0].objects) == 0):
        if length(c.rules[0].objects) == 0:
            c.rules.shift()              // all objects have passed it
            c.first += 1
            continue
        o = first_of(c.rules[0].objects)
        move(c, o, length(c.rules) <= LIMIT and passes(c, o))    // too far behind: removed without a test
        budget -= 1
// simulated for 1,000 objects, a new rule every 50 lookups and 100 objects swept in between: 3 instead of 18 rules tested for each lookup, 8 instead of 205 at most; 8 instead of 400 rules kept
// rules that look at the request can only be tested in lookup; past the limit good objects are lost
```

## varnish-126 — Run periodic jobs from one deadline heap on the shared pool, not one thread each

### Generic form
Before:
```text
function start_probes(list):
    for p in list:
        start_thread(probe_loop, p)      // a thread for each of 1,000 servers, mostly asleep
```
After:
```text
function scheduler(s):                   // a single thread; s.heap: jobs by p.due
    lock(s.mutex)
    while not s.stopped:
        p = first(s.heap)                // none if it is empty
        if p == none:
            wait(s.wake, s.mutex)
        else if p.due > now():
            wait_until(s.wake, s.mutex, p.due)
        else:
            pop_first(s.heap)
            p.running = true
            unlock(s.mutex)              // handing over may take time
            submit(s.pool, run_job, s, p)
            lock(s.mutex)
    unlock(s.mutex)
function run_job(s, p):                  // on a thread of the pool
    do_work(p)
    lock(s.mutex)
    p.running = false
    if not p.removed:
        p.due = now() + p.period         // only now, so a job never overlaps itself
        insert(s.heap, p)
    unlock(s.mutex)
    signal(s.wake)                       // it may be the earliest one
function add_job(s, p, delay):           // delay: spread over the period
    lock(s.mutex)
    p.due = now() + delay
    insert(s.heap, p)
    unlock(s.mutex)
    signal(s.wake)
// simulated, 1,200 random schedules with 2 pool threads: every job runs on time and never twice at
// once; 1,000 probes need one waiting thread and the pool instead of 1,000 threads
// if the pool is full, jobs start late: keep a few threads for urgent ones
```

## varnish-127 — One central, jittered timer instead of many synchronized ones

### Generic form
Before:
```text
function start_timers(parts):
    for p in parts:
        start_timer(p, PERIOD)           // all at the same moment, for ever
```
After:
```text
function poke_loop(parts):
    i = 0
    repeat:
        if stopping():
            return
        sleep(PERIOD / len(parts))       // so each part has its turn once per period
        p = parts[i % len(parts)]
        i += 1
        if p.next_due <= now():          // kept by the part: its earliest deadline
            wake(p)
// simulated, 20 parts with a period of 60: 1 instead of 20 of them wake up in the same moment, and
// only those with something due; at most one period late
```

## varnish-128 — Quiesce idle generations: stop their background work and hide, rather than destroy, their state

### Generic form
Before:
```text
function activate(all, next):
    for c in all:
        c.active = c == next             // the old ones go on asking their servers every second
```
After:
```text
function activate(all, next, now):
    for c in all:
        if c == next:
            c.active = true
            c.idle_since = none
            if c.cold:
                c.cold = false
                c.start_checks()         // its picture of the servers is old until the first answers
                c.show_counters()
        else if c.active:
            c.active = false
            c.idle_since = now
function on_timer(all, now):
    for c in all:
        if not c.active and not c.cold and now - c.idle_since > 600:
            c.cold = true                // ready to come back, but quiet
            c.stop_checks()
            c.hide_counters()
// counted for 20 old configurations with 10 servers each: 10 instead of 210 checks a second
```

## varnish-130 — Keep the readiness loop thin: it only watches fds, workers do the I/O

### Generic form
Before:
```text
function event_loop(loop):
    for c in loop.wait():
        parse_and_answer(c)              // one slow client or a long parse stops the others
```
After:
```text
function event_loop(loop, pool):
    for c in loop.wait():
        loop.remove(c)                   // no second event while somebody works on it
        pool.run(serve, loop, c)
function serve(loop, c):
    repeat:
        parse_and_answer(c)
        if not c.has_more_within(1):     // milliseconds: the next request often follows at once
            break
    if c.open:
        loop.add(c)
// simulated for one request of 100 ms beside 10 of 1 ms and 4 workers: those 10 wait 4 instead of 110 ms at most
// for very short requests the change of thread costs more than the request
```

## varnish-131 — Keep a connection on its worker while more input is likely

### Generic form
Before:
```text
function serve(poller, c):
    r = read_request(c)
    handle(c, r)
    park(poller, c)                      // back to the event loop after every request
```
After:
```text
function serve(poller, c):
    loop:
        r = read_request(c)              // from c.buf first; none: not complete, or closed
        if r == none:
            break
        handle(c, r)
        if len(c.buf) == 0 and not wait_readable(c.fd, LINGER_MS):
            break                        // nothing came: do not hold the thread any longer
    if not c.closed:
        park(poller, c)                  // keeps what is in c.buf
// counted, 4 requests of which 3 come close together: parked 2 times instead of 4
// a thread is held for up to LINGER_MS per connection: not if threads are scarce
```

## varnish-132 — Use the native readiness mechanism directly, with one-shot arming

### Generic form
Before:
```text
function on_open(p, socket):
    p.poller.add(socket)
function on_event(p, socket):
    p.poller.remove(socket)              // or the next bytes give the same connection to a second worker
    p.work.push(socket)
function on_done(p, socket):             // the worker has answered
    p.poller.add(socket)
```
After:
```text
function on_open(p, socket):
    p.poller.add(socket, "once")
function on_event(p, socket):            // the system has switched the socket off by itself
    p.work.push(socket)
function on_done(p, socket):
    p.poller.arm(socket, "once")         // bytes that came in the meantime are reported at once
// counted: 1 instead of 2 system calls for each request, and no moment in which two workers can have it
// a loop that handles the events in its own thread needs neither: leave the socket registered
```

## varnish-135 — Set per-connection socket options only when they were not inherited

### Generic form
Before:
```text
function on_accept(l, fd):
    for o in l.options:
        set_option(fd, o.name, o.value)  // 4-6 system calls per connection
```
After:
```text
function on_accept(l, fd):               // l.checked starts at -1
    if l.checked != l.version:           // version: goes up when a setting is changed
        l.missing = []
        for o in l.options:              // which ones came along from the listener?
            if get_option(fd, o.name) != o.value:
                append(l.missing, o)
        l.checked = l.version
    for o in l.missing:
        set_option(fd, o.name, o.value)
// counted, 1 of 3 options is not inherited: 1.9x fewer system calls
// test it for each listener: systems differ in what they pass on
```

## varnish-137 — Make closing a socket never block a worker

### Generic form
Before:
```text
function drop(c):
    c.socket.close()                     // may wait for data that nobody will take, with the thread
```
After:
```text
function drop(c, reason):
    if reason == "timeout" or reason == "error":
        c.socket.set_linger(true, 0)     // throws away what has not been sent, sends a reset
    c.socket.set_blocking(false)         // else the wait belongs to this thread
    c.socket.close()
function stop_from_outside(c):           // another part still waits for this socket
    c.socket.shut_down("write")          // it will see the end and close by itself
// simulated for 100 clients that are gone, 2 seconds for each: 0 instead of 200 seconds of waiting
```

## varnish-138 — Pace and shed at the front door under overload

### Generic form
Before:
```text
function accept_loop(l):
    while not l.stopped:
        fd = accept(l.fd)
        if fd == NO_ROOM:
            continue                     // out of descriptors: spins at 100%
        start_session(fd)
```
After:
```text
function accept_loop(l):
    pause = 0                            // in ms
    while not l.stopped:
        fd = accept(l.fd)
        if fd == NO_ROOM:
            pause = min(pause + 10, 500)
            l.failed += 1                // count it, so that somebody notices
            sleep_ms(pause)
            continue
        pause = floor(pause / 2)         // recover step by step
        if pause > 0:
            sleep_ms(pause)
        start_session(fd)
// simulated, 1.5 s without descriptors: 150,000 failed calls -> 17
// 13% fewer sessions in that run: it is still slow for a moment after the shortage
```

## varnish-142 — Bound descriptor-closing loops by the real highest fd, or close them in one call

### Generic form
Before:
```text
function close_inherited():
    for fd in 3..max_descriptors():      // may be a million, nearly all of them not open
        close(fd)
```
After:
```text
function close_inherited():
    if close_range(3, LAST) == OK:       // one call, where the system has it
        return
    open = copy_of(open_descriptors())   // first the whole list, then close: from the system
    for fd in open:
        if fd >= 3:
            close(fd)                    // the listing itself may be in the list: harmless
// a limit of 1M descriptors: a million calls -> 1, or one per open descriptor
```

## varnish-144 — Coalesce identical misses: one fetch, many parked waiters

### Generic form
Before:
```text
function fetch(cache, key, on_value):
    v = get(cache.items, key)
    if v != none:
        on_value(v)
        return
    ask_origin(key, on_value)                // 500 requests in the same second: 500 fetches
```
After:
```text
function fetch(cache, key, on_value):        // cache.busy: a map, key -> waiting callbacks
    v = get(cache.items, key)
    if v != none:
        on_value(v)
        return
    w = get(cache.busy, key)
    if w != none:
        append(w, on_value)                  // no thread is held while it waits
        return
    put(cache.busy, key, [on_value])
    ask_origin(key)
function on_origin(cache, key, v, ok):       // also called on an error or a timeout
    w = get(cache.busy, key)
    remove(cache.busy, key)
    if ok:
        put(cache.items, key, v)
    for f in w:
        f(v)                                 // private answers must not be shared like this
// counted, 20 requests for 2 keys: 2 fetches instead of 20
// without the call after an error, the waiting ones wait for ever
```

## varnish-145 — Release parked waiters in a paced, targeted way

### Generic form
Before:
```text
function on_ready(e):
    for w in e.waiting:
        wake(w)                          // 1,000 threads want the same lock now
    clear(e.waiting)
```
After:
```text
function on_ready(e):                    // and at every other end of the fetch, errors too
    release_some(e)
function release_some(e):                // under the lock of e
    for i in 0..2:
        if len(e.waiting) > 0:
            wake(pop_front(e.waiting))
function after_wake(e, w):               // each of them, whatever became of its request
    use_entry(e, w)
    release_some(e)                      // 2, 4, 8, ... at a time
// simulated, 1,000 waiting, 8 cores: at most 498 ready at once instead of 1,000
// the last one is woken later; a wake-up that forgets release_some leaves the rest asleep
```

## varnish-146 — Stream to clients while the origin fetch is still running

### Generic form
Before:
```text
function deliver(o, client):
    wait_until_complete(o)
    for b in o.blocks:
        write(client, b)
```
After:
```text
function fetch(o, source):               // a task of its own; o.blocks: only grows
    repeat:
        b = read_block(source)           // "": the end, none: an error
        lock(o.mutex)
        if b == none or b == "":
            o.state = "done"
            if b == none:
                o.state = "failed"
            broadcast(o.more)
            unlock(o.mutex)
            return
        append(o.blocks, b)
        broadcast(o.more)
        unlock(o.mutex)
function deliver(o, client):             // any number of them
    i = 0                                // goes on here, not from the first block again
    repeat:
        lock(o.mutex)
        while i == len(o.blocks) and o.state == "open":
            wait(o.more, o.mutex)
        if i == len(o.blocks):
            ok = o.state == "done"
            unlock(o.mutex)
            return ok                    // false: break off, the head is already sent
        b = o.blocks[i]
        unlock(o.mutex)
        write(client, b)                 // blocks must not move or go while somebody reads
        i += 1
// simulated, 2,500 random schedules with 3 readers: all get every block in order, and an error
// reaches each of them; the first byte leaves after the first block instead of the last
```

## varnish-149 — Key connection pools by endpoint, not by configuration object

### Generic form
Before:
```text
function pool_of(config):
    if config.pool == none:              // the same server in two configurations: two pools
        config.pool = new_pool(config.address)
    return config.pool
```
After:
```text
function pool_of(pools, config):
    if config.pool != none:
        return config.pool
    key = join([config.address, config.port, config.tls_name, config.timeouts])
    p = pools[key]
    if p == none:
        p = {key: key, users: 0, idle: []}
        pools[key] = p
    p.users += 1
    config.pool = p
    return p
function drop_config(pools, config):
    p = config.pool
    if p == none:
        return
    config.pool = none
    p.users -= 1
    if p.users == 0:
        close_all(p.idle)
        remove_key(pools, p.key)
// counted, 4 definitions of 3 different servers: 3 pools instead of 4; a new configuration starts
// with warm connections
```

## varnish-150 — Queue briefly for scarce upstream slots and back off from failing ones

### Generic form
Before:
```text
function get_slot(b, r, now):
    if b.used == b.limit:
        fail(r)                          // the client tries again at once
        return
    b.used += 1
    start_on(b, r)
```
After:
```text
function get_slot(b, r, now):            // b.used and b.down_until start at 0
    if now < b.down_until or len(b.queue) == MAX_QUEUE:
        fail(r)
        return
    if b.used == b.limit:
        r.give_up = now + MAX_WAIT
        append(b.queue, r)
        return
    b.used += 1                          // before the slow connect, not after it
    start_on(b, r)
function on_done(b, connected, now):     // for every start_on, exactly once
    b.used -= 1
    if not connected:
        b.down_until = now + HOLD        // do not run into the same wall again
    while len(b.queue) > 0 and b.used < b.limit:
        r = pop_front(b.queue)
        if now < b.down_until or now >= r.give_up:
            fail(r)
        else:
            b.used += 1
            start_on(b, r)
// simulated with bursts and an outage of 300 ms: 38% more requests served
// time in the queue adds to the latency: keep MAX_WAIT short, and expire the queue by a timer too
```

## varnish-151 — Splice precompressed fragments instead of recompressing

### Generic form
Before:
```text
function send_page(out, parts):
    page = ""
    for p in parts:
        page = page + gunzip(p.gz)
    write(out, gzip(page))               // for each request
```
After:
```text
function store_part(text):               // once; sync: ends at a whole byte, not marked as last
    return {raw: deflate_blocks(text, sync), crc: crc32(text), n: len(text)}
function send_page(out, parts):
    write(out, GZIP_HEADER)
    crc = 0
    n = 0
    for p in parts:
        write(out, p.raw)                // as it is
        crc = combine_crc(crc, p.crc, p.n)          // from the sums and the length alone
        n += p.n
    write(out, EMPTY_LAST_BLOCK)         // bytes 3 and 0
    write(out, little_endian(crc), little_endian(n % (1 << 32)))
// timed, a page of 58 KB from 5 parts: 0.154 instead of 1.24 ms, 13.3 instead of 12.5 KB
// a part cannot refer to text of the part before it, so small parts are packed less well
```

## varnish-152 — Wrap plain bytes in "stored" deflate blocks to stay format-compliant for free

### Generic form
Before:
```text
function add_plain(out, bytes):              // out: a compressed stream in the making
    append_bytes(out, deflate(bytes))        // compresses 40 bytes, or text that is about to go
```
After:
```text
function add_plain(out, bytes):              // out must end at a byte boundary; not the last block
    p = 0
    while p < len(bytes):
        n = min(65535, len(bytes) - p)
        append(out, 0)                       // block header: stored, and not the last one
        append(out, n & 255)
        append(out, n >> 8)
        append(out, (65535 - n) & 255)       // the size again, inverted
        append(out, (65535 - n) >> 8)
        append_bytes(out, bytes[p..p + n])   // the checksum at the end still has to cover them
        p += n
// runs at the speed of a copy (0.01 ns per byte), 5 bytes more per 65,535
// no gain in size: only for small, random or already compressed pieces
```

## varnish-153 — Parse markup once at store time into a compact delivery program

### Generic form
Before:
```text
function deliver(c, body):
    i = 0
    while i < len(body):
        n = include_length(body, i)      // looks for markup in every body, for every client
        if n > 0:
            send_page(c, include_name(body, i))
            i += n
        else:
            send(c, view(body, i, i + 1))
            i += 1
```
After:
```text
function compile_body(body):             // once, when the body is stored
    steps = []
    from = 0
    i = 0
    while i < len(body):
        n = include_length(body, i)
        if n > 0:
            if i > from:
                append(steps, {page: none, from: from, to: i})
            append(steps, {page: include_name(body, i)})
            from = i + n
            i = from
        else:
            i += 1
    if len(steps) == 0:
        return none                      // no markup: send it as it is
    if len(body) > from:
        append(steps, {page: none, from: from, to: len(body)})
    return steps
function deliver(c, body, steps):
    if steps == none:
        send(c, body)
        return
    for s in steps:
        if s.page != none:
            send_page(c, s.page)
        else:
            send(c, view(body, s.from, s.to))
// 40 KB with 40 includes: 39-52x (24-31 us -> 0.6 us)
// costs one pass and a small list per stored body; not for bodies that are used once
```

## varnish-155 — In multiplexed protocols, wake only the stream that can proceed

### Generic form
Before:
```text
function wait_for_window(c, s):
    lock(c.mutex)
    while s.window <= 0 and not c.closed:
        wait(c.changed, c.mutex)         // one for the whole connection
    unlock(c.mutex)
function on_window(c, s, n):
    lock(c.mutex)
    s.window += n
    wake_all(c.changed)                  // 100 streams wake up, 99 go to sleep again
    unlock(c.mutex)
```
After:
```text
function wait_for_window(c, s):
    lock(c.mutex)
    while s.window <= 0 and not c.closed:
        wait(s.changed, c.mutex)         // its own; tested under the lock before it waits
    unlock(c.mutex)
function on_window(c, s, n):
    lock(c.mutex)
    s.window += n
    if s.window > 0:
        wake_one(s.changed)
    unlock(c.mutex)
function on_close(c):
    lock(c.mutex)
    c.closed = true
    for s in c.streams:                  // this one concerns them all
        wake_one(s.changed)
    unlock(c.mutex)
// simulated, 100 streams that wait: 50x fewer wake-ups
// window for the whole connection is a second reason to wait: give that a list of its own
```

## varnish-157 — Log binary records into a shared-memory ring read by other processes

### Generic form
Before:
```text
function log_event(log, tag, a, b):      // in the server
    write(log, name_of(tag) + " " + text(a) + " " + text(b) + "\n")
```
After:
```text
SIZE = 1024                              // records; memory that other programs can map
function log_event(ring, tag, a, b):     // one writer: no text, no call, never waits
    at = ring.head % SIZE
    ring.number[at] = -1                 // being written
    ring.data[at] = [tag, a, b]
    ring.number[at] = ring.head          // written last, with release order
    ring.head += 1
function read_events(ring, from, out):   // in a tool of its own; returns where to go on
    if ring.head - from > SIZE:
        append(out, "lost " + text(ring.head - SIZE - from) + "\n")
        from = ring.head - SIZE
    while from < ring.head:
        d = ring.data[from % SIZE]
        if ring.number[from % SIZE] != from:    // overwritten meanwhile
            return from                  // the next call counts it as lost
        append(out, name_of(d[0]) + " " + text(d[1]) + " " + text(d[2]) + "\n")
        from += 1
    return from
// timed for the server: 230 to 750x faster than a line written at once, 18 to 35x faster than the text
// made by hand in a buffer; with the work of the reader 8.5 to 29x
```

## varnish-158 — Lock only to reserve space; publish by writing the header last behind a barrier

### Generic form
Before:
```text
lock
p = write_pos;  write_pos += size
copy the record to p                     // copied while others wait
unlock
```
After:
```text
lock
p = write_pos;  write_pos += size        // only the reservation is locked
unlock
copy the payload to p + HEADER
store_release(header at p, tag)          // record becomes visible here
// readers load the header with acquire and stop at an empty one
// slightly slower for records of a few words
```

## varnish-160 — Cut log volume at the source

### Generic form
Before:
```text
function log_request(log, r):
    log.write("begin " + r.id)
    log.write("time " + to_text(r.time, 9))
    for h in r.headers:
        log.write("header " + h)
    log.write("end " + r.id)
```
After:
```text
HIDDEN = {"header": true}                // can be changed while it runs
function log_request(log, r):            // called only for real requests, not for connections without one
    write(log, "time", to_text(r.time, 6))       // nobody reads billionths of a second
    for h in r.headers:
        write(log, "header", h)
    write(log, "end", r.id)              // says all that "begin" says
function write(log, kind, text):
    if not HIDDEN[kind] and text != "":
        log.write(kind + " " + text)
// counted for requests with 20 headers: 2 instead of 23 records
// what is hidden is missing on the day of the accident: make it easy to show
```

## varnish-161 — Format straight into the log buffer's free space, and size the buffer to a transaction

### Generic form
Before:
```text
function log(v, fmt, args):
    t = format(fmt, args)                // into a temporary buffer
    if v.used + len(t) > SIZE:
        flush(v)
    copy_into(v.buffer, v.used, t)
    v.used += len(t)
```
After:
```text
function log(v, fmt, args):              // format_into returns the full length, even if it did not fit
    n = format_into(v.buffer, v.used, SIZE - v.used, fmt, args)
    if n > SIZE - v.used:
        flush(v)                         // sends 0..v.used and sets v.used to 0
        n = min(format_into(v.buffer, 0, SIZE, fmt, args), SIZE)         // a longer one is cut
    v.used += n
// counted, records of 10 to 90 bytes, SIZE 4,096: 0 bytes copied, 1.2% of the records formatted twice
```

## varnish-162 — Frame the log so readers can skip and seek

### Generic form
Before:
```text
function find_kind(log, kind):
    at = 0
    while at < len(log):                 // every reader looks at every record
        n = log[at].size
        if log[at].kind == kind:
            handle(log[at])
        at += 1
```
After:
```text
function write_batch(log, records, id):
    append(log, {kind: BATCH, id: id, count: len(records)})
    for r in records:
        append(log, r)
function find_kind(log, wanted_id, kind):
    at = 0
    while at < len(log):
        b = log[at]                      // always the head of a batch here
        if b.id == wanted_id:
            for k in at + 1..at + 1 + b.count:
                if log[k].kind == kind:
                    handle(log[k])
        at += 1 + b.count                // the rest of the batch is not looked at
// counted, batches of 40 records, 1 id in 100 wanted: 29x fewer records looked at
```

## varnish-163 — Terminate records at the producer so readers parse in place

### Generic form
Before:
```text
function put(ring, bytes):               // record: length, text
    append(ring, length(bytes))
    append_all(ring, bytes)
function matches(ring, at, find):        // find needs a text that ends with 0
    n = ring[at]
    copy = append_all(slice(ring, at + 1, at + 1 + n), [0])
    return find(copy, 0)
```
After:
```text
function put(ring, bytes):               // record: length, text, 0
    append(ring, length(bytes))
    append_all(ring, bytes)
    append(ring, 0)                      // the length does not count it
function matches(ring, at, find):
    return find(ring, at + 1)            // works on the record itself
// timed in a reader of a log: 1.4 to 1.9x faster than a copy of each record
// a text with a 0 inside ends early for such functions: use the length there
```

## varnish-166 — Maintain the segment index as an append-only log readers tail incrementally

### Generic form
Before:
```text
function publish_index(f, segments):     // at every new or removed segment
    write_file(f, format_all(segments))
function read_index(f):
    return parse_all(read_file(f))
```
After:
```text
function add(f, s):
    append(f.lines, {op: ADD, name: s})
    f.live += 1
function drop(f, s):
    append(f.lines, {op: DROP, name: s})
    f.live -= 1
    if len(f.lines) > 2 * f.live + 16:
        rewrite(f)                       // a new file with the live ones only, under a new number
function refresh(r, f):                  // r.at and r.known: what this reader has seen
    if r.number != f.number:
        r.number = f.number
        r.at = 0
        clear(r.known)
    for k in r.at..len(f.lines):
        if f.lines[k].op == ADD:
            r.known[f.lines[k].name] = true
        else:
            remove(r.known, f.lines[k].name)
    r.at = len(f.lines)
// counted, 1,000 segments, 5,000 changes, a reader after each: 560x fewer lines read, 560x fewer
// written
```

## varnish-168 — Instrument decision points with counters, not log lines

### Generic form
Before:
```text
function with_lock(m, work):
    write_log("waiting for the lock")    // on every way through
    lock(m)
    work()
    unlock(m)
```
After:
```text
function with_lock(m, work):
    if not try_lock(m):
        fetch_add(m.contended, 1)        // before waiting, so that a long wait shows at once
        lock(m)
    work()
    unlock(m)
// simulated, 4 threads: 1 addition in 49% of the calls and nothing in the others
// no fair order: who comes with try_lock can overtake those that wait
```

## varnish-172 — Keep the consumer's hot loop free of redundant work

### Generic form
Before:
```text
function drain(log, wanted, counts):
    n = 0
    while n < length(log.records):
        if state(log) == "gone":         // asked for every record
            return n
        r = copy_of(log.records[n])
        parts = split(r, " ")
        if parts[0] == wanted:
            add_to(counts, parts[1], 1)
        n += 1
    return n
```
After:
```text
function drain(log, wanted, counts):
    if state(log) == "gone":             // asked once for all that is there now
        return 0
    n, end = 0, length(log.records)
    while n < end:
        r = log.records[n]               // borrowed: valid until the writer comes round again
        n += 1
        if not starts_with(r, wanted + " "):
            continue
        add_to(counts, copy_of(part(r, 1)), 1)    // the real thing copies only for a new key
    return n
// timed: 8.9 to 10.9x faster, 1.4 to 1.9x of it because records are not copied
```
