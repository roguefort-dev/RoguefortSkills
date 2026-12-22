# Before/after examples for nginx cards (13 cards)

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

## nginx-005 — Embed list links in the object so one node can sit in several structures

### curl 09b9fc9009 2013-08-02 · `lib/multi.c` · `curl_multi_add_handle`
Signal: a container allocates a separate tracking node for every object added to it, holding the list links and per-member state plus a pointer back to the object, although every object always gets exactly one such node.
Source: https://github.com/curl/curl/commit/09b9fc9009 (curl)
Before:
```c
struct Curl_one_easy {
  struct Curl_one_easy *next;
  struct Curl_one_easy *prev;
  struct SessionHandle *easy_handle;
  struct connectdata *easy_conn;
  CURLMstate state;
  /* ... */
};
struct Curl_multi {
  struct Curl_one_easy easy;  /* circular list sentinel */
  /* ... */
};

/* in curl_multi_add_handle(): */
easy = calloc(1, sizeof(struct Curl_one_easy));
if(!easy)
  return CURLM_OUT_OF_MEMORY;
easy->next = &multi->easy;
easy->prev = multi->easy.prev;
multi->easy.prev = easy;
easy->prev->next = easy;

/* in curl_multi_remove_handle(): */
free(easy);
```
After:
```c
struct SessionHandle {
  struct Curl_one_easy *next;
  struct Curl_one_easy *prev;
  struct SessionHandle *easy_handle;
  struct connectdata *easy_conn;
  CURLMstate mstate;
  /* ... rest of the handle ... */
};
#define Curl_one_easy SessionHandle
struct Curl_multi {
  struct Curl_one_easy *easyp;
  struct Curl_one_easy *easylp; /* last node */
  /* ... */
};

/* in curl_multi_add_handle(): */
easy = data;
easy->next = NULL;
if(multi->easyp) {
  struct Curl_one_easy *last = multi->easylp;
  last->next = easy;
  easy->prev = last;
  multi->easylp = easy;
}
else {
  easy->prev = NULL;
  multi->easylp = multi->easyp = easy;
}

/* in curl_multi_remove_handle(): no free */
```

## nginx-009 — Longest-prefix match: radix tree, or a direct-index first level plus short range lists

### Generic form
Before:
```text
function f(rules, x):                // longest prefix that matches address x
    best = none;  longest = -1
    for r in rules:
        if x >> (BITS - r.len) == r.addr >> (BITS - r.len) and r.len > longest:
            best = r.value;  longest = r.len
    return best
```
After:
```text
// build: cut the address space where the winning rule changes; first[t] = index of the first
// range with top bits t (every t starts one, first[] has a final end entry);
// ranges = (lowest low part, value), ascending
function f(first, ranges, x):          // BITS = 32, LOW = 16 for IPv4
    i = first[x >> LOW];  end = first[(x >> LOW) + 1]
    low = x & ((1 << LOW) - 1)
    while i + 1 < end and ranges[i+1][0] <= low: i += 1    // usually zero or one step
    return ranges[i][1]
// 7x with 20 rules, 225x with 1000; costs 2^16 slots, rebuild on change
// if many ranges share one top part, binary-search between i and end
// a bit-by-bit trie updates in place: 12-16x with 1000 rules, but 0.6x with 20
```

## nginx-010 — Match hierarchical wildcards with per-label nested hashes, not regexes

### Generic form
Before:
```text
function f(suffixes, host):          // suffix "example.com" stands for *.example.com
    best = none;  longest = 0
    for i in 0..length(suffixes):      // or one regular expression per rule
        if host.endswith("." + suffixes[i]) and length(suffixes[i]) > longest:
            best = i;  longest = length(suffixes[i])
    return best
```
After:
```text
function f(root, host):                // e.child: hash from label to node; e.value: rule or none
    e = root;  best = none;  end = length(host)
    while true:
        start = host.rfind(".", 0, end) + 1        // last label not yet used
        label = host[start : end]
        if label not in e.child: return best
        e = e.child[label]
        if start == 0: return best         // * needs at least one more label on the left
        if e.value is not none: best = e.value     // deeper = more specific
        end = start - 1
// look exact names up in a plain hash first
// cost depends on the labels in the host, not on the number of rules
// 2x with 50 rules, 190x with 5000, slower with 5 (0.26x)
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

## nginx-017 — Find an unknown limit by doubling until failure, then binary search

### Generic form
Before:
```text
q = max_quant
while estimate_bits(q) > budget and q < 127:
    q += 1
