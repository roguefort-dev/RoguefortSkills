# Before/after examples for speexdsp cards (39 cards)

Each `## <card id>` section holds one or more examples. A "Generic form" example is language-neutral pseudocode of the technique; the others are real changes, cut down to the lines that show the technique and distilled from the cited commits, not verbatim. Fetch one card's examples with:
awk '/^## speexdsp-NNN /{p=1;print;next} /^## /{p=0} p' speexdsp.md

## speexdsp-001 — Run the expensive linear system once on an impulse, then superpose

### Generic form
Before:
```text
# subtract the filtered effect of a short pulse from the target
for i in 0..n: e[i] = 0
for j in 0..k: e[at + j] = pulse[j]
out = run_filter_chain(e, n)
for i in 0..n: t[i] -= out[i]
```
After:
```text
# h = run_filter_chain(impulse, n), computed once per block
for j in 0..k:
    g = pulse[j]
    for i in at + j..n:
        t[i] -= g * h[i - at - j]
```

## speexdsp-002 — Derive the next shifted candidate from the previous one

### Generic form
Before:
```text
for c in 0..count:
    # candidate c starts c samples earlier in the history
    for i in 0..n: x[i] = hist[count + i - c]
    y[c] = run_filter(x, n)
```
After:
```text
for i in 0..n: x[i] = hist[count + i]
if count > 0: y[0] = run_filter(x, n)
for c in 1..count:
    first = hist[count - c]           # the only new sample
    y[c] = array(n)
    for i in 1..n:
        y[c][i] = y[c - 1][i - 1] + first * h[i]
    y[c][0] = first * h[0]            # h = run_filter(impulse, n)
```

## speexdsp-003 — Split a squared distance into a dot product and stored energies

### Generic form
Before:
```text
best = INFINITY
for c in 0..count:
    d = 0
    for i in 0..n:
        diff = x[i] - code[c][i]
        d += diff * diff
    if d < best: best = d; best_c = c
```
After:
```text
best = INFINITY                       # half_energy[c] = |code[c]|^2 / 2
for c in 0..count:
    d = half_energy[c]
    for i in 0..n:
        d -= x[i] * code[c][i]
    if d < best: best = d; best_c = c
x2 = 0
for i in 0..n: x2 += x[i] * x[i]
best = 2 * best + x2                  # only if the true distance is needed
```

## speexdsp-004 — Store one half of a symmetric set and read the sign from the score

### Generic form
Before:
```text
# code[count + c] = -code[c]
best = INFINITY
for c in 0..2 * count:
    d = half_energy[c] - dot(x, code[c])
    if d < best: best = d; best_c = c
```
After:
```text
best = INFINITY
for c in 0..count:                    # stored half only
    p = dot(x, code[c])
    d = half_energy[c] - abs(p)
    if d < best:
        best = d
        best_c = c
        if p < 0: best_c = c + count  # the sign is one index bit
```

## speexdsp-005 — Shortlist with a cheap proxy, then score the survivors exactly

### Generic form
Before:
```text
best = INFINITY
for c in 0..count:
    err = exact_error(c)              # filters and quantises
    if err < best: best = err; best_c = c
```
After:
```text
# approximate unless keep >= count
short = n_smallest(count, keep, cheap_error)
best = INFINITY
for c in short:
    err = exact_error(c)
    if err < best: best = err; best_c = c
```

## speexdsp-006 — Compute a smooth, costly function on coarse bands and interpolate

### Generic form
Before:
```text
for i in 0..n:
    gain[i] = costly_gain(power[i], noise[i])
```
After:
```text
# approximate; costly_gain must depend only on the ratio of its
# inputs, otherwise divide bp and bn by the band weight first
for b in 0..bands: bp[b] = 0; bn[b] = 0
for i in 0..n:
    b = left[i]
    bp[b] += (1 - f[i]) * power[i]; bp[b + 1] += f[i] * power[i]
    bn[b] += (1 - f[i]) * noise[i]; bn[b + 1] += f[i] * noise[i]
for b in 0..bands: g[b] = costly_gain(bp[b], bn[b])
for i in 0..n:
    b = left[i]
    gain[i] = (1 - f[i]) * g[b] + f[i] * g[b + 1]
```

