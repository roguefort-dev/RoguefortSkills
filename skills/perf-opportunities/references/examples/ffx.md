# Before/after examples for ffx cards (41 cards)

Each `## <card id>` section holds one or more examples. A "Generic form" example is language-neutral pseudocode of the technique; the others are real changes, cut down to the lines that show the technique and distilled from the cited commits, not verbatim. Fetch one card's examples with:
awk '/^## ffx-NNN /{p=1;print;next} /^## /{p=0} p' ffx.md

## ffx-001 — Solve for the largest safe strength in closed form

### Generic form
Before:
```text
w = MAX_STRENGTH
while w < 0:                              # w is negative
    out = (centre + w * ring_sum) / (1 + 4 * w)
    if 0 <= out <= 1: break
    w = w * 0.5                           # try again
```
After:
```text
# out reaches 0 or 1 exactly at these strengths
lo = min(ring_min, centre)
hi = max(ring_max, centre)
limit_min = lo / max(4 * ring_max, EPS)
limit_max = (1 - hi) / min(4 * ring_min - 4, -EPS)
w = max(-limit_min, limit_max)            # over all channels
w = clamp(w, MAX_STRENGTH, 0) * sharpness
out = (centre + w * ring_sum) / (1 + 4 * w)
```

## ffx-002 — Compute the adaptive weight once from the dominant channel

### Generic form
Before:
```text
for c in [R, G, B]:
    w[c] = adaptive_weight(ring[c])
    out[c] = apply(ring[c], w[c])
```
After:
```text
w = adaptive_weight(ring[G])             # dominant channel
for c in [R, G, B]:
    out[c] = apply(ring[c], w)
# analysis luma without a full matrix, scaled by 2:
luma2 = 0.5 * R + 0.5 * B + G            # two multiply-adds
```

## ffx-003 — Bound the size of a prefix-sum table by fixing the number of workers

### Generic form
Before:
```text
groups = ceil(n / BLOCK)                 # unbounded
count per group -> table[BINS * groups]
scan(table) in log(groups) passes
```
After:
```text
blocks = ceil(n / BLOCK)
groups = max(min(blocks, MAX_GROUPS), 1)  # n may be 0
per_group = blocks / groups
extra     = blocks % groups              # these take one more
count per group -> table[BINS * groups]
r = reduce(table, chunk = BLOCK)         # small
s = scan(r)                              # fits one group
table = scan_chunks(table) + s[chunk]
```

## ffx-004 — Compute one expensive result per 2x2 block and add more where variance is high

### Generic form
Before:
```text
for each pixel:
    result[pixel] = trace(pixel)
```
After:
```text
for each pixel:
    base = (x & 1) == 0 and (y & 1) == 0
    noisy = variance_history[pixel] > LIMIT
    if is_mirror(pixel) or base or noisy:
        append(pixel, copy_flags for its quad)
for each item:                             # from the list
    r = trace(item.pixel)
    store(item.pixel, r)
    for n in item.copy_flags: store(n, r)
```

## ffx-005 — March through a min pyramid and change level as you go

### Generic form
Before:
```text
for i in 0..max_steps:
    p = p + pixel_step
    if outside(p): return miss
    if p.z >= depth[p.xy]: return hit(p)
```
After:
```text
level = 0
for i in 0..max_steps:
    if level < 0: return hit(p)
    if outside(p): return miss
    z = min_depth[level][cell(p, level)]
    if ray_leaves_cell_before(z):
        p = advance_to_cell_border(p, level)
        level = min(level + 1, COARSEST)     # bigger steps
    else:
        p = advance_to_depth(p, max(z, p.z)) # never backwards
        level = level - 1                    # look closer
```

## ffx-006 — Take two samples from every stored offset by mirroring it

### Generic form
Before:
```text
for k in 0..2*N:
    o = rotate(offset[k], angle) * radius
    lvl = level_for(o); w = weight(k)
    acc += w * eval(sample(p + o, lvl))
```
After:
```text
for k in 0..N:
    o = rotate(offset[k], angle) * radius
    lvl = level_for(o); w = weight(k)
    acc += w * (eval(sample(p + o, lvl)) +
                eval(sample(p - o, lvl)))
```

## ffx-007 — Spend a fixed sample budget where a cheap first pass finds variation

