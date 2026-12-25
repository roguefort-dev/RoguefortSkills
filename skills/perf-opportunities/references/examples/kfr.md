# Before/after examples for kfr cards (40 cards)

Each `## <card id>` section holds one or more examples. A "Generic form" example is language-neutral pseudocode of the technique; the others are real changes, cut down to the lines that show the technique and distilled from the cited commits, not verbatim. Fetch one card's examples with:
awk '/^## kfr-NNN /{p=1;print;next} /^## /{p=0} p' kfr.md

## kfr-001 — Split a transform around its permutation so both halves run on whole strides

### Generic form
Before:
```text
permute(data)                      # scramble first
for pass in 0..log_n:              # early passes work inside a vector
    half = 1 << pass
    for block in 0..n step 2*half:
        for k in 0..half:
            combine(data[block+k], data[block+k+half])
```
After:
```text
# n = rows * cols
for pass in passes(rows):          # top-down, stride >= cols
    for c in 0..cols step LANES:
        combine_lanes(data, c, stride=cols, pass)
permute(data)
multiply_seam_factors(data)
for pass in passes(cols):          # bottom-up, stride >= rows
    for r in 0..rows step LANES:
        combine_lanes(data, r, stride=rows, pass)
```

## kfr-002 — Fuse an element-wise multiplication into the pass that consumes it

### Generic form
Before:
```text
for i in 0..n:
    data[i] = data[i] * factor[i]       # load, multiply, store
for g in groups:
    v[0..R] = load_group(data, g)
    store_group(data, g, combine(v))
```
After:
```text
f = 0
for g in groups:
    v[0..R] = load_group(data, g)
    for k in 0..R:
        v[k] = v[k] * factor[f + k]     # already in registers
    f += R
    store_group(data, g, combine(v))
```

## kfr-003 — Reduce an awkward size to a convenient one through convolution

### Generic form
Before:
```text
for k in 0..n:                       # n has a large prime factor
    X[k] = sum(x[m] * w(k * m) for m in 0..n)
```
After:
```text
M = next_power_of_two(2*n - 1)
# set-up: chirp[m] = exp(-i*pi*m*m/n)
# h[j] = 1/chirp[abs(j-(n-1))] for j in 0..2*n-1, then zeros; H = fft(h, M)
for m in 0..n: a[m] = x[m] * chirp[m]
pad a with zeros to M
A = fft(a, M)
for k in 0..M: A[k] = A[k] * H[k]
y = inverse_fft(A, M)
for k in 0..n: X[k] = y[k + n - 1] * chirp[k] / M
```

## kfr-004 — Update a sliding sum incrementally and resynchronise it regularly

### Generic form
Before:
```text
for i in 0..n:
    out[i] = sum(x[i-W+1 .. i+1])
```
After:
```text
for block in blocks(x):
    s = sum(window)                    # exact restart
    out[block.first] = s
    for i in block.rest:
        s += x[i] - x[i - W]
        out[i] = s
```

## kfr-005 — Build overlapping windows from shared subtotals

### Generic form
Before:
```text
every hop:
    short = mean_square(x[last 0.4 s])
    long  = mean_square(x[last 3 s])      # rereads samples
```
After:
```text
every hop:
    e = sum_of_squares(x[last hop])       # each sample once
    ring_short.push(e)
    ring_long.push(e)
    short = sum(ring_short) / (length(ring_short) * hop)
    long  = sum(ring_long)  / (length(ring_long)  * hop)
```

## kfr-007 — Touch only the range where the operation is not trivial

### Generic form
Before:
```text
for k in 0..bins:
    spectrum[k] = spectrum[k] * gain[k]
```
After:
```text
# set-up
first = first index with gain < 1 - eps
stop  = 1 + last index with gain > eps
# run
for k in first..stop: spectrum[k] = spectrum[k] * gain[k]
fill(spectrum[stop..bins], 0)
```