## speexdsp-007 — Track a sliding minimum with two running values

### Generic form
Before:
```text
push(history, v)                      # L values per track
if length(history) > L: pop_front(history)
low = min_of(history)
```
After:
```text
# by design the window is between L and 2 * L steps long
if step % L == 0:
    low = min(block_low, v)
    block_low = v
else:
    low = min(low, v)
    block_low = min(block_low, v)
step += 1
```

## speexdsp-008 — Keep only the K most extreme samples of each sub-window

### Generic form
Before:
```text
push(events, v)                       # the whole window
if length(events) > 3 * L: pop_front(events)
worst = first(sorted(events), K)
```
After:
```text
# expires a third of the window at a time, by design
if count[cur] == L:
    cur = (cur + 1) % 3
    count[cur] = 0; list[cur] = []
s = list[cur]
count[cur] += 1
if length(s) < K or v < s[K - 1]:
    insert_sorted(s, v)
    if length(s) > K: pop(s)
# when an answer is needed
worst = merge_first(list, K)
```

## speexdsp-009 — Compute only the early part of a decaying response

### Generic form
Before:
```text
tail = run_filter(zeros(n), state, n) # full ringing
for i in 0..n: target[i] = x[i] - tail[i]
```
After:
```text
# approximate for bound < n; the error is the omitted tail
bound = n
if effort == 0: bound = floor(n / 2)
tail = run_filter(zeros(bound), state, bound)
for i in 0..bound: target[i] = x[i] - tail[i]
for i in bound..n: target[i] = x[i]
```

## speexdsp-010 — Rank candidates on every second sample

### Generic form
Before:
```text
for lag in lo..hi:
    s = 0
    for i in 0..n: s += x[i] * y[off + i - lag]
    corr[lag - lo] = s
```
After:
```text
# approximate: estimates half of the full sum, for ranking only
for lag in lo..hi:
    s = 0
    for i in 0..n step 2: s += x[i] * y[off + i - lag]
    corr[lag - lo] = s
```

## speexdsp-011 — Let the inner loop grow with the known non-zero part

### Generic form
Before:
```text
# product of (1 - c[k] * z + z^2) for k in 0..m
for i in 0..2 * m + 1: p[i] = 0
p[0] = 1
for k in 0..m:
    for i in 2 * m down to 0:         # always the full length
        t = p[i]
        if i >= 1: t -= c[k] * p[i - 1]
        if i >= 2: t += p[i - 2]
        p[i] = t
```
After:
```text
p[0] = 1
for k in 0..m:
    len = 2 * k + 1                   # terms present so far
    p[len] = 0; p[len + 1] = 0
    for i in len + 1 down to 2:       # only terms that can change
        p[i] += p[i - 2] - c[k] * p[i - 1]
    p[1] -= c[k] * p[0]
```

## speexdsp-012 — Rank by index first; build state only for the winners

### Generic form
Before:
```text
for p in 0..parents:
    for c in 0..choices:
        err = parent_err[p] + cost(p, c)
        if err < worst(best):
            state = copy(old[p])
            update(state, c)          # long loop
            insert(best, err, state)  # also moves full states
```
After:
```text
for p in 0..parents:
    for c in 0..choices:
        err = parent_err[p] + cost(p, c)
        if err < worst(best):
            insert(best, err, [p, c]) # three numbers
for k in 0..length(best):             # at most N times
    p = best[k].item[0]
    c = best[k].item[1]
    state = copy(old[p])
    update(state, c)
    best[k].item = state
```

