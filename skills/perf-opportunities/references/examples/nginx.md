# Before/after examples for nginx cards (8 cards)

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
