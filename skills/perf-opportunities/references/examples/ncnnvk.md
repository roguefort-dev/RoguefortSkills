# Before/after examples for ncnnvk cards (17 cards)

Each `## <card id>` section holds one or more examples. A "Generic form" example is language-neutral pseudocode of the technique; the others are real changes, cut down to the lines that show the technique and distilled from the cited commits, not verbatim. Fetch one card's examples with:
awk '/^## ncnnvk-NNN /{p=1;print;next} /^## /{p=0} p' ncnnvk.md

## ncnnvk-003 — Use minimal filtering for 3-tap kernels when channels are many

### Generic form
Before:
```text
// x has n + 2 samples, n even; w has 3 taps; 6 multiplications per 2 outputs
for i in 0..n:
    out[i] = x[i]*w[0] + x[i+1]*w[1] + x[i+2]*w[2]
```
After:
```text
// same result up to rounding; h is computed once per kernel
h = [w[0], (w[0] + w[1] + w[2]) / 2, (w[0] - w[1] + w[2]) / 2, w[2]]
for i in 0..n step 2:
    a = x[i]; b = x[i+1]; c = x[i+2]; d = x[i+3]
    m0 = (a - c) * h[0]
    m1 = (b + c) * h[1]
    m2 = (c - b) * h[2]
    m3 = (d - b) * h[3]
    out[i]     = m0 + m1 + m2
    out[i + 1] = m1 - m2 + m3
```

## ncnnvk-011 — Replace per-lane range branches by one formula with a clamped argument

### Generic form
Before:
```text
for each component k of v:
    if v[k] > 20:       v[k] = v[k] * tanh(v[k])
    else if v[k] < -20: v[k] = v[k] * tanh(exp(v[k]))
    else:               v[k] = v[k] * tanh(log(exp(v[k]) + 1))
```
After:
```text
// tanh(log(exp(10) + 1)) is 1 to within single precision, so larger inputs may be clamped
// far negative inputs give 0 instead of a tiny negative value
s = log(exp(min(v, 10)) + 1)          // whole vector at once
v = v * tanh(s)
```

## ncnnvk-013 — Pick interpolation points that keep intermediate values small

### Generic form
Before:
```text
// one row of 6 inputs, points 0, 1, -1, 2, -2; largest sum of |factors| is 10
t[0] = 4*v[0] - 5*v[2] + v[4]
t[1] = (v[4] - 4*v[2]) + (v[3] - 4*v[1])
t[2] = (v[4] - 4*v[2]) - (v[3] - 4*v[1])
t[3] = (v[4] - v[2]) + 2*(v[3] - v[1])
t[4] = (v[4] - v[2]) - 2*(v[3] - v[1])
t[5] = 4*v[1] - 5*v[3] + v[5]
```
After:
```text
// points 0, q/2, -q/2, q, -q with q = sqrt(2); largest sum of |factors| is about 5.1
// kernel and output transforms must be built for the same points
t[0] = v[0] - 2.5*v[2] + v[4]
t[1] = (v[4] - 2*v[2]) + (q/2*v[3] - q*v[1])
t[2] = (v[4] - 2*v[2]) - (q/2*v[3] - q*v[1])
t[3] = (v[4] - 0.5*v[2]) + (q*v[3] - q/2*v[1])
t[4] = (v[4] - 0.5*v[2]) - (q*v[3] - q/2*v[1])
t[5] = v[1] - 2.5*v[3] + v[5]
```

## ncnnvk-017 — Let two kernels share one copy of the weights in one layout

### Generic form
Before:
```text
gpu_a = upload(reorder_for_vector(w))
gpu_b = upload(w)                       // second full copy for the batch path
run(x) = x.rows == 1 ? vector_kernel(x, gpu_a) : batch_kernel(x, gpu_b)
```
After:
```text
gpu_a = upload(reorder_for_vector(w))
run(x) = x.rows == 1 ? vector_kernel(x, gpu_a) : batch_kernel_packed(x, gpu_a)
// batch_kernel_packed indexes the reordered layout and returns the same values
```

## ncnnvk-020 — Pack two half floats into a 32-bit word where 16-bit buffers are not supported

### Generic form
Before:
```text
buffer f32 x[n]
for i in 0..n: x[i] = f(x[i])                  // 4 bytes per value each way
```
After:
```text
// values are rounded to half precision when stored; n is even, x holds n / 2 words
buffer u32 x[n / 2]
for i in 0..n/2:
    (a, b) = unpack_half2(x[i])
    x[i] = pack_half2(f(a), f(b))              // 2 bytes per value each way
```

## ncnnvk-026 — Upload the weights of the next operation while the current one computes

