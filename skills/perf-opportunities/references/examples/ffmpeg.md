# Before/after examples for ffmpeg cards (214 cards)

Each `## <card id>` section holds one or more examples. A "Generic form" example is language-neutral pseudocode of the technique; the others are real changes, cut down to the lines that show the technique and distilled from the cited commits, not verbatim. Fetch one card's examples with:
awk '/^## ffmpeg-NNN /{p=1;print;next} /^## /{p=0} p' ffmpeg.md

## ffmpeg-001 — Evaluate polynomial predictors and ramps incrementally

### Generic form
Before:
```text
for i in 3..n:                         # order-3 fixed predictor
    residual[i] = s[i] - 3*s[i-1] + 3*s[i-2] - s[i-3]
for y in 0..h: for x in 0..w:
    out[y][x] = base + x * dx + y * dy
```
After:
```text
d0 = d1 = d2 = initial differences
for i in 3..n:
    n0 = s[i]; n1 = n0 - d0; n2 = n1 - d1
    residual[i] = n2 - d2
    d0 = n0; d1 = n1; d2 = n2
row = base
for y in 0..h:
    v = row
    for x in 0..w: out[y][x] = v; v += dx
    row += dy
```

## ffmpeg-002 — Compute a parameter in closed form rather than trying every candidate

### Generic form
Before:
```text
best = infinity
for k in 0..MAX_K:
    bits = cost_of_coding(partition, k)     # full pass per k
    if bits < best: best = bits; best_k = k
```
After:
```text
mean = sum_of_magnitudes(partition) / count
best_k = 0 if mean < 1 else min(floor(log2(mean)), MAX_K - 1)   # one pass, one log2
best   = cost_estimate(sum, count, best_k)
```

## ffmpeg-005 — Use a heap when you repeatedly extract the smallest and insert a new element

### Generic form
Before:
```text
while nodes_left > 1:
    a = index of smallest weight           # linear scan
    b = index of second smallest           # linear scan
    merge(a, b)
```
After:
```text
heap = build_min_heap(weights)
while heap.size > 1:
    a = heap.pop_min()
    b = heap.peek_min()
    heap.replace_min(merged(a, b))         # one sift-down
```

## ffmpeg-006 — Seed searches with predictors and prune candidates that cannot win

### Generic form
Before:
```text
for dy in -R..R: for dx in -R..R:          # (2R+1)^2 block comparisons
    cost = compare(block, reference at (dx, dy))
    keep best
```
After:
```text
best = min over predictors {left, top, top-right, median, previous frame}
repeat:                                    # small diamond refinement
    for step in 4 neighbours of best:
        if visited[step]: continue
        visited[step] = true; evaluate; keep best
until best did not move
if co-located block was skipped: only evaluate the zero candidate
```

## ffmpeg-007 — Use a small additive lagged generator when randomness only needs to be noise-like

### Generic form
Before:
```text
x = big_state_generator.next()          # ~2.5 KB state, tempering, refills
```
After:
```text
state: 64 words, index i
function next():
    state[i & 63] = state[(i - 24) & 63] + state[(i - 55) & 63]
    i += 1
    return state[(i - 1) & 63]
```

## ffmpeg-008 — Spend a few cycles classifying the work so the expensive stage can use its biggest kernel

### Generic form
Before:
```text
for each of 16 sub-blocks:
    motion_compensate_4x4(sub.mv)
```
After:
```text
if all 16 sub.mv equal:    motion_compensate_16x16(mv)
elif halves equal:         two calls of 16x8 or 8x16
elif quadrants equal:      four calls of 8x8
else:                      sixteen 4x4 calls
```

## ffmpeg-010 — Tally items per class in the inner loop and apply the cost function once per class afterwards

### Generic form
Before:
```text
bits = 0
for each coefficient:
    c = class_of[coefficient]
    if c == 1:
        if group1 mod 3 == 0: bits += 5     # each group is paid for when it opens
        group1 += 1
    elif c == 2: ...
    else: bits += width[c]
```
After:
```text
count[0..15] = 0
for each coefficient: count[class_of[coefficient]] += 1
bits = ceil(count[1] / 3) * 5 + ceil(count[2] / 3) * 7 + ...
for c in 5..15: bits += count[c] * width[c]
```

## ffmpeg-012 — Detect that an iteration has entered a cycle instead of running it to the iteration cap

### Generic form
Before:
```text
for i in 0..max_iter:
    z = step(z, c)
    if escaped(z): return i
return max_iter                     # interior points pay max_iter every time
```
After:
```text
saved = z; next_save = 1
for i in 0..max_iter:
    z = step(z, c)
    if escaped(z): return i
    if distance(z, saved) < epsilon: return max_iter     # periodic: never escapes
    if i == next_save: saved = z; next_save *= 2
```

## ffmpeg-013 — Evaluate an expensive function on a coarse grid and fill between samples that agree

### Generic form
Before:
```text
for y in rows: for x in cols: out[y][x] = expensive(x, y)
```
After:
```text
for y, x on even coordinates: out[y][x] = expensive(x, y)
for remaining (x, y):
    if the 2 or 4 computed neighbours are equal: out[y][x] = that value
    else:                                        out[y][x] = expensive(x, y)
```

## ffmpeg-014 — Answer "nearest valid neighbour in each direction" with linear sweeps, not a search per item

### Generic form
Before:
```text
for each bad cell:
    for each of 4 directions:
        step outward until a good cell is found       # O(distance)
    value = distance-weighted mix of the 4 finds
```
After:
```text
for each row, left to right:  carry (last_good_value, distance); store into near[cell][LEFT]
for each row, right to left:  same into near[cell][RIGHT]
for each column, down / up:   same into near[cell][TOP], near[cell][BOTTOM]
for each bad cell: value = distance-weighted mix of near[cell][0..3]
```

## ffmpeg-015 — Apply a separable 2D operation as two 1D passes

### Generic form
Before:
```text
for each pixel (x, y):
    acc = 0
    for j in 0..N: for i in 0..N:
        acc += kernel[j][i] * src[y + j][x + i]
    dst[y][x] = acc
```
After:
```text
for y in 0..height + N - 1, each x:      # horizontal, N - 1 extra rows
    tmp[y][x] = sum over i of kh[i] * src[y][x + i]
for each pixel (x, y):                   # vertical
    dst[y][x] = sum over j of kv[j] * tmp[y + j][x]
```

## ffmpeg-016 — Use the cheap solver for passes that do not need the expensive one's generality

### Generic form
Before:
```text
for pass in 0..passes:
    weights = (pass == 0) ? uniform : from_previous_residual
    coefficients = general_solver(samples, weights)
```
After:
```text
coefficients = fast_structured_solver(samples)      # uniform weights
for pass in 1..passes:
    weights = from_previous_residual
    coefficients = general_solver(samples, weights)
```

## ffmpeg-017 — Build a multiplicative lookup table with a sieve instead of calling the expensive function per entry

### Generic form
Before:
```text
for i in 0..N:
  table[i] = cube_root(i) * i
```
After:
```text
tmp[all] = 1.0
for p in primes below N:
  r = cube_root(p)                      # the only slow calls
  for each power q of p below N:
    for k in multiples of q below N: tmp[k] *= r
for i in 0..N: table[i] = round(tmp[i] * i)
```

## ffmpeg-019 — Gather all pairwise statistics in one pass, then score candidates from the table

### Generic form
Before:
```text
repeat K times:
  score[all] = 0
  for each pixel p:
    for each neighbour q of p:
      if chosen[q.value] and not chosen[p.value]: score[p.value] += 1
  choose argmax(score) among symbols not chosen
```
After:
```text
for each pixel p:                       # once
  for each neighbour q of p: pair[q.value][p.value] += 1
repeat K times:
  for v in alphabet: score[v] = sum over chosen u of pair[u][v]
  choose argmax(score) among symbols not chosen
```

## ffmpeg-021 — Start an iterative search from the previous answer and cache per-step costs

### Generic form
Before:
```text
q = global_average_q
while size(encode(dct(block), q)) off target:
  q = adjust(q)
```
After:
```text
coeffs = dct(block)                         # once, not per step
q = previous_frame_q[slice]
while true:
  if cost[q] unknown: cost[q] = size(quantise(coeffs, q))
  if cost[q] on target: break
  q = adjust(q)
previous_frame_q[slice] = q
```

## ffmpeg-022 — Iterate over a worklist of frontier items instead of rescanning the whole grid each pass

### Generic form
Before:
```text
repeat until no change:
  for each cell in grid:
    if cell unsolved and has solved neighbour:
      solve(cell)
```
After:
```text
list = unsolved cells that touch a solved cell; mark them LISTED
while list not empty:
  next = []
  for cell in list:
    solve(cell)
    for n in neighbours(cell):
      if n unsolved and not LISTED: mark n LISTED; next.append(n)
  list = next
```

## ffmpeg-023 — Provide a reduced search as a selectable tier and run the extra pass only when its output is wanted

### Generic form
Before:
```text
encode(frame):
  symbols = collect_all_symbols(frame)      # pass 1, buffered
  tables  = build_optimal_tables(symbols)
  write(symbols, tables)                    # pass 2
```
After:
```text
encode(frame):
  if want_optimal_tables:
    symbols = collect_all_symbols(frame)
    write(symbols, build_optimal_tables(symbols))
  else:
    write_directly(frame, default_tables)   # single pass, no buffer
```

## ffmpeg-024 — Skip the duplicate search while keys keep arriving in increasing order

### Generic form
Before:
```text
function add(list, id):
    for e in list:
        if e.id == id: return e        # O(n) per insert
    return append(list, new(id))
```
After:
```text
function add(list, id):
    if list.empty: list.monotonic = true
    else if not list.monotonic or list.last.id >= id:
        list.monotonic = false
        for e in list:
            if e.id == id: return e
    return append(list, new(id))
```

## ffmpeg-025 — Handle a long run in one step instead of iterating through it

### Generic form
Before:
```text
for i in 0..n:
    if skip_remaining > 0:
        skip_remaining -= 1; continue    # one byte per iteration
    parse(buf[i])
```
After:
```text
i = 0
while i < n:
    if skip_remaining > 0:
        step = min(skip_remaining, n - i)
        skip_remaining -= step; i += step; continue
    parse(buf[i]); i += 1
```

## ffmpeg-026 — Assign canonical prefix codes with a counting pass instead of one pass per length

### Generic form
Before:
```text
code = 0
for len in MAX_LEN down to 1:
    for s in 0..n:                       # full scan per length
        if length[s] == len: codes[s] = code; code += 1
    code = code / 2
```
After:
```text
for s in 0..n: count[length[s]] += 1
first = 0
for len in MAX_LEN down to 1:
    next_code[len] = first
    first = (first + count[len]) / 2
for s in 0..n:
    if length[s] == 0: continue          # unused symbol, no code
    codes[s] = next_code[length[s]]; next_code[length[s]] += 1
```

## ffmpeg-028 — Remove hidden full-length scans and key-value round trips from per-item paths

### Generic form
Before:
```text
while text not empty:
    n = position of next control char in text
    bounded_copy(tmp, text, n + 1)       # also measures ALL of text
    print(tmp); text = text + n
    if text not empty: handle(text[0]); text = text + 1
```
After:
```text
while text not empty:
    n = position of next control char in text
    print(first n chars of text)         # no copy, no full-length scan
    text = text + n
    if text not empty: handle(text[0]); text = text + 1
```

## ffmpeg-029 — Detect inputs that are identical and compute the result once

### Generic form
Before:
```text
for each subblock in block:
    p0 = predict(ref_a, mv_a)
    p1 = predict(ref_b, mv_b)
    out = average(p0, p1)
```
After:
```text
if ref_a == ref_b and mv_a == mv_b and no weighting:
    use single prediction (average of identical inputs is the input)
if all subblocks share the same motion:
    predict the whole block in one call
else:
    per-subblock path as before
```

## ffmpeg-030 — Maintain neighbourhood sums incrementally when each element is produced

### Generic form
Before:
```text
for pos in scan order:
    sum = 0
    for each of 5 template neighbours n of pos:
        if n inside block: sum += min(level[n], cap)
    ctx = context_from(sum)
    level[pos] = decode(ctx)
```
After:
```text
sums = zeroed array with a border (no bounds checks)
for pos in scan order:
    ctx = context_from(sums[pos])        # one load
    v = decode(ctx)
    if v != 0:
        for each position q that has pos in its template:
            sums[q] += min(v, cap)
```

## ffmpeg-034 — Collect optional information lazily and retry expensive probes only when the input has doubled

### Generic form
Before:
```text
open(): scan stream for service descriptions before returning
on each packet: buffer += packet; format = probe(buffer)   # re-probe everything
at end of input: loop { queue.put(empty_packet) }          # busy loop
```
After:
```text
open(): return immediately; fill in descriptions when their packets arrive
on each packet:
    buffer += packet
    if floor(log2(buffer.size)) != floor(log2(buffer.size - packet.size)):
        format = probe(buffer)             # only when size crossed a power of two
at end of input: put empty packet; sleep(10 ms)
```

## ffmpeg-035 — Offer explicit modes that trade exactness, resolution or binary size for speed

### Generic form
Before:
```text
decode at full resolution, exact filters, all conformance steps
scale down for the preview window
```
After:
```text
if lowres == 1: use 4x4 inverse transform on the low-frequency corner,
                motion-compensate at half size        # decode at 1/2 directly
if fast_flag and frame is not used as reference:
    use 2-tap approximation of the sub-pixel filter
if fast_flag: skip mismatch-control corrections
build: small_mode ? looped kernel : fully unrolled kernel
```

## ffmpeg-036 — Gather only the context this item's type will read

### Generic form
Before:
```text
fill_all_neighbour_caches(block)       # left column, top row, corners, both lists
if block.is_skip: mv = predict_skip()
else: ...
```
After:
```text
if block.is_skip:
    load top, left and one corner motion only
    mv = predict_skip()
else:
    fill caches; load top-left only if top-right is unavailable
    load full left column only for partition types that use it
```

## ffmpeg-037 — Keep parsed data in compact stream order and expand it only right before use

### Generic form
Before:
```text
while reading tokens (ordered by coefficient index across all blocks):
    node = new list_node(value, index); append to block[b].list
for each block: walk list into 64-entry array; inverse_transform(array)
```
After:
```text
while reading tokens: token_list[level].append(packed_token)   # flat arrays
for each block in coding order:
    pull this block's tokens from each level's cursor into array
    inverse_transform(array)
```

## ffmpeg-038 — Build border/guard data only on the sides and to the depth the consumer will read

### Generic form
Before:
```text
if block within (max_taps / 2) of the picture edge: copy block to padded scratch; filter from scratch
extend_edges(slice, all four sides)
if top neighbour missing: use slow general filter path
```
After:
```text
reach = extra_pixels[fractional_position]        # 0 for whole-pixel copy, 2-3 for long taps
if block within reach of the picture edge: emulate edge
extend_edges(slice, sides = LEFT|RIGHT plus TOP only for first slice, BOTTOM only for last)
fast path handles "no top neighbour" itself
```

