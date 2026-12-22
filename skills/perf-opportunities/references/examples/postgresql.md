# Before/after examples for postgresql cards (13 cards)

Each `## <card id>` section holds one or more examples. A "Generic form" example is language-neutral pseudocode of the technique; the others are real changes, cut down to the lines that show the technique and distilled from the cited commits, not verbatim. Fetch one card's examples with:
awk '/^## postgresql-NNN /{p=1;print;next} /^## /{p=0} p' postgresql.md

## postgresql-002 — Keep O(1) handles: tail pointers, stored lengths and back links

### Generic form
Before:
```text
function append(queue, item):
    if queue.head is null: queue.head = item; return
    node = queue.head
    while node.next: node = node.next      # walks whole queue
    node.next = item
```
After:
```text
function append(queue, item):
    if queue.tail: queue.tail.next = item
    else: queue.head = item
    queue.tail = item
# sorted insert: check the tail first; start from that stream's last node
```

## postgresql-007 — Engineer the hash table: a well-mixing hash, power-of-two buckets, open addressing

### Generic form
Before:
```text
hash(k) = k[0]*73856093 xor k[1]*19349663 xor k[2]*83492791
p = hash(k) mod table_size           // low bits barely vary for
                                     // structured keys
```
After:
```text
// k holds 3 unsigned 32-bit values; 64-bit wrapping arithmetic
h = (k[0] | (k[1] << 32)) * 0x9E3779B97F4A7C15
h = h xor (h >> 32)
h = (h xor k[2]) * 0xD6E8FEB86659FD93
h = h xor (h >> 32)
p = h & (table_size - 1)             // table_size is a power of two
```

## postgresql-011 — Make each sort comparison cheap

### Generic form
Before:
```text
library_sort(array, count, element_size, compare_callback)
```
After:
```text
SORT_TEMPLATE(array, count, ElementType, (a.key > b.key) - (a.key < b.key))
# expands to an in-place quicksort with the comparison expression inlined,
# typed swaps, median-of-3 pivot, explicit small stack, small ranges finished directly
```

## postgresql-017 — Seek instead of scan: skip scan and skip-ahead intersection

### Generic form
Before:
```text
advance two cursors one element at a time until both inputs end
```
After:
```text
j = 0
for x in the sparse input a:
    step = 1
    while b[j + step - 1] < x: j += step; step *= 2     // bounds checked
    j = lower_bound(b[j .. j+step], x)
    if b[j] == x: emit x
```

## postgresql-021 — Use sublinear, byte-wise and backtrack-free text algorithms

### Generic form
Before:
```text
for i in 0..=len(h)-len(p):
    j = 0
    while j < len(p) and h[i+j] == p[j]: j += 1
    if j == len(p): return i
```
After:
```text
m = len(p); shift[all bytes] = m
for j in 0..m-1: shift[p[j]] = m-1-j
i = 0
while i + m <= len(h):
    c = h[i+m-1]
    if c == p[m-1] and h[i .. i+m] == p: return i
    i += shift[c]                      // skips up to m bytes
// pays for long needles, or a common first byte
```

## postgresql-029 — Use monotonicity and ranges to stop early

### Generic form
Before:
```text
number every row of every partition
keep the rows with row_number <= 3
```
After:
```text
for each partition:
    row_number = 1
    while in partition:
        if row_number > 3:               // can only grow, so the rest fails too
            skip to the next partition;  break
        emit(row);  row_number += 1
```

## postgresql-034 — Compile expression trees into flat step programs with specialized steps

### Generic form
Before:
```text
eval(node, row):
    match node.kind:
        COLUMN: return row[node.col]
        CONST:  return node.value
        ADD:    return eval(node.left, row) + eval(node.right, row)
        LESS:   return eval(node.left, row) < eval(node.right, row)
```
After:
```text
// once: write the tree in post-order into a flat array of steps
// per row:
for s in steps:
    match s.kind:
        COLUMN: push row[s.col]
        CONST:  push s.value
        ADD:    y = pop;  top = top + y
        LESS:   y = pop;  top = (top < y)
return top
```

## postgresql-038 — Aggregate by hashing and spill only what does not fit

### Generic form
Before:
```text
sort rows by key                         // O(n log n)
scan, adding up each run of equal keys
```
After:
```text
table = empty hash table
for row in rows:
    slot = table.find_or_insert(row.key)
    slot.sum += row.value
emit all slots
// over the memory limit: keep updating existing groups and write rows of new
// groups to partitions by hash.  Sorting wins on sorted input or nearly unique keys
```

## postgresql-063 — Pay setup once per batch, plan or command, not per item

### Generic form
Before:
```text
for frame in frames:
    value = evaluate_text("expression text", variables)   # tokenises each time
    coefs = build_filter_vectors(params); apply(coefs); free(coefs)
```
After:
```text
compiled = parse("expression text")        # once: tree
coefs = build_filter_vectors(params)       # once: kept in context
for frame in frames:
    value = evaluate(compiled, variables)
    apply(coefs)
```

## postgresql-086 — Shrink static lookup tables: narrower element types, sparse storage

### Generic form
Before:
```text
const zero_weights: 192 bytes of zeros
const zero_block:   256 bytes of zeros
const cost_row[levels][32]: 16-bit            // only 17 entries of each row are used
```
After:
```text
const zero: 256 bytes of zeros, aligned to 64  // the maximum over all users
zero_weights = view of zero
zero_block   = view of zero
const cost_row[levels][17]: 16-bit
```