### Generic form
Before:
```text
// op[i] needs weight w[i]; one slot on the device
for i in 0..n:
    upload(w[i], slot); wait_gpu()
    compute(op[i], slot); wait_gpu()
```
After:
```text
// two slots; waits on index -1 are left out; done[i] has two waiters: use a timeline or two semaphores
if n > 0: submit_upload(w[0], slot[0], signal = up[0])
for i in 0..n:
    if i + 1 < n:
        // the slot was last read by op[i - 1]
        submit_upload(w[i + 1], slot[(i + 1) % 2], wait = done[i - 1], signal = up[i + 1])
    submit_compute(op[i], slot[i % 2], wait = [up[i], done[i - 1]], signal = done[i])
wait_gpu()
```

## ncnnvk-028 — Convert to the narrow type on the side of the bus that lets the narrow data cross

### Generic form
Before:
```text
staging = copy_of(x32)                    // 4 bytes per value cross the bus
gpu_copy(staging, wide)
gpu_convert(wide, tensor16)
```
After:
```text
if device.is_discrete:
    staging = to_half(x32)                // processor converts, 2 bytes per value cross
    gpu_copy(staging, tensor16)
else:
    staging = copy_of(x32)
    gpu_convert(staging, tensor16)        // same rounding assumed on both sides
```

## ncnnvk-029 — Skip the staging copy when device memory is mapped, but only for data no pending GPU work can touch

### Generic form
Before:
```text
upload(weights, dst):
    staging = allocate_staging(size)
    write(staging.mapped, weights)
    record_copy(staging, dst)             // second copy of the same bytes
```
After:
```text
upload(weights, dst):                     // dst is fresh memory that no command has used
    if dst.mapped:
        write(dst.mapped, weights)
        flush_if_not_coherent(dst)
        record_host_write_to_shader_read_barrier(dst)
        return
    staging = allocate_staging(size)
    write(staging.mapped, weights)
    record_copy(staging, dst)
```

## ncnnvk-031 — Reduce inside the subgroup first and use one shared slot per subgroup

### Generic form
Before:
```text
// workgroup of L invocations, L a power of two; every invocation gets the sum
group_sum(v), invocation t:
    slot[t] = v
    barrier()
    half = L / 2
    while half >= 1:
        if t < half: slot[t] += slot[t + half]
        barrier()
        half = half / 2
    v = slot[0]
    barrier()               // slot may be reused after this
    return v
```
After:
```text
// needs subgroup arithmetic; use different slots for sums that follow each other
group_sum(v, pass), invocation in subgroup sg:
    v = subgroup_add(v)
    if subgroup_count == 1: return v
    if subgroup_elect(): slot[pass][sg] = v
    barrier()
    total = 0
    for i in 0..subgroup_count: total += slot[pass][i]
    return total
```

## ncnnvk-033 — Share matrix tiles between lanes with subgroup shuffles instead of shared memory

### Generic form
Before:
```text
// out = a * b; one output per lane, every lane loads all it needs
lane (x, y):
  s = 0
  for k in 0..K: s += a[y][k] * b[k][x]
  out[y][x] = s
```
After:
```text
// 32 lanes make 8 rows by 32 columns; K is a multiple of 4
// the subgroup size must be fixed at 32 and all lanes active
lane i:
  s[0..8] = 0
  for k in 0..K step 4:
    va = a[m0 + i / 4][k + i % 4]        // each number of a is loaded by one lane
    for z in 0..4:
      v = b[k + z][n0 + i]
      for r in 0..8:
        s[r] += broadcast(va, from lane r * 4 + z) * v
  for r in 0..8: out[m0 + r][n0 + i] = s[r]
```

## ncnnvk-035 — Compute a row's statistics and apply them in the same workgroup

### Generic form
Before:
```text
// x holds rows * n values, n >= 1; dev is a second buffer of the same size
dispatch g in 0..rows:      mean[g] = sum(x, g*n, n) / n
buffer_barrier()
dispatch i in 0..rows*n:    dev[i] = (x[i] - mean[i / n])^2
buffer_barrier()
dispatch g in 0..rows:      scale[g] = 1 / sqrt(sum(dev, g*n, n) / n + eps)
buffer_barrier()
dispatch i in 0..rows*n:    x[i] = (x[i] - mean[i / n]) * scale[i / n]
```
After:
```text
// one workgroup of L invocations per row; group_sum(v) adds v over the group through shared memory
// sums are added in another order, so the last bits may differ
dispatch workgroup g in 0..rows, invocation t in 0..L:
    s = 0
    for i in t..n step L: s += x[g*n + i]
    mean = group_sum(s) / n
    s = 0
    for i in t..n step L: s += (x[g*n + i] - mean)^2
    scale = 1 / sqrt(group_sum(s) / n + eps)
    barrier()        // buffer reads of the whole group finish before the row is overwritten
    for i in t..n step L: x[g*n + i] = (x[g*n + i] - mean) * scale
```

## ncnnvk-037 — Replace one long loop per output by a radix-8 reduction tree

