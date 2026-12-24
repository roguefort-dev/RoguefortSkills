# Before/after examples for envoy cards (105 cards)

Each `## <card id>` section holds one or more examples. A "Generic form" example is language-neutral pseudocode of the technique; the others are real changes, cut down to the lines that show the technique and distilled from the cited commits, not verbatim. Fetch one card's examples with:
awk '/^## envoy-NNN /{p=1;print;next} /^## /{p=0} p' envoy.md

## envoy-001 — Prefer contiguous and open-addressed containers to node-based ones

### Generic form
Before:
```text
function new_table():
    return {bucket: filled(1024, none)}
function put_item(t, key, x):
    e = t.bucket[key & 1023]
    while e != none:
        if e.key == key:
            e.x = x
            return
        e = e.next                       // a cache miss for each node
    t.bucket[key & 1023] = {key: key, x: x, next: t.bucket[key & 1023]}
function find_item(t, key):
    e = t.bucket[key & 1023]
    while e != none and e.key != key:
        e = e.next
    if e == none:
        return none
    return e.x
```
After:
```text
function new_table():                    // keys are not negative; -1 marks a free place
    return {key: filled(16, -1), x: filled(16, none), used: 0}
function place_for(t, key):
    i = u32(mul32(key, 2654435769)) & (length(t.key) - 1)
    while t.key[i] != -1 and t.key[i] != key:
        i = (i + 1) & (length(t.key) - 1)
    return i
function put_item(t, key, x):
    i = place_for(t, key)
    if t.key[i] == -1:
        t.used += 1
    t.key[i], t.x[i] = key, x
    if t.used * 4 > length(t.key) * 3:   // so a search always meets a free place
        old = {key: t.key, x: t.x}
        t.key, t.x = filled(length(old.key) * 2, -1), filled(length(old.key) * 2, none)
        for k in 0..length(old.key):
            if old.key[k] != -1:
                j = place_for(t, old.key[k])
                t.key[j], t.x[j] = old.key[k], old.x[k]
function find_item(t, key):
    return t.x[place_for(t, key)]
// timed: 2 to 4.6x faster than a map of nodes at 4 to 500,000 entries
// growing moves every entry, so nobody may keep a pointer to one
```

## envoy-004 — Give well-known keys fixed integer slots; keep a map only for the rest

### Generic form
Before:
```text
function read_all(map, names):
    s = 0
    for n in names: s += map.get(n)          // hashes the name every time
    return s
```
After:
```text
slot_of = {host: 0, length: 1, type: 2}      // fixed at startup, before any table exists
function read_all(slots, wanted):            // wanted holds slot numbers taken from slot_of once
    s = 0
    for k in wanted: s += slots[k]
    return s
// 39-41x for reads of 12 known names; 54x for creating a table, setting and reading 3 keys
// still 9.6x when every new table clears 256 slots; other names stay in a map
```

## envoy-005 — Recognize keys from a fixed vocabulary with a precompiled decision structure

### Generic form
Before:
```text
for i in 0..K:
    if s == key[i]: return i
return none
```
After:
```text
switch len(s):
    case 4: switch s[0]:
        case "h": return HOST if s == "host" else none
        case "d": return DATE if s == "date" else none
    case 12: return CONTENT_TYPE if s == "content-type" else none
    ...                            // one case per length, generated
    default: return none
```

## envoy-006 — Use a linear-time automaton regex engine, never a backtracking one, on configured or untrusted patterns

### Generic form
Before:
```text
function matches(p, i, s, j):                // p: items {char, optional}
    if i == len(p): return j == len(s)
    if j < len(s) and s[j] == p[i].char:
        if matches(p, i + 1, s, j + 1): return true
    return p[i].optional and matches(p, i + 1, s, j)     // tries again: exponential in the worst case
```
After:
```text
function matches(p, s):                      // len(p) < 32 here, else use several words
    states = with_skips(p, 1)                // bit i: the first i items may be done
    for c in s:
        next = 0
        for i in 0..len(p):
            if ((states >> i) & 1) == 1 and p[i].char == c: next |= 1 << (i + 1)
        states = with_skips(p, next)
    return ((states >> len(p)) & 1) == 1
function with_skips(p, states):
    for i in 0..len(p):
        if ((states >> i) & 1) == 1 and p[i].optional: states |= 1 << (i + 1)
    return states
// 16 optional items before 16 fixed ones: 3,500x; 4 before 4: 3x; the work is len(p) * len(s) at most
// 0.13x for a plain word of 30 letters, so compare literals directly. No back-references possible
```

## envoy-011 — Compact in one pass instead of erasing inside the loop

### Generic form
Before:
```text
function f(a):
    i = 0
    while i < length(a):
        if dead(a[i]): a.pop(i)            // shifts the whole tail each time
        else: i += 1
    return a
```
After:
```text
function f(a):                         // keeps the order
    w = 0
    while w < length(a) and not dead(a[w]): w += 1     // nothing to move yet
    for i in w+1..length(a):
        if not dead(a[i]): a[w] = a[i];  w += 1
    a[w:] = []                             // truncate once
    return a
// no gain if nothing is removed; 1.2x at 1% of 1000, 20x at 50% of 1000
```

## envoy-012 — Promote a small linear collection to a hash index lazily, above a size threshold

### Generic form
Before:
```text
function find(c, name):              // compares names one by one
    for i in 0..len(c.items):
        if c.items[i].name == name: return c.items[i].value
    return none
```
After:
```text
LIMIT = 16
function find(c, name):              // c.index starts as none; names are unique
    if c.index == none:
        if len(c.items) <= LIMIT:
            for i in 0..len(c.items):
                if c.items[i].name == name: return c.items[i].value
            return none
        c.index = map()              // built by the first lookup past the limit
        for i in 0..len(c.items): c.index.put(c.items[i].name, i)
    if not c.index.has(name): return none
    return c.items[c.index.get(name)].value
function add(c, item):
    c.items.append(item)
    if c.index != none: c.index.put(item.name, len(c.items) - 1)
// 1.0-1.2x at 16 entries, 4x at 64, 25-27x at 512
// an index at 4 or 8 entries loses (0.3-0.6x), hence the limit; removals must also fix the index
```

## envoy-013 — Prefix lookups: from per-byte tries to path-compressed radix trees in a flat arena

### Generic form
Before:
```text
function longest(root, s):           // value of the longest stored key that is a prefix of s
    e = root;  best = e.value
    for c in s:                            // one node, one cache miss per byte
        if c not in e.child: break
        e = e.child[c]                     // node with a table of 256 pointers
        if e.value is not none: best = e.value
    return best
```
After:
```text
function longest(t, s):                // t.node, t.edge, t.child: three flat arrays, integer links
    best = none;  i = 0;  n = 0
    while n is not none:
        e = t.node[n]                      // e.at, e.len: this node's text inside t.edge
        if s[i : i+e.len] != t.edge[e.at : e.at+e.len]: break
        i += e.len
        if e.value is not none: best = e.value
        if i == length(s): break
        k = code(s[i]) - e.low             // children only for the range low to low+count-1
        if k < 0 or k >= e.count: break
        n = t.child[e.first + k];  i += 1
    return best
// build once from the sorted keys; an insert would have to split nodes
// 3-5x over a node per byte and about 200x smaller, with path-like keys
```

## envoy-015 — Use a fast, seeded, deterministic non-cryptographic hash

### Generic form
Before:
```text
function bucket_of(text, buckets):
    return default_hash(text) % buckets    // strong and slow, and different in each process
```
After:
```text
PRIME = 2654435769
function bucket_of(text, buckets, seed):    // the same seed gives the same place on every machine
    h = seed ^ length(text)
    for i in 0..length(text) step 4:
        w = 0
        for k in i..min(i + 4, length(text)):
            w = w | (text[k] << (8 * (k - i)))    // one load of 4 bytes, except at the end
        h = mul32(h ^ w, PRIME)
        h = h ^ (h >>> 15)
    return u32(h) % buckets
// timed with 8 bytes a step: 4.5 to 5.9x faster than the standard hash for texts of 4 to 1,000 bytes
// a seed does not make it safe: for keys that an attacker may choose keep the strong hash
```

## envoy-016 — Answer point queries directly; don't materialize a collection to test or find one item

### Generic form
Before:
```text
function has(map, key):
    for k in map.keys():                     // builds a list of all keys
        if k == key: return true
    return false
```
After:
```text
function has(map, key):
    return map.has(key)                      // one probe
// 26-32x for a map of 256 keys, 4x for 4 keys
```

## envoy-017 — Don't sort unless the consumer needs order; sort group keys, not every entry

### Generic form
Before:
```text
function render(entries):            // {name, value}; sorts all entries, comparing long names each time
    out = []
    for e in sort_by_name(entries): out.append(e)        // stable sort
    return out
```
After:
```text
function render(entries):
    group = map()                    // name -> its entries, in arrival order
    for e in entries:
        if not group.has(e.name): group.put(e.name, [])
        group.get(e.name).append(e)
    out = []
    for name in group.keys_sorted():           // only the distinct names are sorted
        for e in group.get(name): out.append(e)
    return out
// 20,000 entries with string names: 1.5x with 50 names, 1.15-1.2x with 2,000
// loses with integer keys (0.2-0.4x); not sorting at all, where allowed, saves over 100x
```

## envoy-019 — Use index-based (pointer-free) hash tables for shared or relocatable memory

### Generic form
Before:
```text
function find(t, key):                   // t lies in memory that several processes share
    for i in 0..t.capacity:              // pointers would be wrong in the other process
        if t.cells[i].used and t.cells[i].key == key:
            return i
    return none
```
After:
```text
function find(t, key):                   // t.slots: a prime near the capacity; NIL: capacity
    i = t.slots[hash(key) % len(t.slots)]
    while i != NIL:                      // numbers of cells instead of pointers
        if t.cells[i].key == key:
            return i
        i = t.cells[i].next
    return none
function insert(t, key):                 // the caller holds the lock and did not find key
    i = t.free
    if i == NIL:
        return none                      // full: it cannot grow
    t.free = t.cells[i].next
    k = hash(key) % len(t.slots)
    t.cells[i].key = key
    t.cells[i].next = t.slots[k]
    t.slots[k] = i
    return i
// counted, 1,000 entries: 1.2 cells looked at instead of 501
// check numbers from another process against the capacity before using them
```

## envoy-020 — Shrink rule sets: express pairs as one matcher and deduplicate identical rule trees

### Generic form
Before:
```text
function route(rules, request):
    for r in rules:
        if evaluate(r.condition, request): return r.target           // equal conditions evaluated again
    return null
```
After:
```text
// at load time: equal conditions share one number, r.id; conditions[id] holds the tree
function route(rules, request):
    known = array(len(conditions), null)     // results for this request only
    for r in rules:
        ok = known[r.id]
        if ok == null:
            ok = evaluate(conditions[r.id], request)
            known[r.id] = ok
        if ok: return r.target
    return null
// 5.2-5.5x when 100 rules share 5 conditions, 0.85x when all 100 differ: then leave the result table out
// only for conditions without side effects that do not depend on the rule
```

## envoy-021 — Bucket consumers by log2 size class for cheap approximate top-k