## kfr-009 — Build the whole expression first, then evaluate it in one pass

### Generic form
Before:
```text
t1 = multiply(a, b)              # allocates, sweeps
t2 = add(t1, c)                  # allocates, sweeps
out = clamp(t2, 0, 1)            # sweeps
```
After:
```text
expr = clamp(add(multiply(a, b), c), 0, 1)   # no work yet
for i in 0..n step W:
    count = min(W, n - i)                    # last block may be short
    store(out, i, expr.evaluate(i, count))
# evaluate(i, count) = clamp(load(a,i)*load(b,i) + load(c,i), 0, 1)
```

## kfr-011 — Maintain sorted order on insert instead of sorting for each query

### Generic form
Before:
```text
on insert(v): append(values, v)
on query():
    tmp = [f(v) for v in values if passes(v)]
    sort(tmp)
    return tmp[0.10 * length(tmp)], tmp[0.95 * length(tmp)]
```
After:
```text
on insert(v):
    insert_at(values, upper_bound(values, v), v)
on query():
    start = upper_bound(values, threshold)
    span = length(values) - start
    return f(values[start + 0.10 * span]),
           f(values[start + 0.95 * span])
```

## kfr-012 — Run every pass over one cache-sized slice before starting the next slice

### Generic form
Before:
```text
for pass in passes:
    for col in 0..total_width:         # whole width each time
        apply(pass, data, col)
```
After:
```text
SLICE = 16 KiB / (element_size * radix)
for start in 0..total_width step SLICE:
    stop = min(start + SLICE, total_width)
    for pass in passes:                # same coefficients again
        for col in start..stop:
            apply(pass, data, col)
```

## kfr-013 — Pick the algorithm split by whether the job fits in cache

### Generic form
Before:
```text
function choose_split(log_n):
    return (log_n / 2, log_n - log_n / 2)    # one rule for all sizes
```
After:
```text
MEASURED = [1, 1, 2, 2, 3, 4, 4, 3, ...]    # per log size
function choose_split(log_n):
    if (elem_size << log_n) > CACHE_BOUND:
        second = log2(256 bytes / elem_size)
        return (log_n - second, second)
    first = MEASURED[log_n]
    return (first, log_n - first)
```

## kfr-014 — Swap symmetric tiles through registers for large index permutations

### Generic form
Before:
```text
for i in 0..n:
    j = reversed(i)
    if i < j:
        swap(data[i], data[j])
```
After:
```text
for low in 0..low_count:                 # outer: few pages at a time
    for high in 0..BLOCK:
        i = low | (high << high_shift)
        j = reversed_tile(i)
        if i > j: continue                # pair already swapped
        a = load_tile(data, i, stride)    # e.g. 8 x 8
        b = load_tile(data, j, stride)
        store_tile(data, i, stride, permute(b))
        store_tile(data, j, stride, permute(a))
```

## kfr-015 — Traverse subproblems depth-first so they shrink into cache

### Generic form
Before:
```text
for level in levels:                  # each level sweeps all data
    for block in blocks(level):
        combine(data, block, level)
```
After:
```text
function solve(offset, level):
    if level == LEAF_LEVEL:
        combine_leaves(data, offset)     # all siblings in one call
        return
    combine(data, offset, level)
    for child in 0..R:
        solve(offset + child * size(level + 1), level + 1)
```

## kfr-018 — Use index symmetry to give every iteration the same work

### Generic form
Before:
```text
for i in 0..tiles:
    j = reversed(i)
    if i < j:   swap_tiles(i, j)
    elif i == j: fix_tile(i)
    # i > j: nothing to do, unpredictable
```
After:
```text
last = tiles - 1                     # tiles: power of two, >= 2
for i in 0..tiles step 2:            # even indices only
    j = reversed(i)
    if i == j:                       # rare
        fix_tile(i); fix_tile(last - i)
    else:
        a = i < j ? i : last - j
        b = i < j ? j : last - i
        swap_tiles(a, b)
```