## speexdsp-014 — Record side data only where a consumer provided a place

### Generic form
Before:
```text
function run_block(st, b):
    v = compute(b)
    for i in 0..n: st.saved[b * n + i] = v[i]   # always kept
    return use(v)
function get_saved(st, dst):
    for i in 0..total: dst[i] = st.saved[i]     # second copy
```
After:
```text
function run_block(st, b):
    v = compute(b)                    # block-sized temporary
    if st.save_to:                    # set by the consumer
        for i in 0..n: st.save_to[b * n + i] = v[i]
    return use(v)
```

## speexdsp-015 — Clear each output byte when you reach it, not the whole buffer

### Generic form
Before:
```text
function reset():
    for i in 0..capacity: buf[i] = 0
    pos = 0; bit = 0
function put(b):
    buf[pos] = buf[pos] | (b << (7 - bit))
    bit += 1
    if bit == 8: bit = 0; pos += 1
```
After:
```text
function reset():
    buf[0] = 0
    pos = 0; bit = 0
function put(b):                      # buf has one spare byte
    buf[pos] = buf[pos] | (b << (7 - bit))
    bit += 1
    if bit == 8: bit = 0; pos += 1; buf[pos] = 0
```

## speexdsp-017 — Apply a costly correction to one part per step, in rotation

### Generic form
Before:
```text
for j in 0..M:
    update(part[j])
    constrain(part[j])                # two transforms each
```
After:
```text
# by design: part j > 0 is constrained every M - 1 steps
for j in 0..M:
    update(part[j])
    if j == 0 or step % (M - 1) == j - 1:
        constrain(part[j])
step += 1
```

## speexdsp-018 — Pick a full table or an interpolated one by comparing their sizes

### Generic form
Before:
```text
build_coarse_table(taps, over)        # interpolate every time
function output(phase):
    return filter_interpolated(phase)
```
After:
```text
full = taps * den                     # one row per exact phase
coarse = taps * over + 8
use_full = full <= max(coarse, budget)
if use_full: build_full_table(taps, den)
else: build_coarse_table(taps, over)
function output(phase):
    if use_full: return filter_direct(phase)
    return filter_interpolated(phase)
```

## speexdsp-019 — Divide out the steep part so a tiny table is enough

### Generic form
Before:
```text
function f(x):
    return special_series(x)          # steep near zero, 1 far away
```
After:
```text
# T[k] = special_series(x) * sqrt(x) at x = k / 2, for k = 0..20
# relative error up to 0.21 %, measured for x from 0.05 to 40
function f(x):
    p = 2 * x
    k = floor(p)
    if k > 19: return 1 + c / x       # asymptote
    r = p - k
    smooth = (1 - r) * T[k] + r * T[k + 1]
    return smooth / sqrt(x + tiny)
```

## speexdsp-020 — Insert into a small top-N list from the worst end

### Generic form
Before:
```text
for i in 0..count:
    if used < N or d[i] < best[N - 1]:
        j = 0
        while j < used and d[i] >= best[j]: j += 1
        for k in N - 1 down to j + 1:
            best[k] = best[k - 1]; idx[k] = idx[k - 1]
        best[j] = d[i]; idx[j] = i
        used = min(used + 1, N)
```
After:
```text
for i in 0..count:
    if used < N or d[i] < best[N - 1]:
        k = min(used, N - 1)
        while k > 0 and d[i] < best[k - 1]:
            best[k] = best[k - 1]; idx[k] = idx[k - 1]
            k -= 1
        best[k] = d[i]; idx[k] = i
        used = min(used + 1, N)
```

## speexdsp-027 — Advance a rational position with precomputed whole and fractional steps

### Generic form
Before:
```text
for k in 0..count:
    total = k * num
    idx[k] = floor(total / den)
    phase[k] = total % den
```
After:
```text
step_int = floor(num / den)           # once per rate change
step_frac = num % den
i = 0; f = 0
for k in 0..count:
    idx[k] = i
    phase[k] = f
    i += step_int
    f += step_frac
    if f >= den: f -= den; i += 1
```

