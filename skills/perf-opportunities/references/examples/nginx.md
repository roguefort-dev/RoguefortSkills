# Before/after examples for nginx cards (2 cards)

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

## nginx-066 — Don't zero memory you are about to overwrite

### Opus 4a4a5464 2011-08-29 · `libcelt/os_support.h` · `celt_alloc`
Signal: A generic allocation wrapper that always calls calloc even though its callers initialise the memory themselves.
Source: https://github.com/xiph/opus/commit/4a4a5464 (BSD-3-Clause)
Before:
```c
static inline void *celt_alloc (size_t size)
{
   return calloc(size,1);
}
static inline void *celt_alloc_scratch (size_t size)
{
   /* Scratch space doesn't need to be cleared */
   return calloc(size,1);
}
```
After:
```c
static inline void *celt_alloc (size_t size)
{
   return malloc(size);
}
static inline void *celt_alloc_scratch (size_t size)
{
   /* Scratch space doesn't need to be cleared */
   return malloc(size);
}
```