### Generic form
Before:
```text
for each pixel: result = estimate(samples = 32)
```
After:
```text
for each pixel: base[p] = estimate(samples = 5)
for each low-res cell c:
    importance[c] = max(base in c) - min(base in c)
blur(importance)
limit = budget / max(average(importance), EPS)
for each pixel:
    extra = min(importance_at(p) * limit, 1) * 27
    result = refine(base[p], extra)
```

## ffx-008 — Reproject by scattering with an atomic minimum

### Generic form
Before:
```text
for each target q:
    best = FAR
    for each source p in search_window(q):
        if lands_on(p, q): best = nearest(best, depth[p])
    out[q] = best
```
After:
```text
fill(out, as_uint(FAR))
for each source p:
    base, w[4] = bilinear_targets(p + motion[p])
    for k in 0..4:
        q = base + corner[k]
        if w[k] > MIN_WEIGHT and inside(q):
            atomic_min(out[q], as_uint(depth[p]))
```

## ffx-009 — Update only the tiles touched by a changed rectangle

### Generic form
Before:
```text
groups = ceil(size / 64)
dispatch(groups):
    process_tile(group_id)
```
After:
```text
first = floor(rect.min / 64)
last  = floor((rect.max - 1) / 64)
dispatch(last - first + 1):
    process_tile(group_id + first)
```

## ffx-010 — Compute the full chain but store only the levels someone reads

### Generic form
Before:
```text
for level in 1..=levels:
    v = reduce(v_neighbours)
    store(image[level], pos, v)
```
After:
```text
for level in 1..=levels:
    v = reduce(v_neighbours)
    if level == needed_level or level == handover_level:
        store(image[level], pos, v)
    if level == levels and pos == 0:
        exposure = to_exposure(v)
```

## ffx-012 — Convert input formats before a multi-tap filter, not inside its loader

### Generic form
Before:
```text
for each output p:
    for t in taps:
        c = to_working_space(load(p + t))    # repeated
        acc += w[t] * c
```
After:
```text
for each input p:
    ready[p] = to_working_space(load(p))      # once
for each output p:
    for t in taps:
        acc += w[t] * ready[p + t]
```

## ffx-013 — Read distant taps from coarser levels

### Generic form
Before:
```text
for t in taps:
    q = p + offset[t] * radius
    acc += eval(sample(depth, q, level = 0))
```
After:
```text
for t in taps:                    # offset[t].log_len precomputed
    q = p + offset[t] * radius
    level = offset[t].log_len + log2(radius) + BIAS
    acc += eval(sample(depth, q, level))
```

## ffx-015 — Bake per-frame random values once into a small tile

### Generic form
Before:
```text
for each ray at p:
    s = sequence[index(frame, dim)]
    s = s ^ scramble[(p.x & 127) + 128 * (p.y & 127)]
    u = to_unit(s)                          # for 2 dimensions
```
After:
```text
for t in tile 128x128:                      # once per frame
    noise[t] = [generate(t, 0), generate(t, 1)]
for each ray at p:
    u = noise[p & 127]
```

## ffx-016 — Accumulate a cheap indicator while loading and skip the heavy loop if it is zero

### Generic form
Before:
```text
result = 0
for s in samples:
    m = load_mask(s)
    result = max(result, pow(m, similarity_power(s)))
```
After:
```text
any = 0
for s in samples:
    mask[s] = load_mask(s)
    any += mask[s]
result = 0
if any > 0:
    for s in samples:
        result = max(result, pow(mask[s], similarity_power(s)))
```

## ffx-017 — Mirror the sampling order so the needed subset is always at the same place

### Generic form
Before:
```text
s = load_4x4(base)                       # always 16 loads
for r in 0..3:
    for c in 0..3:
        v = s[flip_y ? r + 1 : r][flip_x ? c + 1 : c]
        add_to_box(v)                    # select per colour
```
After:
```text
for r in 0..3:                           # 9 loads
    for c in 0..3:
        x = flip_x ? 3 - c : c
        y = flip_y ? 3 - r : r
        s[r][c] = load(base + [x, y])    # select per position
for r in 0..3:
    for c in 0..3: add_to_box(s[r][c])
```

## ffx-018 — Clamp only on the side a constant offset can cross

### Generic form
Before:
```text
function neighbour(p, off, size):
    return clamp(p + off, 0, size - 1)     # min and max
```
After:
```text
function neighbour(p, const off, size):
    r = p + off
    if off < 0: r = max(r, 0)
    if off > 0: r = min(r, size - 1)
    return r                               # tests are folded
```

## ffx-019 — Approximate reciprocal and roots through the float's bit pattern, by required precision