## kfr-019 — Select coefficients per lane and run one polynomial for all cases

### Generic form
Before:
```text
s = r * poly(r*r, SIN_COEF)
c = poly(r*r, COS_COEF)
y = select(use_cos, c, s)            # both evaluated
y = select(flip_sign, -y, y)
```
After:
```text
x2 = r * r
acc = select(use_cos, COS_COEF[K], SIN_COEF[K])
for k in K-1 down to 0:
    acc = acc * x2 + select(use_cos, COS_COEF[k], SIN_COEF[k])
y = select(use_cos, acc, acc * r)
y = select(flip_sign, -y, y)
```

## kfr-021 — Sort small fixed sets with min/max networks

### Generic form
Before:
```text
for i in 1..N:
    v = a[i]; j = i
    while j > 0 and a[j-1] > v:       # unpredictable
        a[j] = a[j-1]; j -= 1
    a[j] = v
```
After:
```text
# even = lanes 0,2,4..  odd = lanes 1,3,5..
for round in 0..N/2:
    lo = min(even, odd);  hi = max(even, odd)
    even = lo;  odd = hi
    # exchange each odd lane with the next even lane
    next = lanes_down(even, last=INFINITY)     # next[k] = even[k+1]
    lo = min(odd, next);  hi = max(odd, next)
    odd = lo;  even = lanes_up(hi, first=even[0])
result = interleave(even, odd)
```

## kfr-022 — Keep recurrence state in locals and samples in plain arrays

### Generic form
Before:
```text
v_in = load_vector(x)
for i in 0..W:
    self.y  = b0 * extract(v_in, i) + self.s1
    self.s1 = self.s2 + b1 * extract(v_in, i) - a1 * self.y
    self.s2 = b2 * extract(v_in, i) - a2 * self.y
    v_out = insert(v_out, i, self.y)
```
After:
```text
s1 = self.s1; s2 = self.s2
for i in 0..W:
    v = x[i]
    y = b0*v + s1
    s1 = s2 + b1*v - a1*y
    s2 = b2*v - a2*y
    out[i] = y
self.s1 = s1; self.s2 = s2
```

## kfr-023 — Flush denormal numbers to zero around decaying feedback code

### Generic form
Before:
```text
function process(block):
    for x in block:
        state = state * 0.99 + x      # tiny values linger
        ...
```
After:
```text
function process(block):
    old = read_float_mode()
    set_float_mode(old OR FLUSH_TO_ZERO OR DENORMALS_ARE_ZERO)
    for x in block:
        state = state * 0.99 + x
        ...
    restore_float_mode(old)
```

## kfr-024 — Advance a derived index from its previous value instead of recomputing it

### Generic form
Before:
```text
for i in 0..n:
    j = table[i] >> (TABLE_BITS - bits)     # or full bit swap
    use(i, j)
```
After:
```text
j = 0
for i in 0..n:
    use(i, j)
    k = count_trailing_zeros(i + 1)
    j = j XOR (n - (n >> (k + 1)))          # n is a power of two
```

## kfr-026 — Transform the threshold once instead of every element

### Generic form
Before:
```text
for v in values:
    if 10 * log10(v) - OFFSET >= gate:
        use(v)
```
After:
```text
limit = 10 ^ ((gate + OFFSET) / 10)
for v in values:
    if v >= limit:
        use(v)
```

## kfr-027 — Generate sines, exponentials and ramps by vector recurrence

### Generic form
Before:
```text
for i in 0..n:
    out[i] = sin(phase + i * step)
```
After:
```text
d = W * step
alpha = 2 * sin(d / 2)^2;  beta = sin(d)
c = [cos(phase + k * step) for k in 0..W]
s = [sin(phase + k * step) for k in 0..W]
for i in 0..n step W:
    store_first(out, i, s, min(W, n - i))   # last block may be short
    dc = alpha * c + beta * s
    ds = alpha * s - beta * c
    c = c - dc
    s = s - ds
```