## ffmpeg-041 — Fetch exactly the inputs and widths the kernel consumes

### Generic form
Before:
```text
p3 = load 16 bytes at row0        # only low 8 used
p2 = load 16 bytes at row1
neighbors = gather all 9 points around (x, y)
```
After:
```text
p3 = load 8 bytes at row0
p2 = load 8 bytes at row1
neighbors = gather only the points this mode reads
```

## ffmpeg-042 — End discovery as soon as everything needed has been seen

### Generic form
Before:
```text
while bytes_read < PROBE_LIMIT:
    parse(next_packet())                 # always runs to the limit
if exists(path): open(path)              # even when already open
```
After:
```text
while bytes_read < PROBE_LIMIT and not all_tables_found():
    parse(next_packet())
if already_open or exists(path): ...
# duration scan: do not update stream/program state while only timing
```

## ffmpeg-048 — Reference input planes that pass through unchanged instead of copying them

### Generic form
Before:
```text
for each plane in output:
    for each row: out[plane][row] = convert(in[...][row])
# even when convert is the identity for 3 of 4 planes
```
After:
```text
split op list by output plane
for each plane:
    if plane is an unmodified copy of input plane p:
        out[plane] = add_reference(in[p])        # no bytes moved
    else if plane is constant or plain copy: memset / memcpy backend
    else: run the compiled kernel chain for this plane only
```

## ffmpeg-049 — Produce the first result without filling the parallel pipeline

### Generic form
Before:
```text
open input; start N decoder threads
feed packets until all N threads are busy          # N frames buffered per input
take first frame; configure graph
probe: decode a full frame to learn its dimensions
```
After:
```text
open input
decode first frame synchronously (flag bypasses thread saturation)
configure graph; continue threaded
probe: parse only the frame-header marker, skip the rest
```

## ffmpeg-050 — Detect frames or regions whose output equals something already available and skip producing them

### Generic form
Before:
```text
for each inter frame:
    out = duplicate(reference)                # full copy
    apply motion and residual (all zero)
for each layer bottom to top: render(layer)   # even if covered
```
After:
```text
if no residual data and every motion vector is zero:
    out = add_reference(reference); return
find topmost fully opaque layer; render from there up
duplicate the frame buffer only after the header says the frame is coded
```

## ffmpeg-051 — Split a search iteration into stages and recompute only the stage that depends on the search variable

### Generic form
Before:
```text
for trial in search_values:
    psd, mask = analyse(signal)            # independent of trial
    bits = allocate(psd, mask, trial)
for cand in codebook:
    mean, clipped = prepare(cand)
    score = distance(block, cand)
    if score < best: best = score; keep(mean, clipped)
```
After:
```text
psd, mask = analyse(signal)                # once (copied when inputs repeat)
for trial in search_values:
    bits = allocate(psd, mask, trial)
for cand in codebook:
    score = distance(block, cand)
    if score < best:
        best = score; mean, clipped = prepare(cand)   # winners only
```

## ffmpeg-054 — Record what the first pass found so later passes iterate only the survivors, in processing order

### Generic form
Before:
```text
pass 1: for n in scan: flag[pos(n)] = decode_flag()
pass 2: for n in scan: if flag[pos(n)]: level[pos(n)] = decode_level()
pass 3: for n in scan: if level[pos(n)] != 0: decode_sign(pos(n))
```
After:
```text
pass 1: for n in scan:
            f = decode_flag()
            list[count] = n          # store always
            count += f               # advance only if set
pass 2: for i in 0..count: lvl[i] = decode_level()     # scan order
pass 3: for i in 0..count: out[pos(list[i])] = apply_sign(lvl[i])
```

## ffmpeg-055 — Precompute per-row and per-column stepping tables before entering the kernels

### Generic form
Before:
```text
for y in 0..height:
    src_y = (y * in_h) / out_h            # recomputed, with subsampling rules
    src = base + src_y * stride
    for x in 0..width:
        sx = (x * in_w) / out_w
```
After:
```text
setup:
    bump[y] = (src_line(y + 1) - src_line(y) - 1) * stride
    xoff[x] = input offset for output x
run:
    for y: for x: use src + xoff[x]
           src += stride + bump[y]
```

## ffmpeg-056 — Do an expensive discovery step once, and keep every fact it reveals

### Generic form
Before:
```text
on each metadata packet: if duration unknown: seek_to_end(); read_last_timestamp(); seek_back()
seek(t): bisect by reading timestamps at trial positions; forget them
```
After:
```text
if duration unknown and not searched_already:
    searched_already = true; seek_to_end(); ...
seek(t): for every timestamp read while bisecting: index.add(position, timestamp)
         next seek starts from the nearest index entries
```

## ffmpeg-057 — Cache scattered byte ranges of a slow source in an ordered interval map

### Generic form
Before:
```text
cache: one contiguous prefix of the source
function read(pos):
    if pos < cached_end: return from cache
    else: fetch everything from cached_end to pos   # or bypass the cache
```
After:
```text
ranges: ordered map logical_pos -> {physical_pos, size}
function read(pos):
    r = ranges.floor(pos)
    if r covers pos:
        if cache_file.position != r.physical(pos): cache_file.seek(...)
        return cache_file.read()
    data = source.read_at(pos)
    append to cache_file
    if new range follows r in both the source and cache_file: extend r
    else: insert new range
```

## ffmpeg-064 — Share a block cache between processes through a mapped file and a small state map

### Generic form
Before:
```text
each process: own HTTP connection, own private cache, same ranges fetched N times
```
After:
```text
cache file: same offsets as the remote file (sparse until filled)
state map: per block {missing, pending, present, failed} + size metadata
read(block):
    if present: copy from cache (optionally verify checksum)
    else: mark pending, fetch into a private buffer, write back, mark present
```

## ffmpeg-065 — Cache expensive rendered pieces keyed by their inputs and recompose from the cache

### Generic form
Before:
```text
on any change:
    for each visible row: parse styles + text; render; draw
```
After:
```text
styles parsed once into the canvas header
for each visible row:
    key = (row script, background, placement)
    strip = cache.get(key) or render and insert
    compose strip
cache bounded to twice the bitmap size, evict least recently shown
```

## ffmpeg-067 — Precompute the encoder's symbol-to-code mapping, escapes and trailing bits included

### Generic form
Before:
```text
if level <= max_level[run]:
    write(code[index(run, level)], len[...])
    write(sign, 1)
else:
    write(escape); write(run, 6); write(level, 12)
```
After:
```text
i = pack_index(last, run, level + OFFSET)
write(code_table[i], len_table[i])     # sign and escape already folded in
# rate estimate elsewhere:  bits += len_table[i]
```

## ffmpeg-068 — Extend a lookup table so the edge-case branch or clamp disappears

### Generic form
Before:
```text
i = clamp(qp + offset, 0, 51)
alpha = alpha_table[i]
t = (strength == 0) ? -1 : tc_table[i][strength - 1]
```
After:
```text
# table padded with 52 saturated entries on each side
alpha = alpha_padded[qp + offset + 52]
# extra column 0 holds the "no filtering" value
t = tc_padded[qp + offset + 52][strength]
```

## ffmpeg-069 — Tabulate small-domain math: log2, square root, powers, digit conversion

### Generic form
Before:
```text
function log2_floor(v):
    n = 0
    while v > 1: v >>= 1; n += 1       # up to 31 iterations
    return n
gain = pow(2.0, exponent / 4.0)        # per band, per frame
```
After:
```text
function log2_floor(v):
    n = 0
    if v >= 65536: v >>= 16; n += 16
    if v >= 256:   v >>= 8;  n += 8
    return n + log2_table[v]           # 256 entries
gain = pow_quarter_table[exponent]     # built once
```

## ffmpeg-070 — Index the lookup table directly by the natural input and size it to the reachable range

### Generic form
Before:
```text
table = build(512 entries)
for each sample:
  idx = int(diff * scale_to_table)        # float multiply + convert
  w = table[min(idx, 511)]
```
After:
```text
max_diff = largest value the filter parameters allow
table = build(max_diff + 1 entries)       # sized at setup
for each sample:
  w = table[diff]                         # integer index, no scaling
```

## ffmpeg-071 — Store coefficient tables in the order the kernel reads them

### Generic form
Before:
```text
for i in 0..n:
    w = twiddle[perm[i]]            # indexed read of a constant
    out[i] = in[perm[i]] * w
```
After:
```text
shuffled[i] = twiddle[perm[i]]      # built once at init
for i in 0..n:
    out[i] = in[perm[i]] * shuffled[i]   # table read is now linear
```

## ffmpeg-074 — Compute context indices with comparison sums and small transition tables instead of if-chains

### Generic form
Before:
```text
if sum < 3: ctx = 0
else if sum > 32: ctx = 2
else: ctx = 1
...
ctx1 = min(4, ones) if greater == 0 else 0
if level == 1: ones += 1 else: greater += 1
```
After:
```text
ctx = (sum > 2) + (sum > 32)
...
ctx1 = ctx_for_level1[node]
node = transition[level > 1][node]     # 8-entry tables
```

## ffmpeg-075 — Turn multi-way data-dependent kernels into conditional selects

### Generic form
Before:
```text
function median3(a, b, c):
    if a > b:
        if c > b: b = (c > a) ? a : c
    else:
        if b > c: b = (c > a) ? c : a
    return b
```
After:
```text
function median3(a, b, c):             # only selects
    lo = min(a, b); hi = max(a, b)
    return max(lo, min(hi, c))
# vector form of a 4-case update:
mask = compare_greater(x, 0)
y = select(mask, y_if_positive, y_if_negative)
```

## ffmpeg-078 — Use a conditional-select decoder where the bit is data, a branching one where the caller branches on it anyway

### Generic form
Before:
```text
if code >= split:                      # unpredictable
    range -= split_range; code -= split; bit = 1
else:
    range  = split_range;              bit = 0
if bit: path_a() else: path_b()        # second jump on the same fact
```
After:
```text
get_bit_select(): bit = code >= split
                  range = bit ? range - split_range : split_range
                  code  = bit ? code - split : code
get_bit_branchy(): if code >= split: update; return 1
                   else: update; return 0
value += get_bit_select()              # bit used as data
if get_bit_branchy(): path_a() else: path_b()
```

## ffmpeg-079 — Compute with flag bits and comparison results instead of branching on them

### Generic form
Before:
```text
if read_bit(): type |= FLAG
if n < 3: level += (level < 0) ? -1 : 1
ctx = 0
if left.slice == cur and left.is_field: ctx += 1
if is_intra(a) or is_intra(b): ...
value = (v odd) ? (v + 1) / 2 : -(v / 2)
```
After:
```text
type |= FLAG * read_bit()
level += ((level >> 31) | 1) & -(n < 3)
ctx = ((left.type >> FIELD_BIT) & 1) & (left.slice == cur)
if is_intra(a.type | b.type): ...
value = 1 + ((v >> 1) xor ((v & 1) - 1))
```

## ffmpeg-081 — Test the loop's exit condition every N iterations, then back up to the exact point

### Generic form
Before:
```text
for i in 0..max_iter:
    z = step(z)
    if magnitude(z) > bailout: break
for k in 1..50: sum += term(k)
```
After:
```text
for i in 0..max_iter step 8:       # max_iter is a multiple of 8
    save = z
    repeat 8 times: z = step(z)
    if magnitude(z) > bailout:
        z = save; redo up to 8 single steps with the test to find the exact i
        break
k = 1
do: previous = sum; sum += term(k); k += 1
while sum != previous
```

## ffmpeg-085 — Write unclamped results while OR-ing them together; redo with clamping only if a high bit appeared

### Generic form
Before:
```text
for x in 0..width:
  dst[x] = clamp(src[x] + 128, 0, 255)
```
After:
```text
seen = 0
for x in 0..width:
  t = src[x] + 128
  dst[x] = low_byte(t); seen = seen | t
if seen has bits outside 0..255:
  for x in 0..width: dst[x] = clamp(src[x] + 128, 0, 255)
```

## ffmpeg-086 — Clamp with min/max and saturating instructions instead of compares and widening

### Generic form
Before:
```text
wide = widen pixels to 16 bit
wide = wide + dc                         # signed add in 16 bit
out  = narrow with clamp to 0..255
```
After:
```text
pos = min(max(dc, 0), 255); neg = min(max(-dc, 0), 255)   # once, fits 8 bit
out = saturating_sub(saturating_add(pixels, pos), neg)   # stays 8 bit
# scalar: v = min(max(v, lo), hi) using native min/max
```

### Opus 05d3e794 2015-11-20 · `celt/arm/fixed_arm64.h` · `SIG2WORD16`
Signal: a per-sample conversion that shifts a 32-bit value then clamps it with max/min to the 16-bit range before truncating.
Source: https://github.com/xiph/opus/commit/05d3e794 (BSD-3-Clause)
Before:
```c
static OPUS_INLINE opus_val16 SIG2WORD16_generic(celt_sig x)
{
   x = PSHR32(x, SIG_SHIFT);
   x = MAX32(x, -32768);
   x = MIN32(x, 32767);
   return EXTRACT16(x);
}
#define SIG2WORD16(x) (SIG2WORD16_generic(x))
```
After:
```c
#include <arm_neon.h>
#undef SIG2WORD16
#define SIG2WORD16(x) (vqmovns_s32(PSHR32((x), SIG_SHIFT)))
```

## ffmpeg-088 — Reorder nested loops so the inner loop accumulates into scalars with invariant conditions hoisted

### Generic form
Before:
```text
for i in 0..n:
    for lag in 0..max_lag:
        corr[lag] += x[i] * x[i - lag]       # memory update each step
for bin in start..end:
    for ch in channels:
        if ch.coupled: out[ch][bin] = cpl[bin] * ch.coord[band_of(bin)]
```
After:
```text
for lag in 0..(max_lag - max_lag mod 2) step 2:
    s0 = 0; s1 = 0
    for i in 0..n:
        s0 += x[i] * x[i - lag]; s1 += x[i] * x[i - lag - 1]
    corr[lag] = s0; corr[lag + 1] = s1
if max_lag is odd: compute the last lag alone
for ch in channels:
    if not ch.coupled: continue              # tested once
    for band in bands: g = ch.coord[band]
        for bin in band: out[ch][bin] = cpl[bin] * g
```

## ffmpeg-090 — Run the follow-up stage per strip, while the data is still in cache

### Generic form
Before:
```text
for row in rows: reconstruct(row)
for row in rows: post_filter(row)      # every row is cold again
```
After:
```text
for row in rows:
    reconstruct(row)
    if row > 0: post_filter(row - 1)   # needs pixels of the next row, so trail by one
post_filter(last_row)
```