### Generic form
Before:
```text
function largest(size, k):           // the k biggest accounts
    order = [i for i in 0..length(size)]
    sort(order, key = lambda i: -size[i])      // whole table per query
    return order[:k]
```
After:
```text
function resize(s, i, bytes):          // s.bucket[c]: accounts of size class c
    old = bit_width(s.size[i] >> 4);  new = bit_width(bytes >> 4)
    s.size[i] = bytes
    if new != old:                         // most updates stay in their class
        s.bucket[old].remove(i);  s.bucket[new].add(i)
function largest(s, k):
    out = []
    for c in length(s.bucket)-1 down to 0:
        for i in s.bucket[c]:
            if length(out) == k: return out
            out.append(i)
    return out
// approximate: sizes within one bucket differ by up to 2x (16 units in the lowest)
// every update pays; with 100 accounts and a query per 4000 updates it lost (0.6x)
```

## envoy-024 — Materialize per-thread replicas only for entities that see traffic

### Generic form
Before:
```text
function on_config(workers, c):
    for w in workers:
        put(w.clusters, c.name, build_cluster(c))        // 32 heavy copies, most of them never used
function find_cluster(w, name):
    return get(w.clusters, name)
```
After:
```text
function on_config(workers, c):          // w.config: name -> small shared description
    for w in workers:
        run_on(w, apply_config, c)       // on the worker's own thread: no lock
function apply_config(w, c):
    put(w.config, c.name, c)
    if has(w.clusters, c.name):          // only those that exist have to follow
        put(w.clusters, c.name, build_cluster(c))
function find_cluster(w, name):
    if has(w.clusters, name):
        return get(w.clusters, name)
    if not has(w.config, name):
        return none
    x = build_cluster(get(w.config, name))
    put(w.clusters, name, x)
    return x
// counted, 10,000 clusters, 32 workers, traffic for 200 clusters: 50x fewer copies
// the first request on each worker pays for it: build the important ones ahead
```

## envoy-028 — Avoid redundant validation and transformation

### Generic form
Before:
```text
function canonical(s):
    out = array(len(s))                      // always allocates
    for i in 0..len(s):
        out[i] = to_lower(s[i])
    return out
```
After:
```text
function canonical(s):
    found = 0
    for i in 0..len(s):                      // no early exit, so the scan can use vector instructions
        found = found | is_upper(s[i])       // is_upper returns 0 or 1
    if found == 0:
        return s                             // the caller gets its own string back
    out = array(len(s))
    for i in 0..len(s):
        out[i] = to_lower(s[i])
    return out
// 2.6x or more for canonical input of 22 to 400 bytes; 0.95x when a letter has to change
// a scan that stops at the first capital ran at 0.2x for 400 canonical bytes
```

## envoy-029 — Draw randomness or hashes only when the outcome depends on them

### Generic form
Before:
```text
function sampled(rng, percent):
    return rng.next() % 100 < percent
```
After:
```text
function sampled(rng, percent):
    if percent == 0: return false
    if percent >= 100: return true
    return rng.next() % 100 < percent
// 4-8x at 0% or 100% with a three-shift generator, more with a costlier one
// loses a little (0.9-0.95x) in between; the generator now advances only when drawn from
```

## envoy-031 — Coalesce cross-thread posts: one scheduled publish per batch, only when something changed

### Generic form
Before:
```text
function on_change(worker, item):
    post(worker, make_task(apply, item))     // one task and one wake-up per change
```
After:
```text
pending = []                                 // guarded by pending_lock
function on_change(worker, item):
    lock(pending_lock)
    append(pending, item)
    first = len(pending) == 1
    unlock(pending_lock)
    if first:                                // empty before: nobody has scheduled the task yet
        post(worker, apply_pending)
function apply_pending():
    lock(pending_lock)
    items = pending
    pending = []
    unlock(pending_lock)
    for x in items:
        apply(x)
// 8-12x for 50 changes in one pass, wake-ups not included
```

## envoy-033 — Update aggregates at coarse points, not on every mutation or event

### Generic form
Before:
```text
function on_event(events, value):
    append(events, value)                 // a record per event, folded when somebody looks
```
After:
```text
function on_event(agg, value):            // agg starts as count 0, total 0, low infinity, high -infinity
    agg.count += 1; agg.total += value
    agg.low = min(agg.low, value)
    agg.high = max(agg.high, value)
// growth of the list and the later fold included: 3.6-4.0x for 100 events, 1.5-1.9x for 10,000
// constant memory; single events are gone, so offer a detailed mode for debugging
```

## envoy-034 — Expire many entries with one timer armed for the oldest

### Generic form
Before:
```text
function touch(e, now):
    cancel_timer(e.timer)
    e.timer = start_timer(now + TTL, e)   // an ordered-tree update for each access
```
After:
```text
function touch(list, e, now):             // list in order of access, newest last
    if list.empty(): start_timer(now + TTL)   // no timer runs while the list is empty
    e.used = now
    list.move_to_end(e)
function on_timer(list, now):             // the only timer
    while not list.empty() and list.first().used + TTL <= now: list.remove_first()
    if not list.empty(): start_timer(list.first().used + TTL)
// 1,000 accesses: 5.5x for 16 entries, 12x for 1,024
// a scan of 16 entries at each tick is 6x faster still; needs the same TTL for all entries
```

## envoy-036 — Keep rarely-set sub-objects out of line and share one immutable default

### Generic form
Before:
```text
struct Task: function; context; deadline; onExpire callback
```
After:
```text
struct Task: function; context; extra: pointer or null
struct Extra: deadline; onExpire callback      # only when used
```

## envoy-037 — Encode absence in the representation you already have

### Generic form
Before:
```text
fn move_out(slot) {              // {present, pointer}: two words with padding
  if slot.present {
    result = {present: true, pointer: slot.pointer}
    slot.present = false
    return result
  }
  return {present: false, pointer: 0}
}
fn is_set(slot) {
  return slot.present
}
```
After:
```text
fn move_out(slot) {              // {pointer}: 0 means absent, no valid object is at 0
  result = {pointer: slot.pointer}
  slot.pointer = 0               // unconditional: harmless if it was already 0
  return result
}
fn is_set(slot) {
  return slot.pointer != 0
}
```

## envoy-038 — Pack many mostly-unset optional scalars into a sparse struct with presence bits

### Generic form
Before:
```text
function get(o, i): return o.value[i]          // none when unset; one slot for each of 64 options
```
After:
```text
function get(o, i):                  // o.vals holds only the values that are set, in option order
    if ((o.mask >> i) & 1) == 0: return none
    return o.vals[popcount(o.mask & ((1 << i) - 1))]
// 5% of the options set: random reads 1.7-1.8x with 300,000 objects, 0.9-1.25x when all fit in cache
// loses when most options are set: reads 0.36-0.76x, building 0.45-0.99x
```

## envoy-039 — Keep only the fields you read, not the whole parsed source

### Generic form
Before:
```text
function new_route(config):
    return {config: copy_of_all(config)}    // text, headers and notes for two numbers
function timeout_of(route):
    return route.config.timeout * route.config.weight
```
After:
```text
function new_route(config):              // only what is read later
    return {timeout: config.timeout, weight: config.weight}
function timeout_of(route):
    return route.timeout * route.weight
// timed: made 290 to 380x faster, read 1.0 to 2x faster; 12 instead of about 760 bytes for each object
// if someone needs the source now and then (a dump of the settings), keep it once, not in each object
```

## envoy-040 — Use a variant of small, type-specific classes instead of one class with fields for every kind

### Generic form
Before:
```text
function new_matcher(config):                // 200 bytes, whatever the kind
    return {kind: config.kind, port: config.port, addr: config.addr, mask: config.mask,
        name: config.name, regex: config.regex}
function matches(m, req):
    if m.kind == PORT:
        return req.port == m.port
    if m.kind == PREFIX:
        return (req.addr & m.mask) == (m.addr & m.mask)
    return req.name == m.name
```
After:
```text
function new_matcher(config):                // a tag plus the largest variant: 24 bytes
    if config.kind == PORT:
        return {kind: PORT, port: config.port}
    if config.kind == PREFIX:
        return {kind: PREFIX, addr: config.addr & config.mask, mask: config.mask}
    return {kind: NAME, name: config.name}   // a pointer; a regex would hide behind one too
function matches(m, req):
    if m.kind == PORT:
        return req.port == m.port
    if m.kind == PREFIX:
        return (req.addr & m.mask) == m.addr
    return req.name == m.name
// 3.4-6.7x for walking 200,000 matchers, 0.9-1.0x for 200, which fit in the cache either way
```

## envoy-042 — One owner, many references: never copy a parent's data into each child

### Generic form
Before:
```text
function new_host(cluster, address):
    return {address: address, name: copy_of(cluster.name), limits: copy_of(cluster.limits)}
function limit_of(host, k):
    return host.limits[k]
```
After:
```text
function new_host(cluster, address):     // the cluster must live as long as its last host: count its
    cluster.users += 1                   // users, or remove the hosts first
    return {address: address, cluster: cluster}
function limit_of(host, k):
    return host.cluster.limits[k]
// timed: made 75 to 80x faster, 16 instead of about 760 bytes; reading 0.9 to 1.4x of before: one more
// pointer to follow
// differs on purpose: a change of the cluster is seen by all of its hosts
```

## envoy-043 — Store elements by value and flatten class hierarchies

### Generic form
Before:
```text
function total_area(shapes):         // array of pointers to separately allocated objects
    s = 0
    for p in shapes: s += p.area()   // pointer load, table load, indirect call
    return s
```
After:
```text
function total_area(shapes):         // array of {kind, w, h} stored by value
    s = 0
    for r in shapes:
        a = r.w * r.h
        if r.kind == 1: a = a >> 1   // triangle
        s += a
    return s
// 5-13x for 100 to 1 million shapes of 24 bytes
// loses when elements are large and moved: sorting 256-byte records by value ran 3-4x slower than sorting pointers
```

## envoy-044 — Embed bookkeeping in the object: intrusive links, intrusive refcounts, one block per object

### Generic form
Before:
```text
create(size):
  data   = allocate_aligned(64, size)
  header = allocate(size_of(Header))  // second allocation
  header.count = 1; header.data = data
  return header
```
After:
```text
create(size):
  base   = allocate_aligned(64, 64 + size)
  header = base                       // size_of(Header) <= 64
  header.count = 1
  return base + 64                    // still 64-byte aligned
header_of(data): return data - 64
```

## envoy-045 — A compact tagged string: inline, borrowed or heap in one fixed-size layout

### Generic form
Before:
```text
function make(bytes):
    return {data: copy_to_heap(bytes), size: len(bytes)}
function bytes_of(s):
    return view(s.data, s.size)
```
After:
```text
function make(bytes, is_static = false):     // 24 bytes: a mode, a size, then a pointer or 22 bytes
    if is_static:
        return {mode: BORROWED, data: bytes, size: len(bytes)}
    if len(bytes) <= 22:
        return {mode: INLINE, chars: copy(bytes), size: len(bytes)}
    return {mode: HEAP, data: copy_to_heap(bytes), size: len(bytes)}
function bytes_of(s):
    if s.mode == INLINE:
        return view(s.chars, s.size)         // valid only until s itself moves
    return view(s.data, s.size)
function destroy(s):
    if s.mode == HEAP:
        free(s.data)
// 3.8x for making a string of 10 bytes (23 ns -> 6 ns); every access has one more branch
```

## envoy-046 — Dictionary-encode repetitive hierarchical names as variable-length token IDs

