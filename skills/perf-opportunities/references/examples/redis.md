# Before/after examples for redis cards (16 cards)

Each `## <card id>` section holds one or more examples. A "Generic form" example is language-neutral pseudocode of the technique; the others are real changes, cut down to the lines that show the technique and distilled from the cited commits, not verbatim. Fetch one card's examples with:
awk '/^## redis-NNN /{p=1;print;next} /^## /{p=0} p' redis.md

## redis-009 — Accumulate unordered, then order once

### Generic form
Before:
```text
s = ordered_tree()
for x in input: s.insert(x)       // O(log n) scattered nodes per element
return s in order
```
After:
```text
seen = hash_set(); v = []
for x in input:
    if seen.add(x): v.append(x)
sort(v)                            // sorts only the distinct values
return v
// pays when the input is heavily duplicated
```

## redis-012 — Sort only the window you return (partial sort / top-K)

### Generic form
Before:
```text
copy = a[0..n]
sort(copy)
return copy[0..k]
```
After:
```text
copy = a[0..n]
partition copy so the k smallest are in copy[0..k]   // quickselect, O(n)
sort(copy[0..k])
return copy[0..k]
// better than a heap when k is a sizeable fraction of n
```

## redis-018 — Merge-join two sorted sequences instead of seeking per element

### Generic form
Before:
```text
for x in a:
    i = lower_bound(b, x)            // full search per element
    if b[i] == x: emit x
```
After:
```text
i = j = 0
while i < len(a) and j < len(b):
    if a[i] == b[j]: emit a[i]; i += 1; j += 1
    elif a[i] < b[j]: i += 1
    else: j += 1
// for inputs of similar size
```

### liquid-dsp 33a0e8e5f 2012-07-18 · `src/matrix/src/smatrix.c` · `SMATRIX(_mul)`
Signal: two nested loops that compare every element of one sorted index list against every element of another to find matches.
Source: https://github.com/jgaeddert/liquid-dsp/commit/33a0e8e5f (MIT)
Before:
```c
T p = 0;
int set_value = 0;
for (i=0; i<nnz_a_r; i++) {
    for (j=0; j<nnz_b_c; j++) {
        if (_a->mlist[r][i] == _b->nlist[c][j]) {
            p += _a->mvals[r][i] * _b->nvals[c][j];
            set_value = 1;
        }
    }
}
```
After:
```c
T p = 0;
int set_value = 0;
i=0;
j=0;
while (i < nnz_a_row && j < nnz_b_col) {
    unsigned int ca = _a->mlist[r][i];
    unsigned int rb = _b->nlist[c][j];
    if (ca == rb) {
        p += _a->mvals[r][i] * _b->nvals[c][j];
        set_value = 1;
        i++;
        j++;
    } else if (ca < rb)
        i++;
    else
        j++;
}
```

## redis-022 — Fenwick tree for weighted pick and positional seek across partitions

### Generic form
Before:
```text
t = random(0 .. total)
s = 0
for i in 0..n:
    s += weight[i]
    if s > t: return i
```
After:
```text
update(i, d): j = i+1; while j <= n: tree[j] += d; j += j & -j
pick(): t = random(0 .. total); p = 0
    for step in powers of two from the largest <= n down to 1:
        if p + step <= n and tree[p+step] <= t:
            p += step; t -= tree[p]
    return p
// pays when weights change between picks
```

## redis-063 — Make the inner loop walk memory contiguously

### Generic form
Before:
```text
for x in 0..width:
    for y in 1..height:
        img[y * width + x] += k * img[(y - 1) * width + x]   # strides a row
```
After:
```text
for y in 1..height:
    for x in 0..width:
        img[y * width + x] += k * img[(y - 1) * width + x]   # adjacent, vectorisable
```

## redis-096 — Skip zero-initialization of memory that will be fully overwritten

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

## redis-099 — Accumulate unbounded data in a list of fixed blocks, not one huge realloc'd buffer