## ffmpeg-092 — Turn element-at-a-time run handling into one bulk fill or copy per run

### Generic form
Before:
```text
for each superblock:
    if run_left == 0: bit = not bit; run_left = read_run()
    flags[i] = bit; run_left -= 1
for y in rows: for x in cols: buf[y][x] = src[y][x]
for i in 0..count: write_byte(io, 0)
```
After:
```text
while i < total:
    run = read_run(); check i + run <= total
    bit = not bit; fill(flags + i, bit, run); i += run
for y in rows: block_copy(buf[y], src[y], cols)
while count: n = min(space_in_io_buffer, count); fill(io.ptr, 0, n); ...
```

## ffmpeg-094 — Prefetch data you can predict several items ahead, and only the candidates that are actually being used

### Generic form
Before:
```text
for each block b:
    motion_compensate(reference[b.ref], b.position + b.vector)   # cold lines
```
After:
```text
for each block b:
    guess = b.position + 4 blocks + b.vector       # this block's vector as estimate
    for each ref in references:
        if used_count[ref] > blocks_done / 32:     # only references in real use
            prefetch(reference[ref], guess)
    motion_compensate(...); used_count[b.ref] += 1
```

## ffmpeg-095 — Rewrite boolean and arithmetic expressions so the latest-arriving input enters last

### Generic form
Before:
```text
# b was just computed; c and d are old
f = (b & c) | (~b & d)            # b passes through 2 levels + a NOT
maj = (a & b) | (a & c) | (b & c)
```
After:
```text
f = d ^ (b & (c ^ d))             # (c ^ d) ready early; b passes 2 cheap ops
maj = (a & b) | ((a | b) & c)     # order arguments so the fresh one is outermost
```

## ffmpeg-096 — Swap instructions for cheaper equivalents and delete redundant moves

### Generic form
Before:
```text
doubled = shift left by 1(v)
ptr = address_of(ptr + stride)              # 3-component address unit
t = copy(m); mask = compare(t, limit)       # m not used again
x = negate(y); r = mul_sub(a, x, C)
```
After:
```text
doubled = add(v, v)
ptr = ptr + stride
mask = compare(m, limit)                    # no copy
r = mul_sub(a, y, -C)                       # sign folded into constant
```

## ffmpeg-097 — Make row offsets constants or precomputed registers

### Generic form
Before:
```text
for row in 0..h:
    a = load(tmp + row * tmp_stride)        # stride passed at run time
    p = load(dst - 7 * stride); q = load(dst + 6 * stride)   # recomputed
```
After:
```text
TMP_STRIDE = 64                             # fixed by design
stride3 = 3 * stride; base_m = dst - 8 * stride; base_p = dst + 4 * stride   # once
for row in 0..h:
    a = load(tmp + row * TMP_STRIDE)
    p = load(base_m + stride); q = load(base_p + 2 * stride)
```

## ffmpeg-098 — Fill with a repeating multi-byte pattern by writing it once and copying from behind

### Generic form
Before:
```text
for y in 0..height:
  for x in 0..width:
    store_16bit(row[y] + 2*x, value)
```
After:
```text
store_16bit(row[0], value); done = 2
while done < 2*width:                 # double the filled part each step
  n = min(done, 2*width - done)
  copy_block(row[0] + done, row[0], n)
  done += n
for y in 1..height:
  copy_block(row[y], row[0], 2*width)
```

## ffmpeg-099 — Benchmark a rewrite on small, medium and large cores before keeping it

### Generic form
Before:
```text
results = bench(new_kernel, on = developer_machine)
keep if faster
```
After:
```text
for core in [small_in_order, mid_out_of_order, big_out_of_order]:
  delta[core] = bench(new_kernel, core) / bench(old_kernel, core)
keep if delta[small] is a clear win and no delta is a clear loss
```

## ffmpeg-100 — Keep constants in spare registers and interleave independent work to hide latency

### Generic form
Before:
```text
stage1: load coeffs[0..8];  compute
stage2: load coeffs[8..16]; compute
stage3: load coeffs[0..8] again; compute
mask = compute_mask(a); branch on mask; then start filter_b
```
After:
```text
load coeffs[0..16] into spare registers once
stage1, stage2, stage3: compute from registers
start first steps of filter_b      # independent of mask
mask = compute_mask(a); branch on mask
```

## ffmpeg-102 — Unroll by the pattern period so alternating work cancels or vectorises

### Generic form
Before:
```text
for i in 0..n:
    for bit in 0..DEPTH:
        if sample[i] has bit set: counter[bit] += 1    # branch per bit
```
After:
```text
for i in 0..n:
    x = sample[i]
    for bit in 0..DEPTH:                 # fixed count, branch-free body
        counter[bit] += (x shifted right by bit) and 1
```

## ffmpeg-103 — Take work off the loop-carried dependency chain of a serial decoder

### Generic form
Before:
```text
index = state + 2 * (range & 0xC0)        # waits for range
lps   = table[index]
mps_range = range - lps
is_lps = low >= (mps_range << 17)         # shift waits for range
new_range = is_lps ? lps : mps_range
shift = norm_table[new_range]             # waits for the decision
```
After:
```text
base = table_address + state              # independent of range
lps  = base[2 * (range & 0xC0)]
mps_range = range - lps
is_lps = (low >> 17) + 1 > mps_range      # low is shifted, not range
lps_shift = norm_table[lps]               # both outcomes in parallel
mps_shift = (mps_range < 256) ? 1 : 0
shift, new_range = is_lps ? (lps_shift, lps) : (mps_shift, mps_range)
```

## ffmpeg-106 — Chain specialised kernels with tail jumps through a compiled list

### Generic form
Before:
```text
for each block:
    for op in ops:
        op.fn(buffer, op.data)        # call, load from buffer, store to buffer
```
After:
```text
kernel_k(regs, entry):
    ... transform regs ...
    next = entry.cont; entry += 1     # one post-incremented load
    jump next(regs, entry)            # tail jump, no return
```

## ffmpeg-107 — Hoist per-call invariants out of pixel loops and compute secondary statistics in their own pass

### Generic form
Before:
```text
for each sample i:
    for each channel c:
        y = filter(x[i][c])
        if abs(x[i][c]) > peak[c]: peak[c] = abs(x[i][c])
        alpha = color.a / 255.0             # same every pixel
        true_peak = max over all channels (recomputed every sample)
```
After:
```text
alpha = color.a / 255.0
for each channel c:                          # own loop, vectorises
    peak[c] = max(peak[c], max_abs(x[..][c]))
for each sample i: for each channel c: y = filter(x[i][c])
true_peak = max over channels               # once per block
```

## ffmpeg-108 — Keep intermediates in registers between stages and write outputs in natural order

### Generic form
Before:
```text
stage 1: compute rows, store to block[]
stage 2: load rows from block[], transform, store to block[]
stage 3: load from block[], clip, store to dst + k*stride (k out of order)
```
After:
```text
stage 1: compute rows in registers
stage 2: transform registers directly
stage 3: clip, store to dst; dst += stride (rows in order)
```

## ffmpeg-109 — Process several bytes per integer operation with masked word arithmetic

### Generic form
Before:
```text
for i in 0..n:
    dst[i] = (dst[i] + src[i]) mod 256
for i in 0..n:
    avg[i] = (a[i] + b[i] + 1) / 2          # needs 9 bits
```
After:
```text
LOW7 = 0x7F7F7F7F7F7F7F7F;  HIGH = 0x8080808080808080
for each 8-byte word:                       # add bytes, no cross-byte carry
    a = load word(src); b = load word(dst)
    store word(dst, ((a & LOW7) + (b & LOW7)) ^ ((a ^ b) & HIGH))
for each word:                              # rounded average, stays in 8 bits
    avg = (a | b) - (((a ^ b) & 0xFEFE..FE) >> 1)
handle the last n mod 8 bytes one at a time
```

## ffmpeg-110 — Clamp and convert floats by operating on their bit patterns

### Generic form
Before:
```text
for i in 0..n:
    v = src[i]
    if v < lo: v = lo                  # float compares
    if v > hi: v = hi
    dst[i] = v
```
After:
```text
# requires lo < 0 < hi
lo_bits = bits(lo); hi_bits = bits(hi); SIGN = 0x80000000
for i in 0..n:
    b = bits(src[i])
    if b > lo_bits: b = lo_bits                 # more negative than lo
    else if (b xor SIGN) > (hi_bits xor SIGN): b = hi_bits
    dst_bits[i] = b
```

## ffmpeg-111 — Checksum several bytes per step and defer the modular reduction

### Generic form
Before:
```text
for b in data: crc = table[(crc xor b) & 255] xor (crc >> 8)
for b in data:
    s1 = (s1 + b) mod 65521; s2 = (s2 + s1) mod 65521
```
After:
```text
bytewise until pointer is 4-aligned
for each 32-bit word w:
    crc = crc xor w
    crc = t3[crc & 255] xor t2[(crc>>8) & 255] xor t1[(crc>>16) & 255] xor t0[crc>>24]
bytewise tail
for each chunk of at most SAFE_LEN bytes:
    for b in chunk: s1 += b; s2 += s1
    s1 = s1 mod 65521; s2 = s2 mod 65521
```

## ffmpeg-112 — Use the narrowest multiply that is provably sufficient, in the form the CPU has an instruction for

### Generic form
Before:
```text
out = (int64(a) * int64(b)) >> 23
sum = rounder
for i: sum -= coef[i] * hist[i]
return compare(int128(ta) * a, int128(tb) * b)
```
After:
```text
out = mul_high32(a << 4, b << 5)      # same bits while |a| < 2^27 and |b| < 2^26
sum = -rounder
for i: sum += coef[i] * hist[i]         # multiply-accumulate; negate once after
if (|ta| | a | |tb| | b) fits in 31 bits:
    return compare(ta * a, tb * b)      # plain 64-bit
else: wide path
```

## ffmpeg-113 — Get magnitudes' bit length from an OR-reduction and a leading-zero count

### Generic form
Before:
```text
max = 0
for i in 0..n: if abs(x[i]) > max: max = abs(x[i])
bits = 0; while max >> bits: bits += 1         # or a byte-table log2
```
After:
```text
acc = 0
for i in 0..n: acc |= abs(x[i])
bits = (acc == 0) ? 0 : 32 - count_leading_zeros(acc)
```

## ffmpeg-114 — Add the rounding constant once, to a term that is already there

### Generic form
Before:
```text
for each block:
    transform(block)
    for i in 0..64:
        out[i] = (block[i] + 32) >> 6
```
After:
```text
for each block:
    block[0] += 32            # bias rides along the DC path
    transform(block)
    for i in 0..64:
        out[i] = block[i] >> 6
```

## ffmpeg-115 — Negate or conditionally negate floats by XOR on the sign bit

### Generic form
Before:
```text
for i in 0..n:
    if i is odd:
        v[i] = -v[i]
    out[i] = v[i] * sign_table[phase(i)]
```
After:
```text
SIGN = 0x80000000
for i in 0..n:
    bits = float_bits(v[i])
    bits ^= (i & 1) * SIGN          # alternate
    bits ^= sign_mask[phase(i)]     # 0 or SIGN
    out[i] = bits_to_float(bits)
```

## ffmpeg-116 — Replace a per-item modulo with a compare, and compute the remainder only when it is needed

### Generic form
Before:
```text
for packet in stream:
    position = (position + packet_size) mod wrap
    expected = (last_counter + 1) mod 16
    if packet.counter != expected: handle_discontinuity()
    last_counter = packet.counter
```
After:
```text
for packet in stream:
    raw_position += packet_size          # no reduction here
    if packet.counter - last_counter != 1:
        if (packet.counter - last_counter) & 15 != 1: handle_discontinuity()
    last_counter = packet.counter
# seek/report code computes raw_position mod wrap when asked
```

## ffmpeg-117 — Cross-multiply to test a ratio in integers

### Generic form
Before:
```text
if abs_float(out_rate - rate) / rate <= 0.05: accept
if sqrt(dx*dx + dy*dy) < epsilon: converged
```
After:
```text
if abs_int(out_rate - rate) * 20 <= rate: accept
if dx*dx + dy*dy < epsilon * epsilon: converged
```

## ffmpeg-118 — Replace division-based integer algorithms with shift/subtract and bit scans

### Generic form
Before:
```text
function gcd(a, b):
    while b != 0: (a, b) = (b, a mod b)
    return a
function trailing_zeros(v):              # branch ladder
    c = 0
    if (v & 0xFFFF) == 0: v >>= 16; c += 16
    if (v & 0xFF) == 0:   v >>= 8;  c += 8
    ...
```
After:
```text
function gcd(a, b):
    if a == 0: return b
    if b == 0: return a
    za = trailing_zeros(a); zb = trailing_zeros(b); k = min(za, zb)
    a >>= za; b >>= zb
    while a != b:
        if a > b: swap(a, b)
        b -= a; b >>= trailing_zeros(b)
    return a << k
function trailing_zeros(v): return TABLE[((v & -v) * DEBRUIJN) >> 27]
```

## ffmpeg-119 — Avoid generic pow: use cube root, exp2, repeated multiplication or a tiny table

### Generic form
Before:
```text
for i in 0..n:
    value = i / 4
    table[i] = value * pow(value, 1.0 / 3.0) * pow(2.0, (i & 3) * 0.25)
for i in -63..64:
    pow2[i] = pow(2.0, i); root[i] = sqrt(pow(2.0, i))
```
After:
```text
quarter = [1.0, 2^(1/4), 2^(1/2), 2^(3/4)]
for i in 0..n:
    if (i & 3) == 0: base = value_of(i) * cube_root(value_of(i))
    table[i] = base * quarter[i & 3]
p = 2^-63
for i in -63..64:
    pow2[i] = p; root[i] = sqrt(p)
    p = p * 2                            # exact doubling
```

## ffmpeg-120 — Construct 2^n for integer n by writing the exponent field

### Generic form
Before:
```text
for band in bands:
    step[band] = pow(2.0, gain - exponent[band])
    env[band]  = exp2(q[band] * 0.5 + 7.0)
```
After:
```text
function exp2_int(n):                    # n within normal range
    return bits_to_float((n + 127) << 23)
for band in bands:
    step[band] = exp2_int(gain - exponent[band])
    env[band]  = exp2_int((q[band] >> 1) + 7) * HALF_STEP[q[band] & 1]   # {1, sqrt2}
```

## ffmpeg-121 — Use single precision in inner loops when the result is rounded to a narrow type anyway

### Generic form
Before:
```text
for i in 0..n:
  q = sqrt(double(x[i]) * double(scale))     # promoted to double
  out[i] = int(q + 0.4054)
```
After:
```text
for i in 0..n:
  q = sqrt_single(x[i] * scale)              # stays single precision
  out[i] = int(q + 0.4054 as single)
```