### Generic form
Before:
```text
// out[o] = sum over i of x[i] * w[o][i]; one invocation per output
dispatch o in 0..outputs:
    s = 0
    for i in 0..n: s += x[i] * w[o][i]
    out[o] = s
```
After:
```text
// same sum in another order, so rounding may differ
if n < 32: run the direct loop
else:
    m = ceil(n / 8)
    dispatch (j, o) in 0..m x 0..outputs:
        s = 0
        for i in 8*j .. min(8*j + 8, n): s += x[i] * w[o][i]
        part[o][j] = s
    buffer_barrier()
    dispatch o in 0..outputs:
        out[o] = sum(part[o][0..m])
```

## ncnnvk-038 — Fuse scores, softmax and weighted sum so the score matrix is never stored

### Generic form
Before:
```text
// p is a buffer of Q * N scores, N >= 1; three dispatches with barriers between them
for q in 0..Q, j in 0..N: p[q][j] = dot(query[q], key[j]) * scale
buffer_barrier()
for q in 0..Q: softmax(p[q][0..N])
buffer_barrier()
for q in 0..Q, d in 0..D: out[q][d] = sum(p[q][j] * value[j][d] for j in 0..N)
```
After:
```text
// one dispatch; N >= 1; same result up to rounding
for q in 0..Q:
    m = -infinity; s = 0; o[0..D] = 0
    for j0 in 0..N step B:
        c = min(B, N - j0)
        for i in 0..c: t[i] = dot(query[q], key[j0 + i]) * scale      // B values on chip
        hi = max(m, max(t[0..c]))
        fix = exp(m - hi)                     // 0 for the first block
        for i in 0..c: t[i] = exp(t[i] - hi)
        s = s * fix + sum(t[0..c])
        for d in 0..D: o[d] = o[d] * fix + sum(t[i] * value[j0 + i][d] for i in 0..c)
        m = hi
    for d in 0..D: out[q][d] = o[d] / s
```

## ncnnvk-039 — Load each matrix tile once per workgroup and multiply from shared memory

### Generic form
Before:
```text
// out = a * b; T x T invocations per workgroup, sizes of out are multiples of T
invocation (x, y):
    s = 0
    for k in 0..K: s += a[y][k] * b[k][x]      // every value is fetched by T invocations
    out[y][x] = s
```
After:
```text
shared sa[T][T], sb[T][T]
invocation (x, y), at (lx, ly) in its workgroup:
    s = 0; k = 0
    while k < K:
        c = min(T, K - k)
        if lx < c: sa[ly][lx] = a[y][k + lx]
        if ly < c: sb[lx][ly] = b[k + ly][x]
        barrier()                              // the tile is complete
        for j in 0..c: s += sa[ly][j] * sb[lx][j]
        barrier()                              // all have read it before it is replaced
        k += T
    out[y][x] = s
```

## ncnnvk-041 — Compute the rearranged address in the kernel instead of rearranging the data first

### Generic form
Before:
```text
// 1-D form: kernel of m taps, step stride, spacing dil; every window lies inside the input
dispatch (x, c, k) in 0..outw x 0..channels x 0..m:
    col[c*m + k][x] = in[c][x * stride + k * dil]
buffer_barrier()
dispatch (x, o) in 0..outw x 0..outc:
    out[o][x] = sum(col[z][x] * w[o][z] for z in 0..channels*m)
```
After:
```text
dispatch (x, o) in 0..outw x 0..outc:
    s = 0
    for z in 0..channels*m:
        c = z / m                                  // integer division
        k = z % m
        s += in[c][x * stride + k * dil] * w[o][z]
    out[o][x] = s
```

## ncnnvk-042 — Fold padding into the load and cropping into the store

### Generic form
Before:
```text
// f maps 4 inputs to 4 outputs; blocks = ceil(n / 4)
dispatch i in 0..blocks*4: padded[i] = i < n ? in[i] : 0
buffer_barrier()
dispatch b in 0..blocks:   big[4*b .. 4*b + 4] = f(padded[4*b .. 4*b + 4])
buffer_barrier()
dispatch i in 0..n:        out[i] = big[i]
```
After:
```text
dispatch b in 0..blocks:
    for u in 0..4: v[u] = 4*b + u < n ? in[4*b + u] : 0
    y[0..4] = f(v)
    for u in 0..4:
        if 4*b + u < n: out[4*b + u] = y[u]
```

## ncnnvk-045 — Round the workgroup size up to a multiple of the subgroup size

### Generic form
Before:
```text
// SG: subgroup size; lanes that run nothing: groups * (round_up(L, SG) - L)
L = min(MAX, width)                         // any value >= 1
groups = ceil(width / L)
dispatch(groups)
```
After:
```text
// SG is a power of two
L = round_up(min(MAX, width), SG)
groups = ceil(width / L)
dispatch(groups)
// the shader returns at once for x >= width
```