### Generic form
Before:
```text
function make_name(parts):                   // "cluster.upstream.http.retry" per metric
    return join(parts, ".")
function same_name(a, b):
    return a == b
function name_text(name):
    return name
```
After:
```text
ids = {}                                     // token -> id, shared by all names
tokens = []                                  // id -> token
function make_name(parts):                   // parts must not contain the separator
    out = []
    for t in parts:
        if not has(ids, t):
            ids[t] = len(tokens)
            append(tokens, t)
        v = ids[t]
        while v >= 128:
            append(out, 128 | (v & 127))     // variable length: one byte for the first 128 tokens
            v = v >> 7
        append(out, v)
    return out
function same_name(a, b):
    return same(a, b)
// 9.5x fewer bytes for 5,000 names of 5 tokens out of 200; hashing a name 1.7-2x faster
// plain equality ran at 0.24x: strings of different length are told apart without reading them
// turning a name back into text needs the table, often under a lock
```

## envoy-047 — Pick a bit-packed index representation when a cost model says it is smaller

### Generic form
Before:
```text
function build(picks, hosts):            // picks: for each slot the number of a host
    t = []
    for p in picks:
        append(t, hosts[p])              // a pointer of 8 bytes for each slot
    return t
function choose(t, slot):
    return t[slot]
```
After:
```text
function build(picks, hosts):
    bits = max(1, 32 - leading_zeros(length(hosts) - 1))
    words = zeros(floor((length(picks) * bits + 31) / 32) + 1)    // a spare word: reads take two
    for i in 0..length(picks):
        at = i * bits
        w = at >> 5
        words[w] = words[w] | (picks[i] << (at & 31))
        if (at & 31) + bits > 32:
            words[w + 1] = words[w + 1] | (picks[i] >>> (32 - (at & 31)))
    return {bits: bits, words: words, hosts: hosts}
function choose(t, slot):                // at most 2^25 slots with 32-bit positions and 6 bits
    at = slot * t.bits
    w, sh = at >> 5, at & 31
    x = t.words[w] >>> sh
    if sh + t.bits > 32:
        x = x | (t.words[w + 1] << (32 - sh))
    return t.hosts[x & ((1 << t.bits) - 1)]
// counted: 10 bits instead of 64 for each slot with 1,000 hosts
// timed: 1.4 to 3x faster with 32M slots, but 0.5 to 0.7x while the plain table fits in the cache
```

## envoy-048 — Strip names and metadata from per-entity counters at high cardinality

### Generic form
Before:
```text
function add_host(s, host):
    for n in COUNTERS:
        s.counters[s.cluster + "." + host.address + "." + n] = {value: 0}    // for each host again
```
After:
```text
function add_host(s, host):
    host.counts = array(len(COUNTERS))   // bare numbers: host.counts[REQUESTS] += 1
function write_stats(s, out):                 // only when someone asks
    for host in s.hosts:
        for i in 0..len(COUNTERS):
            if host.counts[i] != 0:
                emit(out, s.cluster + "." + host.address + "." + COUNTERS[i], host.counts[i])
// counted, 100 hosts with 6 counters: 48 instead of 242 bytes for each host, without the entries
// of the table
// here counters that are still 0 are left out on purpose
```

## envoy-049 — Split a monolithic block by update pattern so cold groups can be absent

### Generic form
Before:
```text
function make_stats():
    return {config: array(20), traffic: array(400)}      // most clusters never see traffic
function on_request(s, i):
    s.traffic[i] += 1
function read_traffic(s, i):
    return s.traffic[i]
```
After:
```text
function make_stats():
    return {config: array(20), traffic: none}
function on_request(s, i):
    if load_acquire(s.traffic) == none:
        t = array(400)
        compare_exchange(s.traffic, none, t)             // another thread may win: free t then
    s.traffic[i] += 1
function read_traffic(s, i):                 // reports must not create the block
    if load_acquire(s.traffic) == none:
        return 0
    return s.traffic[i]
// 3.2 KB less for each cluster without traffic; one more load and test per request
// if resets must keep the counts, the new block has to take over the old one
```

## envoy-050 — Memoize into a sparse tagged map instead of a reserved field per possible value

### Generic form
Before:
```text
function make_info(cert):
    return {cert: cert, cached: array(KINDS)}        // one reserved field per value; 0 = not computed
function get(info, kind):
    if info.cached[kind] == 0:
        info.cached[kind] = compute(info.cert, kind)
    return info.cached[kind]
```
After:
```text
function make_info(cert):
    return {cert: cert, cached: []}
function get(info, kind):
    for e in info.cached:                    // holds what was asked for, usually 0 to 3 entries
        if e.kind == kind:
            return e.value
    v = compute(info.cert, kind)
    append(info.cached, {kind: kind, value: v})
    return v
// saves 650 of 690 bytes per object with 28 string fields; slower to use:
// 0.87x for create, one value and drop; 0.45x per read with 3 entries
```

## envoy-052 — Pin the smallest piece you need, not the whole snapshot

### Generic form
Before:
```text
function on_connect(store, conn, name):
    conn.snapshot = share(store.current)     // keeps the whole old configuration alive
    conn.name = name
function route_of(conn):
    return get(conn.snapshot.value.routes, conn.name)
```
After:
```text
function on_connect(store, conn, name):      // each route is a shared object of its own
    conn.route = share(get(store.current.value.routes, name).handle)
function route_of(conn):                     // must not point back to the snapshot
    return conn.route.value
// the old configuration is freed at once instead of after the last long connection
// a count per route instead of one per snapshot: take it once per connection, not per request
```

## envoy-053 — Hand buffer segments between owners instead of copying bytes

### Generic form
Before:
```text
function move_all(target, source):           // buffers: one contiguous byte array each
    extend(target.bytes, source.bytes)
    truncate(source.bytes, 0)
```
After:
```text
function move_all(target, source):           // buffers: lists of slices
    for s in source.slices:
        n = len(target.slices)
        if n > 0 and len(s) < SMALL and len(target.slices[n - 1]) < SMALL:
            extend(target.slices[n - 1], s)  // copying a few bytes beats a long chain
        else:
            append(target.slices, s)         // the slice changes its owner, no byte moves
    truncate(source.slices, 0)
// 8 slices through 3 stages, without joining: 73-105x at 16 KB each, 1.4-1.7x at 64 bytes
// find SMALL with a benchmark of your own; readers must accept several slices
```

## envoy-054 — Own the buffer implementation: a ring of value slices with inline first slots

### Generic form
Before:
```text
function drain(b, n):                    // b.slices: a list whose first entry is taken out
    while n > 0 and len(b.slices) > 0:
        s = b.slices[0]
        if len(s) > n:
            b.slices[0] = s[n..len(s)]
            return
        n -= len(s)
        remove_at(b.slices, 0)           // moves all the others
```
After:
```text
function push_slice(b, s):               // b.ring: 8 slots inside the buffer object at first
    if b.count == len(b.ring):
        bigger = array(2 * len(b.ring), none)
        for i in 0..b.count:
            bigger[i] = b.ring[(b.first + i) % len(b.ring)]
        b.ring = bigger
        b.first = 0
    b.ring[(b.first + b.count) % len(b.ring)] = s
    b.count += 1
function drain(b, n):
    while n > 0 and b.count > 0:
        s = b.ring[b.first]
        if len(s) > n:
            b.ring[b.first] = s[n..len(s)]       // moves a start mark, copies nothing
            return
        n -= len(s)
        b.ring[b.first] = none
        b.first = (b.first + 1) % len(b.ring)
        b.count -= 1
// counted, about 40 slices queued: 2 entries moved per operation before, none after; no
// allocation up to 8 slices
```

## envoy-055 — Reserve read space in fixed-size slices, fill them fully, and give back what was not used

### Generic form
Before:
```text
function read_into(b, socket):
    s = allocate(16384)
    n = read(socket, [s])
    append(b.slices, {data: s, used: n})         // 16 KB held for 100 bytes
```
After:
```text
function read_into(b, spare, socket):    // spare: slices of 16 KB, a short list for this thread
    last = b.tail                        // the slice that is not full yet, or none
    room = []
    if last != none and last.used < SLICE:
        append(room, part(last, last.used))
    while len(room) < 3:
        append(room, part(take_or_allocate(spare), 0))
    n = read(socket, room)               // one call fills them in order
    left = n
    for r in room:
        m = min(left, SLICE - r.from)
        r.slice.used += max(m, 0)
        left -= m
        if r.slice.used == 0:
            give_or_free(spare, r.slice) // not touched
        else if r.slice != last:
            append(b.slices, r.slice)
            b.tail = r.slice
    return n                             // an error counts as n = 0
// counted, reads of 0 to 4 slices, most of them short: 100% of the held memory is data instead of
// 65%
```

## envoy-060 — Mutate the destination in place instead of building a temporary and merging

### Generic form
Before:
```text
function add_address(headers, address):
    t = clone(headers.forwarded)             // copy, modify, copy back
    if len(t) > 0:
        extend(t, SEPARATOR)
    extend(t, address)
    truncate(headers.forwarded, 0)
    extend(headers.forwarded, t)
```
After:
```text
function add_address(headers, address):
    if len(headers.forwarded) > 0:
        extend(headers.forwarded, SEPARATOR)
    extend(headers.forwarded, address)
// 10x for four appended addresses
// a step that can fail must be checked before the first change
```

## envoy-061 — Skip intermediate representations: no DOM, no text round trip, no second container

### Generic form
Before:
```text
function to_json(rows):
    tree = []                                // one object, one list and several strings per row
    for r in rows:
        append(tree, make_object("id", r.id, "name", r.name))
    return serialize(tree)
```
After:
```text
function to_json(rows):
    out = []
    append(out, "[")
    for i in 0..len(rows):
        if i > 0:
            append(out, ",")
        append(out, "{'id':", rows[i].id, ",'name':'", escape(rows[i].name), "'}")
    append(out, "]")
    return join(out)                         // out stands for the output buffer: no pieces are kept
// 4x for 200 rows with two fields; the text cannot be corrected once it is sent
```

## envoy-062 — Read through views: linearize in place and parse a view instead of copying out

### Generic form
Before:
```text
function peek_header(slices):                // the header has HEADER bytes
    all = []
    for s in slices:
        extend(all, s)                       // copies the whole payload
    if len(all) < HEADER:
        return none
    return parse(all[0..HEADER])
```
After:
```text
function peek_header(slices):
    if len(slices) > 0 and len(slices[0]) >= HEADER:
        return parse(slices[0][0..HEADER])   // a view, nothing copied
    head = []
    for s in slices:
        extend(head, s[0..min(len(s), HEADER - len(head))])
        if len(head) == HEADER:
            return parse(head)
    return none
// 246-266x for 24 bytes in front of 32 KB; grows with the payload
// the view dies with the buffer
```

## envoy-063 — Reference immutable memory instead of copying it in, and tell libraries not to copy

### Generic form
Before:
```text
function add(out, bytes):
    append(out.pieces, {data: copy(bytes), done: none})
```
After:
```text
function add(out, bytes, is_static, on_done):
    if is_static:
        append(out.pieces, {data: bytes, done: on_done})     // on_done may be none for constants
    else:
        append(out.pieces, {data: copy(bytes), done: none})
function drain(out):
    for p in out.pieces:
        if p.done != none:
            p.done()                         // tells the owner that the bytes are free again
    clear(out.pieces)
// 11x for a 24-byte constant (a copy costs one allocation), 14x for 2 KB, thousands for 64 KB
// the bytes must stay unchanged until drain has run
```

## envoy-064 — Accessors return borrowed views, not owned copies or new references

### Generic form
Before:
```text
function name_of(cluster):
    return copy(cluster.name)                // every caller pays for a string of its own
```
After:
```text
function name_of(cluster):
    return view(cluster.name)                // valid as long as the cluster is not changed
function owned_name_of(cluster):
    return copy(cluster.name)                // for callers that keep it, such as async work
// 20x per call for a name of 19 bytes
```

## envoy-072 — Recycle instead of reallocating: scratch buffers, free lists and bounded pools