## kfr-033 — Search for the shortest instruction sequence at build time

### Generic form
Before:
```text
# hand-written per case, or a generic slow gather
for i in 0..N:
    out[i] = in[target_index(i)]
```
After:
```text
# at build time
function plan(target):
    for limit in 0..MAX_STEPS:
        steps = search(identity, target, limit)
        if steps found: return steps
# search(): try each primitive on the index-bit order, recurse

# generated code: only the chosen primitives
for step in plan(target): v = primitive[step](v)
```

## kfr-034 — Derive block width from register width times register count

### Generic form
Before:
```text
WIDTH = lanes_per_register * 4        # guess: good on one CPU
for i in 0..n step WIDTH:
    end = min(i + WIDTH, n)           # last block may be short
    out[i..end] = f(in[i..end])
```
After:
```text
capacity = lanes_per_register * register_count
WIDTH = capacity / 4                  # leaves 3/4 for temporaries
for i in 0..n step WIDTH:
    end = min(i + WIDTH, n)           # last block may be short
    out[i..end] = f(in[i..end])
```

## kfr-035 — Run a serial cascade as a pipeline with one stage per vector lane

### Generic form
Before:
```text
for i in 0..n:
    v = x[i]
    for k in 0..K:                    # serial
        y = b0[k]*v + s1[k]
        s1[k] = s2[k] + b1[k]*v - a1[k]*y
        s2[k] = b2[k]*v - a2[k]*y
        v = y
    out[i] = v
```
After:
```text
# b0, s1, last ... are vectors with K lanes
for i in 0..n + K-1:                  # K-1 extra steps drain the lanes
    v = shift_in(last, i < n ? x[i] : 0)   # lane k gets last[k-1]
    y = b0*v + s1
    s1 = s2 + b1*v - a1*y
    s2 = b2*v - a2*y
    last = y
    if i >= K-1: out[i-(K-1)] = y[K-1]
```

## kfr-039 — Decompose a wide shuffle into two in-register permutes and a blend

### Generic form
Before:
```text
tmp = store_to_memory(wide)
for i in 0..N:
    out[i] = tmp[index[i]]
```
After:
```text
# decided at build time from the constant index list
b0, b1 = the only two register blocks referenced
p0 = permute(register(wide, b0), index % N)
p1 = permute(register(wide, b1), index % N)
out = blend(p0, p1, mask = (index / N == b1))
```

## kfr-040 — Fold a reordering pass into the pass that already loads and stores the data

### Generic form
Before:
```text
for i in 0..rows:
    v = load_strided(input, i, stride)
    store_strided(output, i, stride, combine(v))
for i in 0..n:                       # extra sweep
    j = reversed(i)
    if i < j: swap(output[i], output[j])
```
After:
```text
j = 0
for i in 0..rows:
    v = load_strided(input, i, stride)
    v = reorder_inside_vector(combine(v))
    store(output, row=j, v)           # final position
    j = next_reversed(j, i)
```

## kfr-042 — Decide at plan time which buffer each stage reads so no final copy is needed

### Generic form
Before:
```text
src = input; dst = scratch
for stage in stages:
    stage.run(dst, src)
    src = dst
    dst = other(dst)
if src != output: copy(output, src)
```
After:
```text
# plan: reads_scratch[s] chosen so the last stage writes output,
# flipping parity at stages that may run in place
for s in 0..count:
    src = reads_scratch[s] ? scratch : (s == 0 ? input : output)
    last = (s == count - 1)
    dst = last ? output : (reads_scratch[s+1] ? scratch : output)
    stages[s].run(dst, src)
```

## kfr-043 — Handle a circular buffer as at most two linear runs