## ffmpeg-125 — Replace a linear walk to find a position with a closed-form or remembered answer

### Generic form
Before:
```text
# find scan index of coordinate (x, y)
i = last
loop:
    i -= 1
    if scan_x[i] == x and scan_y[i] == y: break
# append with duplicate check
for p in programs: if p.id == new_id: return p
```
After:
```text
d = x + y                         # diagonal number
i = triangular(d) - clipped corners + x     # pure arithmetic
if new_id > last_id_seen and ids_were_increasing:
    append without searching
skip_bits((count - 1) * field_length)       # instead of a loop of skips
```

## ffmpeg-127 — Use linearity and algebraic identities to do a shared step once

### Generic form
Before:
```text
A = prefix_sum(top);  B = prefix_sum(left)      # same shift/add sequence twice
out = A + B
sum += c0*x + c1*x + c2*x + ... + c6*x          # seven taps read the same sample
acc_sum2 += (a+b)^2; acc_diff2 += (a-b)^2; acc_a2 += a^2; acc_b2 += b^2
```
After:
```text
out = prefix_sum(top + left)                    # once
center = c0 + c1 + ... + c6;  sum += center * x
acc_a2 += a^2; acc_b2 += b^2; acc_ab += a*b
sum2 = acc_a2 + acc_b2 + 2*acc_ab;  diff2 = acc_a2 + acc_b2 - 2*acc_ab
```

## ffmpeg-128 — Read a float's bit pattern or exponent as a cheap logarithm

### Generic form
Before:
```text
score += log2(a) + log2(b) + log2(c)      # three double-precision calls
for each lane: e = bit_scan_reverse(extract(v, lane))    # scalar per lane
```
After:
```text
score += bits_of_float(a * b * c)         # one value, monotonic in log2
f = int_to_float(v)                       # all lanes
e = (bits_of(f) >> 23) - 127              # exact for 0 < v < 2^24
```

## ffmpeg-129 — Bound the worst case once so the common path can use plain arithmetic

### Generic form
Before:
```text
for each sample:
    acc = 0
    for k in 0..order:
        acc = saturate(acc + coeff[k] * hist[k])     # every product
```
After:
```text
bound = sum(abs(coeff)) * max(abs(input), abs(recent outputs))
if bound < 2^31:
    for each sample: acc = sum(coeff[k] * hist[k])   # plain
else:
    saturating loop as before
```

## ffmpeg-130 — Process buffers in machine words and hand whole runs of blocks to the primitive

### Generic form
Before:
```text
for each byte i: out[i] = in[i] xor keystream[pos++]; if pos == 16: refill
for each 16-byte block: decrypt(block, 1)
for y in rows: for x in 0..w: tab[y][x] = v
```
After:
```text
while at least 8 bytes left in both the input and the keystream block:
    out word = in word xor keystream word
remaining bytes: one at a time
decrypt(all complete blocks, count)          # one call
pattern = v replicated into 8 bytes
for y in rows: store pattern (as 1, 2, 4 or 8-byte writes by width)
```

## ffmpeg-131 — Audit build flags: error-reporting semantics, addressing model, assertions and auto-vectorisation

### Generic form
Before:
```text
CFLAGS = -O3
source: force assertions enabled in every file
compiler auto-vectoriser: on (default)
```
After:
```text
CFLAGS = -O3 -fno-math-errno               # sqrt inlines to one instruction
       + non-PIC data addressing for executables on this platform
       + auto-vectoriser off (no gain measured, wrong code on some targets)
source: assertions follow the release/debug setting
```

## ffmpeg-132 — Write source shapes the compiler cannot pessimise: evaluate once, test at the bottom, index flat

### Generic form
Before:
```text
x = MAX(1, expensive(i))                   # macro: expensive() runs twice
while n > 0: body; n -= 1                  # n known > 0 on entry
v = block2d[row][col]
w[i & 15] = mix(w[(i-3) & 15], w[(i-8) & 15])
if helper() < 0: fail                      # helper always returns 0
```
After:
```text
t = expensive(i); x = MAX(1, t)
do: body; n -= 1 while n > 0
v = block[row * 8 + col]
w[i] = mix(w[i-3], w[i-8])                 # 80-entry linear array
helper()                                   # returns nothing
```

## ffmpeg-136 — Use forms of min, abs, rounding and complex math that compile to single instructions

### Generic form
Before:
```text
m = float_min_with_nan_rules(a, b)        # library call
v = round_half_away(x * gain)             # no single instruction
z = complex_exp(i * w); h = complex_abs((a0 + a1*z + a2*z*z) / (1 + b1*z + b2*z*z))
```
After:
```text
m = (a < b) ? a : b                       # one instruction
v = round_to_nearest_current_mode(x * gain)
zr = cos(w); zi = -sin(w)
h = hypot(a0 + a1*zr + a2*(zr*zr - zi*zi), a1*zi + 2*a2*zr*zi) / hypot(... same for b ...)
```

## ffmpeg-137 — Pass the few scalars a kernel needs directly instead of a pointer to a parameter struct

### Generic form
Before:
```text
function band_filter(dst, src, params_struct, component):
    offsets = params_struct.offset_table[component]
    start   = params_struct.band_position[component]
```
After:
```text
function band_filter(dst, src, offsets, start, width, height):
    ...                                   # everything already in registers
```

## ffmpeg-141 — In build scripts, replace per-item process spawns with built-in string operations and one batched tool call

### Generic form
Before:
```text
for item in list:
  cleaned=$(echo "$item" | filter_tool ...)     # subshell + process each time
  info=$(extract_tool pattern source_file)       # re-reads the same file
```
After:
```text
eval "$(extract_tool all_patterns source_file)"  # once: sets variables
for item in list:
  cleaned=${item%suffix}                         # built-in expansion
  info=$(lookup variable set above)              # no new process
```

## ffmpeg-142 — Tell the compiler that buffers do not overlap, or copy a batch into locals when they may

### Generic form
Before:
```text
function clip(dst, src, lo, hi, n):          # dst may equal src
    for i in 0..n:
        dst[i] = clamp(src[i], lo, hi)       # each store may alias next load
```
After:
```text
function clip(dst, src, lo, hi, n):
    for i in 0..n step 8:
        m = min(8, n - i)
        local t[8]
        for j in 0..m: t[j] = clamp(src[i+j], lo, hi)
        for j in 0..m: dst[i+j] = t[j]
# or, when overlap is forbidden: declare dst and src as non-aliasing
```

## ffmpeg-144 — Mark internal symbols hidden and replace pointer tables with offsets

### Generic form
Before:
```text
export table SQUARES[512]
value = load(address_from_indirection_table(SQUARES) + 256 + x)
names = [ptr("fooKHR"), ptr("fooEXT"), ptr("foo"), ...]   # one relocation each
```
After:
```text
hidden table SQUARES[512]
value = load(pc_relative(SQUARES + 256) + x)              # offset folded
names = ["foo", ...]; suffix chosen in code ("", "EXT", "KHR")
```

## ffmpeg-145 — Express a data conversion as a list of primitive operations and optimise the list before running it

### Generic form
Before:
```text
read -> to_float -> scale a -> scale b -> dither(all 4 comps)
     -> max(0) -> min(limit, all 4 comps) -> to_int -> write
# alpha is constant, two scales adjacent, min not needed on exact comps
```
After:
```text
read -> to_float -> scale (a*b) -> dither(3 comps)
     -> min(limit, only comps that can exceed it) -> to_int -> write
# passes: merge scales, drop unused components per op,
#         drop clamps implied by tracked min/max, remove dead ops
```

## ffmpeg-146 — Enumerate every kernel variant the pipeline can request and generate exactly those

### Generic form
Before:
```text
hand-written kernels for the cases someone thought of
generic fallback (slow) for everything else
```
After:
```text
signatures = { kernel_signature(op) for every op of every format pair }
for sig in signatures:
    emit specialised kernel(sig)           # macro / generator
lookup table: signature -> function
```

## ffmpeg-147 — Enable autovectorisation and feed the compiler the facts it needs

### Generic form
Before:
```text
function add(dst: pointer, src: pointer, n):       # may alias
    for i in 0..n: dst[i] = clip(dst[i] + src[i])
memset(ptr, 0, size)                               # alignment unknown
```
After:
```text
function add(dst: no-alias pointer, src: no-alias pointer, n):
    for i in 0..n: dst[i] = clip(dst[i] + src[i])
assume(ptr is 16-byte aligned); assume(value <= max)
build flags: tree vectorisation on for modern compilers
```

## ffmpeg-148 — Vectorise running sums and neighbour predictors by restructuring the dependency

### Generic form
Before:
```text
acc = left
for i in 0..n:
    acc = (acc + delta[i]) mod 256         # one serial add per byte
    out[i] = acc
```
After:
```text
carry = vector of left in every lane
for each full 16-byte block v of delta:
    v = v + shift_lanes(v, 1)
    v = v + shift_lanes(v, 2)
    v = v + shift_lanes(v, 4)
    v = v + shift_lanes(v, 8)              # v[i] = sum of block[0..i]
    v = v + carry
    store v; carry = broadcast(last lane of v)
last n mod 16 bytes: serial loop, starting from carry
```

## ffmpeg-149 — Keep vector lanes as narrow as the arithmetic allows

### Generic form
Before:
```text
for 8 pixels: widen bytes to 16-bit lanes
    t = (p1 + q1 + 1) >> 1; ...filter math in 16 bits...
    narrow back to bytes with saturation
y = (r*CR + g*CG + b*CB) >> 16            # coefficients need 17 bits
```
After:
```text
for 16 pixels: stay in 8-bit lanes
    t = rounding_average(p1, q1)           # no overflow, no widening
    ...saturating add/sub, compare masks...
y = (r*CR' + g*CG' + b*CB') >> 15         # coefficients fit signed 16-bit
                                           # => 16-bit multiply-add lanes
```

## ffmpeg-150 — Build simple vector constants in registers and pick the instruction that needs none

### Generic form
Before:
```text
mask = load 16 bytes from constant_pool[0xFE repeated]
ones = load all-ones constant; inverted = x xor ones
```
After:
```text
ones = compare_equal(r, r)                 # all bits set, no memory
mask = ones + ones                         # per-byte 0xFF + 0xFF = 0xFE
inverted = nor(x, x)                       # one instruction, no constant
```

## ffmpeg-151 — Own the entire inner loop: one block, a single index counting up to zero, two rows per pass

### Generic form
Before:
```text
for i in 0..n step 8:
    [vector fragment: load src[i..i+8], convert]
    [compiler code: reload pointers, bump i, compare]
    [vector fragment: store dst[i..i+8]]
```
After:
```text
# n is a multiple of 16 (buffers padded to it)
src_end = src + n; dst_end = dst + n; i = -n
[single vector block]
loop:
    a = load at src_end[i]; b = load at src_end[i + 8]   # unrolled x2
    store convert(a) at dst_end[i]; store convert(b) at dst_end[i + 8]
    i += 16
    repeat while i < 0                     # the add sets the condition
```

## ffmpeg-153 — Reshape a scalar loop into a shared, already-vectorised primitive behind a function pointer

### Generic form
Before:
```text
function exponent_difference(a, b, n):
    sum = 0
    for i in 0..n: sum += abs(a[i] - b[i])
for each consumer: v = to_fixed(coef[i])      # converted in two places
```
After:
```text
sum = dsp.sum_abs_diff_bytes(a, b, n)         # existing video kernel, SIMD
dsp.float_to_fixed24(fixed, coef, n)           # one bulk primitive, then both consumers read fixed[]
```

### Opus 06925511 2026-06-04 · `celt/celt_decoder.c` · `deemphasis`
Signal: a hot per-sample loop written inline inside a larger function's branches, with no way to substitute a CPU-specific implementation.
Source: https://github.com/xiph/opus/commit/06925511 (BSD-3-Clause)
Before:
```c
void deemphasis(celt_sig *in[], opus_res *pcm, int N, int C, int downsample,
      const opus_val16 *coef, celt_sig *mem, int accum)
{
   /* ... */
   } else
   {
      for (j=0;j<N;j++)
      {
         celt_sig tmp = SATURATE(x[j] + VERY_SMALL + m, SIG_SAT);
         m = MULT16_32_Q15(coef0, tmp);
         y[j*C] = SIG2RES(tmp);
      }
   }
   mem[c] = m;
}
```
After:
```c
/* pitch.h */
#ifndef OVERRIDE_CELT_DEEMPHASIS
# define celt_deemphasis(y, x, coef, m, N, arch) \
    ((void)(arch), celt_deemphasis_c(y, x, coef, m, N))
#endif

void deemphasis(celt_sig *in[], opus_res *pcm, int N, int C, int downsample,
      const opus_val16 *coef, celt_sig *mem, int accum, int arch)
{
   /* ... */
   } else if (C == 1)
   {
      m = celt_deemphasis(y, x, coef0, m, N, arch);
   } else
   {
      for (j=0;j<N;j++) { /* strided stereo fallback as before */ }
   }
   mem[c] = m;
}
```

## ffmpeg-154 — In vector kernels, choose instructions and data flow that remove whole steps

### Generic form
Before:
```text
widen bytes to 16-bit lanes; multiply by tap A; multiply neighbour by tap B; add
t = (x + 64) >> 7                                  # add-constant then shift
x = x + c1; ...; x = x + c2
transpose 4 rows; write 4 bytes per row (2 unchanged)
inner loop: shuffle lanes, then butterfly
```
After:
```text
multiply-add adjacent byte pairs by (A, B)        # one instruction
t = rounding_multiply_high(x, 256)                # same result
x = x + (c1 + c2)                                 # one constant
write only the 2 changed bytes per row
input permutation table delivers lanes already in order; loop: butterfly
```

## ffmpeg-157 — Do byte arithmetic in bytes using rounding-average and multiply-add instead of widening

### Generic form
Before:
```text
for x in 0..w step 8:
    a = widen 8 bytes to 16-bit; b = widen 8 bytes; c = widen 8 bytes
    r = (a + 2*b + c + 2) >> 2
    store narrow(r)
```
After:
```text
for x in 0..w step 16:                       # w is a multiple of 16
    a = load 16 bytes; b = load 16 bytes; c = load 16 bytes
    t = average_round_down(a, c)             # via inverted rounding average
    r = average_round_up(t, b)
    store 16 bytes r
# 2D half-sample: multiply-add byte pairs with (1,1), then one rounding multiply
```

## ffmpeg-158 — Choose shuffles that stay within a lane and store halves directly

### Generic form
Before:
```text
t = permute across lanes(a); u = permute across lanes(b)    # per row
high = shuffle upper half down(v); store 8 bytes(high)
splat = duplicate qword; shuffle low words; shuffle high words
```
After:
```text
r = combine(a, b)                       # in-lane ops
r = permute across lanes(r)             # once, at the end
store upper 8 bytes(v)                  # direct
splat = unpack words with itself; unpack dwords with itself
```