### Generic form
Before:
```text
per packet:
  units = []                      # grows by reallocation
  split(packet, units)
  ...
  free(units)
```
After:
```text
ctx.units.count = 0               # capacity retained
per packet:
  split(packet, ctx.units)        # reallocates only if capacity is short
  ...
  ctx.units.count = 0
at close: free(ctx.units)
```

## envoy-074 — Bound buffered bytes with high/low watermarks and backpressure

### Generic form
Before:
```text
function on_data(conn, bytes):
    conn.buffered += len(bytes)              // a slow receiver: grows without a limit
    conn.write(bytes)
function on_sent(conn, n):
    conn.buffered -= n
```
After:
```text
function on_data(conn, bytes):               // conn.paused starts as false
    conn.buffered += len(bytes)
    conn.write(bytes)
    if conn.buffered > conn.high and not conn.paused:
        conn.paused = true
        conn.source.stop_reading()           // the pressure reaches the sender through TCP
function on_sent(conn, n):
    conn.buffered -= n
    if conn.paused and conn.buffered <= conn.low:        // low = high / 2: no flapping
        conn.paused = false
        conn.source.start_reading()          // also looks at bytes that already wait there
// simulated, a receiver 3 times slower: at most 1,040 bytes buffered instead of 350,000
// the throughput stays the same as long as low covers one trip to the sender
```

## envoy-075 — Account buffer memory per stream and reclaim from the largest first

### Generic form
Before:
```text
function reclaim(streams, need):
    order = sorted_by_bytes(streams)         // biggest first: sorts all of them under pressure
    i = 0
    while need > 0 and i < len(order):
        need -= order[i].bytes
        reset(order[i])
        i += 1
```
After:
```text
function charge(acct, s, n):                 // n may be negative; s.class starts at 0
    s.bytes += n
    c = bit_length(s.bytes)                  // size class: 2^(c-1) .. 2^c - 1 bytes
    if c != s.class:                         // rare: only at a power of two
        remove(acct.classes[s.class], s)
        add(acct.classes[c], s)              // class 0, no bytes, is a set as well
        s.class = c
function reclaim(acct, need):
    n = 0
    c = len(acct.classes) - 1
    while c > 0:
        for s in copy(acct.classes[c]):
            if need <= 0 or n == 50:         // not all streams in one pass
                return
            need -= s.bytes
            reset(s)                         // charges -s.bytes, which moves it to class 0
            n += 1
        c -= 1
// 20,000 streams: finding the 50 biggest takes under 1 us instead of 250 us
// only sorted by class: a stream can be up to twice as big as one that goes before it
```

## envoy-077 — Transform or allocate only when the input actually needs it

### Generic form
Before:
```text
function canonical(s): return copy_lowercase(s)      // always a new string
```
After:
```text
function canonical(s):                       // may return s itself, so treat the result as read-only
    for c in s:
        if c >= "A" and c <= "Z": return copy_lowercase(s)
    return s
// 4.4-4.6x for 25 bytes that are already lowercase
// 0.83-0.86x when the only capital stands at the end, 1.0x when it comes first
```

### curl 862b02f894 2017-04-04 · `lib/telnet.c` · `send_telnet_data`
Signal: a loop that escapes a buffer one byte at a time and issues a poll plus a socket write for every single byte, even though most inputs contain no byte that needs escaping.
Source: https://github.com/curl/curl/commit/862b02f894 (curl)
Before:
```c
unsigned char outbuf[2];
int out_count;

while(!result && nread--) {
  outbuf[0] = *buffer++;
  out_count = 1;
  if(outbuf[0] == CURL_IAC)
    outbuf[out_count++] = CURL_IAC;

  total_written = 0;
  do {
    /* poll for POLLOUT, then: */
    result = Curl_write(conn, conn->sock[FIRSTSOCKET],
                        outbuf+total_written, out_count-total_written,
                        &bytes_written);
    total_written += bytes_written;
  } while(!result && total_written < out_count);
}
```
After:
```c
/* Determine size of new buffer after escaping */
escapes = 0;
for(i = 0; i < nread; i++)
  if((unsigned char)buffer[i] == CURL_IAC)
    escapes++;
outlen = nread + escapes;

if(outlen == nread)
  outbuf = (unsigned char *)buffer;
else {
  outbuf = malloc(nread + escapes + 1);
  j = 0;
  for(i = 0; i < nread; i++) {
    outbuf[j++] = buffer[i];
    if((unsigned char)buffer[i] == CURL_IAC)
      outbuf[j++] = CURL_IAC;
  }
}

total_written = 0;
while(!result && total_written < outlen) {
  /* poll for POLLOUT, then: */
  result = Curl_write(conn, conn->sock[FIRSTSOCKET],
                      outbuf + total_written, outlen - total_written,
                      &bytes_written);
  total_written += bytes_written;
}
if(outbuf != (unsigned char *)buffer)
  free(outbuf);
```

### curl 00d5562650 2026-06-25 · `lib/proxy.c` · `proxy_detect_proxy`
Signal: on every request, a lookup key is built with a printf-style format and then uppercased for a retry, even for the two dominant input values whose keys are fixed constant strings.
Source: https://github.com/curl/curl/commit/00d5562650 (curl)
Before:
```c
char proxy_env[20];

curl_msnprintf(proxy_env, sizeof(proxy_env), "%s_proxy", scheme->name);
proxy = curl_getenv(proxy_env);

if(!proxy && !curl_strequal("http_proxy", proxy_env)) {
  /* There was no lowercase variable, try the uppercase version: */
  Curl_strntoupper(proxy_env, proxy_env, sizeof(proxy_env));
  proxy = curl_getenv(proxy_env);
}

if(!proxy) {
  if(curl_strequal("ws_proxy", proxy_env))
    proxy = curl_getenv("http_proxy");
  else if(curl_strequal("wss_proxy", proxy_env)) {
    proxy = curl_getenv("https_proxy");
    if(!proxy)
      proxy = curl_getenv("HTTPS_PROXY");
  }
  /* ... all_proxy / ALL_PROXY ... */
}
```
After:
```c
char name_buf[20];

if((scheme != &Curl_scheme_https) && (scheme != &Curl_scheme_http)) {
  curl_msnprintf(name_buf, sizeof(name_buf), "%s_proxy", scheme->name);
  proxy = curl_getenv(name_buf);
  if(!proxy) {
    Curl_strntoupper(name_buf, name_buf, sizeof(name_buf));
    proxy = curl_getenv(name_buf);
  }
}

if(!proxy &&
   ((scheme == &Curl_scheme_https) || (scheme == &Curl_scheme_wss))) {
  proxy = curl_getenv("https_proxy");
  if(!proxy)
    proxy = curl_getenv("HTTPS_PROXY");
}
else if(!proxy &&
        ((scheme == &Curl_scheme_http) || (scheme == &Curl_scheme_ws))) {
  proxy = curl_getenv("http_proxy");
}
/* ... all_proxy / ALL_PROXY ... */
```

## envoy-079 — Intern names once up front and use handles on the hot path

### Generic form
Before:
```text
function count(stats, name):
    stats[find(stats.index, name)] += 1      // hashes and compares the name for every request
```
After:
```text
function make_filter(stats, names):          // names: every value the library can produce
    f = {ids: []}
    for n in names:
        append(f.ids, find(stats.index, n))  // once, at construction
    return f
function count(stats, f, which):             // which: position in names
    stats[f.ids[which]] += 1
// 24-37x for 16 names of 27 bytes, 45x for 2,000; other names still need the lookup
```

## envoy-080 — Govern the intern pool: share one dictionary, keep unbounded values out, bound to the configured set

### Generic form
Before:
```text
function count_event(s, parts):
    name = []
    for p in parts:
        append(name, intern(s.table, p.text))    // one entry for ever for each client's text
    add_one(s, name)
```
After:
```text
function count_event(s, parts):          // s.table: one for all, filled from the configuration
    name = []
    for p in parts:
        id = s.table[p.text]
        if id != none:
            append(name, id)
        else if p.show:
            append(name, p.text)         // stored in this name only, no lock and no entry
        else:
            append(name, OTHER)
    add_one(s, name)
// counted, 5,000 events with texts from clients: 4 instead of 4,991 table entries
// on purpose the unknown texts are counted together, unless they are to be shown
```

## envoy-083 — Compile output templates: pre-render static parts and fold constant templates

### Generic form
Before:
```text
function render(template, values, out):      // "a=%V0% b=%V1%"
    i = 0
    while i < len(template):
        if template[i .. i + 2] == "%V" and i + 3 < len(template):
            out.append(values[digit(template[i + 2])])
            i += 4
        else:
            out.append(template[i])
            i += 1
```
After:
```text
function compile(template):                  // once, when the configuration is loaded
    return list of parts, each Literal(text) or Value(index)         // same scan as above
function render(parts, values, out):
    for p in parts:
        if p is Literal: out.append(p.text)
        else: out.append(values[p.index])
// 1.4-1.9x for 12 short parts, 6-8x for a constant line of 47 bytes
// values that need escaping still have to be escaped at render time
```

## envoy-084 — Latch dynamic flags once per connection or request

### Generic form
Before:
```text
function on_item(conn, x):
    if flags_enabled("strict_mode"): x = strict(x)      // read lock, string hash, map probe: per item
    if flags_enabled("log_items"): log(x)
    return x
```
After:
```text
function on_connect(conn):
    conn.strict = flags_enabled("strict_mode")
    conn.log_items = flags_enabled("log_items")
function on_item(conn, x):
    if conn.strict: x = strict(x)
    if conn.log_items: log(x)
    return x
// 86-92x for the two tests against a locked map of 200 flags
// a flag that changes reaches new connections only: too slow for an emergency switch on long-lived ones
```

## envoy-088 — Compute expensive hashes once and carry them with the value

### Generic form
Before:
```text
function apply(current, update):             // both are large values
    if hash(update) == hash(current): return current     // hashes both, each time
    rebuild(update)
    return update
```
After:
```text
function receive(value):
    return {value: value, digest: hash(value)}           // once, when the value arrives
function apply(current, update):
    if update.digest == current.digest: return current
    rebuild(update)
    return update
// comparing two stored digests costs under 1 ns at any size; hashing 1 KB twice takes 250 ns, 64 KB 18 us
// for one single comparison a direct compare is best: 5x faster than two hashes at 64 bytes, 18-22x above
// equal digests do not prove equality: compare the values too where a wrong match matters
```

## envoy-090 — Cache expensive-to-build clients keyed by config, bounded by LRU and one expiry timer

### Generic form
Before:
```text
function client_for(c, config):
    return create_client(config)         // for each stream
```
After:
```text
function client_for(c, config):          // c.list: the most recently used last; one cache per thread
    key = config.key                     // computed once, when the configuration was read
    e = c.map[key]
    if e != none:
        remove(c.list, e)                // a linked list does it in one step
    else:
        e = {key: key, client: create_client(config), used: 0}
        c.map[key] = e
    e.used = now()
    append(c.list, e)
    if not c.armed:
        arm_timer(c, e.used + IDLE)
        c.armed = true
    return e.client
function on_timer(c):                    // a single timer, for the oldest entry
    while len(c.list) > 0 and c.list[0].used + IDLE <= now():
        remove_key(c.map, pop_front(c.list).key)
    c.armed = len(c.list) > 0
    if c.armed:
        arm_timer(c, c.list[0].used + IDLE)
// counted, 5,000 streams over 60 configurations: 494 instead of 5,000 clients built, one timer
// armed at a time
// add a limit on the number of entries; hashing the whole configuration for each lookup eats the
// gain
```