### Generic form
Before:
```text
append(data):
    if need > capacity: reallocate one contiguous buffer and copy it all
```
After:
```text
append(data):
    while data is not empty:
        if last block is full: add a new fixed-size block to the list
        copy what fits into the last block    // old data never moves
```

## redis-104 — Compute derived values once per request and pass them along

### Opus 7a56741b 2009-06-13 · `libcelt/celt.c` · `celt_encode_float`
Signal: Two or more functions called on the same array that each apply the same expensive transform (log, sqrt, exp) to every element before using it.
Source: https://github.com/xiph/opus/commit/7a56741b (BSD-3-Clause)
Before:
```c
compute_band_energies(st->mode, freq, bandE);
if (shortBlocks || intra_decision(bandE, st->oldBandE, nbEBands)) /* ... */;
coarse_needed = quant_coarse_energy(st->mode, bandE, /* ... */);
/* intra_decision */
for (i=0;i<len;i++) {
   celt_word16_t d = SUB16(amp2Log(eBands[i]), oldEBands[i]);
   dist = MAC16_16(dist, d,d);
}
/* quant_coarse_energy_mono */
x = amp2Log(eBands[i]);
```
After:
```c
compute_band_energies(st->mode, freq, bandE);
for (i=0;i<st->mode->nbEBands*C;i++)
   bandLogE[i] = amp2Log(bandE[i]);
if (shortBlocks || intra_decision(bandLogE, st->oldBandE, nbEBands)) /* ... */;
coarse_needed = quant_coarse_energy(st->mode, bandLogE, /* ... */);
/* intra_decision */
for (i=0;i<len;i++) {
   celt_word16_t d = SUB16(eBands[i], oldEBands[i]);
   dist = MAC16_16(dist, d,d);
}
/* quant_coarse_energy_mono */
x = eBands[i];
```

### Opus d883670b 2008-04-04 · `libcelt/cwrs.c` · `decode_comb32`
Signal: Two functions called back to back with the same parameters that each allocate and fill an identical lookup table before using it.
Source: https://github.com/xiph/opus/commit/d883670b (BSD-3-Clause)
Before:
```c
celt_uint32_t ncwrs(int _n,int _m){
   ALLOC(nc,_n+1, celt_uint32_t);
   for (i=0;i<_n+1;i++) nc[i] = 1;
   for (i=0;i<_m;i++) next_ncwrs32(nc, _n+1, 0);
   return nc[_n];
}
void cwrsi(int _n,int _m,celt_uint32_t _i,int *_x,int *_s){
   ALLOC(nc,_n+1, celt_uint32_t);
   for (j=0;j<_n+1;j++) nc[j] = 1;
   for (k=0;k<_m-1;k++) next_ncwrs32(nc, _n+1, 0);
   /* ... unrank using nc ... */
}
cwrsi(N, K, ec_dec_uint(dec, ncwrs(N, K)), comb, signs);
```
After:
```c
celt_uint32_t ncwrs_u32(int _n,int _m,celt_uint32_t *_u){
  memset(_u,0,_n*sizeof(*_u));
  for(k=1;k<_m;k++)unext32(_u,_n,2);
  return ncwrs_unext32(_n,_u);   /* leaves column _m in _u */
}
void cwrsi32(int _n,int _m,celt_uint32_t _i,int *_x,int *_s,celt_uint32_t *_u){
  /* ... unrank using _u directly ... */
}
static inline void decode_comb32(int _n,int _m,int *_x,int *_s,ec_dec *_dec){
  ALLOC(u,_n,celt_uint32_t);
  cwrsi32(_n,_m,ec_dec_uint(_dec,ncwrs_u32(_n,_m,u)),_x,_s,u);
}
```

## redis-111 — Replace a pure function over a small domain with a precomputed table

### Generic form
Before:
```text
digits = 1
while v >= 10:
    v = v / 10; digits += 1
```
After:
```text
table[0..65536] = precomputed digit counts   // built once
if v < 65536: digits = table[v]
else: digits = slow_path(v)
// only helps while inputs stay inside the table's domain
```

