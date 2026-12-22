# Before/after examples for fftw cards (33 cards)

Each `## <card id>` section holds one or more examples. A "Generic form" example is language-neutral pseudocode of the technique; the others are real changes, cut down to the lines that show the technique and distilled from the cited commits, not verbatim. Fetch one card's examples with:
awk '/^## fftw-NNN /{p=1;print;next} /^## /{p=0} p' fftw.md

## fftw-001 — Choose the algorithm by timing candidates on the real machine

### Generic form
Before:
```text
function transform(x):
    if size(x) < LIMIT: algo_a(x)      # guess
    else: algo_b(x)
```
After:
```text
function make_plan(shape):
    best = none
    for solver in applicable(shape):
        plan = solver.build(shape)
        if best == none or time(plan) < time(best):
            best = plan
    return best
plan = make_plan(shape)     # once
plan.run(x)                 # many times
```

## fftw-003 — Cut a search with cheap rules, then relax them only on failure

### Generic form
Before:
```text
function plan(p):
    return best over all solvers(p)
```
After:
```text
function plan(p):
    r = search(p, skip = {slow, ugly})
    if r == none: r = search(p, skip = {slow})
    if r == none: r = search(p, skip = {})
    return r
# inside search: stop at the first clearly good option
```

## fftw-005 — Halve the longer side recursively until a tile is reached

### Generic form
Before:
```text
for i in 0..n step t:
    for j in 0..m step t:
        tile(i, min(i + t, n), j, min(j + t, m))
```
After:
```text
function visit(i0, i1, j0, j1):
    loop:
        if i1 - i0 >= j1 - j0 and i1 - i0 > t:
            mid = (i0 + i1) / 2
            visit(i0, mid, j0, j1); i0 = mid
        else if j1 - j0 > t:
            mid = (j0 + j1) / 2
            visit(i0, i1, j0, mid); j0 = mid
        else:
            tile(i0, i1, j0, j1); return
```

## fftw-006 — Transpose non-square data in place using blocks from the common divisor

### Generic form
Before:
```text
tmp = allocate(n * m)
transpose(data, tmp)
copy(tmp, data)
```
After:
```text
d = gcd(n, m)
if element is large: follow_cycles(data)
else if d is large:
    small_transposes(data, buffer of n * m / d)
    swap_square_blocks(data, d)
    small_transposes(data, buffer of n * m / d)
else:
    move excess strip to buffer
    transpose the square part in place, then reinsert
```

## fftw-007 — Do not measure until there is something to compare

### Generic form
Before:
```text
for c in candidates:
    t = measure(c)
    if t < best_t: best = c; best_t = t
```
After:
```text
for c in candidates:
    if best == none: best = c; continue
    if best_t unknown: best_t = measure(best)
    t = measure(c)
    if t < best_t: best = c; best_t = t
```

## fftw-008 — Give plans a sleeping state and build tables only on activation

### Generic form
Before:
```text
function build(problem):
    plan.table = compute_table(problem)     # expensive
    return plan
best = cheapest of build(p) for all options
```
After:
```text
function build(problem):
    return plan with sizes only
function activate(plan):
    plan.table = compute_table(plan.sizes)
best = cheapest of build(p) for all options
activate(best)
```

## fftw-009 — Memoise the search over subproblems by a hash of the problem

### Generic form
Before:
```text
function best(problem):
    for s in solvers:
        try s using best(sub) for sub in s.split(problem)
    return cheapest
```
After:
```text
function best(problem):
    sig = digest(problem)           # hashed once
    hit = table.get(sig)
    if hit: return build(hit.solver, problem)
    result = search all solvers as before
    table.put(sig, id_of(result.solver))
    return result
```

## fftw-010 — Save tuning results and tag them with the configuration

### Generic form
Before:
```text
on start:
    tuning = measure_everything()    # each run
```
After:
```text
on start:
    saved = read_file()
    if saved.config_hash == hash(build_options, features):
        tuning = saved.data
    else:
        tuning = measure_everything()
        write_file(hash(build_options, features), tuning)
```

## fftw-011 — Keep durable and temporary cache entries in separate tables

### Generic form
Before:
```text
function end_of_job():
    for slot in table:
        if not slot.keep: remove(slot)
```
After:
```text
function lookup(k):
    return durable.get(k) or scratch.get(k)
function end_of_job():
    free(scratch)
    scratch = new_table()
```

## fftw-012 — Share constant tables through a reference-counted registry

### Generic form
Before:
```text
function activate(plan):
    plan.table = compute_table(plan.n, plan.m)
```
After:
```text
function activate(plan):
    t = registry.find(n == plan.n and m >= plan.m)
    if t == none:
        t = compute_table(plan.n, plan.m)
        registry.add(t)
    t.users += 1
    plan.table = t
```

