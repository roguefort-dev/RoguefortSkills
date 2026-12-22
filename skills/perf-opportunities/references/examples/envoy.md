# Before/after examples for envoy cards (29 cards)

Each `## <card id>` section holds one or more examples. A "Generic form" example is language-neutral pseudocode of the technique; the others are real changes, cut down to the lines that show the technique and distilled from the cited commits, not verbatim. Fetch one card's examples with:
awk '/^## envoy-NNN /{p=1;print;next} /^## /{p=0} p' envoy.md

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