## speexdsp-029 — Transform away a vertical slope before fitting a polynomial

### Generic form
Before:
```text
function angle(x):
    return exact_acos(x)
```
After:
```text
# absolute error up to 0.0007 rad, measured over [-1, 1]
function angle(x):
    neg = x < 0
    f = 1 - abs(x)
    r = sqrt(f * (2.0104 + f * (0.27373 + f * 0.18136)))
    if neg: return PI - r
    return r
```

## speexdsp-030 — Fold the input by symmetry and use a polynomial in the square

### Generic form
Before:
```text
function c(x):                        # 0 <= x <= PI
    return library_cos(x)
```
After:
```text
# absolute error up to 0.0000068, measured over [0, PI]
function c(x):                        # 0 <= x <= PI only
    s = 1
    if x > PI / 2:
        x = PI - x
        s = -1
    y = x * x
    p = 0.0414877472 - 0.0012712095 * y
    return s * (0.9999932946 + y * (-0.4999124376 + y * p))
```

## speexdsp-031 — Use a small private float only where the range is huge

### Generic form
Before:
```text
for i in 0..n:                        # a library call each
    out[i] = emulated_float_multiply(a[i], b[i])
```
After:
```text
# each product is low by a relative error below 3 * 2^-14
function pack(x):                     # x >= 0
    if x == 0: return [0, 0]
    e = floor_log2(x) - 14            # one bit search
    return [floor(x / pow(2, e)), e]  # one shift
function times(p, q):
    m = floor(p[0] * q[0] / 32768)
    e = p[1] + q[1] + 15
    if m > 0 and m < 16384: m = floor(p[0] * q[0] / 16384); e -= 1
    return [m, e]
for i in 0..n: out[i] = times(pack(a[i]), pack(b[i]))
```

## speexdsp-032 — Add a group at full precision, then shift once

### Generic form
Before:
```text
sum = 0
for i in 0..n:
    sum += (x[i] * y[i]) >> 6         # 6 bits lost in each term
```
After:
```text
# n is a multiple of 4; results differ by rounding: the grouped sum
# drops less, so 0 <= after - before < n
# needs abs(x[i] * y[i]) < 2^29
sum = 0
for i in 0..n step 4:
    part = x[i] * y[i]
    part += x[i + 1] * y[i + 1]
    part += x[i + 2] * y[i + 2]
    part += x[i + 3] * y[i + 3]
    sum += part >> 6
```

## speexdsp-033 — Merge a scale factor into the shift that already follows

### Generic form
Before:
```text
for i in 0..n:
    v = (x[i] + 2) >> 2               # scale by 1/4, loses 2 bits
    out[i] = (v * c[i] + 16384) >> 15
```
After:
```text
# closer to the exact product, so the last bit can differ
for i in 0..n:
    out[i] = (x[i] * c[i] + 65536) >> 17
```

## speexdsp-034 — Use the wider accumulator only in the modes that can show the difference

### Generic form
Before:
```text
function pick_kernel(quality):
    return sum_in_double              # every mode pays
```
After:
```text
function pick_kernel(quality):
    if quality > 8: return sum_in_double
    return sum_in_single              # rounding is below filter error
```

## speexdsp-038 — Group sliding offsets by alignment and load each group once

### Generic form
Before:
```text
for lag in 0..lags:
    sum = zero_vector()
    for j in 0..n step W:
        sum += load(x, j) * load(y, lag + j)     # unaligned
    corr[lag] = sum_lanes(sum)
```
After:
```text
# n is a multiple of W; y needs 2 * W readable spare elements
for j in 0..n step W: xv[j / W] = load(x, j)
for off in 0..W:
    for j in 0..n + lags step W: yv[j / W] = load(y, off + j)
    for lag in off..lags step W:
        base = (lag - off) / W
        sum = zero_vector()
        for j in 0..n / W:
            sum += xv[j] * yv[base + j]          # aligned
        corr[lag] = sum_lanes(sum)
```