## fftw-013 — Replace a big table by two square-root-sized ones

### Generic form
Before:
```text
for k in 0..n: table[k] = root(k, n)      # n sin/cos pairs
w = table[k]
```
After:
```text
r = power of two near sqrt(n)
for i in 0..r:     low[i]  = root(i, n)
for i in 0..ceil(n / r): high[i] = root(i * r, n)
w = high[k div r] * low[k mod r]
```

## fftw-014 — Store a few coefficients and compute the rest by multiplication

### Generic form
Before:
```text
for j in 0..m:
    w1..w15 = load 15 coefficients(j)
    kernel16(data[j], w1..w15)
```
After:
```text
for j in 0..m:
    w1, w3, w9, w15 = load 4 coefficients(j)
    others = products such as w3 * conj(w1), w9 * w1
    kernel16(data[j], w1, w3, w9, w15, others)
```

## fftw-015 — Keep a small table of index multiples

### Generic form
Before:
```text
a = x[k1 * stride]; b = x[k2 * stride]; c = x[k3 * stride]
```
After:
```text
# at plan time
for k in 0..max: at[k] = k * stride
# in the kernel
a = x[at[k1]]; b = x[at[k2]]; c = x[at[k3]]
```

## fftw-016 — Remove index wrapping from the inner loop

### Generic form
Before:
```text
j = 0
for i in 0..n:
    acc += x[i] * w[j]
    j += step
    if j >= n: j -= n         # unpredictable
```
After:
```text
# table row for this step, stored in access order
row = ordered[step]
for i in 0..n:
    acc += x[i] * row[i]
```

## fftw-018 — Multiply modulo p by doubling and conditional subtraction

### Generic form
Before:
```text
function mulmod(x, y, p):
    if product_fits(x, y): return (x * y) mod p
    h = y / 2
    return (mulmod(x, h, p) + mulmod(x, y - h, p)) mod p
```
After:
```text
function mulmod(x, y, p):          # x, y < p
    if y > x: swap(x, y)
    r = 0
    while y > 0:
        if y is odd: r = r + x; if r >= p: r -= p
        x = x + x; if x >= p: x -= p
        y = y >> 1
    return r
```

## fftw-019 — Get the last partial block by clamping, not dividing

### Generic form
Before:
```text
function block_len(n, block, i):
    full = n / block
    if i < full:  return block
    if i == full: return n mod block
    return 0
```
After:
```text
function block_len(n, block, i):
    rest = n - i * block
    return clamp(rest, 0, block)
```

## fftw-020 — Generate straight-line kernels and simplify them symbolically

### Generic form
Before:
```text
function small_transform(x, n):
    for each stage, for each pair:
        generic butterfly with table lookups
```
After:
```text
# generator, run at build time
graph = evaluate(transform(symbols(n)))
graph = fold_constants(graph)
graph = share_equal_and_negated_nodes(graph)
graph = collect_common_factors(graph)
emit(schedule(graph), name = "kernel_" + n)
```

## fftw-021 — Order straight-line code by cutting its dependency graph in halves

### Generic form
Before:
```text
emit all first-stage operations
emit all second-stage operations
emit all third-stage operations      # long lifetimes
```
After:
```text
function schedule(graph):
    if graph is small: emit(graph); return
    for part in connected_components(graph):
        (early, late) = cut_in_middle(part)
        schedule(early)
        schedule(late)
```

## fftw-022 — Stop a compiler rewrite that makes generated code slower

### Generic form
Before:
```text
for i in 0..n:
    use x[1 * stride], x[2 * stride] ... x[31 * stride]
    # compiler keeps 31 separate pointers and spills them
```
After:
```text
for i in 0..n:
    use x[1 * stride], x[2 * stride] ... x[31 * stride]
    stride = stride xor opaque_zero
    # stride looks changed each time, so no pointer explosion
```

## fftw-024 — Transpose two vectors in registers and store them whole

### Generic form
Before:
```text
store_low(out + 0, a);  store_high(out + s, a)
store_low(out + 2, b);  store_high(out + s + 2, b)
```
After:
```text
lo = combine_low(a, b)
hi = combine_high(a, b)
store_full(out + 0, lo)
store_full(out + s, hi)
```

## fftw-025 — Finish an odd count with a vector step whose lanes alias

### Generic form
Before:
```text
for i in 0..n - n mod 2 step 2:
    kernel_vector(x + i, lane_stride = 1)
if n mod 2 == 1:
    kernel_scalar(x + n - 1)
```
After:
```text
for i in 0..n - n mod 2 step 2:
    kernel_vector(x + i, lane_stride = 1)
if n mod 2 == 1:
    kernel_vector(x + n - 1, lane_stride = 0)
```

