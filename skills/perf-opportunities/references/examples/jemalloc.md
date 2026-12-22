# Before/after examples for jemalloc cards (6 cards)

Each `## <card id>` section holds one or more examples. A "Generic form" example is language-neutral pseudocode of the technique; the others are real changes, cut down to the lines that show the technique and distilled from the cited commits, not verbatim. Fetch one card's examples with:
awk '/^## jemalloc-NNN /{p=1;print;next} /^## /{p=0} p' jemalloc.md

## jemalloc-011 — Use a cheap LCG for non-cryptographic randomness: take high bits, reject to stay unbiased

### Generic form
Before:
```text
r = heavy_generator.next()                 # large state, or a crypto source
value = r mod range                        # division, slightly biased
```
After:
```text
k = ceil(log2(range))
do:
    state = state * MULTIPLIER + INCREMENT  # 64-bit wraparound
    value = state >> (64 - k)               # top bits only
while value >= range
return value
```

## jemalloc-015 — Skip checks and preparation the source already guarantees or the next step will overwrite

### liquid-dsp f394199bd 2026-10-04 · `src/matrix/src/matrix.math.proto.c` · `matrix_mul_transpose`
Signal: a loop that zeroes an output buffer immediately before a loop nest that writes every output element by plain assignment.
Source: https://github.com/jgaeddert/liquid-dsp/commit/f394199bd (MIT)
Before:
```c
    // clear _xxT
    for (i=0; i<_m*_m; i++)
        _xxT[i] = 0.0f;

    T sum = 0;
    for (r=0; r<_m; r++) {
        for (c=0; c<_m; c++) {
            sum = 0.0f;
            for (i=0; i<_n; i++)
                sum += /* x(r,i) * x(c,i) */;
            _xxT[r*_m + c] = sum;
        }
    }
```
After:
```c
    T sum;
    for (r=0; r<_m; r++) {
        for (c=0; c<_m; c++) {
            sum = 0.0f;
            for (i=0; i<_n; i++)
                sum += /* x(r,i) * x(c,i) */;
            _xxT[r*_m + c] = sum;
        }
    }
```

### liquid-dsp 1c7f09661 2011-02-17 · `src/fec/src/fec_hamming74.c` · `fec_hamming74_decode`
Signal: a memset or zero-fill of an output array immediately before a loop that assigns or packs every element of that array.
Source: https://github.com/jgaeddert/liquid-dsp/commit/1c7f09661 (MIT)
Before:
```c
unsigned int enc_msg_len = fec_block_get_enc_msg_len(_dec_msg_len,4,7);

// clear output array
memset(_msg_dec, 0x00, _dec_msg_len*sizeof(unsigned char));

for (i=0; i<_dec_msg_len; i++) {
    liquid_unpack_array(_msg_enc, enc_msg_len, k, 7, &r0);  k += 7;
    liquid_unpack_array(_msg_enc, enc_msg_len, k, 7, &r1);  k += 7;
    s0 = hamming74_dec_gentab[r0];
    s1 = hamming74_dec_gentab[r1];
    _msg_dec[i] = (s0 << 4) | s1;
}
```
After:
```c
unsigned int enc_msg_len = fec_block_get_enc_msg_len(_dec_msg_len,4,7);

for (i=0; i<_dec_msg_len; i++) {
    liquid_unpack_array(_msg_enc, enc_msg_len, k, 7, &r0);  k += 7;
    liquid_unpack_array(_msg_enc, enc_msg_len, k, 7, &r1);  k += 7;
    s0 = hamming74_dec_gentab[r0];
    s1 = hamming74_dec_gentab[r1];
    _msg_dec[i] = (s0 << 4) | s1;
}
```

## jemalloc-047 — Represent a free-object cache as a dense pointer stack with boundary pointers

### Generic form
Before:
```text
get():  p = free_head;  free_head = p.next    // touches a cold object
put(p): p.next = free_head;  free_head = p
```
After:
```text
stack = fixed array of pointers to free objects
get():
    if top == empty_mark: refill()
    top -= 1;  return stack[top]              // the object itself is not touched
put(p):
    if top == full_mark: flush_oldest()
    stack[top] = p;  top += 1
```

## jemalloc-112 — Hand off work through a lock-free MPSC queue with one CAS per batch

### Generic form
Before:
```text
push: lock(m); list.append(node); unlock(m)
pop:  lock(m); node = list.pop(); unlock(m)
```
After:
```text
push(node):                          // any thread
    node.next = load(top)
    while not cas_release(top, node.next, node):
        node.next = load(top)
drain():                             // the single consumer
    n = exchange_acquire(top, null)
    reverse the chain n              // restores arrival order
    process every node
```

## jemalloc-136 — Back large sparse structures with demand-zero virtual memory

### Generic form
Before:
```text
table = alloc(COUNT * ENTRY)
fill(table, 0)                           # touches every page
for (i, v) in few_entries:
    table[i] = v
```
After:
```text
table = map_anonymous(COUNT * ENTRY)     # reads as zero, no memory yet
for (i, v) in few_entries:
    table[i] = v                         # only these pages become resident
```

## jemalloc-152 — Pay instrumentation costs only for sampled events

### Generic form
Before:
```text
for each event:
    start = read_clock()                 // paid by every event
    handle(event)
    elapsed = read_clock() - start
    if sampled(event): record(elapsed)
```
After:
```text
for each event:
    if sampled(event):
        start = read_clock()
        handle(event)
        record(read_clock() - start)
    else:
        handle(event)
```