### Generic form
Before:
```text
len  = sqrt(d2)
gain = 1 / (sum + eps)
out  = colour * gain
```
After:
```text
function approx_rcp(x):  return as_float(0x7EF07EBB - as_int(x))
function approx_sqrt(x): return as_float((as_int(x) >> 1) + 0x1FBC4639)
function better_rcp(x):
    r = as_float(0x7EF19FFF - as_int(x))
    return r * (2 - r * x)               # one Newton step
len  = approx_sqrt(d2)                   # steering value
gain = better_rcp(sum + eps)             # visible value
```

## ffx-020 — Approximate fourth and eighth roots by shifting the exponent

### Generic form
Before:
```text
p = pow(x, 1/8)            # logarithm, multiply, exponential
y = pow(p, 8)
```
After:
```text
function eighth_root(x): return as_float((as_int(x) >> 3) + 0x378D8723)
function eighth_power(p):
    p = p * p; p = p * p
    return p * p
p = eighth_root(x)
y = eighth_power(p)
```

## ffx-021 — Keep per-level values in variables and scale them when the level changes

### Generic form
Before:
```text
while marching:
    res = float(size) / 2^level
    inv = 1 / res
    t = (cell_border * inv - origin) / dir
    level += skipped ? 1 : -1
```
After:
```text
inv_dir = dir != 0 ? 1 / dir : HUGE      # finite, avoids inf - inf
res = float(size) / 2^level; inv = 1 / res
while marching:
    t = cell_border * inv * inv_dir - origin * inv_dir
    level += skipped ? 1 : -1
    res *= skipped ? 0.5 : 2
    inv *= skipped ? 2 : 0.5
```

## ffx-024 — Pack several small counters into one word and prefix-sum them together

### Generic form
Before:
```text
for b in 0..4:
    rank[b]  = prefix_sum(key == b ? 1 : 0)      # 4 scans
    total[b] = sum(key == b ? 1 : 0)
start = [0, total0, total0+total1, total0+total1+total2]
pos = start[key] + rank[key]
```
After:
```text
one  = 1 << (key * 8)                 # 8 bits per bin
rank = prefix_sum(one)                # one scan, 4 counters
tot  = sum(one)
start = (tot << 8) + (tot << 16) + (tot << 24)
pos = ((start + rank) >> (key * 8)) & 255
```

## ffx-025 — Sort a block locally so that scattered writes come out in runs

### Generic form
Before:
```text
for each item in block:
    d = digit(item)
    dest[offset[d]++] = item             # jumps between bins
```
After:
```text
local = stable_sort_by_digit(block)      # fast memory
hist  = count_digits(block)
first = prefix_sum(hist)
for i in 0..len(local):
    d = digit(local[i])
    dest[offset[d] + i - first[d]] = local[i]    # runs
for d in 0..BINS: offset[d] += hist[d]
```

## ffx-026 — Read memory in lane order, then transpose in fast memory for a serial scan

### Generic form
Before:
```text
for each thread t:
    s = 0
    for k in 0..RUN:
        s += buffer[t * RUN + k]          # strided across threads
```
After:
```text
for each thread t:
    for k in 0..RUN:
        i = k * THREADS + t               # neighbours together
        shared[i % RUN][i / RUN] = buffer[i]
barrier()
for each thread t:
    s = 0
    for k in 0..RUN: s += shared[k][t]    # run t, in order
```

## ffx-027 — Copy the one field that later passes need into its own compact array

### Generic form
Before:
```text
for each pass in later_passes:
    for each neighbour q:
        rough = load(material, q).w         # 4 channels read
```
After:
```text
in first_pass:
    m = load(material, p)
    roughness[p] = m.w                      # 1 channel
for each pass in later_passes:
    for each neighbour q:
        rough = load(roughness, q)
```

## ffx-028 — Split an image into interleaved layers before sampling widely

### Generic form
Before:
```text
for each pixel p:
    pattern = patterns[(p.x & 1) + 2 * (p.y & 1)]
    for t in taps:
        acc += eval(depth[p + pattern[t]])     # scattered
```
After:
```text
for each pixel p:
    layer[(p.x & 1) + 2 * (p.y & 1)][p / 2] = depth[p]
for k in 0..4:                                  # one at a time
    for each pixel q in layer[k]:
        for t in taps:
            acc += eval(layer[k][q + pattern_k[t]])
interleave(results)
```