## fftw-026 — Use the three-operand form when inputs are needed again

### Generic form
Before:
```text
t = copy(a)
t = masked_add(mask, t, b)
u = copy(a)
u = masked_sub(mask, u, b)
```
After:
```text
t = add(a, b)        # all lanes, separate target
u = sub(a, b)
store_masked(mask, out0, t); store_masked(mask, out1, u)
```

## fftw-027 — Copy strided data into a small contiguous buffer before working on it

### Generic form
Before:
```text
for c in 0..cols:
    kernel(data + c, stride = row_len)
```
After:
```text
for c in 0..cols step batch:
    count = min(batch, cols - c)     # last batch may be short
    copy_in(buf, data, columns c .. c+count)
    for b in 0..count:
        kernel(buf + b, stride = batch)
    copy_out(data, buf, columns c .. c+count)
```

## fftw-028 — Space buffers off the power of two

### Generic form
Before:
```text
distance = n                     # often 1024, 4096 ...
buf[k] = base + k * distance
```
After:
```text
distance = smallest d >= n with d mod 8 == 6
buf[k] = base + k * distance
```

## fftw-029 — Transpose in tiles, through a buffer when strides conflict

### Generic form
Before:
```text
for i in 0..n:
    for j in 0..m:
        out[j][i] = in[i][j]
```
After:
```text
t = sqrt(cache_bytes / (elem_bytes * 2))
for each tile (I, J) of size t x t:
    if stride_conflicts:
        buf = read tile (I, J) row by row
        write buf to out column block by row
    else:
        for i in I: for j in J: out[j][i] = in[i][j]
```

## fftw-030 — Reorder loops and tables together so both are read sequentially

### Generic form
Before:
```text
for j in 0..m:
    for k in 1..r:
        data[k * m + j] *= table[j * (r - 1) + k - 1]
```
After:
```text
# table regenerated with k as the outer index
t = 0
for k in 1..r:
    for j in 0..m:
        data[k * m + j] *= table[t]
        t += 1
```

## fftw-033 — Keep finished threads waiting for the next job

### Generic form
Before:
```text
for j in 1..jobs: t[j] = create_thread(work, j)
work(0)
for j in 1..jobs: join(t[j])
```
After:
```text
for j in 1..jobs:
    w = idle.pop() or create_worker()
    w.job = (work, j)
    signal(w)
work(0)
wait until all jobs report done
# each worker: run job, report, idle.push(self), sleep
```

## fftw-034 — Let the host application run your parallel loops

### Generic form
Before:
```text
library.run():
    own_pool.parallel_for(jobs, work)
```
After:
```text
library.set_parallel_for(callback)
library.run():
    if callback: callback(work, jobs)
    else: own_pool.parallel_for(jobs, work)
```

## fftw-036 — Pick a batch size that divides the total

### Generic form
Before:
```text
batch = MAX_BATCH
main = prepare(batch)
rest = prepare(total mod batch)
```
After:
```text
batch = clamp(total, 1, MAX_BATCH)
for b from batch down to batch / 4:
    if total mod b == 0: batch = b; break
main = prepare(batch)
if total mod batch != 0: rest = prepare(total mod batch)
```

## fftw-038 — Exchange small messages through intermediates in log rounds

### Generic form
Before:
```text
for each peer q in 0..p:
    send(q, block[q])               # p - 1 tiny messages
    receive(q)
```
After:
```text
if block_bytes < LIMIT:
    half = p / 2
    swap with partner in other half: all blocks for that half
    recurse inside own half
else:
    exchange directly with every peer
```

## fftw-039 — Exchange data in fixed pairs with one reusable buffer

### Generic form
Before:
```text
recv_all = allocate(p * block)
for q in 0..p: start_send(q); start_receive(q, recv_all)
wait_all()
copy(recv_all, data)
```
After:
```text
buf = allocate(block)
for round in 0..p:
    q = partner(me, round)
    if q != me:
        copy(data[q], buf)
        send_receive(q, send = buf, receive_into = data[q])
```

## fftw-042 — Reset the upper register halves before leaving wide-vector code

### Generic form
Before:
```text
function kernel_wide(x):
    ... 256-bit work ...
    return
```
After:
```text
function kernel_wide(x):
    ... 256-bit work ...
    clear_upper_halves()
    return
```

## fftw-043 — Calibrate measurements with work like the work being measured

### Generic form
Before:
```text
min_time = resolution_from(pointer_chase_loop)
t = time_once(candidate)
```
After:
```text
min_time = resolution_from(typical_kernel)
reps = 1
loop:
    t = min over several runs of time(repeat candidate reps times)
    if t >= min_time: return t / reps
    reps *= 2
```
