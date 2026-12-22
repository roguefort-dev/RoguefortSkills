# Before/after examples for pffft cards (20 cards)

Each `## <card id>` section holds one or more examples. A "Generic form" example is language-neutral pseudocode of the technique; the others are real changes, cut down to the lines that show the technique and distilled from the cited commits, not verbatim. Fetch one card's examples with:
awk '/^## pffft-NNN /{p=1;print;next} /^## /{p=0} p' pffft.md

## pffft-001 — Compose several levels of permutation into a single sweep

### Generic form
Before:
```text
for level in 0..levels:
    for i in 0..n:
        tmp[i] = data[perm(level, i)]
    swap(tmp, data)
```
After:
```text
digits = zeros(levels)
src = 0
for i in 0..n:
    out[i] = data[src]
    d = 0
    src += stride[0]; digits[0] += 1
    while d + 1 < levels and digits[d] == radix[d]:
        src -= radix[d] * stride[d]; digits[d] = 0
        d += 1
        src += stride[d]; digits[d] += 1
```

## pffft-002 — Merge a leftover tiny stage into its neighbour as one larger kernel

### Generic form
Before:
```text
stages = [4, 4, 4, 2]       # last stage does little work
for r in stages:
    run_stage(r, data)
```
After:
```text
stages = [4, 4, 8]          # 4 x 2 merged into one kernel
for r in stages:
    run_stage(r, data)
```

## pffft-003 — Leave intermediate data in the order the algorithm produces

### Generic form
Before:
```text
spec = reorder(forward(signal))
prod = pointwise(spec, filter_spec)
out  = inverse(unorder(prod))
```
After:
```text
spec = forward_native(signal)
prod = pointwise(spec, filter_spec_native)
out  = inverse_native(prod)
```

## pffft-004 — Compute loop geometry once at setup, not on every call

### Generic form
Before:
```text
function run(plan, data):
    done = 1
    for r in plan.factors:
        inner = plan.n / (done * r)
        stage(data, r, done, inner)
        done *= r
```
After:
```text
function setup(plan):
    for each stage s:
        plan.stage[s] = (radix, done, inner)
function run(plan, data):
    for s in plan.stage:
        stage(data, s.radix, s.done, s.inner)
```

## pffft-005 — Index a sine table with a wrapping integer phase

### Generic form
Before:
```text
phase = phase + step
if phase >= 2 * PI: phase -= 2 * PI
s = sin(phase); c = cos(phase)
```
After:
```text
phase = wrap(phase + step)             # unsigned integer
i = phase >> (WORD_BITS - TABLE_BITS)
s = table[i]
c = table[i + TABLE_SIZE / 4]          # 5/4-length table
```

## pffft-006 — Give the "loop runs once" case its own code

### Generic form
Before:
```text
for k in 0..outer:
    for i in 0..inner:      # inner is often 1
        kernel(k, i)
```
After:
```text
if inner == 1:
    for k in 0..outer: kernel_single(k)
else:
    for k in 0..outer:
        for i in 0..inner: kernel(k, i)
```

## pffft-009 — Prefetch the output lines when a loop is stalled on stores

### Generic form
Before:
```text
for i in 0..n:
    for s in 0..streams:
        out[s][i] = compute(i, s)
```
After:
```text
ahead = 128 bytes if size >= threshold else none
for i in 0..n:
    for s in 0..streams:
        if ahead: prefetch_for_write(out[s] + i + ahead)
        out[s][i] = compute(i, s)
# two specialised loops, chosen once per call
```

## pffft-010 — Trigger a cache workaround on the aliasing stride, not on total size

### Generic form
Before:
```text
use_prefetch = total_bytes >= limit
```
After:
```text
aliases = (stream_stride_bytes mod way_size) == 0
          and stream_count >= ways
use_prefetch = aliases
```

## pffft-011 — Never reload with a different width what you just stored

### Generic form
Before:
```text
store_vector(buf, v)
buf[0] = scalar_fix        # narrow store
v = load_vector(buf)       # wide load: stalls
```
After:
```text
v = insert_lane(v, 0, scalar_fix)
# or: reload only with the width that was stored
```

## pffft-012 — Reduce the angle exactly in integers before calling sine and cosine

### Generic form
Before:
```text
for k in 0..n:
    angle = 2 * PI * k / n
    table[k] = (cos(angle), sin(angle))
```
After:
```text
for k in 0..n:
    (j, octant) = fold_to_first_octant(k, n)  # integers
    angle = 2 * PI * j / n
    (c, s) = (cos(angle), sin(angle))
    table[k] = undo_folding(c, s, octant)
```