## envoy-091 — For a handful of entries, use a linear MRU vector instead of a hash-based LRU

### Generic form
Before:
```text
node = hash_map.find(key)            // hash, bucket, pointer chase
if node: move_to_front(list, node); return node.value
if hash_map.size == 4: evict(list.tail)
value = make(key)
hash_map[key] = list.push_front(new Node(key, value))
return value
```
After:
```text
i = linear_find(recent, key)         // array of at most 4 entries, most recent first
if i not found:
    if recent.size < 4: append an empty slot
    i = recent.size - 1              // reuse the last slot, evicting the oldest
    recent[i] = (key, make(key))
rotate recent[0..i] right by one     // entry i moves to the front
return recent[0].value
```

## envoy-092 — Warm caches before serving traffic

### Generic form
Before:
```text
function start(s, config):
    listen(s)                            // the first request for each name waits for its keys
function keys_for(s, name):
    if s.keys[name] == none:
        s.keys[name] = fetch(name)
    return s.keys[name]
```
After:
```text
function start(s, config):
    for name in config.names:            // only what the configuration names
        s.keys[name] = fetch(name)       // all at the same time, with a limit on the wait
    listen(s)
function keys_for(s, name):
    if s.keys[name] == none:             // failed at the start, or not named there
        s.keys[name] = fetch(name)
    return s.keys[name]
// counted: no request waits for a fetch instead of the first one for each name
// the start takes as long as the slowest fetch; do not warm what may never be asked for
```

## envoy-093 — Probe for an existing entry before doing expensive creation-time work

### Generic form
Before:
```text
function counter(name):
    tags = derive_tags(name)                 // several string splits, wasted on a hit
    if not table.has(name): table.set(name, {n: 0, tags: tags})
    return table.get(name)
```
After:
```text
function counter(name):
    e = table.get(name)
    if e != null: return e
    e = {n: 0, tags: derive_tags(name)}
    table.set(name, e)
    return e
// 12x when every name exists already, 0.94-0.97x when none does (one more probe)
```

## envoy-098 — Pick cheaper instructions: integers over floats, adds over modulo, counters over RNGs

### Generic form
Before:
```text
function less(a, b, c, d):           // is a/b < c/d?  32-bit unsigned, b and d not 0
    return to_f64(a) / to_f64(b) < to_f64(c) / to_f64(d)
```
After:
```text
function less(a, b, c, d):
    return a * d < c * b             // unsigned 64-bit products of 32-bit values cannot overflow
// 2-2.2x
// exact, where the divided form can call two different ratios equal
// signed values: only while b and d are positive
```

## envoy-102 — Swap hand-rolled or generic primitives for tuned libraries

### Generic form
Before:
```text
function digest(data):
    s = first_state()
    for block in blocks_of(data):
        for round in 0..64:
            s = mix_round(s, block, round)    // written by hand, plain instructions
    return s
```
After:
```text
function digest(data):
    return library_digest(data)          // tuned, uses the processor's own instructions
function test_digest(samples, old_digest):    // before the change, with many lengths
    for d in samples:
        if old_digest(d) != digest(d):
            fail("the library gives another result")
// timed: the digest instructions were 3.3 to 6x faster than a good loop
// not for one tiny call: loading a library costs more than it saves
```

### curl dd0b6809e8 2026-11-17 · `lib/md5.c` · `my_md5_init`
Signal: hashing implemented through a legacy, deprecated operating-system crypto API that requires acquiring a provider context per hash and querying the digest length before fetching it
Source: https://github.com/curl/curl/commit/dd0b6809e8 (curl)
Before:
```c
#include <wincrypt.h>
struct md5_ctx {
  HCRYPTPROV hCryptProv;
  HCRYPTHASH hHash;
};

static CURLcode my_md5_init(void *pctx)
{
  struct md5_ctx *ctx = pctx;
  if(!CryptAcquireContext(&ctx->hCryptProv, NULL, NULL, PROV_RSA_FULL,
                          CRYPT_VERIFYCONTEXT | CRYPT_SILENT))
    return CURLE_OUT_OF_MEMORY;
  if(!CryptCreateHash(ctx->hCryptProv, CALG_MD5, 0, 0, &ctx->hHash)) {
    /* ... */
  }
  return CURLE_OK;
}
/* update: CryptHashData(ctx->hHash, bytes, ilen, 0) */
/* final:  CryptGetHashParam(... HP_HASHVAL, NULL, &length ...) then
           CryptGetHashParam(... HP_HASHVAL, digest, &length ...) */
```
After:
```c
#include <bcrypt.h>
struct md5_ctx {
  BCRYPT_ALG_HANDLE hAlg;
  BCRYPT_HASH_HANDLE hHash;
};

static CURLcode my_md5_init(void *pctx)
{
  struct md5_ctx *ctx = pctx;
  ctx->hAlg = ctx->hHash = NULL;
  if(!BCRYPT_SUCCESS(BCryptOpenAlgorithmProvider(&ctx->hAlg,
                                                 BCRYPT_MD5_ALGORITHM,
                                                 NULL, 0)))
    return CURLE_FAILED_INIT;
  if(!BCRYPT_SUCCESS(BCryptCreateHash(ctx->hAlg, &ctx->hHash,
                                      NULL, 0, NULL, 0, 0))) {
    /* ... */
  }
  return CURLE_OK;
}
/* update: BCryptHashData(ctx->hHash, bytes, ilen, 0) */
/* final:  BCryptFinishHash(ctx->hHash, digest, CURL_MD5_DIGEST_LEN, 0) */
```

## envoy-103 — Use SIMD lanes and hardware engines, and dispatch to the best instruction set at runtime

### Generic form
Before:
```text
function digest_all(messages):
    out = []
    for m in messages:                   // each step waits for the one before
        append(out, digest(m))
    return out
```
After:
```text
function digest_all(messages):           // all of the same length
    out = []
    i = 0
    while DIGEST_8 != none and i + 8 <= length(messages):    // chosen once at the start by asking the
        append_all(out, DIGEST_8(messages[i..i + 8]))        // processor; lane k works on message k
        i += 8
    while i < length(messages):
        append(out, digest(messages[i]))
        i += 1
    return out
// timed with a simple mixer: 4.1 to 5.3x faster with AVX2; no gain with fewer than 8 messages
// the same code without AVX2 lost 10 to 20%, so keep the simple loop there
```

## envoy-104 — Compile embedded VM code to native code and use guard pages for bounds checks

### Generic form
Before:
```text
fn load(memory, index, offset) {            // index and offset: 32 bits, without sign
  if index + offset + 4 > memory.size { return fault() }   // for every access
  return read4(memory.base + index + offset)
}
```
After:
```text
fn reserve_memory(size) {                   // size is a multiple of the page size
  let base = map_no_access(8 * GB + PAGE)      // only addresses, no real memory
  allow_access(base, size)
  return base
}
fn load(memory, index, offset) {            // index + offset + 4 is at most 8 GB + 2
  return read4(memory.base + index + offset)   // outside: the hardware reports a fault,
}                                              // and a handler turns it into fault()
```

## envoy-105 — Treat binary size as a budget: optimize for size, strip, hide symbols, compile out features

### Generic form
Before:
```text
build --output tool
// the profiler is linked in because one hidden flag uses it
```
After:
```text
build --strip-symbols --output tool                  // release
build --enable profiling --output tool-profiling     // developers
```

## envoy-106 — Guard against accidental busy loops in timers and CAS retries

### Generic form
Before:
```text
function set_expiry_timer(t, deadline, now):     // the timer counts in seconds
    arm(t, floor((deadline - now) / 1000))       // 0.9 s left: 0, so it fires again and again
function add_capped(place, n, limit):
    old = load(place.value)
    while not cas(place.value, old, min(old + n, limit)):
        cpu_relax()                      // old is never read again: spins for ever
```
After:
```text
function set_expiry_timer(t, deadline, now):
    if deadline <= now:
        expire(t)
        return
    arm(t, ceil((deadline - now) / 1000))        // never 0, and never early
function add_capped(place, n, limit):
    repeat:
        old = load(place.value)          // again after each failure
        if cas(place.value, old, min(old + n, limit)):
            return
// simulated, a deadline in 2.9 s: the timer fires 1 time instead of more than 1,000 times; the
// loop without the second read hung in 100% of 200 random schedules
```

## envoy-109 — Build shared state once on a coordinator, publish immutable snapshots to per-thread slots

### Generic form
Before:
```text
function handle(request):
    read_lock(rw)
    c = add_reference(config)                // two or three shared atomic writes per request
    read_unlock(rw)
    answer(request, c)
    release(c)
```
After:
```text
// generation = atomic(1); per thread: local = a reference to config, seen = 1
function publish(fresh):                     // the coordinator; fresh is never changed afterwards
    write_lock(rw)
    old = config
    config = fresh
    write_unlock(rw)
    generation.fetch_add(1, release)
    release(old)
function handle(request):
    now = generation.load(acquire)           // read only: the line stays in every cache
    if now != seen: refresh(now)             // rare: new reference under the read lock, then drop the old one
    answer(request, local)
// 26-49x with 4 threads, 13-18x with 12, 7x with one, for reading one field
// an idle thread keeps the old version alive: post a message to it when that matters
```

## envoy-110 — Take shared locks at setup time, not on the request path

### Generic form
Before:
```text
function on_request(stats, route):
    lock(stats.mutex)                        // global: every thread, every request
    c = get(stats.by_name, route.name)
    if c == none:
        c = {hits: 0}
        put(stats.by_name, route.name, c)
    unlock(stats.mutex)
    atomic_add(c.hits, 1)
```
After:
```text
function add_route(stats, route):            // setup
    lock(stats.mutex)
    c = get(stats.by_name, route.name)
    if c == none:
        c = {hits: 0}
        put(stats.by_name, route.name, c)
    unlock(stats.mutex)
    route.counter = c                        // lives at least as long as the route
function on_request(route):
    atomic_add(route.counter.hits, 1)
// 4.6x with one thread, 70x with eight that all looked the name up under the lock
// only for a bounded set of names; put unknown values in one shared "other" counter
```

## envoy-111 — Shrink critical sections: swap queues out, move bookkeeping out, lock once per batch

### Generic form
Before:
```text
loop:
    lock(m)
    if queue is empty: unlock(m); break
    item = queue.pop_front()
    unlock(m)
    process(item)
```
After:
```text
batch = []
loop:
    lock(m)
    swap(batch, queue)                       // everything at once
    unlock(m)
    if batch is empty: break
    for item in batch: process(item)
    batch.clear()                            // keeps its memory for the next swap
// 1.95x on 1 thread; 0.95-1.08x on 4 and 12, where producers taking the lock per item dominate
// items posted meanwhile wait for the next round
```

## envoy-113 — Remove synchronization from state that is single-threaded or immutable after startup

### Generic form
Before:
```text
function option(server, name):
    lock(server)
    x = server.options.get(name)
    unlock(server)
    return x
```
After:
```text
function start(server, options):         // before the first worker starts
    server.options = frozen(options)
function option(server, name):
    return server.options.get(name)      // never written again: no lock
// timed with 8 threads: 30 to 42x faster than a lock, which readers can share only for 1.4 to 2.3x
// check in test builds that nobody writes after the start
```

## envoy-115 — Lock only on the final refcount release; CAS everything else