## ffmpeg-159 — Introduce a wider vector tier as one baseline feature set, with alignment and test support landed first

### Generic form
Before:
```text
if has(F) and has(BW) and has(DQ) and has(VL): use kernel_512
buffer alignment = 32
harness: checks 16 vector registers
```
After:
```text
WIDE512 = F + CD + BW + DQ + VL            # one baseline flag
if has(WIDE512): use kernel_512
buffer alignment = max_alignment_for(cpu)  # 64 when WIDE512 present
harness: checks all 32 vector registers and mask registers
```

## ffmpeg-160 — Accumulate filter taps with multiply-accumulate straight into wide lanes

### Generic form
Before:
```text
for each output (2 per iteration):
  products = multiply lanes(pixels, coeffs)
  pairs    = interleave(products)
  sum      = horizontal add(pairs)
  out      = clip(sum >> shift)
```
After:
```text
for each output (4 per iteration):
  acc = 0
  for each tap t:
    acc = multiply-add lanes(acc, pixels[t], broadcast(coeff[t]))
  out = saturating narrowing shift(acc, shift)
```

## ffmpeg-161 — Change the data contract so the vector kernel needs no edge handling

### Generic form
Before:
```text
kernel(dst, src, w):
  for x in 0..w step 16: vector body
  for remaining x: scalar tail
  handle w == 0
```
After:
```text
caller:
  w_main = round_down(w, 16)
  if w_main > 0: kernel(dst, src, w_main)     # no tail, never empty
  scalar_routine(dst + w_main, src + w_main, w - w_main)
```

## ffmpeg-162 — Lay data out so each step splits into two independent computation chains

### Generic form
Before:
```text
re = load real parts;  im = load imaginary parts
t  = shuffle(re, im)            # regroup for butterfly
u  = butterfly(t)               # one long chain
out = shuffle(u)
```
After:
```text
even = load even-index complex values
odd  = load odd-index complex values
a = butterfly_half(even)        # chain 1
b = butterfly_half(odd)         # chain 2, runs in parallel
out = combine(a, b)
```

## ffmpeg-163 — Filter in the data's native orientation instead of transposing to reuse another kernel

### Generic form
Before:
```text
block = transpose(load rows)
block = horizontal_filter(block)         # reuse of the row kernel
store transpose(block)
```
After:
```text
r0..r5 = load six consecutive rows       # each is one vector
out = (r2 + r3) * 20 - (r1 + r4) * 5 + (r0 + r5)   # lane-wise
store out; slide the row window down by one
```

## ffmpeg-166 — Choose the vector length and register grouping per kernel, at run time if needed

### Generic form
Before:
```text
configure vectors: fixed widest grouping
for each sample:
    acc = dot(history[0..order], coeffs[0..order])   # order may be 1..32
```
After:
```text
grouping = smallest grouping whose capacity >= order   # from hardware length
configure vectors: grouping
for each sample:
    acc = dot(history[0..order], coeffs[0..order])
```

## ffmpeg-167 — Rework loops so vector loads are unit-stride; do the reordering in registers

### Generic form
Before:
```text
for chunk i:
    a = load contiguous(src + i)
    w = load with stride -1(window_end - i)      # reversed, element by element
    store(dst + i, a * w)
```
After:
```text
for chunk i:
    a = load contiguous(src + i)
    w = load contiguous(window_end - i - lanes + 1)  # normal load
    w = reverse lanes in register(w)
    store(dst + i, a * w)
```

## ffmpeg-168 — Use integer dot-product instructions, and split kernels so each half can use the best instruction set

### Generic form
Before:
```text
for each 16 bytes:
    lo, hi = widen bytes to 16 bit
    acc += pairwise add(lo * lo) + pairwise add(hi * hi)
```
After:
```text
for each 16 bytes:
    acc = dot-product-accumulate(acc, bytes, bytes)   # 4 products per lane
# two-stage filter: stage1 = has_dotprod ? h_filter_dot : h_filter_plain
#                   stage2 = v_filter_plain (shared)
```

## ffmpeg-169 — Add a kernel that produces several adjacent outputs so shared inputs are loaded once

### Generic form
Before:
```text
for y in rows step 2:
    filter_line(dst[y], src rows y-4..y+4)
    copy_line(dst[y+1], src[y+1])
    # next iteration reloads most of the same rows
```
After:
```text
for y in rows step 4:
    filter_3_lines(dst[y..y+2], src rows y-4..y+6)   # filter, copy, filter
    copy_line(dst[y+3], src[y+3])
# split work between threads at multiples of 4 rows
```

## ffmpeg-170 — Collapse any chain of byte-moving operations into a single table shuffle

### Generic form
Before:
```text
for each pixel:
    r, g, b = load 3 bytes
    swap r and b
    widen each to 16 bits, byte-swap
    store 4 words with alpha = constant
```
After:
```text
mask = solve(op list)         # once, at setup: output byte i comes from input byte mask[i] or is zero
for each vector of input:
    v = load exact number of input bytes
    out = byte_shuffle(v, mask) (or with constant where needed)
    store
```

## ffmpeg-171 — Handle the row tail by re-running the vector kernel on the last full vector

### Generic form
Before:
```text
i = 0
while i + V <= n: process_vector(i); i += V
while i < n: process_scalar(i); i += 1
```
After:
```text
if n < V: scalar path; return
i = 0
while i + V <= n: process_vector(i); i += V
if i < n: process_vector(n - V)        # overlaps already-seen elements
```

## ffmpeg-172 — Keep indices in float form and gather with a biased base address

### Generic form
Before:
```text
pos = value * scale                    # float
i = float_to_int(floor(pos))           # conversion per lane
frac = pos - int_to_float(i)
a = gather(table, i)
```
After:
```text
pos = value * scale
base = floor(pos)
frac = pos - base
bits = bit_pattern(base + 8388608.0)          # equals 0x4B000000 + i
a = gather(table_address - 4 * 0x4B000000, bits)
```

## ffmpeg-173 — When every output has its own input offset, compute several outputs together and transpose

### Generic form
Before:
```text
for each output x:
    acc = 0
    for t in 0..taps: acc += in[offset[x] + t] * weight[x][t]
    out[x] = acc
```
After:
```text
for each full group of 4 outputs x0..x3:        # leftover outputs: scalar loop
    for t in 0..taps step 4:                    # taps zero-padded to a multiple of 4
        r0..r3 = load 4 inputs at offset[x0..x3] + t
        c0..c3 = transpose_4x4(r0..r3)          # lane k now holds output k
        acc += c0*w0 + c1*w1 + c2*w2 + c3*w3    # weights stored transposed
    out[x0..x3] = acc
```

## ffmpeg-174 — Vectorise recursive filters across channels using a packed state layout

### Generic form
Before:
```text
state[channel][tap]                     # planar per channel
for each sample:
    for each channel c:
        y = b0*x + state[c][0]
        state[c][0] = b1*x - a1*y + state[c][1]
        ...
```
After:
```text
state[tap][channel]                     # packed: all channels of a tap adjacent
for each sample:
    X = load vector of channels
    Y = b0*X + S0
    S0 = b1*X - a1*Y + S1
    ...
if channels == 1: use the scalar loop
```

## ffmpeg-175 — Unpack bit-packed fields with one shuffle to final position, then a per-lane multiply and shift

### Generic form
Before:
```text
for each group of packed 10-bit samples:
    luma   = shuffle(load part 1, mask_y);  shift, mask
    u      = shuffle(load part 2, mask_u);  shift, mask
    v      = shuffle(load part 2, mask_v);  shift, mask
    second shuffle to reorder words for output
```
After:
```text
v = load whole group once
w = shuffle(v, mask_final)             # each 16-bit lane = the 2 bytes holding one field, already in output order
w = multiply_low(w, per_lane_power_of_two)
w = logical_shift_right(w, 6)
store Y, U, V slices of w
```

## ffmpeg-176 — Use pairwise multiply-add and widening multiplies instead of widen-then-multiply

### Generic form
Before:
```text
a16 = widen(a8); b16 = widen(b8)
lo = a16 * c0; hi = b16 * c1               # 2 multiplies
sum = widen(lo) + widen(hi) + round
out = sum >> shift
```
After:
```text
pairs = interleave(a, b)                   # (a0,b0,a1,b1,...)
sum = multiply_add_pairs(pairs, (c0,c1,c0,c1,...))    # 32-bit a*c0 + b*c1
out = (sum + round) >> shift
# narrow source: acc = widening_multiply_accumulate(acc, a8, c8)
```

## ffmpeg-177 — Fold several threshold tests into one comparison of a maximum

### Generic form
Before:
```text
m1 = abs_diff(p1, p0) > T
m2 = abs_diff(q1, p0) > T
m3 = abs_diff(p2, p0) > T
mask = m1 or m2 or m3                      # 3 compares, 2 ors
abs_diff(x, y) = sat_sub(x, y) or sat_sub(y, x)   # per pair
```
After:
```text
hi = max(p1, q1, p2); lo = min(p1, q1, p2)       # all tests share the centre p0
d  = max(sat_sub(hi, p0), sat_sub(p0, lo))
mask = d > T                               # 1 compare
# count of values <= T: compare_equal(max(v, T), T)
```

## ffmpeg-178 — Use masks and known signs to merge code variants and drop corrective operations

### Generic form
Before:
```text
if hev: f = clip(p1 - q1); f = clip(3*(q0 - p0) + f)
else:   f = clip(3*(q0 - p0))
out = clip_u8(u8 + s8) via separate positive and negative parts
q = sign(x) * (abs(x) * k >> 4)
```
After:
```text
f = clip(p1 - q1) and hev_mask
f = clip(3*(q0 - p0) + f)                    # one path
out = (saturating_add_signed((u8 - 128), s8)) + 128
q = (x * k + (x < 0 ? 15 : 0)) >> 4           # arithmetic shift
```

## ffmpeg-179 — Compute CRCs by carry-less-multiply folding, with a size threshold for heavier variants

### Generic form
Before:
```text
crc = init
for each byte b:
    crc = table[(crc xor b) and 0xFF] xor (crc >> 8)
```
After:
```text
if length >= 8192 and cpu has both: 192-byte hybrid fold (crc instruction + clmul)
else if cpu has clmul: fold 4 x 128-bit lanes per 64 bytes, then reduce
else if cpu has crc32 instruction: 8 bytes per instruction
tail: scalar
```

## ffmpeg-180 — Pad buffers and index spaces so inner loops need no edge or bounds checks

### Generic form
Before:
```text
while count > 0:
    if in >= in_end or out >= out_end: fail
    out[0] = in[0]; in += 1; out += 1; count -= 1
left = (x > 0) ? flags[y * width + x - 1] : DEFAULT
```
After:
```text
# buffers allocated with PAD spare bytes
if in + count > in_end or out + count > out_end: fail   # once per chunk
copy in 8-byte steps (may overrun into padding by up to 7)
# all per-block arrays use stride = width + 1, guard column preset
left = flags[index - 1]
```

## ffmpeg-183 — Merge the small tables a hot routine uses into one block addressed from a single base

### Generic form
Before:
```text
shift = norm_table[range]; lps = range_table[state][q]; next = transition[state]
names : array of pointers to strings
```
After:
```text
T = address_of(merged_tables)          # one base, materialised once
shift = T[NORM + range]; lps = T[RANGE + 4 * state + q]; next = T[TRANS + state]
names : array of fixed 4-byte character records
```

## ffmpeg-185 — Produce sub-images by adjusting offset and stride, not by copying pixels

### Generic form
Before:
```text
left  = new_image(w / 2, h)
right = new_image(w / 2, h)
for y in 0..h:
    copy(left.row(y),  in.row(y)[0 .. w/2])
    copy(right.row(y), in.row(y)[w/2 .. w])
```
After:
```text
left  = reference(in);  left.width  = w / 2
right = reference(in);  right.width = w / 2
right.data += (w / 2) * bytes_per_pixel
# interleaved rows: view.stride = 2 * in.stride; view.data += in.stride
```

## ffmpeg-186 — Keep just the edge rows and columns a neighborhood filter needs, not a second frame

### Generic form
Before:
```text
copy(whole_frame_backup, frame)
for each block:
    filter(dst = frame.block, src = whole_frame_backup.block_with_margin)
```
After:
```text
for each block:
    if not filter_enabled(block): continue        # no copy
    save last row and last column of block into small line buffers
    build src margin: saved lines of neighbors already filtered,
                      frame pixels for skipped or later neighbors
    filter(dst = frame.block, src = block + margins)
```

## ffmpeg-187 — Fuse multiple scans into one pass and transform only the part you will read

### Generic form
Before:
```text
units = find_all_unit_boundaries(buffer)        # pass 1
for u in units: clean[u] = unescape(buffer[u])  # pass 2, full copy
for u in units: parse_header(clean[u])          # pass 3
decide_frame_end(units)                         # pass 4
```
After:
```text
for each boundary found while scanning buffer once:
    header = unescape(first few bytes after boundary)
    parse_header(header)
    update frame-end state
```

## ffmpeg-189 — Keep one shared copy of large kernels and tables, and spend the saved footprint on specialised variants

### Generic form
Before:
```text
transform_16x16_add: [expanded core] [add to pixels]
transform_16x16_put: [expanded core] [store pixels]
table_fixed[32768]  = build()     # same values
table_float[32768]  = build()     # same values
```
After:
```text
core_16:              [core once]
transform_16x16_add:  call core_16; [add to pixels]
transform_16x16_put:  call core_16; [store pixels]
shared_table[32768] = build()     # used by both variants
```

## ffmpeg-190 — Run a serial recurrence on several adjacent columns at once, or in small square tiles

### Generic form
Before:
```text
for x in 0..width:
  for y in 1..height:
    img[y][x] += nu * img[y-1][x]        # strides a whole row per step
```
After:
```text
for x0 in 0..width step G:               # G = several vectors, e.g. 64 columns
  g = min(G, width - x0)
  prev = copy of img[0][x0 .. x0+g]      # previous row stays in registers
  for y in 1..height:
    for k in 0..g:                       # contiguous, independent lanes
      prev[k] = img[y][x0+k] + nu * prev[k]
      img[y][x0+k] = prev[k]
```

## ffmpeg-191 — Permute by reading through the index table, not writing through it

### Generic form
Before:
```text
for i in 0..n:
    out[perm[i]] = in[i]        # sequential read, scattered write
```
After:
```text
inv = invert(perm)              # once, at setup
for i in 0..n:
    out[i] = in[inv[i]]         # gathered read, sequential write
```

## ffmpeg-193 — Restructure nested loops so the inner loop walks memory sequentially

