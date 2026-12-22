# Before/after examples for memcached cards (9 cards)

Each `## <card id>` section holds one or more examples. A "Generic form" example is language-neutral pseudocode of the technique; the others are real changes, cut down to the lines that show the technique and distilled from the cited commits, not verbatim. Fetch one card's examples with:
awk '/^## memcached-NNN /{p=1;print;next} /^## /{p=0} p' memcached.md

## memcached-003 — Pre-size structures when the final size is known, and switch growth off

### Generic form
Before:
```text
table = growable(initial_capacity)
for item in items:
    if table.full(): table.grow_and_move()   # copies everything so far
    table.insert(item)
```
After:
```text
table = with_capacity(expected_count)
for item in items:
    table.insert(item)                   # no growth on this path
# export the fill level: a low estimate must be noticed
```

## memcached-008 — Replace timers with on-access evaluation of time-based state

### Generic form
Before:
```text
function on_tick(c, now):
    for e in c.entries:
        if e.deadline <= now: e.alive = false
function get(c, k):
    if c.entries[k].alive: return c.entries[k].value
    return none
```
After:
```text
function get(c, k, now):                     // no work per tick
    if c.entries[k].deadline > now: return c.entries[k].value
    return none
// 1,024 entries: 165-200x with 8 reads per tick, 2.3-3x with 1,024
// entries that are never read keep their memory: add eviction or a slow background sweep
```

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

## memcached-045 — Choose when to carve a fresh page: lazy bump pointer or one-time pre-split

### Generic form
Before:
```text
addPage(page):
    for i in 0..CAP: push(free, page + i*ITEM)    # touches every item
take():
    return pop(free)                              # NONE when empty
```
After:
```text
addPage(page):                  # called only when carved == CAP
    current = page; carved = 0
take():
    if free is not empty: return pop(free)
    if carved == CAP: return NONE
    item = current + carved*ITEM
    carved += 1
    return item
# initially carved = CAP; an extra test per take, no page pre-touch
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

## memcached-081 — Use atomics to avoid a lock, but drop them once a lock already covers the field

### Generic form
Before:
```text
lock(item.lock)
item.finished = true
unlock(item.lock)
lock(global_lock)
atomic_decrement(remaining)
schedule_next()
unlock(global_lock)
```
After:
```text
lock(global_lock)              // protects finished + remaining
item.finished = true
remaining -= 1
schedule_next()
unlock(global_lock)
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

## memcached-145 — Log by writing compact binary records into per-thread buffers drained by a background formatter

### Generic form
Before:
```text
log(event):
    lock
    append(output, format(event))        // formatting on the request path
    unlock
```
After:
```text
log(event):                              // one ring per thread, one writer
    if write_pos - load_acquire(read_pos) == CAPACITY: dropped += 1;  return
    ring[write_pos % CAPACITY] = { event id, raw fields }
    store_release(write_pos, write_pos + 1)
background thread:
    for each ring:
        end = load_acquire(write_pos)
        for r in read_pos..end: append(output, format(ring[r % CAPACITY]))
        store_release(read_pos, end)
```