### Generic form
Before:
```text
for i in 0..T:
    acc += taps[i] * history[(cursor + i) % T]
```
After:
```text
first = T - cursor
acc  = dot(taps[0 .. first],  history[cursor .. T])
acc += dot(taps[first .. T],  history[0 .. cursor])
```

## kfr-044 — Follow permutation cycles with a small bitmap to transpose in place

### Generic form
Before:
```text
tmp = allocate(rows * cols)
for r in 0..rows:
    for c in 0..cols:
        tmp[c*rows + r] = m[r*cols + c]
copy(m, tmp)
```
After:
```text
last = size - 1;  done = bitmap((size + 1) / 2)
for origin in 0..(size + 1)/2 where not done[origin]:
    a = m[origin];  b = m[last - origin]; hole = origin
    next = source_of(origin)
    while min(next, last - next) != origin:
        done[min(next, last - next)] = true
        m[hole] = m[next];  m[last - hole] = m[last - next]
        hole = next;  next = source_of(next)
    if next != origin: swap(a, b)
    m[hole] = a;  m[last - hole] = b
```

## kfr-045 — Store two-dimensional data in one flat block

### Generic form
Before:
```text
rows = list of lists
for r in 0..R:
    assert length(rows[r]) == C
    for c in 0..C:
        use(rows[r][c])               # pointer, then element
```
After:
```text
data = array of R * C
for r in 0..R:
    for c in 0..C:
        use(data[r * C + c])
```

## kfr-047 — Make allocation bookkeeping optional and leave it off by default

### Generic form
Before:
```text
function allocate(size, align):
    stats.count += 1;  stats.bytes += size
    raw = malloc(size + align - 1 + HEADER)
    p = align_up(raw + HEADER, align)
    header(p) = {offset, refs: 1, size}
    return p
```
After:
```text
function allocate(size, align):
    if BUILD_WITH_TRACKING:
        return tracked_allocate(size, align)
    return platform_aligned_allocate(align_up(size, align), align)
```

## kfr-049 — Divide parallel work into aligned chunks with a minimum size

### Generic form
Before:
```text
for w in 0..workers:
    spawn(process, w*n / workers, (w+1)*n / workers)    # tiny, unaligned
```
After:
```text
chunk = max(ceil(n / workers), MIN_CHUNK)
chunk = round_up(chunk, LANES)
tasks = ceil(n / chunk)               # may be fewer than workers
for t in 0..tasks:
    start = t * chunk
    spawn(process, start, min(start + chunk, n))
```

## kfr-050 — Split a long computation into steps the caller can spread over time

### Generic form
Before:
```text
on callback():
    collect(input)
    if block_full:
        transform(out, in)            # spike in this period
```
After:
```text
on callback():
    collect(input)
    if block_full:
        job = start(plan, out, in, scratch)
    if job.active:
        for s in 0..steps_per_callback:
            if not step(plan, job):   # runs one stage
                job.active = false
                break
```

## kfr-052 — Use a self-sorting variant when a scratch buffer is affordable

### Generic form
Before:
```text
for pass in passes:
    in_place_pass(data, pass)
reorder(data)                     # scattered access
```
After:
```text
src = input; dst = scratch
for pass in passes:
    for k in 0..n/R:
        v = load_strided(src, k, n/R)
        store_sorted(dst, k, combine(v))   # partly sorted already
    swap(src, dst)
# result is in natural order
```

## kfr-053 — Pack real data into a half-size complex transform