### Generic form
Before:
```text
for j in 0..width:
    dst[j] = buf[base + j / 4 + (j mod 4) * plane_stride]   # 4 interleaved planes
```
After:
```text
p = buf + base
for j in 0..width / 4:                   # four sequential streams
    dst[4*j + 0] = p[j]
    dst[4*j + 1] = p[j + plane_stride]
    dst[4*j + 2] = p[j + 2 * plane_stride]
    dst[4*j + 3] = p[j + 3 * plane_stride]
last width mod 4 outputs: original formula
```

## ffmpeg-196 — Shrink scratch arrays to the narrowest element type and the real block width

### Generic form
Before:
```text
sign_level : array of int32 [64*64]
abs_level  : array of int32 [64*64]
scratch    : rows of MAX_STRIDE bytes
motion     : one record per 4x4 cell, copied for temporal use
```
After:
```text
sign_level : array of int8  [64*64]     # values in -1..1
abs_level  : array of uint8 [64*64]     # values in 0..5
coeffs     : int16 while every level fits, widened once if one does not
scratch    : rows of (block_width + padding) bytes
motion     : temporal copy kept on the 8x8 grid that readers use
```

## ffmpeg-198 — Have the producer store data in the order the SIMD kernel consumes it

### Generic form
Before:
```text
parser: block[scan[i]] = coefficient
kernel: rows = transpose_and_interleave(block)      # shuffles on every call
        ... transform ...
```
After:
```text
init:   scan2[i] = kernel_permutation[scan[i]]
parser: block[scan2[i]] = coefficient               # already in kernel order
kernel: ... transform directly ...
```

## ffmpeg-199 — Allocate once from a known or bounded size; grow geometrically and without copying when unknown

### Generic form
Before:
```text
for each sample in table (count known from header):
    add_index_entry(stream, pos, time)     # sorted insert + possible realloc
function transform(in): tmp = allocate(n); ...; free(tmp)
buffer = realloc(buffer, needed)           # copies old, unneeded data
```
After:
```text
index = allocate(sample_count * entry_size)
for each sample: index[k++] = {pos, time}
context.tmp allocated at init, reused by transform()
if needed > capacity:
    free(buffer); capacity = needed + needed / 16; buffer = allocate(capacity)
```

## ffmpeg-205 — Embed the private part of an object in the same allocation as the public part

### Generic form
Before:
```text
pub = allocate(Public)
pub.internal = allocate(Internal)      # second allocation
... pub.internal.field ...             # extra pointer load each use
```
After:
```text
struct Full { Public pub; fields of Internal... }
full = allocate(Full)
pub  = address of full.pub             # same address as full
... full_of(pub).field ...             # constant offset, no load
```

## ffmpeg-206 — Pool reference-counted objects so taking and sharing a reference never allocates

### Generic form
Before:
```text
function new_ref(buf):
    h = allocate(Handle)               # can fail, costs a malloc
    h.buf = buf; atomic_increment(buf.refs)
    return h
function pool_get(pool):
    lock(pool); e = pop or allocate_entry(); unlock(pool)
```
After:
```text
function new_ref(obj):
    atomic_increment(header_of(obj).refs)   # cannot fail
    return obj
function pool_get(pool):
    lock(pool); e = pop(pool); unlock(pool)
    if e is none: e = allocate_entry()      # outside the lock
function unref_last(obj): pool.reset(obj); push(pool, obj)
```

## ffmpeg-207 — Carve many small per-item records out of pooled pages instead of one pool call each

### Generic form
Before:
```text
for each coding_unit in block:
    node = pool.get()            # lock / atomic per node
    node.palette = zeroed 3-plane palette table   # always embedded
    list.append(node)
at end: for node in list: pool.put(node)
```
After:
```text
for each coding_unit in block:
    if page is null or page.used == PAGE_ENTRIES:
        page = pool.get()        # one round trip per page
        page.used = 0
    node = page.slot[page.used]; page.used += 1
    node.palette = null          # allocated only if the unit is palette coded
at end: return whole pages to the pool
```

## ffmpeg-208 — Run dependent work items on separate threads, synchronised only by "how far has my dependency got"

### Generic form
Before:
```text
for each frame in order:
    parse_header(frame)
    for each row: decode_row(frame, previous_frame)   # one core busy
```
After:
```text
thread k, for its frame:
    copy_state_from(previous thread); parse_header(frame)
    signal_setup_done()                 # next thread may start its frame now
    for each row:
        wait_until(reference.progress >= last_reference_row_this_row_reads)
        decode_row(frame, reference)
        publish(frame.progress = row)
    publish(frame.progress = MAX)       # also on every error path
```

## ffmpeg-209 — Parallelise a 2-D raster with top/left dependencies as a wavefront of row threads

### Generic form
Before:
```text
for y in rows:
    for x in cols: decode_cell(x, y)        # needs (x-1, y) and (x+1, y-1)
```
After:
```text
row thread for y:
    for x in cols:
        if y > 0:
            need = pack(y - 1, min(x + 1, last_col))  # cells the row above must have done
            if position[above] < need:                 # read without the lock first
                lock; waiting_for[me] = need
                while position[above] < need: wait(cond)
                waiting_for[me] = none; unlock
        decode_cell(x, y)
        position[me] = pack(y, x)      # position and waiting_for: sequentially consistent
        if waiting_for[below] <= position[me]: lock; broadcast(cond); unlock
```

## ffmpeg-210 — Let any idle worker take the next independent task, with scratch state owned per worker

### Generic form
Before:
```text
for each slice: best_q[slice] = search_quantiser(slice, shared_scratch)
```
After:
```text
workers pull slice numbers from a shared counter/queue:
    best_q[slice] = search_quantiser(slice, scratch[worker_id])
frames: submit(frame) -> any idle worker encodes -> results emitted in submission order
```

## ffmpeg-211 — Give each pool worker its own lock and condition, claim jobs with an atomic counter, and let the caller take a share

### Generic form
Before:
```text
worker():
  lock(shared_mutex)
  while no job: wait(shared_cond, shared_mutex)
  job = next_job; next_job += 1
  unlock(shared_mutex); run(job)
```
After:
```text
worker(w):
  lock(w.mutex); while not w.go: wait(w.cond, w.mutex); unlock(w.mutex)
  loop:
    job = atomic_fetch_add(next_job, 1)
    if job >= job_count: break
    run(job)
submit(): wake each worker; run the same claim loop on this thread
```

## ffmpeg-213 — Break compound inputs into independent units before the parallel stage

### Generic form
Before:
```text
for packet in stream:
  submit(worker_pool, decode_all_frames_in, packet)   # 1 worker, k frames
```
After:
```text
for packet in stream:
  for frame_data in split_bundle(packet):             # cheap header parse
    submit(worker_pool, decode_one_frame, frame_data)
# inside a frame: run independent tiles/rows as parallel jobs
```

## ffmpeg-215 — Copy only the state the next worker actually depends on, and size scratch per job rather than per thread

### Generic form
Before:
```text
start_next_worker(prev, next):
  copy_all_context_fields(next, prev)
  next.frame_pool = prev.frame_pool           # raw shared pointer
  for each thread: allocate big scratch tables
```
After:
```text
start_next_worker(prev, next):
  if codec.needs_inter_frame_state:
    codec.update_context(next, prev)          # only what it declares
  next.frame_pool = reference(prev.frame_pool)   # immutable, refcounted
  for each slice job: allocate scratch tables
```

## ffmpeg-216 — Give each pipeline stage its own thread and route everything through one scheduler

### Generic form
Before:
```text
loop:
    pkt = read(input)
    frame = decode(pkt)
    frame = filter(frame)
    out = encode(frame)
    write(output, out)          # everything waits for everything
```
After:
```text
sched = new scheduler
sched.add(reader); sched.add(decoder); sched.add(filter)
sched.add(encoder); sched.add(writer); sched.connect(...)
each stage thread:
    loop: item = sched.receive(me); result = work(item); sched.send(me, result)
```

## ffmpeg-218 — Synchronise threads on a small dedicated progress object, and only where needed

### Generic form
Before:
```text
struct ThreadFrame { frame; owner; progress_buffer }   # for every frame
get_buffer(tf): allocate frame data + progress buffer
```
After:
```text
struct Progress { atomic position; lock; condition }
intra-only decoders: get_buffer(frame)                 # no progress at all
inter decoders: shared_picture { frame; Progress }     # refcounted, shared by reference
report(p, row): if row > p.position: set, lock, broadcast, unlock
await(p, row): if p.position >= row: return            # lock-free fast path
```

## ffmpeg-220 — Decode independent substreams concurrently and do the cross-boundary step serially afterwards

### Generic form
Before:
```text
for each slice in picture (in order):
    decode slice
    compute edge strengths (reads neighbouring slice)
    filter
```
After:
```text
collect all independent slices of the picture
run in parallel: for each slice: decode (skip edge strengths on slice borders)
serial pass:
    compute deferred border strengths
    filter whole picture in the original order
```

## ffmpeg-221 — Split per-frame analysis into row slices with integer partial sums, and do not split tiny work

### Generic form
Before:
```text
for y in 0..height:
    for x: total += metric(row[y][x])
```
After:
```text
jobs = min(threads, rows, pixels / MIN_PIXELS_PER_JOB)
if jobs <= 1: run inline
parallel for j in jobs: part[j] = integer sum of metric over rows of slice j
total = sum(part)
```

## ffmpeg-222 — Let workers pull small jobs from a shared counter, and offer a mode that removes cross-unit dependencies

### Generic form
Before:
```text
thread t encodes rows [rows * t / threads, rows * (t+1) / threads)
decode all slices; then filter across slice edges (serial)
```
After:
```text
next_row = atomic 0
each worker:
    loop: r = fetch_and_increment(next_row); if r >= rows: stop; encode_row(r)
if fast_mode: filter inside each slice only          # slices fully independent
              => each worker decodes and filters its own slice
```

## ffmpeg-223 — Derive the worker count from available CPUs, capped by the number of independent work units

### Generic form
Before:
```text
threads = user_setting or 1
```
After:
```text
if user_setting == auto:
    threads = min(cpus_in_affinity_mask(), 16)
    threads = min(threads, block_rows_in_picture)     # no more workers than rows
if purpose == probe_stream_parameters: threads = 1
```

## ffmpeg-224 — Wait on the event itself; isolate blocking sources on their own threads; rate-limit unavoidable polls

### Generic form
Before:
```text
reader: while queue_is_full(): sleep(10 ms)
main:   loop: key = poll_keyboard(); packet = read(slow_input_a) ...; read(input_b)
```
After:
```text
reader: lock; while queue_is_full(): wait(queue_drained, timeout); unlock
consumer: on taking the last item: signal(queue_drained)
main:   if now - last_key_poll > 100 ms: key = poll_keyboard()
one thread per input file: read packets into that input's queue
```

## ffmpeg-225 — Bound inter-stage queues by data size as well as item count, and decouple slow inputs with a reader thread

### Generic form
Before:
```text
enqueue(pkt):
  if queue.count >= MAX_PACKETS: fail("too many packets buffered")
  queue.push(pkt)
```
After:
```text
enqueue(pkt):
  if queue.count >= MAX_PACKETS and queue.bytes >= BYTE_THRESHOLD:
    fail("too many packets buffered")
  queue.push(pkt); queue.bytes += pkt.size
# live inputs: reader thread fills a bounded queue of chosen length
```

## ffmpeg-226 — Give inter-thread queues some depth and make each queued item worth the hand-off

### Generic form
Before:
```text
queue = bounded_queue(capacity = 1)
reader emits 4096-byte packets          # a few samples each at high channel counts
```
After:
```text
queue = bounded_queue(capacity = 8)
reader emits about 1/25 s of audio per packet (capped)
decoder_pool.extra_frames += queue capacity
```

## ffmpeg-227 — Break work into dependency-ordered stage tasks and keep the ready queue O(1)

### Generic form
Before:
```text
lock(pool)
insert task into list sorted by (stage, position)     # O(n) under the lock
unlock(pool)
```
After:
```text
lock(pool)
append task to queues[task.stage_priority]            # O(1)
unlock(pool)
worker: take head of the first non-empty queue, PARSE stage first
```

## ffmpeg-228 — Produce results in the order the downstream consumer waits for them

### Generic form
Before:
```text
for each tile column (left to right):
    for each row in column:
        decode block row
report progress: only complete after the last column
```
After:
```text
for each row (top to bottom):
    for each tile column:
        decode this column's blocks of the row   # per-column parser state kept
    report progress(row)
```

## ffmpeg-229 — Dispatch the largest jobs first when jobs share a fixed pool of workers

### Generic form
Before:
```text
for slice in raster order:
    dispatch(slice)
```
After:
```text
order = slices sorted by size descending        # previous frame's sizes for an encoder
write order to a small buffer the workers read
for k in 0..count:
    dispatch(order[k])
```

## ffmpeg-230 — Keep inter-thread queues short and throttle producers that are not the bottleneck

### Generic form
Before:
```text
queue depth = 8 frames per stage per input
all decoders run flat out; frames pile up on inputs the graph is not reading
for each stream: sleep(per-stream lag)          # sleeps add up
```
After:
```text
queue depth = 2
scheduler: a decoder may produce only while downstream wants its stream
delay = min over streams of required sleep; sleep(delay) once
```

## ffmpeg-231 — Remember what seeking has already discovered, and order reads to avoid seeks

### Generic form
Before:
```text
function seek(target):
    lo = 0; hi = file_size
    while hi - lo > threshold:             # each step: seek + scan for a timestamp
        mid = (lo + hi) / 2; ts = read_timestamp_near(mid)
        if ts < target: lo = mid else: hi = mid
```
After:
```text
function seek(target):
    (lo, hi) = bracket from in-memory index      # entries from earlier seeks/reads
    while hi - lo > threshold:
        mid = interpolate(lo, hi, target), falling back to bisection if progress stalls
        ts = read_timestamp_near(mid); index.insert(mid, ts, distance_scanned)
        narrow lo / hi
at open: if container has an index chunk: load it into index
```

## ffmpeg-233 — Shape I/O calls to what the underlying device makes cheap

### Generic form
Before:
```text
while bytes_left: n = read(in, buf, 1 KB); write(out, buf, n)
seek(stream, target)                      # always a protocol-level seek
```
After:
```text
while bytes_left: n = read(in, buf, min(32 MB, bytes_left)); write(out, buf, n)
if target is ahead of buffer end by less than a threshold (or stream is not seekable):
    read_and_discard(target - position)
else: protocol_seek(target)
unseekable input: append everything read to a temp file; serve backward seeks from it
```

## ffmpeg-235 — Retain or refetch a window behind the read position so short backward seeks stay in memory

### Generic form
Before:
```text
function seek(target):
    if target in buffer: move pointer; return
    underlying_seek(target)              # buffer now starts at target
    refill()                             # next seek to target-1 misses again
```
After:
```text
function seek(target):
    if target in buffer: move pointer; return
    if target is slightly before buffer start:
        underlying_seek(max(0, target - buffer_size / 2))
        refill(); move pointer to target; return
    if target is slightly ahead: read_and_discard(target - position); return
    underlying_seek(target); refill()
```