## speexdsp-039 — Round a free length up to the vector width

### Generic form
Before:
```text
j = 0; sum = 0
while j + W <= taps:
    sum += dot_vec(x, c, j)
    j += W
while j < taps:                       # up to W - 1 scalar steps
    sum += x[j] * c[j]
    j += 1
```
After:
```text
padded = ceil(taps / W) * W           # at set-up
for j in taps..padded: c[j] = 0       # or design a longer filter
# per call
sum = 0
for j in 0..padded step W:
    sum += dot_vec(x, c, j)
```

## speexdsp-043 — Reorder steps so each temporary is used up before the next is made

### Generic form
Before:
```text
for j in 0..M:
    for i in 0..n:
        grad[j][i] = p[i] * X[j][i] * E[i]
for j in 0..M:
    for i in 0..n:
        W[j][i] += rate[j] * grad[j][i]
```
After:
```text
for j in 0..M:
    for i in 0..n:
        W[j][i] += rate[j] * (p[i] * X[j][i] * E[i])
```

## speexdsp-044 — Store overlapping triangular bands as one index and two weights

### Generic form
Before:
```text
for b in 0..bands:
    out[b] = 0
    for i in 0..n:                    # nearly all weights are zero
        out[b] += weight[b][i] * power[i]
```
After:
```text
for b in 0..bands: out[b] = 0
for i in 0..n:
    b = left[i]
    out[b] += wl[i] * power[i]
    out[b + 1] += wr[i] * power[i]
```

## speexdsp-046 — Store trained tables in the narrowest type that keeps their precision

### Generic form
Before:
```text
# table: 32-bit floats
for i in 0..n:
    out[i] = gain * table[row * n + i]
```
After:
```text
# offline: small[k] = round(table[k] * 32), stored as signed bytes
# each element is off by at most gain / 64
g = gain / 32                         # scale folded into the gain
for i in 0..n:
    out[i] = g * small[row * n + i]
```

## speexdsp-047 — Store independent values and compute the products when needed

### Generic form
Before:
```text
# 6 stored values per row: three gains and three products
for r in 0..rows:
    s = 0
    for k in 0..6:
        s += t[r * 6 + k] * c[k]
    score[r] = s
```
After:
```text
# 3 stored values per row
for r in 0..rows:
    g0 = g[r * 3]
    g1 = g[r * 3 + 1]
    g2 = g[r * 3 + 2]
    s = g0 * c[0] + g1 * c[1] + g2 * c[2]
    s += g0 * g1 * c[3] + g1 * g2 * c[4] + g0 * g2 * c[5]
    score[r] = s
```

## speexdsp-048 — Pass the summary the reader needs instead of the raw data

### Generic form
Before:
```text
copy = get_signal(inner)              # total values
for b in 0..blocks:
    e = 0
    for i in 0..n: e += copy[b * n + i] * copy[b * n + i]
    level[b] = sqrt(e / n)
```
After:
```text
# inside the owner, over its own data
function get_levels(sig):
    for b in 0..blocks:
        e = 0
        for i in 0..n: e += sig[b * n + i] * sig[b * n + i]
        level[b] = sqrt(e / n)
    return level
level = get_levels(inner.sig)         # one value per block
```

## speexdsp-049 — Size each history buffer by how far back it is really read

### Generic form
Before:
```text
KEEP = 640                            # one size for all signals
for i in 0..KEEP - block: buf[i] = buf[i + block]
for i in 0..block: buf[KEEP - block + i] = fresh[i]
now = KEEP - block
```
After:
```text
keep = max_lag + block                # the furthest read is max_lag
for i in 0..max_lag: buf[i] = buf[i + block]
for i in 0..block: buf[max_lag + i] = fresh[i]
now = max_lag                         # reads buf[now + i - lag]
```