```
After:
```text
if estimate_bits(max_quant) <= budget: return max_quant
lo = max_quant; step = 1                 # lo always fails
while lo + step < 127 and estimate_bits(lo + step) > budget:
    lo += step; step *= 2
hi = min(lo + step, 127)
while hi - lo > 1:
    mid = (lo + hi) / 2
    if estimate_bits(mid) > budget: lo = mid else: hi = mid
return hi
```

## nginx-020 — Carry progress across calls instead of restarting from the beginning

### Generic form
Before:
```text
on_more_data(buffer):
  i = 0
  while i < buffer.length:
    if is_terminator(buffer[i]): return i
    i += 1
  return NOT_FOUND            # next call rescans everything
```
After:
```text
on_more_data(buffer):
  i = state.scanned
  while i < buffer.length:
    if is_terminator(buffer[i]): state.scanned = 0; return i
    i += 1
  state.scanned = i
  return NOT_FOUND
```

## nginx-032 — Do not recompute what another layer already computes

### Generic form
Before:
```text
data = library.decode(block)               # hashes data inside
digest = hash(digest, data)                # and hashed again here
```
After:
```text
data = library.decode(block, skipDigest)   # the caller owns the digest
digest = hash(digest, data)
```

## nginx-039 — Use the free low bits of aligned pointers as tags

### Generic form
Before:
```text
struct Leaf
    data[...]
    next: pointer; prev: pointer
    count: u16; mode: u8              // plus padding
```
After:
```text
struct Leaf aligned to 512            // low 9 bits of its address are zero
    data[...]                         // gains the space of count, mode, padding
    next_tagged: next | mode
    prev_tagged: prev | count         // count < 512
count = prev_tagged & 511
prev  = prev_tagged & ~511
```

## nginx-048 — Return small churned objects to a free list inside the arena

### Generic form
Before:
```text
acquire():
  return heap_alloc(RECORD)

release(r):
  heap_free(r)
```
After:
```text
acquire():
  if free_head != NONE:
    r = free_head; free_head = r.link    // link reuses a dead field
    return r                             // contents are stale
  return arena.emplace_back()

release(r):
  r.link = free_head; free_head = r

finish():
  arena.destroy()
```

## nginx-054 — Put bounded data on the stack, inline, or in static storage

### Generic form
Before:
```text
sizes = allocate(count * element_size)   # count is at most 256
parse(sizes)
free(sizes)
data = builder.close_and_copy_out()      # allocate + copy even for 20 bytes
```
After:
```text
sizes = fixed array of 256 on the stack
parse(sizes)
data = builder.view_internal()           # points into builder's own buffer
use(data)
builder.release()
```

## nginx-089 — Put the common case first, and measure what "common" really is

### Generic form
Before:
```text
loop:
    code = decode()
    if code == ESCAPE: read long form
    else if code == END: break
    else: normal run/level
    if position > limit: error               # every symbol
```
After:
```text
# coefficients are stored at position & MASK, so a bad run stays inside the block
loop:
    code = decode()
    if code is normal:                       # tested first, falls through
        normal run/level
    else if code == END: break
    else: read long form                     # escape last
after loop: if position > limit: error     # once
```

## nginx-095 — Write primitives specialised to your data (ASCII, short lengths, binary keys)

### Generic form
Before:
```text
for c in text:
  if not lib_is_alnum(c) and c != '_':     // "C" locale
    out.push(BACKSLASH)
  out.push(c)
```
After:
```text
for c in text:
  if (c < 'a' or c > 'z') and (c < 'A' or c > 'Z')
     and (c < '0' or c > '9') and c != '_':
    out.push(BACKSLASH)
  out.push(c)
```