## ffmpeg-237 — Do not rewrite a growing index after every append when nobody reads it until the end

### Generic form
Before:
```text
on_segment_done(seg):
  segments.append(seg)
  rewrite_whole_playlist(segments)
```
After:
```text
on_segment_done(seg):
  segments.append(seg)
  if mode is live: rewrite_whole_playlist(segments)
on_finish():
  if mode is on_demand: rewrite_whole_playlist(segments)
```

## ffmpeg-240 — Use a much larger read buffer for network sources than for local files

### Generic form
Before:
```text
buffer_size = 32 KB for every protocol
```
After:
```text
if protocol (or a nested protocol) uses the network and we are reading:
    buffer_size = 256 KB
else if protocol reports a max packet size:
    buffer_size = exactly one packet
else:
    buffer_size = 32 KB
```

## ffmpeg-241 — Turn short forward seeks into reads and skip no-op seeks on remote sources

### Generic form
Before:
```text
seek(target):
    close request; open new range request at target        # every time
scan backwards: for each step: seek(pos - step); read
```
After:
```text
seek(target):
    if target == position: return
    if 0 < target - position <= short_seek_size:
        mark bytes to discard; keep the current request running
    else: new range request
scan backwards: read the last 1 MiB once, search in memory
```

## ffmpeg-242 — Open the next segment before the current one ends, and never retry a failed prefetch per read

### Generic form
Before:
```text
read():
    if current segment finished: open(next)          # wait for headers now
    ...
prefetch failure: flag left unset, so every read() tries again
```
After:
```text
read():
    if not next_requested: next_requested = true; try open(next) in advance
    if current finished:
        use prefetched handle, or open normally if prefetch failed
        next_requested = false
retry(n): wait min(base * 2^n, max) before reissuing
```

## ffmpeg-244 — Keep frames in device memory across stages; map or import them instead of downloading and re-uploading

### Generic form
Before:
```text
surface = device_decode(packet)
host = download(surface)             # copy 1
host2 = cpu_scale(host)
surface2 = upload(host2)             # copy 2
device_encode(surface2)
```
After:
```text
surface = device_decode(packet)
surface2 = device_scale(surface)     # same device, no transfer
device_encode(surface2)
# if host access is needed:
view = map(surface)   # or: import page-aligned host buffer on the device
```

## ffmpeg-245 — Submit transfers asynchronously and rotate over every available command queue

### Generic form
Before:
```text
upload(frame):
  cmd = record_copy(frame)
  submit(queue[0], cmd)
  wait(cmd)
```
After:
```text
upload(frame):
  cmd = record_copy(frame)
  q = queues[next_queue]; next_queue = (next_queue + 1) mod queue_count
  submit(q, cmd, signal = frame.semaphore)     # no wait
# consumers wait on frame.semaphore when they use the frame
```

## ffmpeg-246 — Size device surface pools from the real pipeline depth and keep surfaces registered between uses

### Generic form
Before:
```text
surfaces = max(user_value, 32)              # fixed floor
per frame:
  register(surface); encode(surface); unregister(surface)
```
After:
```text
surfaces = max(1, lookahead + b_frames + async_depth + per_thread_extra)
free_queue = fifo(all surfaces)
per frame:
  s = free_queue.pop()                      # already registered
  encode(s); on completion: free_queue.push(s)
unregister only when the registration table is full
```

## ffmpeg-247 — Keep several requests outstanding on asynchronous hardware instead of submit-then-wait

### Generic form
Before:
```text
for each frame:
    job = device.submit(frame)
    out = device.wait(job)               # device and CPU alternate
    emit(out)
```
After:
```text
for each frame:
    inflight.push(device.submit(frame))
    if inflight.size == ASYNC_DEPTH:
        emit(device.wait(inflight.pop_oldest()))
while inflight not empty: emit(device.wait(inflight.pop_oldest()))
```

## ffmpeg-248 — Keep the pool of in-flight GPU work small and reclaim finished slots promptly

### Generic form
Before:
```text
each decoding thread owns a pool of N execution contexts
next = contexts[(index++) mod N]         # always move on
```
After:
```text
one shared pool, contexts = about N/2 (measured)
if current context has finished executing: reuse it
else: next = contexts[(index++) mod count]
```

## ffmpeg-249 — Use pooled, correctly-typed staging buffers for CPU-GPU transfers and let the device copy

### Generic form
Before:
```text
per frame:
    staging = create_buffer(size, default_memory)
    map(staging); cpu_copy(image -> staging -> frame); destroy(staging)
```
After:
```text
per frame:
    staging = pool.get(size, host_visible + host_cached)
    try import frame memory directly, else:
        device_copy(image -> staging); cpu_copy(staging -> frame)
    pool.put(staging)
```

## ffmpeg-250 — Give each GPU decode thread a small local window of the bitstream

### Generic form
Before:
```text
function get_bits(n):
    word = load 4 bytes from global buffer at position   # every call
    ...
```
After:
```text
window : small array in workgroup-shared memory, per invocation
function get_bits(n):
    if bits_left < n:
        align position to 4 bytes
        copy next chunk (16 bytes to several KB) into window
    take n bits from window
```

## ffmpeg-251 — Avoid per-item reads of device memory; gather on the device and read back once

### Generic form
Before:
```text
for each tile:
    size[tile] = read 4 bytes from mapped device buffer    # uncached, over the bus
for each slice:
    copy slice bytes from mapped device buffer to packet
```
After:
```text
device: gather pass packs all slices and sizes contiguously in device memory
device: one copy command moves the packed result to a host-cached buffer
host:   read sizes and payload from normal memory
uploads: allocate transfer buffers as page-locked memory
```

## ffmpeg-252 — Pass a separable 2-D table as two 1-D factors so constants can fold

### Generic form
Before:
```text
constants scale[64]
for i in 0..64:
    coeff[i] = coeff[i] * scale[index_of(i)]       # load per coefficient
```
After:
```text
constants s[8]
for y in 0..8:
    fy = s[y]                                      # hoisted
    for x in 0..8:
        coeff[y][x] = coeff[y][x] * fy * s[x]
```

## ffmpeg-253 — Put shader tables and per-slice state in the storage class the driver handles best

### Generic form
Before:
```text
const big_table[...] declared inside the shader        # spilled to scratch per use
state accessed through a raw 64-bit buffer address
bits_per_sample read from a push constant at run time
texture(sampler, coord)                                # bilinear path for a plain fetch
```
After:
```text
# table of len entries, read many times by the lanes of a workgroup
parallel(len, i => shared[i] = table[i])               # once for each workgroup
barrier()                                              # then all lanes read shared[]
bind state as a regular storage buffer; mark lookup data uniform / readonly
bits_per_sample is a specialisation constant
imageLoad(image, integer_coord)                        # direct texel access
```

## ffmpeg-254 — Run a serial coder across one SIMD group in lockstep instead of one lane plus barriers

### Generic form
Before:
```text
invocation 0: for each symbol:
    read state byte from shared memory
    barrier
    decode; write updated state to shared memory
    barrier
other 31 invocations: mostly idle
```
After:
```text
each of 32 lanes holds one of the 32 state bytes of the context
for each symbol (all lanes, uniform control flow):
    s = broadcast(state from the lane that owns it)
    decode with one compare and two selects
    lanes selected by a mask adapt their state in place
contexts and residuals for the next 32 samples computed one per lane
```

## ffmpeg-255 — Keep only the lines a predictor needs in a small cache instead of round-tripping through images

### Generic form
Before:
```text
intermediate : full-size image per frame
for each sample:
    top = imageLoad(intermediate, x, y - 1)
    left = imageLoad(intermediate, x - 1, y)
    imageStore(intermediate, x, y, value)
```
After:
```text
cache : 2 lines per slice (previous, current)
for each sample:
    predict from cache[prev][x], cache[cur][x - 1]
    cache[cur][x] = value
write the finished line to the output image once; swap lines
```

## ffmpeg-257 — Make reader state a single bit index and fetch with one unaligned wide load

### Generic form
Before:
```text
read(n):
    if count < n:                     # unpredictable refill branch
        word |= next_bytes() << ...; count += 16
    value = top n bits of word
    word <<= n; count -= n
```
After:
```text
read(n):                              # state: bit_index only; 1 <= n <= 25
    w = load 32 bits big-endian at buffer[bit_index / 8]   # unaligned
    value = (w << (bit_index mod 8)) >> (32 - n)
    bit_index += n
```

## ffmpeg-258 — Decode prefix codes with a peek-indexed table and compile-time depth

### Generic form
Before:
```text
node = root
loop:
    bit = read_one_bit()
    node = node.child[bit]             # one branch + load per bit
    if node.is_leaf: return node.symbol
```
After:
```text
index = peek_bits(FIRST_BITS)          # FIRST_BITS constant per table
(sym, len) = table[index]
if len < 0:                            # long code: second level
    skip_bits(FIRST_BITS)
    index = peek_bits(-len)
    (sym, len) = table[sym + index]    # sym held the sub-table offset
skip_bits(len)
return sym
```

## ffmpeg-259 — Refill the bit cache only when the next read could exhaust it, and peek several flags at once

### Generic form
Before:
```text
for i in 0..trailing_count:
    sign[i] = 1 - 2 * read_one_bit()
...
code = decode(); refill()              # refill after every symbol
extra = read_bits(code.len)
```
After:
```text
f = peek_bits(3); skip_bits(trailing_count)
sign[0] = 1 - ((f >> 2) & 1) * 2
sign[1] = 1 - ((f >> 1) & 1) * 2
sign[2] = 1 - ( f       & 1) * 2
...
code = decode()
if code.len > GUARANTEED_BITS - 16: refill()   # very rare
extra = read_bits(code.len)
```

## ffmpeg-260 — Accumulate output bits in a register and store whole words; bulk-copy when aligned

### Generic form
Before:
```text
write(value, n):
    load word at buffer[pos / 8]; or in shifted value; store back
    pos += n
```
After:
```text
write(value, n):
    if n < free:
        acc = (acc << n) | value; free -= n
    else:
        acc = (acc << free) | (value >> (n - free))
        store acc big-endian; advance 4 bytes
        free += 32 - n; acc = value
append(src, bits):                     # large and byte-aligned
    flush accumulator; block-copy src; continue
```

## ffmpeg-261 — Skip the general bit reader when the fields are byte- or fixed-step aligned

### Generic form
Before:
```text
reader = open_bit_reader(data)
count = reader.read(32)
for i in 0..32: table[i] = sign_extend(reader.read(16))
```
After:
```text
count = load_be32(p); p += 4
for i in 0..32: table[i] = as_signed16(load_be16(p)); p += 2
```

## ffmpeg-262 — Make the adaptive binary arithmetic decoder branch-free and reshape its state for fewer operations

### Generic form
Before:
```text
r_lps = lps_range[state][range >> 6]
range -= r_lps
if low < range * SCALE:                # unpredictable
    bit = state & 1; state = mps_next[state]
else:
    low -= range * SCALE; range = r_lps
    bit = !(state & 1); state = lps_next[state]
while range < 256: range *= 2; low *= 2; maybe refill
```
After:
```text
r_lps = lps_range[state][range_index]  # range kept pre-shifted
range -= r_lps
mask  = not ((low - range_scaled) arithmetic-shift to all-ones-or-zero)   # ones if low >= range_scaled
low  -= range_scaled & mask
range += (r_lps - range) & mask
state ^= mask                          # negative side of table = LPS
bit = state & 1; state = merged_next[state]
shift = norm_shift[range]; range <<= shift; low <<= shift
if low's refill marker set: refill 16 bits
```

## ffmpeg-263 — Turn a small fixed decision tree walk into straight-line nested tests

### Generic form
Before:
```text
node = 0
do: node = tree[node][decode_bit(prob[node / 2])]
while node > 0
mode = -node
switch mode: case ZERO: ...; case NEAR: ...; case SPLIT: ...
```
After:
```text
if decode_bit(prob[0]):
    if decode_bit(prob[1]):
        if decode_bit(prob[2]): handle_split()
        else:                   handle_new()
    else: handle_near()
else: handle_zero()
```

## ffmpeg-264 — Make the per-read safety check cheap and branch-free, and let callers that are safe by construction opt out

### Generic form
Before:
```text
read_bits(n): v = extract(buffer, index, n); index += n
```
After:
```text
read_bits(n): v = extract(buffer, index, n)
              index = min(index + n, size_in_bits_plus_pad)     # checked build (default)
# in a consumer whose input is padded and which checks once per block:
#   compile this file with UNCHECKED_READER -> index += n
```

## ffmpeg-265 — Choose lookup-table index width by measurement on each target

### Generic form
Before:
```text
TABLE_BITS = 9            # one value everywhere, chosen long ago
entry = table[peek_bits(TABLE_BITS)]
if entry.is_subtable: entry = subtable_lookup(entry)
```
After:
```text
TABLE_BITS = 5 on small-cache target, 10 where measured faster
entry = table[peek_bits(TABLE_BITS)]
if entry.is_subtable: entry = subtable_lookup(entry)
# decide by benchmarking representative streams per platform
```

## ffmpeg-267 — Test for the most frequent symbol before entering the general decoder

### Generic form
Before:
```text
decode_coeff():
  v = decode_variable_length(bits)
  if v != 0:
    v = scale(v); v = apply_sign(v, read_bit())
  return v
```
After:
```text
decode_coeff():
  if top_bit(bits) == 1:        # the code for zero
    skip_bits(1); return 0
  v = decode_variable_length(bits)
  v = scale(v); return apply_sign(v, read_bit())
```

## ffmpeg-268 — Decode several variable-length symbols per table lookup

### Generic form
Before:
```text
while more:
  code_len = count_prefix(bits)
  value    = read_bits(code_len)
  out[n] = value; n += 1
```
After:
```text
while more:
  e = table[state][next_byte()]       # precomputed per (state, byte)
  for k in 0..e.count: out[n + k] = e.values[k]
  n += e.count
  state = e.next_state                # partial code carried over
```

## ffmpeg-269 — Prove the worst case fits once, then run the inner loop unchecked

### Generic form
Before:
```text
for x in 0..width:
  if bits_left(reader) <= 0: fail
  out[x] = read_symbol_checked(reader)
```
After:
```text
if bits_left(reader) < width * MAX_SYMBOL_BITS:
  use the checked loop
else:
  for x in 0..width:
    out[x] = read_symbol_unchecked(reader)
```

## ffmpeg-270 — Search for a byte pattern a word or vector at a time, with a rare slow path