### Generic form
Before:
```text
function unref(obj):
    lock(registry.mutex)                     // also when many references remain
    obj.refs -= 1
    last = obj.refs == 0
    if last: registry.remove(obj)
    unlock(registry.mutex)
    if last: destroy(obj)
```
After:
```text
// refs is atomic; find() adds a reference only while it holds the registry lock
function unref(obj):
    n = obj.refs.load(relaxed)
    while n > 1:                             // never goes from 1 to 0 here
        if obj.refs.compare_exchange(n, n - 1, release): return          // obj must not be touched any more
        n = obj.refs.load(relaxed)
    lock(registry.mutex)
    last = obj.refs.fetch_sub(1, acq_rel) == 1           // find() may have revived it in between
    if last: registry.remove(obj)
    unlock(registry.mutex)
    if last: destroy(obj)
// ref and unref, where ref still locks: 1.15-1.26x with 4 threads, 1.1-4x with 12, 1.0x with one
// objects that die with their first unref gain nothing
```

## envoy-120 — Give each thread its own timer instead of broadcasting periodic updates

### Generic form
Before:
```text
function every_second(main):
    t = format_date(now())
    for w in main.workers:
        post(w, t)                       // wakes them all at once, also the idle ones
```
After:
```text
function start_worker(w):
    refresh(w)
function refresh(w):                     // in the thread of w
    w.date = format_date(now())
    set_timer(w, 1000 - now() % 1000, refresh)   // at the next full second
// counted, 8 workers: no message between threads instead of 8 each second
// each worker formats for itself: not for values that are costly to make
```

## envoy-122 — Lock-free rate limiting: one atomic "virtual time" with refill on access

### Generic form
Before:
```text
lock(m)
tokens = min(burst, tokens + (now - last) * rate)
last = max(last, now)
ok = tokens >= 1
if ok: tokens -= 1
unlock(m)
```
After:
```text
// times in integer ns; interval = ns per token; span = burst * interval
// used_until: atomic, starts at 0; the clock must start above span
t = used_until.load(relaxed)
loop:
    start = max(t, now - span)               // idle time refills at most burst tokens
    if start + interval > now: return false
    if used_until.compare_exchange_weak(t, start + interval, relaxed): return true
    // a failed exchange has put the current value in t
// same decisions as the bucket in 100,000 requests at random times
// all admitted: 1.0x on 1 thread, 4.5x on 4, 3x on 12; nearly all refused (a read only): 6x, 390x, 570x
// relaxed is enough: the limiter guards no other data
```

## envoy-123 — Eliminate superlinear work from config ingestion

### Generic form
Before:
```text
function remove_all(list, unwanted):
    i = 0
    while i < len(list):
        if unwanted(list[i]):
            remove_at(list, i)               // moves everything behind it, for each match
        else:
            i += 1
```
After:
```text
function remove_all(list, unwanted):
    kept = 0
    for i in 0..len(list):
        if not unwanted(list[i]):
            list[kept] = list[i]             // each entry moves at most once
            kept += 1
    truncate(list, kept)
// 49-56x for 10,000 entries of which 20% go, 2.4-2.6x for 100
```

## envoy-125 — Validate by constructing once, then commit the same object

### Generic form
Before:
```text
function apply_config(server, text):
    check(build(parse(text)))            // built only to see whether it works
    server.config = build(parse(text))   // and a second time
```
After:
```text
function apply_config(server, text):
    c = build(parse(text))               // must not start timers or register anything yet
    if c.error != none:
        return c.error                   // the old one goes on
    old = server.config
    server.config = c                    // exactly the object that was checked
    activate(c)
    release(old)                         // when its last user is done
    return none
// counted: 1 instead of 2 objects built, and a faulty text changes nothing
```

## envoy-127 — Send less over the control-plane stream, and reuse what was already received

### Generic form
Before:
```text
function subscribe(stream, names):
    stream.send({node: stream.node, names: names, version: stream.version})      // 2 KB about this machine each time
```
After:
```text
function on_connect(stream):
    stream.node_sent = false             // a new stream knows nothing
    stream.known = new_set()
function subscribe(stream, names):       // names: a set of everything that is wanted
    m = {added: [], removed: []}
    for n in names:
        if not has(stream.known, n):
            append(m.added, n)
    for n in stream.known:
        if not has(names, n):
            append(m.removed, n)
    if stream.node_sent and length(m.added) + length(m.removed) == 0:
        return
    if not stream.node_sent:
        m.node = stream.node
        stream.node_sent = true
    stream.known = new_set(names)
    stream.send(m)
// counted for 1,000 names added one by one: 1,000 instead of 500,500 names sent, the node once instead of 1,000 times
```

## envoy-130 — Ask the kernel only for events you can act on

### Generic form
Before:
```text
function on_reason_starts(poller, c):    // output is full, or a lookup is pending
    poller_set(poller, c.fd, NOTHING)
function on_reason_ends(poller, c):
    poller_set(poller, c.fd, READ)       // reads again although another reason still holds
```
After:
```text
function on_reason_starts(poller, c):    // c.paused: number of reasons, starts at 0
    c.paused += 1
    if c.paused == 1:
        poller_set(poller, c.fd, NOTHING)
function on_reason_ends(poller, c):      // exactly once for each start
    c.paused -= 1
    if c.paused == 0:
        poller_set(poller, c.fd, READ)   // forget this and the connection hangs silently
// counted, 3 reasons that overlap: 2.8x fewer system calls
// differs: the first version reads again while another reason still holds
```

### curl 53a8a6e5a6 2008-11-24 · `lib/ssh.c` · `ssh_easy_statemach`
Signal: a loop that re-invokes a non-blocking operation immediately whenever it reports "try again", without waiting for the socket readiness direction the operation is actually blocked on
Source: https://github.com/curl/curl/commit/53a8a6e5a6 (curl)
Before:
```c
static CURLcode ssh_statemach_act(struct connectdata *conn)
{
  /* ... */
    rc = libssh2_sftp_stat(/* ... */);
    if(rc == LIBSSH2_ERROR_EAGAIN)
      break;
  /* ... */
  return result;
}

static CURLcode ssh_easy_statemach(struct connectdata *conn)
{
  struct ssh_conn *sshc = &conn->proto.sshc;
  CURLcode result = CURLE_OK;

  while((sshc->state != SSH_STOP) && !result)
    result = ssh_statemach_act(conn);

  return result;
}
```
After:
```c
static CURLcode ssh_statemach_act(struct connectdata *conn, bool *block)
{
  int rc = LIBSSH2_ERROR_NONE;
  *block = 0;
  /* ... */
    rc = libssh2_sftp_stat(/* ... */);
    if(rc == LIBSSH2_ERROR_EAGAIN)
      break;
  /* ... */
  if(rc == LIBSSH2_ERROR_EAGAIN)
    *block = TRUE;
  return result;
}

static CURLcode ssh_easy_statemach(struct connectdata *conn)
{
  struct ssh_conn *sshc = &conn->proto.sshc;
  CURLcode result = CURLE_OK;

  while((sshc->state != SSH_STOP) && !result) {
    bool block;
    result = ssh_statemach_act(conn, &block);
    if((CURLE_OK == result) && block) {
      int dir = libssh2_session_block_directions(sshc->ssh_session);
      curl_socket_t sock = conn->sock[FIRSTSOCKET];
      curl_socket_t fd_read = CURL_SOCKET_BAD;
      curl_socket_t fd_write = CURL_SOCKET_BAD;
      if(LIBSSH2_SESSION_BLOCK_INBOUND & dir)
        fd_read = sock;
      if(LIBSSH2_SESSION_BLOCK_OUTBOUND & dir)
        fd_write = sock;
      /* wait for the socket to become ready */
      Curl_socket_ready(fd_read, fd_write, 1000);
    }
  }
  return result;
}
```

### curl c175d184a2 2015-05-20 · `lib/http2.c` · `http2_send`
Signal: a send path that hands one buffer to a lower layer and returns, leaving that layer's "wants to write" flag cleared while more upload data is still pending, so the event loop stops waiting for writability and the upload stalls until some other event
Source: https://github.com/curl/curl/commit/c175d184a2 (curl)
Before:
```c
    stream->upload_mem = mem;
    stream->upload_len = len;
    nghttp2_session_resume_data(h2, stream->stream_id);
    rv = nghttp2_session_send(h2);
    if(nghttp2_is_fatal(rv)) {
      *err = CURLE_SEND_ERROR;
      return -1;
    }
    len -= stream->upload_len;

    return len;
```
After:
```c
    stream->upload_mem = mem;
    stream->upload_len = len;
    nghttp2_session_resume_data(h2, stream->stream_id);
    rv = nghttp2_session_send(h2);
    if(nghttp2_is_fatal(rv)) {
      *err = CURLE_SEND_ERROR;
      return -1;
    }
    len -= stream->upload_len;

    stream->upload_mem = NULL;
    stream->upload_len = 0;

    if(stream->upload_left) {
      /* more data to send: makes nghttp2_session_want_write() nonzero,
         so the socket is checked for writability */
      nghttp2_session_resume_data(h2, stream->stream_id);
    }

    return len;
```

## envoy-135 — Let the kernel spread and steer connections to workers

### Generic form
Before:
```text
function start(workers, address):
    s = open_listener(address)
    s.listen(1024)
    for w in workers:
        w.poller.add(s)                  // all wait for the same socket: all wake up
```
After:
```text
function start(workers, address):
    for w in workers:
        s = open_listener(address)
        s.set("reuse port", true)        // before bind: several sockets for one address
        s.bind(address)
        s.listen(1024)
        w.poller.add(s)                  // the system deals new connections out by a hash
// simulated for 1,000 connections and 8 waiting workers: 1,000 instead of 8,000 wake-ups
// it counts connections, not work: long ones can meet on one worker; what waits at a closed socket is lost
```

## envoy-136 — Don't make per-operation system queries whose answer nobody uses

### Generic form
Before:
```text
is_repo = exists(dir + "/.git")
size = metadata(file).size
if use_git_rules and require_repo and not is_repo: skip_git_rules()
if size_limit is set and size > size_limit: skip(file)
```
After:
```text
if use_git_rules and require_repo and not exists(dir + "/.git"):
    skip_git_rules()
if size_limit is set and metadata(file).size > size_limit:
    skip(file)
```

## envoy-137 — Peek once, share the bytes, and ask for only as many as needed

### Generic form
Before:
```text
function detect(c, sniffers):
    for s in sniffers:
        b = peek(c.fd, 65536)            // the same bytes are copied for each of them
        r = s.look(b)
        if r == YES:
            return s
    return none
```
After:
```text
function detect(c, sniffers):            // called for each "readable"; c.size starts at 64
    if len(sniffers) == 0:
        return none
    loop:
        b = peek(c.fd, c.size)           // once for all
        unsure = false
        for s in sniffers:               // look returns YES, NO or MORE
            r = s.look(b)
            if r == YES:
                return s
            unsure = unsure or r == MORE
        if not unsure:
            return none
        if len(b) < c.size or c.size >= 65536:
            return WAIT                  // nothing more to see for now
        c.size = c.size * 4              // the peek was full: look at more
// counted: 4.7x fewer bytes copied for 2 sniffers
// differs: whoever is sure first wins, not the first in the list
```

## envoy-138 — Use completion-based kernel interfaces to amortize submissions

### Generic form
Before:
```text
function turn(ring):
    for r in ring.requests:
        submit(ring, [r])                // a system call for each request
    ring.requests = []
    repeat:
        c = wait_one(ring)               // and one for each completion
        if c == none:
            return
        handle(c)
```
After:
```text
function turn(ring):
    done = submit_and_wait(ring, ring.requests)  // one call; returns all that is ready
    ring.requests = []
    for c in done:
        handle(c)                        // new requests wait for the next turn
    advance(ring, len(done))             // one shared write for the whole batch
```

