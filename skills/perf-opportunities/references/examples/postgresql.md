# Before/after examples for postgresql cards (8 cards)

Each `## <card id>` section holds one or more examples. A "Generic form" example is language-neutral pseudocode of the technique; the others are real changes, cut down to the lines that show the technique and distilled from the cited commits, not verbatim. Fetch one card's examples with:
awk '/^## postgresql-NNN /{p=1;print;next} /^## /{p=0} p' postgresql.md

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

## postgresql-075 — Embed container links in the payload allocation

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

## postgresql-086 — Shrink static lookup tables: narrower element types, sparse storage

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