### Generic form
Before:
```text
state = 0                      # key bytes all distinct
for each byte b:
    if b == key[state]: state += 1
    else: state = (b == key[0]) ? 1 : 0
    if state == 4: found
```
After:
```text
if fewer than 4 bytes: not found
window = read 4 bytes as one big-endian word
loop:
    if window == KEY_WORD: found
    if at end: not found
    window = (window shifted left 8) or next_byte
# for "any zero byte" style tests: check 8 or 16 bytes per step,
# handle the exact position only when the test is non-zero
```

## ffmpeg-271 — Decode a run of raw arithmetic-coder bits with one division

### Generic form
Before:
```text
value = 0
for i in 0..n:
    offset = offset * 2 (+ refill when needed)
    if offset >= scaled_range:
        offset -= scaled_range
        value = value * 2 + 1
    else:
        value = value * 2
```
After:
```text
x = (offset << n) with n bits refilled up front
q = x / scaled_range
r = x mod scaled_range
if q fits in n bits:
    value = q; offset = r
else:
    fall back to the serial loop
```

## ffmpeg-272 — Refill bit and byte readers in large units and read whole values with one bounds check

### Generic form
Before:
```text
function read_u32():
    return read_u8() << 24 | read_u8() << 16 | read_u8() << 8 | read_u8()   # 4 buffer checks
read escape (6 bits); refill; refill; read 16 bits
put_bits(n1, code1); put_bits(n2, code2)
```
After:
```text
function read_u32():
    if buffer has 4 bytes: v = load 4 bytes big-endian; advance 4; return v
    else: byte-wise fallback with refill
read escape (6 bits); read 16 bits      # cache still holds at least 19 bits
put_bits(n1 + n2, code1 << n2 | code2)
```

## ffmpeg-273 — Fold scale, normalisation and rounding constants into coefficients that are already applied

### Generic form
Before:
```text
transform(buf)                         # twiddles as designed
for i in 0..n: buf[i] *= OUTPUT_SCALE
for i in 0..n: c[i] = (c[i] * weight[i]) << shift[class[i]]
for i in 0..n: out[i] = (l[i]*cl + r[i]*cr) / (cl + cr)
```
After:
```text
init: twiddle[k] *= OUTPUT_SCALE       # once
transform(buf)                         # output already scaled
init: factor[q][i] = weight[i] << shift[class[i]]
for i in 0..n: c[i] *= factor[q][i]
init: total = cl + cr; cl /= total; cr /= total
for i in 0..n: out[i] = l[i]*cl + r[i]*cr
```

## ffmpeg-275 — Use transform structure: split-radix recursion and compute only the non-redundant half

### Generic form
Before:
```text
full = inverse_mdct(coefs)                 # N values, half are mirrors
for i in 0..N/2:
    out[i] = full[i] * window[i] + overlap[i]
for i in 0..n: w[i] = window_function(i, n)
```
After:
```text
half = inverse_mdct_half(coefs)            # N/2 independent values
for i in 0..N/4:                           # walk from both ends
    a = half[i]; b = half[N/2 - 1 - i]
    out[i], out[N/2-1-i] = combine(a, b, window[i], window[N/2-1-i], overlap)
for i in 0..(n + 1)/2:
    v = window_function(i, n); w[i] = v; w[n-1-i] = v
```

## ffmpeg-276 — Interpolate two filter outputs instead of interpolating every coefficient

### Generic form
Before:
```text
acc = 0
for k in 0..taps:
    c = phase_a[k] + (phase_b[k] - phase_a[k]) * frac   # blend per tap
    acc += in[pos + k] * c
```
After:
```text
a = 0; b = 0
for k in 0..taps:
    a += in[pos + k] * phase_a[k]
    b += in[pos + k] * phase_b[k]
acc = a + (b - a) * frac                                # blend once
```

## ffmpeg-277 — Add a tiny kernel for the degenerate input, and a batched one for runs of it

### Generic form
Before:
```text
for each block in macroblock:
    if count[block] > 0: full_inverse_transform(block)
```
After:
```text
# count = index of the last non-zero coefficient + 1, so 1 means DC only
for each row of 4 blocks:
    if all four counts <= 1:  dc_add_four_blocks(row)       # one vector per pixel row
    else for each block:
        if count == 1: dc_add(block)
        elif count > 1: full_inverse_transform(block)
```

## ffmpeg-278 — Convert straight from source to destination representation; skip the canonical intermediate when no stage needs it

### Generic form
Before:
```text
planar_tmp = to_internal_planar_format(input)        # pass 1
if resample or remix: process(planar_tmp)
output = to_output_format_and_layout(planar_tmp)     # pass 2
wide = upconvert_10bit_to_16bit(row); scale(wide)
```
After:
```text
if not resample and not remix:
    output = convert(input, sample_format and interleaving in one loop)
else: staged path
scale_10bit(row)                                      # reads native depth, shifts adjusted
```

## ffmpeg-279 — Compute half of a symmetric filter bank and generate trig values by recurrence

### Generic form
Before:
```text
for phase in 0..phases:                  # taps even, center = taps/2 - 1, cutoff 1
    for tap in 0..taps:
        x = pi * (tap - center - phase / phases)
        filter[phase][tap] = (x == 0 ? 1 : sin(x) / x) * window(tap, phase)
```
After:
```text
sin_table[phase] = sin(-pi * phase / phases) for one period
for phase in 0..phases / 2 + 1:
    for tap in 0..taps:
        x = pi * (tap - center - phase / phases)
        s = sin_table[phase], negated if (tap - center) is odd   # sin(a + k*pi)
        filter[phase][tap] = (x == 0 ? 1 : s / x) * window(tap, phase)
        if phase > 0:
            filter[phases - phase][taps - 1 - tap] = filter[phase][tap]   # mirror
```

## ffmpeg-280 — Evaluate a symmetric function once and apply it to both mirrored positions

### Generic form
Before:
```text
for i in 0..n:
  w = a - b * cos(2*pi*i / (n-1))
  out[i] = w * in[i]
```
After:
```text
for i in 0..(n + 1)/2:
  w = a - b * cos(2*pi*i / (n-1))
  out[i]     = w * in[i]
  out[n-1-i] = w * in[n-1-i]
```

## ffmpeg-281 — Compute the shared product once per butterfly and derive both outputs by add and subtract

### Generic form
Before:
```text
out[a]   =  ev.re + od.re*c - od.im*s
out[a+1] =  ev.im + od.im*c + od.re*s
out[b]   =  ev.re - od.re*c + od.im*s
out[b+1] = -ev.im + od.im*c + od.re*s
```
After:
```text
t.re = od.re*c - od.im*s
t.im = od.im*c + od.re*s
out[a]   = ev.re + t.re
out[a+1] = ev.im + t.im
out[b]   = ev.re - t.re
out[b+1] = t.im - ev.im
```

## ffmpeg-282 — Build non-power-of-two transforms from a tiny odd kernel combined with the optimised power-of-two one

### Generic form
Before:
```text
transform_generic(in, out, N = 15 * M)     # mixed radix, scalar
```
After:
```text
for i in 0..M:                               # M is a power of two
  small_fft_15(in gathered through index_map[i], tmp[0..15][i])
for k in 0..15:
  fft_power_of_two(tmp[k], M)                # reuse the fast routine
for i in 0..N:
  out[i] = tmp[out_map[i]]
```

## ffmpeg-283 — Sum in the transform domain and run one inverse transform per output

### Generic form
Before:
```text
for each output ear:
  for each input channel c:
    spec = spectrum[c] * response[c][ear]
    time = inverse_fft(spec)
    out[ear] += time
```
After:
```text
for each output ear:
  acc = zeros
  for each input channel c:
    acc += spectrum[c] * response[c][ear]
  out[ear] += inverse_fft(acc)            # once
```

## ffmpeg-284 — When the interpolation fraction is exactly zero, call the non-interpolating kernel

### Generic form
Before:
```text
for each output sample:
  a = dot(src, filter[phase])
  b = dot(src, filter[phase + 1])
  out = a + (b - a) * frac / denom
```
After:
```text
phases = output_rate / gcd(input_rate, output_rate)   # exact
if frac == 0 and frac_step == 0:
  for each output sample: out = dot(src, filter[phase])
else:
  interpolating loop as before
```

## ffmpeg-285 — Precompute the minimal swap list for an in-place permutation

### Generic form
Before:
```text
tmp = allocate(n)
for i in 0..n:
    tmp[i] = data[perm[i]]
copy(data, tmp, n)
```
After:
```text
leaders = cycle_start_indices(perm)     # once, at setup
for start in leaders:
    carry = data[start]; i = start
    while perm[i] != start:
        data[i] = data[perm[i]]; i = perm[i]
    data[i] = carry
```

## ffmpeg-286 — Run a divide-and-conquer kernel bottom-up instead of by call/return recursion

### Generic form
Before:
```text
function transform(buf, n):
    if n <= BASE: base_case(buf, n); return     # sizes BASE and BASE/2
    transform(buf, n/2)
    transform(buf + n/2, n/4)
    transform(buf + 3n/4, n/4)
    combine(buf, n)
```
After:
```text
for each leaf block in schedule(n):         # leaves first, sizes BASE and BASE/2
    base_case(block)
    while block completes a larger group:
        combine(group)                       # fall through, no call
        block = group
```

## ffmpeg-287 — Assemble transforms from small registered kernels chosen by priority

### Generic form
Before:
```text
function imdct_960(x):          # hand-written, owns its own FFT
    pre_rotate(x)
    private_fft_15x64(x)
    post_rotate(x)
```
After:
```text
register(kernel="fft", sizes=pow2, cpu=AVX2, prio=288, fn=fft_avx2)
register(kernel="fft", factors=[15, any], prio=..., fn=fft_15xM)
register(kernel="imdct", needs="fft of n/2", fn=imdct_generic)
ctx = build(type=imdct, n=960)  # picks best child for each node
ctx.run(x)
```

## ffmpeg-289 — Exploit known-zero regions of a transform's input

### Generic form
Before:
```text
clear(coeffs, size * size)
decode coefficients into coeffs
for each column strip of 4: first_pass(strip)       # all strips
for each row: second_pass(row)                      # all rows
dequant: for each c: c = (c + offset) >> shift      # even when shift == 0
```
After:
```text
read last_x, last_y
if only DC: decode it; fill block from it; return   # no clear needed
clear(coeffs, size * size); decode coefficients into coeffs
strips = min(all, ceil(col_limit / 4))
for each of the first `strips` strips: first_pass(strip)
if only one row non-zero: transform that row, replicate down
else: for each row that will be read later: second_pass(row)   # e.g. not the padding
if shift == 0: return                               # identity dequant
```

## ffmpeg-290 — Process vertical passes in blocks of columns through a packed scratch buffer

### Generic form
Before:
```text
for each column x:
    copy column to line buffer
    for each lifting step: update line buffer (scalar, along y)
    copy line buffer back to column
```
After:
```text
for each strip of 16 columns:
    for y in wavefront order:
        row vectors r[y] (16 samples wide)
        apply the 4 lifting steps to rows as they become ready
    write rows back
remainder columns and short passes: scalar path
```

## ffmpeg-293 — Skip state-transition instructions when the path taken never entered that state

### Generic form
Before:
```text
function encode_block():
    run_vector_kernel()                  # may be legacy or modern variant
    reset_legacy_vector_state()          # always
    float_math()
```
After:
```text
function encode_block():
    run_vector_kernel()
    if kernel_used_legacy_registers: reset_legacy_vector_state()
    float_math()
```

## ffmpeg-295 — Probe CPU features once at load time and branch on a cached flag

### Generic form
Before:
```text
function byteswap32(x):
    return generic_shift_and_mask_swap(x)        # baseline only
```
After:
```text
at library load: HAS_BITMANIP = os_capability_vector() has BITMANIP
function byteswap32(x):
    if HAS_BITMANIP: return single_instruction_swap(x)
    return generic_shift_and_mask_swap(x)
```

## ffmpeg-296 — Use a compiler-native type only when the target executes it in hardware

### Generic form
Before:
```text
function half_to_float(h):
    return (float)(native_half)h         # library emulation on old CPUs
```
After:
```text
if target_has_half_float_instructions:
    function half_to_float(h): return (float)(native_half)h
else:
    function half_to_float(h): return table_based_convert(h)
```

## ffmpeg-297 — Re-measure hand-written fast paths against current compilers and CPUs and remove the losers

### Generic form
Before:
```text
if cpu_has(simd): fn = handwritten_simd       # assumed faster forever
manual 8x unrolled scalar loop
```
After:
```text
bench handwritten vs compiler output on current cores
if handwritten loses on all: delete it, keep the plain loop
if it loses on specific models: skip it there
       (e.g. avoid gather-based path on CPUs with the gather mitigation)
if it loses for a case (1 channel): do not select it for that case
```

## ffmpeg-298 — Align hot code and constants and resolve branch conditions early

### Generic form
Before:
```text
function entry aligned to 4 bytes; constants aligned to 4 bytes
loop:
    ... compute ...
    store results
    counter -= 1            # flags set right before the branch
    branch if not zero
```
After:
```text
function entry and constants aligned to 16 bytes
loop:
    ... compute ...
    counter -= 1            # flags ready early
    store results           # several instructions separate flags from branch
    branch if not zero
```

## ffmpeg-299 — Keep logging and polling out of per-item paths

### Generic form
Before:
```text
for unit in frame:
    decode(unit)
    if not all_blocks_flushed: log("not all blocks processed")   # fires per unit
for frame in frames:
    key = poll_keyboard()                  # syscall per frame, even at EOF on stdin
```
After:
```text
for unit in frame:
    decode(unit)                           # invariant checked by assertion only
if frame_had_problem: log(once per frame)
for frame in frames:
    if not stdin_closed:
        key = poll_keyboard(); if key == EOF: stdin_closed = true
```

## ffmpeg-300 — Measure small kernels with serialized timestamps, outlier-aware statistics and a per-function test bench

### Generic form
Before:
```text
t0 = read_cycle_counter()
kernel(args)
t1 = read_cycle_counter()                # may be reordered around kernel
print(t1 - t0)                           # single noisy number
```
After:
```text
t0 = serialize_then_read_cycle_counter()
kernel(args)
t1 = serialize_then_read_cycle_counter()
histogram[log2(t1 - t0)] += 1; discard outliers ("skips") from the mean
harness: for each cpu_flag variant: compare output with reference; report cycles
```

## ffmpeg-301 — Make generators, exhaustive tests and logging cheap enough to run constantly

### Generic form
Before:
```text
for each of ~40000 format pairs: build op list, format full dump, compare   # serial
log(DEBUG, format_op_list(ops))             # formatted even when DEBUG is off
reduce(a, b) always with 128-bit division
```
After:
```text
parallel for each format pair (slice threads): build, compare
if log_level >= DEBUG: log(format_op_list(ops))
reduce: if both fit in 64 bits use 64-bit gcd, else 128-bit
fixtures (uploaded frames, reference conversions) created once per source format
```
