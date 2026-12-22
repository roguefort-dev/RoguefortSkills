# Before/after examples for netty cards (7 cards)

Each `## <card id>` section holds one or more examples. A "Generic form" example is language-neutral pseudocode of the technique; the others are real changes, cut down to the lines that show the technique and distilled from the cited commits, not verbatim. Fetch one card's examples with:
awk '/^## netty-NNN /{p=1;print;next} /^## /{p=0} p' netty.md

## netty-011 — Detect cycles with O(1) memory instead of a visited set

### Generic form
Before:
```text
seen = empty set
x = start
while x exists:
    if x in seen: return CYCLE
    seen.add(x)                            # hash + allocation per step
    x = next(x)
return NO_CYCLE
```
After:
```text
slow = fast = start
loop:
    repeat 2 times:
        fast = next(fast)
        if fast is none: return NO_CYCLE
        if fast == slow: return CYCLE
    slow = next(slow)
```

## netty-046 — Grow geometrically, cap the step, and use the slack you already have

### Generic form
Before:
```text
if need > capacity:
    reallocate(need)                          // or always double: up to half wasted
```
After:
```text
if need > capacity:
    if capacity < THRESHOLD: new = capacity * 2
    else:                    new = capacity + STEP   // bounds the waste
    reallocate(max(need, new))
// at very large sizes plain doubling copies less; the cap trades time for memory
```

## netty-059 — Share immutable instances for markers, empty results and defaults

### Opus 40603b2f 2010-08-25 · `libcelt/modes.c` · `celt_mode_create`
Signal: A factory function that finds a matching entry in a table of constant objects and then mallocs and memcpy's it into a fresh instance that is never modified.
Source: https://github.com/xiph/opus/commit/40603b2f (BSD-3-Clause)
Before:
```c
const CELTMode *m = NULL;
CELTMode *mode = NULL;
for (i=0;i<TOTAL_MODES;i++)
{
   if (Fs == static_mode_list[i]->Fs &&
       frame_size == static_mode_list[i]->shortMdctSize*static_mode_list[i]->nbShortMdcts)
   {
      m = static_mode_list[i];
      break;
   }
}
if (m == NULL)
   return NULL;
mode = (CELTMode*)celt_alloc(sizeof(CELTMode));
CELT_COPY(mode, m, 1);
mode->marker_start = MODEPARTIAL;
/* ... */
return mode;
```
After:
```c
for (i=0;i<TOTAL_MODES;i++)
{
   if (Fs == static_mode_list[i]->Fs &&
       frame_size == static_mode_list[i]->shortMdctSize*static_mode_list[i]->nbShortMdcts)
   {
      return (CELTMode*)static_mode_list[i];
   }
}
if (error)
   *error = CELT_BAD_ARG;
return NULL;
```

## netty-088 — Compare and hash byte strings a word at a time

### Generic form
Before:
```text
for i in 0..n:
    if a[i] != b[i]: return false
return true
```
After:
```text
i = 0
while i + 8 <= n:
    if load8(a, i) != load8(b, i): return false   // 8 bytes per compare, early exit
    i += 8
compare the remaining bytes
return true
```

## netty-095 — Power-of-two arithmetic with bit operations: clz for log2, masks instead of modulo

### Generic form
Before:
```text
function log2_floor(v):
    n = 0
    while v > 1: v >>= 1; n += 1
    return n
slot = hash % table_size
```
After:
```text
function log2_floor(v):              # v is 32-bit
    return 31 - count_leading_zeros(v | 1)
# table_size is a power of two
slot = hash & (table_size - 1)
```

## netty-103 — Decode variable-length integers branch-free, a word at a time

### Generic form
Before:
```text
loop over bytes: accumulate 7 bits, branch on the continuation bit of each byte
```
After:
```text
w = load 4 bytes little-endian at p       // needs 4 readable bytes (pad or bytewise tail)
stop = (not w) and 0x80808080
if stop == 0: handle 5-byte case
len = (count_trailing_zeros(stop) + 1) / 8
w = w and low_bytes_mask(len)
v = (w and 0x7F) | ((w >> 1) and 0x3F80) | ((w >> 2) and 0x1FC000) | ((w >> 3) and 0xFE00000)
p += len
// wins when lengths are unpredictable; branchy unrolled decode wins when one length dominates
```

## netty-104 — Shape loops by hand: fuse passes the compiler will not merge, split loops that defeat it

### Opus 3d152a5d 2008-04-15 · `libcelt/vq.c` · `alg_quant`
Signal: A function prologue containing several consecutive loops over the same N that each set or read one array.
Source: https://github.com/xiph/opus/commit/3d152a5d (BSD-3-Clause)
Before:
```c
for (j=0;j<N;j++) {
   if (X[j]>0) signx[j]=1; else signx[j]=-1;
}
sum = 0;
for (j=0;j<N;j++)
   sum = MAC16_16(sum, P[j],P[j]);
Rpp = ROUND16(sum, NORM_SHIFT);
for (i=0;i<N;i++)
   y[i] = 0;
for (i=0;i<N;i++)
   iy[i] = 0;
```
After:
```c
sum = 0;
for (j=0;j<N;j++) {
   if (X[j]>0) signx[j]=1; else signx[j]=-1;
   iy[j] = 0;
   y[j] = 0;
   sum = MAC16_16(sum, P[j],P[j]);
}
Rpp = ROUND16(sum, NORM_SHIFT);
```

### Opus 7cef98ec 2021-07-06 · `dnn/nnet.c` · `compute_gru_a_input`
Signal: a buffer initialised by a memcpy and then updated by several consecutive loops that each add another array of the same length.
Source: https://github.com/xiph/opus/commit/7cef98ec (BSD-3-Clause)
Before:
```c
RNN_COPY(gru_a_input, gru_a_condition, 3*GRU_A_STATE_SIZE);
accum_embedding(&gru_a_embed_sig, gru_a_input, last_sig);
accum_embedding(&gru_a_embed_pred, gru_a_input, pred);
accum_embedding(&gru_a_embed_exc, gru_a_input, last_exc);

/* accum_embedding: */
for (i=0;i<layer->dim;i++)
   output[i] += layer->embedding_weights[input*layer->dim + i];
```
After:
```c
compute_gru_a_input(gru_a_input, gru_a_condition, GRU_A_STATE_SIZE,
                    &gru_a_embed_sig, last_sig, &gru_a_embed_pred, pred, &gru_a_embed_exc, last_exc);

void compute_gru_a_input(float *output, const float *input, int N, const EmbeddingLayer *layer1, int val1,
                         const EmbeddingLayer *layer2, int val2, const EmbeddingLayer *layer3, int val3) {
   int i;
   for (i=0;i<3*N;i++) {
      output[i] = input[i] + layer1->embedding_weights[val1*layer1->dim + i]
                           + layer2->embedding_weights[val2*layer2->dim + i]
                           + layer3->embedding_weights[val3*layer3->dim + i];
   }
}
```