## envoy-140 — Take cached timestamps at the right point in the loop

### Generic form
Before:
```text
function turn(loop_state, poller):
    loop_state.now = clock()             // old by the time the wait ends
    for e in wait_events(poller):
        handle(e, loop_state.now)
```
After:
```text
function turn(loop_state, poller):
    events = wait_events(poller)         // may sleep for seconds
    loop_state.now = clock()             // after the wait, before the first handler
    for e in events:
        handle(e, loop_state.now)
// no gain in speed: each wait of 50 ms made the stored time 50 ms too old
// work that takes long inside a handler still makes it stale
```

## envoy-142 — Open connections before the request needs them

### Generic form
Before:
```text
function start(p, r):
    if len(p.ready) > 0:
        run_on(r, pop(p.ready))
    else:
        append(p.waiting, r)             // for the 2-3 round trips that a new one takes
        connect_async(p)
function on_connection(p, c):            // a new one, or one that has finished a request
    if len(p.waiting) > 0:
        run_on(pop_front(p.waiting), c)
    else:
        append(p.ready, c)
```
After:
```text
function start(p, r):                    // p.active and p.total start at 0
    p.active += 1                        // requests that run or wait
    if len(p.ready) > 0:
        run_on(r, pop(p.ready))
    else:
        append(p.waiting, r)
    open_ahead(p)
function open_ahead(p):
    n = min(ceil(p.active * RATIO) - p.total, 3)         // RATIO: e.g. 1.5
    for i in 0..n:                       // a few per call, and only for a healthy host
        p.total += 1                     // open or being opened; goes down when one closes
        connect_async(p)
function on_connection(p, c):
    if len(p.waiting) > 0:
        run_on(pop_front(p.waiting), c)
    else:
        append(p.ready, c)
function on_done(p, c):
    p.active -= 1
    on_connection(p, c)
// simulated, load that goes up and down: 0.4% of the requests wait instead of 3.8%
// a wrong guess costs the host a handshake: close what has been idle for long
```

## envoy-143 — Delete idle per-key connection pools

### Generic form
Before:
```text
function get_pool(m, key):
    if not has(m.pools, key):
        put(m.pools, key, new_pool(key)) // one for each client address ever seen
    return get(m.pools, key)
```
After:
```text
function get_pool(m, key):
    if not has(m.pools, key):
        put(m.pools, key, new_pool(key))
    p = get(m.pools, key)
    p.empty_since = INFINITY
    return p
function on_closed(m, p, now):           // after a request or a connection has ended
    if p.requests == 0 and p.connections == 0:
        p.empty_since = now
function each_second(m, now):            // not at once: many keys come back soon
    for p in values_of(m.pools):         // a copy: the loop removes from the map
        if now - p.empty_since >= GRACE:
            remove(m.pools, p.key)
// simulated, clients that come and go: 16 pools at the end instead of 7,430; 1.4x more are made
// whoever holds on to p across a wait has to count as a request
```

## envoy-144 — Rebuild load-balancing structures on membership change, not per pick

### Generic form
Before:
```text
function pick(hosts, zone):
    fit = []
    for h in hosts:                      // for each request
        if h.healthy and h.zone == zone:
            append(fit, h)
    if len(fit) == 0:
        return none
    return fit[random_below(len(fit))]
```
After:
```text
function hosts_changed(b, hosts):        // members or health: rare
    by_zone = new_map()
    for h in hosts:
        if h.healthy:
            if not has(by_zone, h.zone):
                put(by_zone, h.zone, [])
            append(get(by_zone, h.zone), h)
    b.by_zone = by_zone                  // swapped in as a whole
function pick(b, zone):
    fit = get(b.by_zone, zone)
    if fit == none:
        return none
    return fit[random_below(len(fit))]
// 200 hosts in 8 zones: 0.2 us -> 0.002 us per choice, 85-95x
// rebuild after each change of health: not if health changes with every request
```

## envoy-145 — Weighted round robin with an earliest-deadline-first heap

### Generic form
Before:
```text
pick:                                   // O(hosts)
    for h in hosts: credit[h] += weight[h]
    best = host with the largest credit
    credit[best] -= total_weight
    return best
```
After:
```text
start: heap holds (1 / weight[h], h) for each host, smallest deadline first
pick:                                   // O(log hosts)
    (deadline, h) = top of heap
    replace top with (deadline + 1 / weight[h], h)
    return h
// a plain scan wins for about 8 hosts or fewer
```

## envoy-146 — Power of N choices instead of a global least-loaded scan

### Generic form
Before:
```text
best = 0
for h in 1..hosts:
    if load[h] < load[best]: best = h
return best                             // everyone herds to the same host
```
After:
```text
a = random host
b = random host
return load[a] <= load[b] ? a : b
// near-best, not best; scan everything when there are only a few hosts
```

## envoy-147 — Consistent hashing with a fixed-size lookup table

### Generic form
Before:
```text
ring = sorted (hash, host) pairs, many per host
pick(key): binary search ring for the first hash >= key, wrapping to 0
```
After:
```text
build(hosts), at least one host, m prime:
    table = m empty slots
    for each host h: next[h] = hash1(h) mod m;  skip[h] = hash2(h) mod (m-1) + 1
    until table is full, for each host h in turn:
        while table[next[h]] is taken: next[h] = (next[h] + skip[h]) mod m
        table[next[h]] = h;  stop when the last slot is filled
pick(key): return table[key mod m]
// a membership change moves slightly more keys than a ring does
```

## envoy-148 — Group hosts by weight when there are few distinct weights

### Generic form
Before:
```text
pick: pop the earliest deadline from a heap of all hosts, reinsert it
```
After:
```text
on membership change:
    group hosts by weight, one queue per distinct weight
    cumulative[g] = running sum of weight * hosts in group
pick:
    x = random in [0, cumulative[last])
    g = first group with cumulative[g] > x      // binary search
    h = queue[g][pos[g]]
    pos[g] = (pos[g] + 1) wrapped to the queue length
    return h
// cost follows the number of distinct weights; short-run order is less even
```

## envoy-149 — Defer a backed-up stream instead of pausing the whole multiplexed connection

### Generic form
Before:
```text
function on_data(conn, s, b):
    append_bytes(s.out, b)
    if len(s.out) >= HIGH:
        stop_reading(conn)               // one slow stream stops all the others
```
After:
```text
function on_data(conn, s, b):            // s.waiting starts empty; credit limits its size
    if s.blocked or len(s.waiting) > 0:
        append_bytes(s.waiting, b)       // behind what waits already: keeps the order
        return
    deliver(s, b)
    give_credit(conn, s, len(b))         // only now may the peer send more for this stream
function on_unblocked(conn, s):          // also called again by run_soon
    s.blocked = false
    n = min(len(s.waiting), CHUNK)
    if n > 0:
        deliver(s, view(s.waiting, 0, n))    // may set s.blocked again
        drop_front(s.waiting, n)
        give_credit(conn, s, n)
        if len(s.waiting) > 0 and not s.blocked:
            run_soon(conn, s)            // the other streams have their turn first
// up to one window of memory per blocked stream; the other streams go on
// no gain if the connection carries a single stream
```

## envoy-150 — Encode protocol framing from literal pieces with one size computation

### Generic form
Before:
```text
out += format("HTTP/1.1 {} OK\r\n", status)
for (k, v) in headers: out += format("{}: {}\r\n", k, v)
```
After:
```text
size = fixed parts
for (k, v) in headers: size += length(k) + length(v) + 4
reserve size bytes in out                // one growth at most
append "HTTP/1.1 ";  append_integer(status);  append " OK\r\n"
for (k, v) in headers:
    append k;  append ": ";  append v;  append "\r\n"
// append_integer writes digits backwards into a 20-byte scratch; 0 gives "0"
```

## envoy-151 — Deliver body data to the pipeline once per read

### Generic form
Before:
```text
function on_read(p, b):
    for piece in body_pieces(p, b):      // dozens per read with chunked encoding
        run_filters(p.stream, piece)
```
After:
```text
function on_read(p, b):
    out = []
    for piece in body_pieces(p, b):
        append_bytes(out, piece)
    if len(out) > 0:
        run_filters(p.stream, out)       // before the end of the message is reported
// counted: 15x fewer passes through the filters
// costs one copy of the body bytes: with one piece per read pass it on as it is
```

## envoy-152 — Race transports with timing based on what you know about the peer

### Generic form
Before:
```text
function open(h, now):
    start_new_transport(h)
    set_timer(h, 300)                    // too long for a near host, too short for a far one
function on_timer(h):
    start_old_transport(h)
```
After:
```text
function open(h, now):                   // h.failed_at starts at -INFINITY, h.rtt at 0
    start_new_transport(h)
    if h.rtt == 0 or now - h.failed_at < REMEMBER:
        start_old_transport(h)           // nothing known, or it was blocked not long ago
    else:
        set_timer(h, h.rtt * 2)
function on_timer(h):                    // only if nothing is connected by then
    start_old_transport(h)
function on_connected(h, which, now):    // the first one wins
    cancel_the_other(h, which)
    if which == OLD:
        h.failed_at = now
    else:
        h.failed_at = -INFINITY
// simulated, 20 ms hosts, the new transport blocked on 10%: the 95th percentile 338 ms -> 38 ms
// forget h.failed_at when the network changes: another one may block nothing
```

## envoy-153 — Remember negotiated peer limits to size new connections

### Generic form
Before:
```text
function new_connection(p):
    return {limit: 100, used: 0}         // a guess until the peer has told its limit
```
After:
```text
function new_connection(p):              // p.last_limit starts at 100
    return {limit: p.last_limit, used: 0}        // what this host said the last time
function on_settings(p, c, limit):
    c.limit = limit                      // the word of the peer counts, also when it is lower
    p.last_limit = limit
// simulated, hosts that allow 10 and sometimes 20: 0.4 requests too many per connection, not 40
// one entry per host name, and bounded: the limit may differ behind the same address
```

## envoy-156 — Shrink and cache the handshake flight

### Generic form
Before:
```text
function first_answer(server):
    return server.hello + join(server.certificates)
```
After:
```text
function first_answer(server, client):
    for method in server.methods:        // best first
        if has(client.methods, method):
            c = get(server.packed, method)       // the same chain for everyone: pack it once
            if c == none:
                c = pack(method, join(server.certificates))
                set(server.packed, method, c)    // empty this map when the certificates change
            return server.hello + c
    return server.hello + join(server.certificates)
// computed: before the client has proved its address a server may send 3 times what it got, 3,600 bytes:
// a chain of 4,000 bytes packed to 3,000 needs 1 instead of 2 round trips
```

## envoy-157 — Batch asymmetric crypto across handshakes

### Generic form
Before:
```text
function sign(worker, job):
    job.done(sign_one(job.data))
```
After:
```text
function sign(worker, job):              // worker.jobs: empty at the start
    append(worker.jobs, job)
    if length(worker.jobs) == 8:         // as many as the vector registers take at once
        run_jobs(worker)
    else if length(worker.jobs) == 1:
        worker.start_timer(0.2, run_jobs)        // milliseconds; the first one waits no longer than this
function run_jobs(worker):               // also called by the timer
    jobs = worker.jobs
    worker.jobs = []
    worker.stop_timer()
    if length(jobs) == 0:
        return
    results = sign_many(map(jobs, j => j.data))
    for i in 0..length(jobs):
        jobs[i].done(results[i])
// counted for 1,000 handshakes at once: 125 instead of 1,000 runs
// with few handshakes the timer only adds delay; needs a routine for several keys at a time
```

