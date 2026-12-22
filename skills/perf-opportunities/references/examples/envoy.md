# Before/after examples for envoy cards (16 cards)

Each `## <card id>` section holds one or more examples. A "Generic form" example is language-neutral pseudocode of the technique; the others are real changes, cut down to the lines that show the technique and distilled from the cited commits, not verbatim. Fetch one card's examples with:
awk '/^## envoy-NNN /{p=1;print;next} /^## /{p=0} p' envoy.md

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