## ffx-029 — Quantise side data to a few bits and pack it next to the main value

### Generic form
Before:
```text
store(weights, p, [left, right, top, bottom])   # 4 channels
store(factor, p, f)
store(flags, p, moved)
```
After:
```text
q = round([left, right, top, bottom] * 3)       # 2 bits each
store(edges, p, (q[0] << 6) | (q[1] << 4) | (q[2] << 2) | q[3])
# sign = flag; TINY keeps it when f is 0
store(factor, p, moved ? -max(f, TINY) : f)
```

## ffx-030 — Mark intermediates that need not survive so that other work can share their memory

### Generic form
Before:
```text
for r in resources:
    r.memory = allocate(r.size)           # all private
```
After:
```text
for r in resources:
    if r.survives_between_runs:
        r.memory = allocate(r.size)
    else:
        r.memory = shared_pool.place(r.size)   # overlaps others
barrier_before_first_use(shared_pool)
```

## ffx-031 — Let the last worker to finish carry on with the next stage

### Generic form
Before:
```text
dispatch(all tiles): reduce_tile()
global_barrier()
dispatch(1 group): reduce_remaining(tile_results)
```
After:
```text
dispatch(all tiles):
    reduce_tile()                        # writes tile_results
    memory_barrier(tile_results)         # visible to all groups
    local_barrier()                      # whole group has written
    if first_thread_in_group:
        shared_done = atomic_add(counter, 1)
    local_barrier()
    if shared_done != tile_count - 1: exit
    counter = 0                          # ready for next frame
    reduce_remaining(tile_results)       # last group only
```

## ffx-033 — Update a global statistic from a subset of threads and rescale it

### Generic form
Before:
```text
for each pixel p:
    atomic_add(total, value[p])
average = total / count
```
After:
```text
for each pixel p:
    if p.x % 3 == 0 and p.y % 3 == 0:
        atomic_add(total, value[p])
samples = ceil(width / 3) * ceil(height / 3)
k = count / samples                     # 9, or slightly less
average = total * k / count
```

## ffx-034 — Group items that use the same parameters into one dispatch slice

### Generic form
Before:
```text
dispatch(w, h):
    k = (2 * y + x) % 5                # neighbours differ
    run_taps(x, y, pattern[k])
```
After:
```text
dispatch(ceil(w / 5), h, 5):           # slice s
    x = 5 * tx + (3 * ty + s) % 5      # same k for all of s
    y = ty
    if x < w:                          # last column may overhang
        run_taps(x, y, pattern[(2 * y + x) % 5])
```

## ffx-035 — Build a whole reduction pyramid in one dispatch through group shared memory

### Generic form
Before:
```text
for level in 1..=12:
    dispatch(threads covering size(level)):
        out[level][p] = reduce(out[level-1][2p .. 2p+1])
    global_barrier()                     # 12 drains
```
After:
```text
dispatch(one group per 64x64 tile):      # 32x32 threads, t = thread xy
    p = 32 * group + t
    v = reduce(source, 2x2 at 2 * p)
    out[1][p] = v; shared[t] = v
    for level in 2..=6:
        local_barrier()
        s = 1 << (level - 1); h = s / 2
        if t.x % s == 0 and t.y % s == 0:    # slots stay spread out
            v = reduce(shared at t, t+[h,0], t+[0,h], t+[h,h])
            out[level][p / s] = v; shared[t] = v
    if last_group_to_finish():           # atomic counter
        repeat the same steps on out[6] for levels 7..=12
```

## ffx-037 — Exchange 2x2 neighbours through quad lanes instead of shared memory

### Generic form
Before:
```text
shared[pos] = v
group_barrier()
if (pos.x & 1) == 0 and (pos.y & 1) == 0:
    r = reduce(shared[pos], shared[pos + [1,0]],
               shared[pos + [0,1]], shared[pos + [1,1]])
```
After:
```text
q = lane & ~3
r = reduce(v_of_lane(q), v_of_lane(q | 1),
           v_of_lane(q | 2), v_of_lane(q | 3))
if (lane & 3) == 0: store(r)
```

## ffx-038 — Give each thread several outputs so the next level uses only its own values

### Generic form
Before:
```text
v = reduce(input, tile(thread))          # 1 output per thread
shared[thread] = v
group_barrier()
if thread < count / 4:
    next = reduce(shared[4 values])
```
After:
```text
for k in 0..4:
    v[k] = reduce(input, tile(4 * thread + k))
    store(level, 4 * thread + k, v[k])
next = reduce(v[0], v[1], v[2], v[3])    # registers only
store(level + 1, thread, next)
```

