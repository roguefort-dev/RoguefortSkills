# Before/after examples for nginx cards (3 cards)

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

## nginx-046 — Allocate from per-lifetime regions with a bump pointer and free them all at once

### Generic form
Before:
```text
for each object of the request: p = heap_allocate(size)
at request end: for each object: free(p)
```
After:
```text
alloc(arena, size):
    p = align(arena.next)
    if p + size > arena.end: return allocate_from_new_block(arena, size)
    arena.next = p + size
    return p
at request end: release the arena's blocks    // no per-object free
```