## pffft-019 — Reshape a kernel when the compiler runs out of registers

### Generic form
Before:
```text
c0..c5 = constants held live across the loop
for i in 0..n:
    out = kernel(in[i], c0..c5)   # spills each time
```
After:
```text
consts = local_array(c0..c5)
for i in 0..n:
    out = kernel(in[i], reload c from consts when used)
# fewer live values, no spills of working data
```

## pffft-020 — Vectorise across independent subproblems instead of inside one

### Generic form
Before:
```text
function solve(x):            # scalar, irregular inside
    for each step: combine elements of x
```
After:
```text
# lane L holds subproblem L
v = interleave(sub[0], sub[1], sub[2], sub[3])
solve_same_code(v)            # each variable is a vector
transpose_blocks(v)
merge_lanes(v)                # one final combine stage
```

## pffft-021 — Use wider registers by pairing two rows, keeping the narrow layout

### Generic form
Before:
```text
for i in 0..n:
    a = load4(x[i]); b = load4(y[i])
    store4(x[i], a + b); store4(y[i], a - b)
```
After:
```text
for i in 0..n step 2:
    a = load8(x[i], x[i+1]); b = load8(y[i], y[i+1])
    store8(x[i], a + b); store8(y[i], a - b)
handle_odd_row_with_narrow_code()
```

## pffft-022 — Move register halves through load and store ports, not the shuffle port

### Generic form
Before:
```text
a = load8(p0); b = load8(p1)
lo = shuffle(a, b, low_halves)
hi = shuffle(a, b, high_halves)
store8(q0, lo); store8(q1, hi)
```
After:
```text
a = load8(p0); b = load8(p1)
store_low_half(q0, a);  store_low_half(q0 + 4, b)
store_high_half(q1, a); store_high_half(q1 + 4, b)
```

## pffft-026 — Buffer each output stream until a whole cache line can be written

### Generic form
Before:
```text
for i in 0..n:
    for s in 0..streams:
        out[s][i] = compute(i, s)   # part of a line
```
After:
```text
for i in 0..n step per_line:
    count = min(per_line, n - i)
    for s in 0..streams:
        for k in 0..count:
            line[k] = compute(i + k, s)
        if count == per_line: store_full_line(out[s] + i, line)
        else: copy(out[s] + i, line, count)
```

## pffft-027 — Handle the edge cases of a row while the row is still in cache

### Generic form
Before:
```text
for r in rows: first(r)
for r in rows: middle(r)
for r in rows: last(r)
```
After:
```text
for r in rows:
    first(r)
    middle(r)
    last(r)
```

## pffft-029 — Use a cheaper product when one operand is known to be real

### Generic form
Before:
```text
for k in 0..bins:
    out[k].re = a[k].re * h[k].re - a[k].im * h[k].im
    out[k].im = a[k].re * h[k].im + a[k].im * h[k].re
```
After:
```text
for k in 0..bins:       # h is real
    out[k].re = a[k].re * h[k]
    out[k].im = a[k].im * h[k]
```

## pffft-032 — Decimate with integrators and combs in wrapping integers

### Generic form
Before:
```text
# h = triangle of 2 * ratio - 1 taps; samples before in[0] are 0
for each output m:
    acc = 0
    for t in 0..taps:
        acc += in[(m - 1) * ratio + 1 + t] * h[t]
    out[m] = acc
```
After:
```text
for each input x:                 # input rate
    s1 = wrap(s1 + x)
    s2 = wrap(s2 + s1)
    if last_of_group:             # output rate
        d1 = wrap(s2 - prev_s2); prev_s2 = s2
        out.append(wrap(d1 - prev_d1)); prev_d1 = d1
```

## pffft-033 — Pick thresholds from a per-CPU table at setup

### Generic form
Before:
```text
if size > 24 KiB: use_prefetch()     # one guess for all
```
After:
```text
# once, at setup
plan.limits = tuning_table[detect_core()] or defaults
# per call
if size > plan.limits.prefetch_from: use_prefetch()
```

## pffft-035 — Benchmark at several code alignments and keep the fastest batches

### Generic form
Before:
```text
t = time(run old 1000000 times)
u = time(run new 1000000 times)
report(t / u)
```
After:
```text
for pad in [0, 16, 32, 48]:
    builds = compile(old, pad), compile(new, pad)
    repeat many times:
        for b in shuffled(builds):
            best[b] = min(best[b], cycles(short_batch(b)))
report(compare best over all pads)
```