## ffx-039 — Spread shared-memory slots of later levels to avoid bank conflicts

### Generic form
Before:
```text
# level of 8x8 values kept in a 16x16 array
shared[x][y] = v                        # dense corner
```
After:
```text
shared[x * 2 + (y & 1)][y * 2] = v      # staggered
# readers apply the same mapping
```

## ffx-042 — Process two distant tiles together, one in each half of packed 16-bit registers

### Generic form
Before:
```text
for each thread (x, y) in tile 8x8:
    colour = filter(x, y)                # 32-bit scalars
    store(x, y, colour)
```
After:
```text
for each thread (x, y) in tile 8x8:      # covers 16x8
    px = [x, x + 8]
    r2, g2, b2 = filter_pair(px, y)      # 16-bit pairs
    for k in 0..2:
        store(px[k], y, [r2[k], g2[k], b2[k]])
```

## ffx-043 — Let one thread group filter several tiles in a row

### Generic form
Before:
```text
dispatch(ceil(w / 8), ceil(h / 8)):
    p = pixel(group, thread)
    store(p, filter(p))
```
After:
```text
dispatch(ceil(w / 16), ceil(h / 16)):
    p = 16 * group + tile_pos(thread)     # 8x8 block
    store(p, filter(p)); p.x += 8
    store(p, filter(p)); p.y += 8
    store(p, filter(p)); p.x -= 8
    store(p, filter(p))
```

## ffx-044 — Map linear lane numbers to positions in nested 2x2 order

### Generic form
Before:
```text
x = lane % 8
y = lane / 8                    # lanes 0..3 lie in one row
```
After:
```text
x = (lane & 1) | ((lane >> 1) & 2) | ((lane >> 2) & 4)
y = ((lane >> 1) & 1) | ((lane >> 2) & 2) | ((lane >> 3) & 4)
# lanes 0..3 form a 2x2 block, 0..15 a 4x4 block
```

## ffx-045 — Append from a whole wave with one atomic operation

### Generic form
Before:
```text
if needs_work:
    slot = atomic_add(counter, 1)            # per lane
    list[slot] = item
```
After:
```text
n    = wave_count(needs_work)
mine = wave_prefix_count(needs_work)
if first_lane_in_wave:
    base = atomic_add(counter, n)            # per wave
base = broadcast_from_first_lane(base)
if needs_work:
    list[base + mine] = item
```

## ffx-046 — Classify first, then dispatch work only for the items that need it

### Generic form
Before:
```text
dispatch(all tiles):
    for each pixel:
        if is_glossy(pixel): denoise(pixel)
```
After:
```text
dispatch(all tiles):                       # cheap
    if any_pixel_needs_denoise(tile):
        append(tile_list, tile)
args = [tile_count, 1, 1]                  # written by the GPU
barrier(tile_list, args)
dispatch_indirect(args):
    tile = tile_list[group_id]
    for each pixel in tile:
        if is_glossy(pixel): denoise(pixel)
```

## ffx-047 — End a loop early when only a few lanes are still working

### Generic form
Before:
```text
while not hit and i < max_steps:
    step(); i += 1                    # waits for the slowest
```
After:
```text
while not hit and i < max_steps:
    few = wave_active_count() <= MIN_LANES
    if few and not needs_exact_result: break
    step(); i += 1
result = hit ? shade() : fallback()
```

## ffx-048 — Run several filter iterations in one group with a shrinking border

### Generic form
Before:
```text
for i in 0..iterations:
    dispatch(all pixels): out = blur3x3(in)
    global_barrier()
    swap(in, out)
```
After:
```text
dispatch(all tiles):
    shared[0] = load(tile + border(iterations))
    for i in 0..iterations:
        barrier()
        # valid region shrinks by one cell per iteration
        for each cell in my part of tile + border(iterations-i-1):
            shared[(i+1) & 1][cell] = blur3x3(shared[i & 1], cell)
    barrier()
    store(inner tile, shared[iterations & 1])
```

## ffx-049 — Request the wave width a kernel runs best with

### Generic form
Before:
```text
kernel filter(threads = 64):          # driver selects 32 or 64
    ...
```
After:
```text
if device.supports_width(64) and device.supports_width_control:
    use(filter_wave64)                # width requested
else:
    use(filter_default)
```
