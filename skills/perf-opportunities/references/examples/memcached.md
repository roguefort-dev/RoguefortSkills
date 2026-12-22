# Before/after examples for memcached cards (4 cards)

Each `## <card id>` section holds one or more examples. A "Generic form" example is language-neutral pseudocode of the technique; the others are real changes, cut down to the lines that show the technique and distilled from the cited commits, not verbatim. Fetch one card's examples with:
awk '/^## memcached-NNN /{p=1;print;next} /^## /{p=0} p' memcached.md

## memcached-009 — Invalidate everything in O(1) with a cutoff timestamp or generation number

### Generic form
Before:
```text
on clear():
    for i in 0..n: slot[i] = empty       // O(n)
on access(i):
    use(slot[i])
```
After:
```text
on clear():
    generation += 1                      // O(1)
on access(i):
    if slot[i].generation != generation:
        slot[i] = empty; slot[i].generation = generation
    use(slot[i])
// a plain clear is faster when most slots are used each round
```

## memcached-056 — Use a segmented LRU with lazy, flag-based promotion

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
on hit(e):   e.active = 1                 // no relink
on insert(e): push_front(hot, e)
on evict():
    while hot over its share:
        e = pop_back(hot); move e to (e.active ? warm : cold); e.active = 0
    while warm over its share:
        e = pop_back(warm); move e to (e.active ? warm : cold); e.active = 0
    e = pop_back(cold)
    if e.active: e.active = 0; push_front(warm, e); retry
    return e
```

## memcached-129 — Tokenize once, in place, into a compact offset index

### Generic form
Before:
```text
tokens = split(line, ' ')                // allocates and copies each token
```
After:
```text
tokens = fixed array of (offset, length), 16 bits each;  n = 0
inside = false
for i in 0..length(line):
    if line[i] == ' ':
        if inside: tokens[n] = (start, i - start);  n += 1;  inside = false
        if n == capacity: stop
    else if not inside: start = i;  inside = true
if inside: tokens[n] = (start, length(line) - start);  n += 1
// the line is not changed, so it can be forwarded as is
```

## memcached-142 — Distribute keys with cheap, stable hashing, and co-locate related keys

### Generic form
Before:
```text
pick(key): return key mod servers       // nearly all keys move on resize
```
After:
```text
pick(key, servers):                     // no table
    b = -1;  j = 0
    while j < servers:
        b = j
        key = wrapping(key * 2862933555777941757 + 1)
        j = floor((b + 1) * 2^31 / ((key >> 33) + 1))
    return b                            // -1 when there are no servers
// servers can only be added or removed at the end of the list
// with key tags, hash only the tag so related keys share a server
```
