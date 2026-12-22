# Before/after examples for varnish cards (7 cards)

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
