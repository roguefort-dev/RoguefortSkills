# Before/after examples for memcached cards (2 cards)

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