## speexdsp-050 — Keep high precision for updating and a narrow copy for reading

### Generic form
Before:
```text
for i in 0..n:
    y += (w32[i] / 65536) * x[i]      # wide multiply
    w32[i] += step[i]
```
After:
```text
# by design y differs by the fraction dropped: < abs(x[i]) per term
for i in 0..n:
    y += (w32[i] >> 16) * x[i]        # 16 x 16 bit multiply
    w32[i] += step[i]                 # full precision kept
```

## speexdsp-052 — Give all layers one scratch stack

### Generic form
Before:
```text
function process(x):                  # each layer allocates its own
    tmp = allocate(n)
    work(tmp, x)
    inner_process(x)                  # allocates again inside
    release(tmp)
```
After:
```text
function process(x, s):
    mark = s.top
    tmp = s.base + s.top
    s.top = align(s.top + n)
    check(s.top <= s.size)
    work(tmp, x)
    inner_process(x, s)               # continues behind tmp
    s.top = mark
```

## speexdsp-055 — Use the transposed form so a recursive filter keeps one state array

### Generic form
Before:
```text
for i in 0..n:
    acc = b[0] * x[i]
    for j in 1..order + 1:
        acc += b[j] * xh[j - 1] - a[j] * yh[j - 1]
    for j in order - 1 down to 1:
        xh[j] = xh[j - 1]; yh[j] = yh[j - 1]
    xh[0] = x[i]; yh[0] = acc
    y[i] = acc
```
After:
```text
# mem has order + 1 entries; the last one stays zero
for i in 0..n:
    xi = x[i]
    yi = b[0] * xi + mem[0]
    for j in 0..order:                # independent across j
        mem[j] = mem[j + 1] + b[j + 1] * xi - a[j + 1] * yi
    y[i] = yi
```

## speexdsp-056 — When splitting into two bands, compute only kept samples and share the products

### Generic form
Before:
```text
for i in 0..n:
    lo[i] = 0; hi[i] = 0
    for j in 0..taps:
        lo[i] += h[j] * x[i + j]
        hi[i] += (1 - 2 * (j % 2)) * h[j] * x[i + j]
for k in 0..floor(n / 2):
    low[k] = lo[2 * k]
    high[k] = hi[2 * k]
```
After:
```text
for k in 0..floor(n / 2):
    even = 0; odd = 0
    for j in 0..taps step 2:          # taps is even
        even += h[j] * x[2 * k + j]
        odd += h[j + 1] * x[2 * k + j + 1]
    low[k] = even + odd
    high[k] = even - odd
```

## speexdsp-060 — Run a long filter as equal blocks in the frequency domain

### Generic form
Before:
```text
for i in 0..n:
    y[i] = 0
    for j in 0..pieces * n:           # every tap for every sample
        if t * n + i - j >= 0:
            y[i] += h[j] * x[t * n + i - j]
```
After:
```text
# H[p] = rfft(piece p followed by n zeros), prepared once
X[t] = rfft(join(block(x, t - 1), block(x, t)))   # length 2n
Y = zeros()
for p in 0..min(pieces, t + 1):
    accumulate(Y, X[t - p], H[p])     # complex multiply-add
z = irfft(Y)
for i in 0..n: y[i] = z[n + i]        # first half is wrapped around
```

## speexdsp-062 — Count operations inside the arithmetic primitives

### Generic form
Before:
```text
function mul(a, b): return a * b
t0 = clock()
run(frame)
report(clock() - t0)                  # noisy and host-specific
```
After:
```text
# counting build only; the release build maps mul to a * b
ops = 0
function mul(a, b):
    ops += 1                          # or the cost on the target
    return a * b
run(frame)
report(ops)                           # same number on every run
```
