# Before/after examples for libuv cards (4 cards)

Each `## <card id>` section holds one or more examples. A "Generic form" example is language-neutral pseudocode of the technique; the others are real changes, cut down to the lines that show the technique and distilled from the cited commits, not verbatim. Fetch one card's examples with:
awk '/^## libuv-NNN /{p=1;print;next} /^## /{p=0} p' libuv.md

## libuv-006 — Stop scanning once the known number of hits is found

### Generic form
Before:
```text
function dispatch(slots, ready):     // walks every slot although `ready` says how many are set
    out = []
    for i in 0..len(slots):
        if slots[i] != 0: out.append(i)
    return out
```
After:
```text
function dispatch(slots, ready):     // ready is the exact number of set slots
    out = []
    if ready == 0: return out
    for i in 0..len(slots):
        if slots[i] != 0:
            out.append(i)
            ready -= 1
            if ready == 0: return out
    return out
// 8-43x when the set slots are near the front, 1.6x when 3 are anywhere
// loses to a vectorised full scan: 0.3x with AVX-512 for 3 anywhere, 0.63x and 0.15x when all are set
```

## libuv-020 — Store booleans as bits in one flags word, and overlap bits whose meanings are mutually exclusive

### Generic form
Before:
```text
function idle(h):                    // eight separate integers per handle, three tested here
    return h.closing == 0 and h.reading == 0 and h.writing == 0
function set_reading(h, on): h.reading = on
```
After:
```text
CLOSING = 1; READING = 2; WRITING = 4
function idle(h):                    // one load, one test for any of the three
    return (h.flags & (CLOSING | READING | WRITING)) == 0
function set_reading(h, on):
    h.flags = h.flags & ~READING
    if on != 0: h.flags = h.flags | READING
// testing three states: 3.3-14x over arrays of handles
// setting one flag becomes a read-modify-write, unsafe if another thread writes a different flag
```

## libuv-044 — Read before you write atomically, and use exchange when there is no retry loop

### Generic form
Before:
```text
poll():                              // called far more often than set
    if compareAndSwap(pending, true, false):
        doWork()
```
After:
```text
poll():
    if not loadRelaxed(pending): return      // line stays shared
    if exchange(pending, false):             // acquire and release
        doWork()                             // one thread wins
// a flag set a moment ago may be seen only by the next poll
```

## libuv-064 — Create helper threads lazily, with explicit stacks reserved rather than committed

### Generic form
Before:
```text
worker = create_thread(run)      // size chosen by the OS
```
After:
```text
attributes.stack_size = 1 MiB    // measured maximum + margin
worker = create_thread(run, attributes)
```