## envoy-161 — Create metric objects once per long-lived owner, and look them up before deriving

### Generic form
Before:
```text
function on_request(registry, cluster, status):
    name = "cluster." + cluster.name + ".rq_" + text(status)
    count_up(registry, name)             // finds or makes the counter under a lock
```
After:
```text
function make_cluster(registry, name):   // once; the cluster lives longer than its connections
    c = {name: name, rq: new_map()}
    for status in [2, 3, 4, 5]:
        set(c.rq, status, counter(registry, "cluster." + name + ".rq_" + text(status)))
    return c
function on_request(registry, cluster, status):
    add_one(get(cluster.rq, status))     // an atomic addition
// timed: 36 to 66x faster with 1 thread, 24 to 199x with 8 threads
// counters of a cluster that nobody uses exist now too, with the value 0
```

## envoy-162 — Don't allocate metrics that may never be incremented

### Generic form
Before:
```text
function make_cluster(name):
    return {name: name, stats: zeros(100)}
function count(c, k):
    c.stats[k] += 1
function read(c, k):
    return c.stats[k]
```
After:
```text
function make_cluster(name):
    return {name: name, stats: none}
function count(c, k):
    if c.stats == none:                  // threads: the one that loses the exchange frees its block
        c.stats = zeros(100)
    c.stats[k] += 1
function read(c, k):
    if c.stats == none:                  // report a 0, or alerts will miss the metric
        return 0
    return c.stats[k]
// timed to make 2,000 owners and count: 115 to 224x faster with 1% used, 11 to 36x with 10%,
// 0.87 to 1.01x when all are used; 800 bytes less for each unused owner
```

## envoy-163 — Plain atomic counters with latched deltas and a used flag

### Generic form
Before:
```text
add(n):    lock; value += n; pending += n; unlock
flush():   lock; delta = pending; pending = 0; unlock
```
After:
```text
add(n):
    atomic_add(value, n)
    atomic_add(pending, n)
    store(used, 1)
flush():
    if load(used): emit(atomic_exchange(pending, 0))       // exact delta, no lock
// slower than one atomic add; for very hot counters use one slot per thread
```

## envoy-164 — Per-thread caches in front of a locked metrics store

### Generic form
Before:
```text
function get(key):
  lock_shared(mutex)
  entry = map.find(key)
  unlock_shared(mutex)
  if entry is none:
    entry = create_under_exclusive_lock(key)   // rechecks the map
  return entry
```
After:
```text
function get(key, my_cache):              // my_cache belongs to one worker
  entry = my_cache.find(key)
  if entry is not none: return entry        // nearly always
  lock_shared(mutex)
  entry = map.find(key)
  unlock_shared(mutex)
  if entry is none:
    entry = create_under_exclusive_lock(key)   // rechecks the map
  my_cache.insert(key, entry)
  return entry
```

## envoy-165 — Per-thread histograms swapped and merged off the hot path

### Generic form
Before:
```text
function record(h, v):
    lock(h.mutex)                        // all threads, for each value
    h.bins[bin_of(v)] += 1
    unlock(h.mutex)
```
After:
```text
function record(w, v):                   // on the worker w; w.bins[0] and w.bins[1] start with zeros
    w.bins[w.active][bin_of(v)] += 1     // nobody else writes here: no lock
function swap_bins(w):                   // runs on the worker, between two events
    w.active = 1 - w.active
    return w.bins[1 - w.active]
function flush_all(workers, total):      // on the main thread, never two at the same time
    for w in workers:
        idle = ask_worker(w, swap_bins)  // returns when the worker has done it
        for i in 0..len(idle):
            total[i] += idle[i]
            idle[i] = 0                  // ready for the next swap
// 1 thread 7.8x, 8 threads all the time at it 520x
// memory: 2 x workers x histograms x bins; make those that nobody uses only at the first value
```

## envoy-166 — Bracket metric flushes so sinks write once

### Generic form
Before:
```text
function flush_metrics(store, sinks):
    for m in store:
        for s in sinks:
            send_packet(s, format(m))    // a system call for each metric and sink
```
After:
```text
function flush_metrics(store, sinks):
    texts = []
    for m in store:
        append(texts, format(m))         // once for all sinks
    for s in sinks:
        s.buffer = []
        s.used = 0
        for t in texts:
            if s.used + len(t) > PACKET and s.used > 0:
                send_packet(s, s.buffer)
                s.buffer = []
                s.used = 0
            append(s.buffer, t)
            s.used += len(t)
        if s.used > 0:
            send_packet(s, s.buffer)
// counted, 1,000 metrics of 20 to 60 bytes, packets of 1,400: 33x fewer calls
// very large stores: stream in parts, or the memory for all texts is needed at once
```

## envoy-167 — Iterate the authoritative store instead of snapshotting it

### Generic form
Before:
```text
function export_all(store, out):
    list = []
    for m in values(store):              // a copy of every name and value first
        append(list, {name: copy_of(m.name), value: m.value})
    for m in list:
        append(out, line(m))
```
After:
```text
function for_each(store, size, item):    // under the lock of the store
    size(length(store))
    for m in values(store):
        item(m)
function export_all(store, out):
    for_each(store, n => reserve(out, n), m => append(out, line(m)))
// timed: 1.5 to 2x faster; nobody can add a metric meanwhile, so keep the work for each item short
```

## envoy-168 — Maintain the exported subset at creation time

### Generic form
Before:
```text
function export_all(store):
    for m in store.all:
        if is_exported(m.name):          // pattern matching for every metric at every flush
            write_metric(m)
```
After:
```text
function add_metric(store, m):
    append(store.all, m)
    if is_exported(m.name):              // once: the name and the rules do not change
        append(store.exported, m)
function set_rules(store):               // when the rules do change
    store.exported = []
    for m in store.all:
        if is_exported(m.name):
            append(store.exported, m)
function export_all(store):
    for m in store.exported:
        write_metric(m)
// counted, 10,000 metrics, 300 exported, 100 flushes: 100x fewer matches
```

## envoy-170 — Prefilter regexes by literal prefix and required substring

### Generic form
Before:
```text
for name in names:
    for rule in rules: if rule.regex matches name: apply(rule, name)
```
After:
```text
buckets = rules grouped by the literal first token of their pattern
for name in names:
    for rule in buckets[first token of name]:
        if name does not contain rule.required_text: continue     // cheap reject
        if rule.regex matches name: apply(rule, name)
// a pattern without a literal first token must be tried for every name
```

## envoy-171 — Tiered inclusion matching with memoized and definitive fast paths

### Generic form
Before:
```text
function wanted(rules, name):            // for each new metric or event
    for p in rules.patterns:             // the dear tests first
        if matches(p, name):
            return true
    for x in rules.prefixes:
        if starts_with(name, x):
            return true
    return false
```
After:
```text
function wanted(rules, name, known):     // known: map, only for answers that needed the patterns
    for x in rules.prefixes:
        if starts_with(name, x):
            return true                  // definitive, nothing to remember
    if length(rules.patterns) == 0:
        return false
    r = get(known, name)
    if r == none:
        r = false
        for p in rules.patterns:
            if matches(p, name):
                r = true
                break
        if length(known) >= 10000:       // names may never end
            clear(known)
        set(known, name, r)
    return r
// timed, the decision alone: 7.9 to 8.1x faster with 50 patterns, but 0.4 to 0.8x with 3 and 0.2 to 0.3x with
// one prefix, where the tests cost less than the map; for fixed kinds one bit each is 6 to 34x faster
```

## envoy-172 — Do tracing work only for spans that will be exported

### Generic form
Before:
```text
function handle(tracer, req):
    tags = new_map()
    for level in [tracer.tags, req.route.tags]:    // later levels win
        for k, v in level:
            set(tags, k, v)
    set(tags, "path", describe(req))
    if req.sampled:
        append(tracer.out, tags)
```
After:
```text
function handle(tracer, req):
    if not req.sampled:                  // known at the start of the request
        return
    span = new_map()
    for level in [tracer.tags, req.route.tags]:
        for k, v in level:
            set(span, k, v)              // straight into the span, no map in between
    set(span, "path", describe(req))
    append(tracer.out, span)
// timed with events of which 9 to 17% were kept: 7.8 to 15.6x faster than text made first and thrown away
// (3.3x with 50 patterns to match); of no use when the decision falls at the end of the request
```

## envoy-174 — Bound metric cardinality

### Generic form
Before:
```text
function count(c, label):
    if c.values[label] == none:
        c.values[label] = 0              // a new series for every value that a client invents
    c.values[label] += 1
```
After:
```text
function setup(c, known):                // the values that the configuration can produce
    for label in known:
        c.values[label] = 0
    c.other = 0
function count(c, label):
    if c.values[label] == none:
        c.other += 1
    else:
        c.values[label] += 1
// counted, 100,000 requests with 5,150 different values, 20 of them known: 21 series instead of 5,150
```

## envoy-175 — Skip a periodic job while the previous run is still going

### Generic form
Before:
```text
function on_timer(j):
    start_job(j)                         // may start before the last one has finished
```
After:
```text
function on_timer(j):                    // j.busy starts as false
    if swap(j.busy, true):
        j.skipped += 1                   // shown as a metric: the interval is too short
        return
    start_job(j)
function on_done(j):                     // also after an error, or it never runs again
    store(j.busy, false)
// simulated, every 10 s, 1 run in 5 takes 35 s: at most 1 at a time instead of 4
```

## envoy-176 — Benchmarks and memory budgets enforced in CI

### Generic form
Before:
```text
# allocations are looked at only when someone suspects a problem
run profiler program big_input
```
After:
```text
counts = {}
for file in FIXED_INPUTS {
  reset(counting_allocator)
  program(file)
  counts[file] = [counting_allocator.allocations, counting_allocator.reallocations]
}
write("allocations.txt", counts)
fail_if_changed("allocations.txt")         # the difference is part of the review
```

### curl 44312b4b11 2026-01-12 · `lib/urldata.h`
Signal: a large, rarely used sub-structure embedded by value inside a frequently allocated handle struct, inflating every instance, with a size limit test that allows the bloat
Source: https://github.com/curl/curl/commit/44312b4b11 (curl)
Before:
```c
struct UserDefined {
  /* ... */
  struct curl_httppost *httppost;  /* linked list of old POST data */
  curl_mimepart mimepost;  /* MIME/POST data. (~440 bytes) */
  /* ... */
};

/* init of every handle */
Curl_mime_initpart(&set->mimepost);

#define IS_MIME_POST(a) ((a)->set.mimepost.kind != MIMEKIND_NONE)

/* unit test */
#define MAX_CURL_EASY           5850
```
After:
```c
struct UserDefined {
  /* ... */
  struct curl_httppost *httppost;  /* linked list of old POST data */
  curl_mimepart *mimepostp;  /* MIME/POST data. */
  /* ... */
};

/* allocated only when the option is set */
static CURLcode setopt_mimepost(struct Curl_easy *data, curl_mime *mimep)
{
  struct UserDefined *s = &data->set;
  if(!s->mimepostp) {
    s->mimepostp = curlx_malloc(sizeof(*s->mimepostp));
    if(!s->mimepostp)
      return CURLE_OUT_OF_MEMORY;
    Curl_mime_initpart(s->mimepostp);
  }
  return Curl_mime_set_subparts(s->mimepostp, mimep, FALSE);
}

#define IS_MIME_POST(a) \
  ((a)->set.mimepostp && ((a)->set.mimepostp->kind != MIMEKIND_NONE))

/* unit test */
#define MAX_CURL_EASY           5370
```