## redis-127 — Over-copy in fixed-size chunks inside a safety margin, then finish exactly

### Generic form
Before:
```text
for item in items:
  copyExact(dst + o, src + i, item.len)
  o = o + item.len;  i = i + item.len
```
After:
```text
# src has 16 readable bytes after its end
k = 0
while k < count and o + len[k] + 16 <= dstEnd:   # inside the margin
  for j in 0..len[k] step 16:
    copy16(dst + o + j, src + i + j)             # may overshoot
  o = o + len[k];  i = i + len[k];  k = k + 1
while k < count:                                 # close to the end
  copyExact(dst + o, src + i, len[k])
  o = o + len[k];  i = i + len[k];  k = k + 1
```

## redis-132 — Unpack bit-packed fields in parallel with byte shuffles, and port kernels to every ISA

### Generic form
Before:
```text
# 6-bit fields, 3 packed bytes -> 4 output bytes
for each group of 3 bytes:
    v = b0 | b1 << 8 | b2 << 16
    for k in 0..4: out[k] = (v >> (6 * k)) & 63
```
After:
```text
for each vector of packed groups:
    v = byte_shuffle(load(src), SPREAD)       # one group per 32-bit lane
    a = v & 0x3F
    b = (v << 2) & 0x3F00
    c = (v << 4) & 0x3F0000
    d = (v << 6) & 0x3F000000
    store(out, a | b | c | d)                 # one field per byte
```

## redis-136 — Prefetch the next node while working on the current one

### Generic form
Before:
```text
node = head
while node != NONE:
  if matches(node, wanted): return node   # real work per node
  node = node.next                        # miss starts only now
return NONE
```
After:
```text
node = head
while node != NONE:
  following = node.next
  if following != NONE: prefetch(following)
  if matches(node, wanted): return node   # overlaps the miss
  node = following
return NONE
# a loss when the comparison is trivial or the list is in cache
```

## redis-153 — Buffer in user space so you make one syscall per block, not per field

### Generic form
Before:
```text
for field in fields: write(file, field)      // one system call each
```
After:
```text
put(bytes):
    if used + length(bytes) > capacity: flush()
    if length(bytes) >= capacity: write(file, bytes)     // too big to buffer
    else: copy bytes to buffer[used..];  used += length(bytes)
flush():
    if used > 0: write(file, buffer[0 .. used]);  used = 0
for field in fields: put(field)
flush()                                      // do not lose the tail
```

## redis-165 — Parse streaming input with a cursor; compact the buffer once per batch

### Generic form
Before:
```text
on input:
    append to buffer
    while newline found, searching from the buffer start:
        handle the message
        remove it from the buffer front      // moves the rest every time
```
After:
```text
on input:
    append to buffer
    start = 0                                // scan = bytes already searched
    while newline found at p, searching from scan:
        handle buffer[start .. p]
        start = p + 1;  scan = start
    if start > 0: remove buffer[0 .. start]  // once per batch
    scan = length(buffer)                    // never search the tail again
```

## redis-185 — Serialize numbers in binary, not as decimal text

### Generic form
Before:
```text
save: for x in numbers: write decimal_text(x) and a separator
load: split the text, parse each decimal
```
After:
```text
save: for x in numbers: write the 8 bytes of x in little-endian order
load: x[i] = the 8 bytes at i * 8
// swap bytes only on big-endian hosts
```

## redis-197 — Compute all requested percentiles in one pass over the histogram

### Generic form
Before:
```text
for p in percentiles:
    walk the histogram from the start until count reaches p
```
After:
```text
order = percentiles sorted ascending
k = 0;  seen = 0
for i in 0..buckets:
    seen += histogram[i]
    while seen >= target(order[k]):      // at least 1
        result[order[k]] = i
        k += 1
        if k == number of percentiles: return
```