### liquid-dsp 801b0ad9a 2011-07-19 · `src/utility/src/count_bits.c`
Signal: a lookup table of small counts or flags (values under 256) declared with int or wider elements and without const.
Source: https://github.com/jgaeddert/liquid-dsp/commit/801b0ad9a (MIT)
Before:
```c
// number of ones in a byte
unsigned int liquid_c_ones[256] = {
    0, 1, 1, 2, 1, 2, 2, 3, 1, 2, 2, 3, 2, 3, 3, 4,
    /* ... */
    4, 5, 5, 6, 5, 6, 6, 7, 5, 6, 6, 7, 6, 7, 7, 8
};
unsigned char liquid_c_ones_mod2[256] = { /* ... */ };
```
After:
```c
// auto-generated file (do not edit)
unsigned const char liquid_c_ones[256] = {
    0, 1, 1, 2, 1, 2, 2, 3, 1, 2, 2, 3, 2, 3, 3, 4,
    /* ... */
    4, 5, 5, 6, 5, 6, 6, 7, 5, 6, 6, 7, 6, 7, 7, 8};
unsigned const char liquid_c_ones_mod2[256] = { /* ... */ };
```

### Opus c1ca587d 2010-05-15 · `libcelt/modes.c`
Signal: A large constant array declared as int (or another wide type) whose literal values all fit in 0..255.
Source: https://github.com/xiph/opus/commit/c1ca587d (BSD-3-Clause)
Before:
```c
#define BITALLOC_SIZE 12
static const int band_allocation[BARK_BANDS*BITALLOC_SIZE] =
   {  4,  0,  0,  0,  0,  0,  0,  0,  0,  0, /* ... */
      2,  2,  1,  1,  2,  2,  1,  1,  1,  1, /* ... */
      /* ... all values small ... */
   };
```
After:
```c
#define BITALLOC_SIZE 12
static const unsigned char band_allocation[BARK_BANDS*BITALLOC_SIZE] =
   {  4,  0,  0,  0,  0,  0,  0,  0,  0,  0, /* ... */
      2,  2,  1,  1,  2,  2,  1,  1,  1,  1, /* ... */
      /* ... all values small ... */
   };
```

### Opus 41a5593c 2010-07-08 · `libcelt/kiss_fft.c` · `kiss_fft_alloc_twiddles`
Signal: An index or permutation array, sized by a transform length that is always small, stored with a full machine-word element type.
Source: https://github.com/xiph/opus/commit/41a5593c (BSD-3-Clause)
Before:
```c
struct kiss_fft_state {
    int nfft;
    int factors[2*MAXFACTORS];
    int *bitrev;
    kiss_twiddle_cpx *twiddles;
};
/* ... */
st->bitrev = (int*)KISS_FFT_MALLOC(sizeof(int)*nfft);
compute_bitrev_table(0, st->bitrev, 1, 1, st->factors, st);
```
After:
```c
struct kiss_fft_state {
    int nfft;
    int factors[2*MAXFACTORS];
    celt_int16 *bitrev;
    kiss_twiddle_cpx *twiddles;
};
/* ... */
st->bitrev = (celt_int16*)KISS_FFT_MALLOC(sizeof(celt_int16)*nfft);
compute_bitrev_table(0, st->bitrev, 1, 1, st->factors, st);
```

## postgresql-125 — Vector-scan for rare special bytes and bulk-copy the clean chunks

### Generic form
Before:
```text
for i in 0..n
    if i >= 2 and src[i] <= 3 and dst[p-2] == 0 and dst[p-1] == 0
        dst[p] = 3; p += 1
    dst[p] = src[i]; p += 1
```
After:
```text
// dst has room for the worst case of n * 3 / 2 bytes
i = 0; p = 0
while i < n
    // two neighbouring zeros, the last one before the end of the block, can trigger an escape
    if i >= 2 and i + 16 <= n and no k in i-2 .. i+13 has src[k] == 0 and src[k+1] == 0
        copy 16 bytes from src + i to dst + p
        i += 16; p += 16
    else
        if i >= 2 and src[i] <= 3 and dst[p-2] == 0 and dst[p-1] == 0
            dst[p] = 3; p += 1
        dst[p] = src[i]; p += 1; i += 1
```

## postgresql-129 — Inline the small case before dispatch, and delete micro-optimizations that no longer pay

### Generic form
Before:
```text
function find(data, n, key):       // compiled for WIDE, not inlined
  if n < 32: return find_short(data, n, key)
  ... wide vector loop ...
```
After:
```text
inline function find(data, n, key):  // plain code, inlines in callers
  if n < 32: return find_short(data, n, key)
  return find_wide(data, n, key)

function find_wide(data, n, key):    // compiled for WIDE
  ... wide vector loop ...
```

## postgresql-153 — Use change counters: lock-free readers and reuse of unchanged results

### Generic form
Before:
```text
read:  lock(m); copy = data; unlock(m)
write: lock(m); data = new; unlock(m)
```
After:
```text
write (writers serialised by a lock):
    store(seq, seq + 1);  release_fence()    // odd: in progress
    store the words of data, relaxed atomic
    store_release(seq, seq + 1)              // even again
read:
    repeat:
        s = load_acquire(seq);  if s is odd: retry
        copy = the words of data, relaxed atomic
        acquire_fence()
    until load(seq) == s
    use copy
```