### Generic form
Before:
```text
for i in 0..n:
    z[i] = complex(x[i], 0)
Z = fft(z, n)                     # upper half is a mirror
```
After:
```text
Z = fft(view_as_complex(x), n/2)    # even in re, odd in im
for k in 1..n/4 + 1:
    a = Z[k]; b = conj(Z[n/2 - k])
    even = a + b
    odd  = (a - b) * twiddle[k]
    X[k]         = (even + odd) / 2
    X[n/2 - k]   = conj((even - odd) / 2)
X[0] = Z[0].re + Z[0].im;  X[n/2] = Z[0].re - Z[0].im
# or two signals x, y in one transform, for any n:
Z = fft([complex(x[i], y[i]) for i in 0..n], n)
for k in 0..n/2 + 1:
    a = Z[k]; b = conj(Z[(n - k) % n])
    X[k] = (a + b) / 2;  Y[k] = (a - b) / 2i
```

## kfr-054 — Precompute the part of a sum that cannot change within the block

### Generic form
Before:
```text
on call(new_samples):
    append(block, new_samples)
    spec[newest] = fft(padded(block))
    acc = 0
    for p in 0..P:
        acc += filter[p] * spec[age(p)]
    emit(inverse(acc))
```
After:
```text
on call(new_samples):
    if block is empty:
        history = 0
        for p in 1..P: history += filter[p] * spec[age(p)]
    append(block, new_samples)
    spec[newest] = fft(padded(block))
    acc = history + filter[0] * spec[newest]
    emit(inverse(acc))
```

## kfr-055 — Change the sample rate by using different forward and inverse transform sizes

### Generic form
Before:
```text
for i in 0..outputs:
    acc = 0
    for t in 0..taps:                # hundreds or thousands
        acc += x[pos(i) - t] * filter[phase(i)][t]
    out[i] = acc
```
After:
```text
S = real_fft(block, N)
extend S to M/2+1 bins by mirroring    # upsample, M = N * factor
for k in 0..M/2+1:
    S[k] = S[k] * gain[k]              # real gain
y = inverse_real_fft(S, M)
emit(y[valid_region] / N)
```

## kfr-056 — Compute only the outputs you keep and only the inputs that are non-zero

### Generic form
Before:
```text
up = insert_zeros(x, L)
for i in 0..length(up):
    y[i] = sum(up[i - t] * h[t] for t in 0..taps)
out = every_Mth(y)
```
After:
```text
g = gcd(L, M);  L = L / g;  M = M / g
h = every_gth(h, g), zero-padded to a multiple of L
taps = length(h);  depth = taps / L       # bank is built from this h
for i in 0..outputs:
    pos = (first + i) * M                 # integer grid
    start = ceil_div(pos - taps + 1, L)
    phase = phase_of(pos, L)
    out[i] = dot(x[start .. start+depth], bank[phase])
```

## kfr-057 — Compute only the wanted frequency bins with a two-term recurrence

### Generic form
Before:
```text
X = fft(x[0..n])                 # all bins, buffer required
result = X[bin]
```
After:
```text
omega = 2*pi*bin / n
coeff = 2 * cos(omega)          # one lane per frequency
q1 = 0; q2 = 0
for i in 0..n:
    q0 = coeff * q1 - q2 + x[i]
    q2 = q1
    q1 = q0
re = q1 * cos(omega) - q2
im = q1 * sin(omega)
```

## kfr-060 — Make generic fallbacks report themselves in a diagnostic build

### Generic form
Before:
```text
function shuffle<T, N>(v, order):
    if has_fast_version(T, N, order): return fast(v, order)
    return element_by_element(v, order)       # nobody notices
```
After:
```text
if SHOW_NOT_OPTIMIZED: define note(sig) = print(sig)
else:                  define note(sig) = (nothing)

function shuffle<T, N>(v, order):
    if has_fast_version(T, N, order): return fast(v, order)
    note(signature_of_this_function)
    return element_by_element(v, order)
```

## kfr-061 — Build optional per-stage timers into a staged pipeline

### Generic form
Before:
```text
t = now()
run_all(stages)
print("total", now() - t)
```
After:
```text
for stage in stages:
    if MEASURE: t = now()
    stage.run()
    if MEASURE: stage.time += now() - t

for stage in stages:
    print(stage.name, stage.time / calls)
```
