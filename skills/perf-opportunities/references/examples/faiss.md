# Before/after examples for faiss cards (72 cards)

Each `## <card id>` section holds one or more examples. A "Generic form" example is language-neutral pseudocode of the technique; the others are real changes, cut down to the lines that show the technique and distilled from the cited commits, not verbatim. Fetch one card's examples with:
awk '/^## faiss-NNN /{p=1;print;next} /^## /{p=0} p' faiss.md

## faiss-001 — Add a matrix-vector path for a batch of one

### Generic form
Before:
```text
matrix_multiply(A, X, out)          // packs all of A, even for one column
```
After:
```text
if columns(X) == 1:
    matrix_vector(A, X, out)        // reads A in place
else:
    matrix_multiply(A, X, out)      // the packing pays off over many columns
// results can differ in the last bits
```

## faiss-003 — Accept any split point in a range when partitioning

### Generic form
Before:
```text
t = exact_kth_smallest(vals, k)
keep all v < t, then ties equal to t until k are kept
```
After:
```text
// returns between qmin and qmax smallest values; 0 < qmin <= qmax < n
lo = min(vals) - 1                 // integer values, count(v <= lo) == 0
hi = max(vals)                     // count(v <= hi) == n
loop:
    t = lo + ceil((hi - lo) / 2)   // rounds up, so lo < t <= hi
    n_lt = count(v < t)
    n_le = count(v <= t)
    if n_le < qmin:
        lo = t
    else if n_lt > qmax:
        hi = t - 1
    else:
        break
q = min(qmax, n_le)
keep all v < t, then the first q - n_lt ties equal to t
```

## faiss-004 — Select approximate top items in parallel lanes, then merge

### Generic form
Before:
```text
for i in 0..n:
    if x[i] < heap.top:
        heap.replace_top(x[i], i)
```
After:
```text
// B buckets, N kept per bucket; approximate; N = 1 shown
best[0..B] = +infinity
idx[0..B] = -1
full = (n / B) * B                       // integer division
for i in 0..full step B:
    for b in 0..B:                       // one vector compare and two blends
        better = x[i + b] < best[b]
        idx[b] = better ? i + b : idx[b]
        best[b] = better ? x[i + b] : best[b]
for b in 0..B:
    if best[b] < heap.top:
        heap.replace_top(best[b], idx[b])
for i in full..n:
    if x[i] < heap.top:
        heap.replace_top(x[i], i)        // the leftovers are exact
```

## faiss-006 — Replace the heap by counters when distances are small integers

### Generic form
Before:
```text
for j in 0..n:
    d = hamming(q, code[j])
    if d < heap.top:
        heap.replace_top(d, j)
```
After:
```text
// k > 0; d in 0..=dmax; ids has (dmax + 1) * k slots; count[..] = 0
limit = dmax                     // largest distance that can still enter
below = 0                        // stored items with distance < limit
for j in 0..n:
    d = hamming(q, code[j])
    if d > limit or count[d] == k:
        continue
    ids[d*k + count[d]] = j
    count[d] += 1
    if d < limit:
        below += 1
    while below == k and limit > 0:
        limit -= 1
        below -= count[limit]
// read lists 0..=limit in order and stop after k items
```

## faiss-008 — Stop a distance computation early with a bound on what is left

### Generic form
Before:
```text
for i in 0..n:
    d2 = 0
    for j in 0..d:
        d2 += (q[j] - x[i][j])^2
    if d2 < threshold:
        accept(i, d2)
```
After:
```text
// tail_x[i][l], tail_q[l]: norm of the dimensions from level l onwards
for i in 0..n:
    d2 = tail_x[i][0]^2 + tail_q[0]^2
    alive = true
    for l in 0..levels:
        d2 -= 2 * dot(q, x[i], dims of level l)
        slack = 2 * tail_x[i][l + 1] * tail_q[l + 1]   // 0 after the last level
        if d2 - slack >= threshold:
            alive = false
            break
    if alive:
        accept(i, d2)
```

## faiss-009 — Abandon a candidate when a random projection makes it very unlikely

### Generic form
Before:
```text
for each candidate c:
    d2 = squared_distance(x, c, all d dimensions)
    keep the nearest
```
After:
```text
// coeff[p]: a quantile of the partial-to-full ratio, coeff[d] = 1
// x and all candidates have been rotated by the same random matrix
best = squared_distance(x, previous_best, all d dimensions)
for each candidate c:
    d2 = 0
    p = 0
    while p < d:
        d2 += squared_distance(x, c, dims p..p + block)
        p += block                       // d is a multiple of block
        if d2 > best * coeff[p]:
            break                        // may, rarely, drop the true nearest
    if p == d and d2 < best:
        best = d2
        nearest = c
```

## faiss-010 — Stop an iterative optimiser when the objective stops moving

### Generic form
Before:
```text
for it in 0..max_iterations:
    state = improve(state)
```
After:
```text
previous = +infinity
for it in 0..max_iterations:
    (state, objective) = improve(state)     // lower is better, objective >= 0
    if previous is finite and
       previous - objective <= tolerance * previous:
        break
    previous = objective
// tolerance = 0 stops only when nothing improves
```

## faiss-012 — Build a large partition in two levels with sizes in proportion

### Generic form
Before:
```text
centres = cluster(points, C)               // about n * C distances per round
```
After:
```text
// requires C <= n; every group ends up with at most as many centres as points
G = round(sqrt(C))
coarse = cluster(sample(points), G)
groups = assign(points, coarse)
running = 0
given = 0
for g in 0..G:
    running += size(groups[g])
    target = floor(C * running / n)        // cumulative, so the total is C
    centres += cluster(groups[g], target - given)   // skip when 0
    given = target
```

## faiss-013 — Update the minimum with the newest centre only

### Generic form
Before:
```text
for t in 1..k:
    for i in 0..n:
        near[i] = min over c in centres of dist(x[i], c)
    centres.add(x[choose(near)])
```
After:
```text
// centres starts with one element, k >= 1
near[0..n] = +infinity
for t in 1..k:
    newest = centres.last
    for i in 0..n:                        // parallel
        near[i] = min(near[i], dist(x[i], newest))
    centres.add(x[choose(near)])
```

## faiss-014 — Use sorted order and prefix sums for one-dimensional clustering

### Generic form
Before:
```text
centres = random_start(k)
for it in 0..iterations:
    assign every value to its nearest centre
    move each centre to the mean of its values
```
After:
```text
// x sorted ascending, 1 <= k <= n; S, Q: prefix sums of x and x*x
cost(a, b) = (Q[b] - Q[a]) - (S[b] - S[a])^2 / (b - a)   // range a..b
for b in 1..=n:
    best[1][b] = cost(0, b)
for c in 2..=k:
    for b in c..=n:
        best[c][b] = min over a in c-1..b of best[c-1][a] + cost(a, b)
        // the best a never decreases with b, so the search can be narrowed
follow the stored split positions back to get the ranges
```

## faiss-015 — Compute the change of a move, not the whole objective

### Generic form
Before:
```text
swap(perm, a, b)
new_cost = sum over i, j of w[i][j] * D[perm[i]][perm[j]]
```
After:
```text
// w and D symmetric with zero diagonal, a != b; perm before the swap
delta = 0
pa = perm[a]
pb = perm[b]
for i in 0..n:
    if i != a and i != b:
        p = perm[i]
        delta += (w[a][i] - w[b][i]) * (D[pb][p] - D[pa][p])
new_cost = cost + 2 * delta          // the (a, b) pair itself is unchanged
if accept(delta):
    swap(perm, a, b)
```

## faiss-016 — Turn all-pairs distances into a matrix product plus norms

### Generic form
Before:
```text
for i in 0..nx:
    for j in 0..ny:
        d2[i][j] = squared_distance(x[i], y[j])
```
After:
```text
nx2 = squared_norms(x)
ny2 = squared_norms(y)
for block bx of rows of x, block by of rows of y:
    ip = matrix_multiply(x[bx], transpose(y[by]))
    for i in bx, j in by:
        v = nx2[i] + ny2[j] - 2 * ip[i][j]
        d2[i][j] = max(v, 0)             // rounding can go below zero
// not bit-identical to the direct formula
```

## faiss-017 — Split a formula by what each part depends on

### Generic form
Before:
```text
// table for query q and partition p, entry k of part m
for each probed p:
    r = q - centre[p]
    for m in 0..M, k in 0..K:
        table[m][k] = squared_distance(r[m], word[m][k])
```
After:
```text
// offline, for every partition: P * M * K values
stored[p][m][k] = |word[m][k]|^2 + 2 * dot(centre[p][m], word[m][k])
// once per query
cross[m][k] = -2 * dot(q[m], word[m][k])
// per probed partition: one addition per entry
for m in 0..M, k in 0..K:
    table[m][k] = stored[p][m][k] + cross[m][k]
// sum over m of table[m][code[m]], plus |q - centre[p]|^2, is the distance
```

## faiss-018 — Skip pairs that were already compared in an earlier round

### Generic form
Before:
```text
repeat:
    for each node v:
        for each pair (a, b) in neighbours(v), a != b:
            try_link(a, b)
until nothing changed
```
After:
```text
repeat:
    for each node v:
        fresh[v] = neighbours of v marked new
        old[v] = neighbours of v marked old
        mark the entries of fresh[v] as old
    for each node v:
        for each pair (a, b) within fresh[v], and each a in fresh[v], b in old[v]:
            if a != b:
                try_link(a, b)            // inserted entries are marked new
until nothing changed
```

## faiss-019 — Process distinct items and attach copies to a representative

### Generic form
Before:
```text
for i in 0..n:
    insert(structure, record[i])          // copies crowd out other neighbours
```
After:
```text
// next_copy[..] = -1; representatives are the lowest index of each group
for each group g of equal records, indices ascending:
    insert(structure, record[g[0]], id = g[0])
    for t in 1..size(g):
        next_copy[g[t - 1]] = g[t]
function report(result_id):
    id = result_id
    while id != -1:
        emit(id)                          // stop when k results are out
        id = next_copy[id]
```

## faiss-020 — Repeat only the items that failed the last check

### Generic form
Before:
```text
repeat:
    bad = [s in sample if fails(s)]
    repair(bad)
until bad is empty or round limit
```
After:
```text
active = sample
repeat:
    bad = [s in active if fails(s)]
    repair(bad)
    active = bad                       // items that passed are not tested again
until bad is empty or round limit
// a repair that breaks an item which passed is not noticed here
```

## faiss-021 — Choose between a mark array and a hash set by universe size

### Generic form
Before:
```text
visited = mark_array(universe_size)
```
After:
```text
if universe_size <= CROSSOVER:             // measured
    visited = reusable mark_array(universe_size)
else:
    visited = hash_set()
    visited.reserve(expected_visits)       // avoids rehashing during the search
search(visited)
```

## faiss-022 — Sort small keys by parallel counting and in-place cycles

### Generic form
Before:
```text
sort items by key                          // n log n comparisons
```
After:
```text
parallel for t in 0..T:                    // segment t of the input
    for i in segment(t):
        count[t][key[i]] += 1
position = 0
for b in 0..B:
    for t in 0..T:
        start[t][b] = position             // stable: earlier segments first
        position += count[t][b]
parallel for t in 0..T:
    for i in segment(t):
        out[start[t][key[i]]] = i
        start[t][key[i]] += 1
```

## faiss-025 — Enumerate the smallest sums in order and sort only what is reached

### Generic form
Before:
```text
all = every combination of one entry per list    // K^M sums
sort(all)
result = all[0..k]
```
After:
```text
// ranks (r_0 .. r_{M-1}); value = sum of sorted(list m, r_m); k <= K^M
push heap: (value of all-zero ranks, ranks = 0, last = 0)
while result has fewer than k entries:
    (value, ranks, last) = pop smallest
    append (value, ranks) to result
    for m in last..M:                 // advancing only m >= last avoids duplicates
        if ranks[m] + 1 < K:
            next = ranks with ranks[m] + 1
            delta = sorted(m, next[m]) - sorted(m, ranks[m])
            push heap: (value + delta, next, m)
// sorted(m, r) extends the sorted prefix of list m on demand
```

## faiss-027 — Compute pairwise values when asked instead of filling the matrix

### Generic form
Before:
```text
D = all_pairs_distances(candidates)       // n * n values
for i in 0..n:
    keep[i] = not any(j < i with keep[j] and D[i][j] < limit[i])
```
After:
```text
kept = []
for i in 0..n:
    good = true
    for group of up to 4 entries in kept, in order:
        d[0..size] = distances(candidate[i], group)
        if any d < limit[i]:
            good = false
            break
    if good:
        kept.append(i)
// same decisions; at most 3 distances per item are computed needlessly
```

## faiss-028 — Do not rebuild derived tables that the user may not need

### Generic form
Before:
```text
index = read(file)
index.table = build_table(index)           // always
```
After:
```text
index = read(file)
if not (flags & SKIP_TABLE):
    index.table = build_table(index)
...
function search(q):
    if index.table is empty:
        return search_direct(q)            // slower, same result
    return search_with_table(q)
```

## faiss-031 — Keep per-item locks and work arrays between calls

### Generic form
Before:
```text
function add(items):
    locks = create_locks(total + size(items))    // every call
    insert_parallel(items, locks)
    destroy(locks)
```
After:
```text
function add(items):
    need = total + size(items)
    if size(self.locks) < need:
        grow(self.locks, max(need, 2 * size(self.locks)))   // initialise new ones
    insert_parallel(items, self.locks)
    if not self.retain_locks:
        destroy(self.locks)
```

## faiss-033 — Run the common first stage once for all shards

### Generic form
Before:
```text
parallel for s in shards:
    part[s] = s.search(q)                  // each one runs the first stage
result = merge(part)
```
After:
```text
stage1 = first_stage(q)                    // once, with the common model
parallel for s in shards:
    part[s] = s.search_preassigned(q, stage1)
result = merge(part)
```

## faiss-035 — Shrink lookup tables until one table fits in a vector register

### Generic form
Before:
```text
// 8-bit digits, 256 float entries per table
for r in 0..n:
    sum = 0.0
    for m in 0..M:
        sum += table[m][code[r][m]]      // one memory load per digit
    out[r] = sum
```
After:
```text
// 4-bit digits, 16 byte entries per table; coarser codes and rounded sums
// column[m][b] holds digit m of the 32 records of block b, side by side
// precondition: 255 * M <= 65535, so a 16-bit lane cannot wrap
for b in 0..nblocks:
    acc = vector of 32 lanes, 16 bits each, all zero
    for m in 0..M:
        digits = load32(column[m][b])
        acc += widen(shuffle(table8[m], digits))   // 32 lookups at once
    store(out[32*b .. 32*b + 32], acc)
```

## faiss-036 — Look up the low and high bytes separately and recombine per segment

### Generic form
Before:
```text
// 16-bit entries, summed in 32-bit lanes: widen on every term
for m in 0..M:
    for lane in 0..L:
        acc[lane] += table16[m][digit[m][lane]]
```
After:
```text
// a segment of 256 terms keeps each byte sum below 65536 (255 * 256)
for s in 0..M step 256:
    lo[0..L] = 0                      // 16-bit lanes
    hi[0..L] = 0                      // 16-bit lanes
    for m in s..min(s + 256, M):
        for lane in 0..L:
            lo[lane] += table16[m][digit[m][lane]] & 255
            hi[lane] += table16[m][digit[m][lane]] >> 8
    for lane in 0..L:
        acc[lane] += lo[lane] + (hi[lane] << 8)    // 32-bit
```

## faiss-037 — Build a table of subset sums from smaller subsets

### Generic form
Before:
```text
for code in 0..16:
    sum = base
    for b in 0..4:
        if (code >> b) & 1:
            sum += v[b]
    table[code] = sum
```
After:
```text
table[0] = base
size = 1
for b in 0..4:
    for j in 0..size:
        table[size + j] = table[j] + v[b]
    size = size * 2
// same order of additions, so results are identical in floating point
```

## faiss-038 — Split a loop whose branch depends only on the index

### Generic form
Before:
```text
for j in 0..32:
    i = index[j] & 15
    if j < 16:
        out[j] = table[i]
    else:
        out[j] = table[16 + i]
```
After:
```text
for j in 0..16:
    out[j] = table[index[j] & 15]
    out[j + 16] = table[16 + (index[j + 16] & 15)]
```

## faiss-039 — Loop over blocks of records per table slice so the slice stays in L1

### Generic form
Before:
```text
// total table size = M slices, larger than L1
for r in 0..n:
    sum = 0
    for m in 0..M:
        sum += table[m][code[r*M + m]]
    out[r] = sum
```
After:
```text
// the order of additions changes: float sums may differ in the last bits
for r0 in 0..n step 64:
    r1 = min(r0 + 64, n)
    out[r0..r1] = 0
    for m0 in 0..M step 4:               // four slices stay in L1
        for r in r0..r1:
            part = 0
            for m in m0..min(m0 + 4, M):
                part += table[m][code[r*M + m]]
            out[r] += part
// use the record-by-record loop when n is small, for example below 16
```

## faiss-040 — Use plain loads with several partial sums where gathers are slow

### Generic form
Before:
```text
sum = 0
for m in 0..M:
    sum += table[m][code[m]]          // each add waits for the previous one
```
After:
```text
// float results can differ in the last bits from the single chain
a[0..4] = 0
m = 0
while m + 4 <= M:
    for j in 0..4:
        a[j] += table[m + j][code[m + j]]
    m += 4
while m < M:
    a[0] += table[m][code[m]]
    m += 1
sum = (a[0] + a[1]) + (a[2] + a[3])
```

## faiss-047 — Merge terms before accumulating so that all sums stay in registers

### Generic form
Before:
```text
// terms 0 and 1 of each step have separate partial sums, split at the end
for m in 0..M step 2:                      // M is even
    for lane in 0..W:                      // word = two adjacent bytes
        mixed0[lane] += word(term[m], lane)
        odd0[lane] += word(term[m], lane) >> 8
        mixed1[lane] += word(term[m + 1], lane)
        odd1[lane] += word(term[m + 1], lane) >> 8
separate even and odd bytes, then add both terms
```
After:
```text
// one set of 16-bit sums; precondition: 255 * M <= 65535, M is even
sum[..] = 0
for m in 0..M step 2:
    for lane in 0..2*W:                    // one lane per byte
        pair = widen(term[m][lane]) + widen(term[m + 1][lane])
        sum[lane] += pair                  // add-and-widen is one instruction
// identical integer sums with half the live accumulators
```

## faiss-048 — Quantise a family of tables with one scale that bounds the whole sum

### Generic form
Before:
```text
// bounds single entries only: the 16-bit sum can wrap for many tables
span = max over m of (max(table[m]) - min(table[m]))
scale = 255 / span
for m in 0..M:
    for j in 0..K:
        q[m][j] = floor((table[m][j] - min(table[m])) * scale + 0.5)
```
After:
```text
// bias + sum / scale approximates the float sum; need 0.5 * M < 65535
column_span = max over m of (max(table[m]) - min(table[m]))
total_span = sum over m of (max(table[m]) - min(table[m]))
bias = sum over m of min(table[m])
if column_span == 0:
    scale = 0                       // all tables constant: result is bias
else:
    scale = min(255 / column_span, (65535 - 0.5 * M) / total_span)
for m in 0..M:
    for j in 0..K:
        q[m][j] = floor((table[m][j] - min(table[m])) * scale + 0.5)
```

## faiss-049 — Give one wide-range term its own integer multiplier

### Generic form
Before:
```text
// the last term spans R times more than the others and sets the scale
scale = 255 / span(last)
sum = 0
for m in 0..M:
    sum += round(value[m] * scale)     // small terms collapse to few levels
sum += round(last * scale)
```
After:
```text
// mult is a small integer, chosen so that last * scale / mult <= 255
scale = 255 / span(others)
mult = ceil(span(last) * scale / 255)
sum = 0                                // lane must hold 255*M + 255*mult
for m in 0..M:
    sum += round(value[m] * scale)
sum += mult * round(last * scale / mult)
// last is rounded to a step of mult units, the others to one unit
```

## faiss-050 — Add bytes in 16-bit lanes without unpacking, then undo the mixing once

### Generic form
Before:
```text
for t in 0..n:
    for lane in 0..L:
        even[lane] += word[t][lane] & 255
        odd[lane] += word[t][lane] >> 8
```
After:
```text
// 16-bit unsigned lanes; precondition: n * 255 <= 65535, that is n <= 257
for t in 0..n:
    for lane in 0..L:
        mixed[lane] = (mixed[lane] + word[t][lane]) mod 65536
        odd[lane] += word[t][lane] >> 8
for lane in 0..L:
    // (odd << 8) is taken mod 65536 as well
    even[lane] = (mixed[lane] - (odd[lane] << 8)) mod 65536
```

## faiss-051 — Move an affine decode from every record into the query

### Generic form
Before:
```text
// decoded value = lo + step * code
for r in 0..n:
    sum = 0
    for i in 0..d:
        diff = q[i] - (lo + step * code[r][i])
        sum += diff * diff
    dist[r] = sum
```
After:
```text
// requires step != 0; if step == 0 every record has the same distance
for i in 0..d:
    q2[i] = (q[i] - lo) / step           // once per query
for r in 0..n:
    sum = 0
    for i in 0..d:
        diff = q2[i] - code[r][i]
        sum += diff * diff
    dist[r] = sum * step * step
// dot product: dist[r] = lo * sum(q) + step * dot(q, code[r])
```

## faiss-052 — Choose the number encoding so that a correction term vanishes

### Generic form
Before:
```text
// record bits x in {0,1}; query digits u in 0..2^B, offset encoding
ones = popcount(x)                          // per record
s = 0
for j in 0..B:
    s += popcount(plane[j] & x) << j        // plane[j] = bit j of every u
// sum over i of (2*x_i - 1) * (2*u_i - (2^B - 1))
signed_dot = 4*s - 2*(2^B - 1)*ones - 2*sum(u) + (2^B - 1)*d
```
After:
```text
// the same digits read as odd values 2*u - (2^B - 1)
max_dot = (2^B - 1) * d                     // constant for the scan
diff = 0
for j in 0..B:
    diff += popcount(plane[j] xor x) << j
signed_dot = max_dot - 2*diff               // no per-record bit count
// identical integers; planes and x use d bits, padding bits must be zero
```

## faiss-053 — Replace a library rounding call when the range is known

### Generic form
Before:
```text
for i in 0..n:
    out[i] = to_byte(round(scale * (x[i] - lo)))    // library call
```
After:
```text
// precondition: 0 <= scale * (x[i] - lo) <= 255, no NaN
for i in 0..n:
    out[i] = to_byte(truncate(scale * (x[i] - lo) + 0.5))
// may differ from round() for inputs just below k + 0.5
```

## faiss-058 — Give each compiled variant its own symbol

### Generic form
Before:
```text
// header compiled by base.cpp and by wide.cpp with other flags
inline function sum_codes(table, code):
    ...
// the linker merges both copies into one of them
```
After:
```text
template<LEVEL>
inline function sum_codes(table, code):
    ...
// base.cpp uses sum_codes<BASE>, wide.cpp uses sum_codes<WIDE>
```

## faiss-059 — Compare a block with the threshold, then visit only the set bits

### Generic form
Before:
```text
for i in 0..n:
    if score[i] < threshold:
        insert(i, score[i])              // may lower threshold
```
After:
```text
for b in 0..n step W:
    mask = 0
    for lane in 0..min(W, n - b):        // the last block is trimmed
        mask |= (score[b + lane] < threshold) << lane    // one vector compare
    while mask != 0:
        lane = count_trailing_zeros(mask)
        mask &= mask - 1                 // clear the lowest set bit
        if score[b + lane] < threshold:  // threshold may have moved
            insert(b + lane, score[b + lane])
```

## faiss-062 — Let packed bits act directly as a lane mask

### Generic form
Before:
```text
sum = 0
for i in 0..d:
    if extract_bit(bits, i):                // function call per element
        sum += x[i]
```
After:
```text
// W lanes; W bits per group; float additions happen in another order
acc = zero_vector
i = 0
while i + W <= d:
    mask = load_bits(bits, i, W)
    acc += select(mask, x[i..i+W], 0)
    i += W
sum = horizontal_sum(acc)
while i < d:
    sum += bit(bits, i) ? x[i] : 0
    i += 1
```

## faiss-063 — Keep the running minimum in registers instead of storing all distances

### Generic form
Before:
```text
for j in 0..n:
    dist[j] = distance(q, item[j])
best = argmin(dist)                        // second pass over memory
```
After:
```text
// n is a multiple of W, n > 0; finish a tail with a scalar loop
best_val = vector of +infinity
best_idx = vector of 0
idx = [0, 1, ..., W-1]
for j in 0..n step W:
    v = distances(q, item[j..j+W])
    m = v < best_val
    best_val = select(m, v, best_val)
    best_idx = select(m, idx, best_idx)
    idx += W
best = index of the smallest best_val      // ties: see the warning
```

## faiss-066 — Interleave records in blocks as wide as the vector unit

### Generic form
Before:
```text
// record-major: the fields of one record are contiguous
for r in 0..n:
    for m in 0..M:
        code[r*M + m] = digit(r, m)
```
After:
```text
// block-major: W records per block, field m of all W records contiguous
// allocate ceil(n / W) * W * M entries, zero-filled, so the tail is padding
for r in 0..n:
    block = r / W          // integer division
    lane = r % W
    for m in 0..M:
        code[(block*M + m)*W + lane] = digit(r, m)
// scans must ignore lanes with block*W + lane >= n
```

## faiss-067 — Store short vectors by component so one instruction compares many

### Generic form
Before:
```text
// rows: item j occupies y[j*d .. j*d + d]
for j in 0..n:
    s = 0
    for i in 0..d:
        diff = q[i] - y[j*d + i]
        s += diff * diff
    dist[j] = s
```
After:
```text
// columns: component i of item j is at yt[i*n + j]
dist[0..n] = 0
for i in 0..d:
    for j in 0..n:                         // vectorises over items
        diff = q[i] - yt[i*n + j]
        dist[j] += diff * diff
// for wide d keep the running sums of a few items in registers instead
```

## faiss-068 — Decode compressed input block by block instead of all at once

### Generic form
Before:
```text
wide = allocate(n * d)                    // for example 2 or 4 times the input
decode(codes, wide, n)
process(wide, n)
```
After:
```text
wide = allocate(block * d)                // reused, one per thread
for start in 0..n step block:
    count = min(block, n - start)
    decode(codes at start, wide, count)
    process(wide, count)
// process must be able to accumulate its result over blocks
```

## faiss-069 — Store only the triangle of a pairwise table

### Generic form
Before:
```text
// full table, (M*K) * (M*K) entries
cross[m1*K + a][m2*K + b] = dot(word[m1][a], word[m2][b])
```
After:
```text
// blocks with m2 < m1 only: K*K * M*(M-1)/2 entries
offset(m1) = K * K * (m1 * (m1 - 1) / 2)
for m1 in 1..M:
    for m2 in 0..m1:
        for b in 0..K:
            for a in 0..K:
                cross[offset(m1) + (m2*K + b)*K + a] = dot(word[m1][a], word[m2][b])
norms[m*K + a] = dot(word[m][a], word[m][a])
```

## faiss-070 — Read large records in place and gather only small ones

### Generic form
Before:
```text
for t in 0..m:
    copy(buffer + t*d, base + id[t]*d, d)
process(buffer)
```
After:
```text
if d < LARGE:                             // measured threshold
    for t in 0..m:
        copy(buffer + t*d, base + id[t]*d, d)
        row[t] = buffer + t*d
else:
    for t in 0..m:
        row[t] = base + id[t]*d           // no copy, storage must stay in place
process(row)
```

## faiss-071 — Size per-request tables by what is visited

### Generic form
Before:
```text
factors = allocate(nq * L)
for q in 0..nq, for r in 0..P:
    list = probe[q][r]
    factors[q * L + list] = prepare(q, list)
```
After:
```text
factors = allocate(nq * P)
for q in 0..nq, for r in 0..P:
    list = probe[q][r]
    factors[q * P + r] = prepare(q, list)
// consumers receive r together with list
```

## faiss-072 — Store the scan bits and the remaining bits separately, each once

### Generic form
Before:
```text
scan_part[i] = code[i] >> 4                // 4 bits per value
full[i] = code[i]                          // 8 more bits per value
```
After:
```text
// code has b bits, 4 < b <= 8
scan_part[i] = code[i] >> (b - 4)          // leading 4 bits
rest[i] = code[i] & ((1 << (b - 4)) - 1)   // remaining b - 4 bits
function full_code(i):                     // only for refined items
    return (scan_part[i] << (b - 4)) | rest[i]
```

## faiss-075 — Free the source while the target grows

### Generic form
Before:
```text
for l in 0..L:
    target[l] = allocate(size(source[l]))
for l in 0..L:
    convert(source[l], target[l])
free(source)                               // both were complete until here
```
After:
```text
for l in 0..L:
    target[l] = allocate(size(source[l]))
    convert(source[l], target[l])
    free(source[l])                        // the peak grows by one part only
// the source is consumed: do not use this if callers still need it
```

## faiss-078 — Build in growing batches against a frozen snapshot

### Generic form
Before:
```text
parallel for item in items:
    links = search(shared, item)          // takes locks while others write
    lock each target and add the reverse link
```
After:
```text
done = insert_first(items)                // seed with one item
while done < n:
    batch = min(done, cap, n - done)      // doubles until it reaches cap >= 1
    parallel for i in done..done + batch:
        links[i] = search(snapshot, i)    // read-only
    updates = all (target, i, distance) from links
    partition updates by target
    parallel for each target group:       // one owner per target
        merge(target, group sorted by (distance, i))
    done += batch
```

## faiss-080 — Scale the interval between checks with the number of threads

### Generic form
Before:
```text
period = items_per_check(cost_per_item)       // sized for one thread
for start in 0..n step period:
    parallel process(start..min(start + period, n))
    check_cancel()
```
After:
```text
period = items_per_check(cost_per_item) * max_threads()
for start in 0..n step period:
    parallel process(start..min(start + period, n))
    check_cancel()
```

## faiss-084 — Build one hash table in parallel by address range

### Generic form
Before:
```text
parallel for i in 0..n:
    lock(table)
    insert(table, key[i], value[i])
    unlock(table)
```
After:
```text
// table size 2^b, 2^p partitions of size R = 2^(b - p); keys are unique
slot(k) = hash(k) mod 2^b
partition(k) = slot(k) >> (b - p)
order = bucket_sort(indices by partition(key))
parallel for part in 0..2^p:
    base = part * R
    for i in order within part:
        s = slot(key[i])
        tries = 0
        while used[s]:
            s = base + ((s - base + 1) mod R)     // stay inside the partition
            tries += 1
            if tries == R:
                fail("partition full")
        put(s, key[i], value[i])
```

## faiss-085 — Merge two sorted runs in parallel by splitting at pivots

### Generic form
Before:
```text
merge(a, b, out)                           // one thread, all items
```
After:
```text
// T pieces; equal items: those from a come first
for t in 0..=T:
    i[t] = (t * size(a)) / T
i_b[0] = 0
i_b[T] = size(b)
for t in 1..T:
    i_b[t] = i[t] < size(a) ? lower_bound(b, a[i[t]]) : size(b)
parallel for t in 0..T:
    merge(a[i[t]..i[t + 1]], b[i_b[t]..i_b[t + 1]], out + i[t] + i_b[t])
// lower_bound: first position in b with b[pos] >= value
```

## faiss-086 — Release the interpreter's global lock around native work

### Generic form
Before:
```text
wrapper(args):
    native_args = convert(args)
    result = native_call(native_args)      // all script threads wait
    return convert(result)
```
After:
```text
wrapper(args):
    native_args = convert(args)
    release_global_lock()
    result = native_call(native_args)      // must not touch script objects
    acquire_global_lock()                  // also on the error path
    return convert(result)
```

## faiss-088 — Pass the remaining work budget into the loop that spends it

### Generic form
Before:
```text
scanned = 0
for batch in batches:
    scan(batch, all items)
    scanned += size(batch)
    if scanned >= max_items:           // overshoots by up to one batch
        break
```
After:
```text
// max_items >= 0
scanned = 0
for batch in batches:
    take = min(size(batch), max_items - scanned)
    if take == 0 and max_items == scanned:
        break
    scan(batch, first take items)
    scanned += take
// scans fewer items than before, so results can differ
```

## faiss-089 — Switch algorithms on total work, not on one dimension

### Generic form
Before:
```text
if count < 20:
    simple_method()
else:
    batched_method()
```
After:
```text
WORK_LIMIT = measured break-even of count * item_size
if count * item_size < WORK_LIMIT:        // use a type that cannot overflow
    simple_method()
else:
    batched_method()
```

## faiss-090 — Split work along the axis that has enough items

### Generic form
Before:
```text
parallel for q in 0..nq:                  // nq = 2 keeps 2 threads busy
    top[q] = scan(query[q], data[0..n])
```
After:
```text
if nq >= threads or n < MIN_ROWS:
    parallel for q in 0..nq:
        top[q] = scan(query[q], data[0..n])
else:
    S = threads
    parallel for s in 0..S:               // iterate segments, not thread ids
        for q in 0..nq:
            part[s][q] = scan(query[q], data[(s*n)/S .. ((s + 1)*n)/S])
    for q in 0..nq:
        top[q] = merge(part[0..S][q])     // break ties by id
```

## faiss-091 — Replace a barrier per block by one long parallel region

### Generic form
Before:
```text
for start in 0..n step BLOCK:             // two barriers per block
    D = parallel_matrix_product(queries, data[start..min(start + BLOCK, n)])
    parallel for q in 0..nq:
        update(top[q], D[q])
```
After:
```text
// nq >= 1; the block shrinks for many queries to bound the private buffer
block = min(1024, max(32, BUFFER_VALUES / nq))
parallel for s in 0..S:                   // S segments, one region in total
    end = ((s + 1) * n) / S
    for start in (s*n)/S..end step block:
        D = serial_matrix_product(queries, data[start..min(start + block, end)])
        for q in 0..nq:
            update(part[s][q], D[q])
merge part[0..S] into top                 // ties by id; the only synchronisation
```

## faiss-092 — Look for serial steps between parallel ones

### Generic form
Before:
```text
distances = parallel_matrix_product(queries, block)
for q in 0..nq:                           // one thread
    update_top(q, distances[q])
for q in 0..nq:                           // one thread
    sort(top[q])
```
After:
```text
distances = parallel_matrix_product(queries, block)
parallel for if (nq >= MIN_QUERIES) q in 0..nq:
    update_top(q, distances[q])           // touches only state of q
parallel for if (nq >= MIN_QUERIES) q in 0..nq:
    sort(top[q])
```

## faiss-094 — Use shrinking chunks when task costs vary

### Generic form
Before:
```text
parallel for t in 0..threads {
    for i in n * t / threads..n * (t + 1) / threads {
        work(i)
    }
}
```
After:
```text
// shared: lock m, next = 0
parallel for t in 0..threads {
    loop {
        lock(m)
        let lo = next
        let size = max(floor((n - lo) / threads), MIN_PIECE)
        let hi = min(lo + size, n)
        next = hi
        unlock(m)
        if lo == hi { break }
        for i in lo..hi { work(i) }     // pieces shrink towards the end
    }
}
```

## faiss-095 — Let a container either own its memory or view a mapped file

### Generic form
Before:
```text
function load(file):
    n = read_count(file)
    codes = allocate(n)
    read(file, codes, n)                   // full copy to the heap
```
After:
```text
type Array = Owned(buffer) or View(pointer, count, keep_alive)
function load(mapping, position):
    n = read_count(mapping, position)
    codes = View(mapping.address + position, n, keep_alive = mapping)
// writing to a View: copy to an Owned buffer first, or refuse
// the file must store elements aligned and in native byte order
```

## faiss-096 — Keep a small filter in memory and full records on disk

### Generic form
Before:
```text
for i in 0..n:
    d = distance(q, read_record(i))        // one read per record
    top.add(d, i)
```
After:
```text
pages = group candidates by page, where bound(i) < top.threshold
queue = pages ordered by the smallest bound in the page
while queue not empty or reads in flight:
    while in_flight < DEPTH and queue not empty:
        p = queue.pop()
        if p.bound >= top.threshold:
            clear queue                    // all others are at least as large
            break
        submit_read(p)
    if in_flight > 0:
        page = wait_for_one_read()
        for i in page with bound(i) < top.threshold:
            top.add(distance(q, record i in page), i)
```

## faiss-097 — Wait for a completion instead of polling

### Generic form
Before:
```text
while work remains:
    submit_what_fits()
    events = get_events(min = 0)           // returns at once, often empty
    process(events)
```
After:
```text
while work remains:
    submit_what_fits()
    can_submit = (work is queued) and (in_flight < DEPTH)
    min_events = 1
    if can_submit or in_flight == 0:
        min_events = 0                     // never block with nothing in flight
    events = get_events(min = min_events)
    process(events)
```

## faiss-099 — Copy through a pooled ring of pinned buffers

### Generic form
Before:
```text
copy_to_device(device_ptr, pageable_ptr, bytes)     // driver stages or pins
```
After:
```text
ring = pool.acquire(device)                // K pinned buffers with events
offset = 0
slot = 0
while offset < bytes:
    wait(ring.event[slot])                 // earlier transfer has finished
    size = min(CHUNK, bytes - offset)
    memcpy(ring.buffer[slot], pageable_ptr + offset, size)
    ring.event[slot] = async_copy(device_ptr + offset, ring.buffer[slot], size)
    offset += size
    slot = (slot + 1) % K
wait for all events of the ring
pool.release(ring)
```

## faiss-101 — Tile a job so that data larger than device memory still fits

### Generic form
Before:
```text
upload(queries)
upload(items)                              // fails if larger than memory
result = top_k(queries, items)
```
After:
```text
for tile Q of queries:
    upload(Q)
    best[Q] = empty heaps on the host
    for tile X of items:                   // X sized to the memory limit
        upload(X)
        part = top_k(Q, X)                 // k per query, on the device
        merge(best[Q], part, id_offset = start of X)
// merging by (distance, id) gives the same result as one large run
```

## faiss-102 — Use contiguous access order for each hardware thread

### Generic form
Before:
```text
// generic transpose: position derived from strides for every element
for i in my_thread_id..n step threads_in_group:
    out[i] = in[general_index(i, dims, strides)]
```
After:
```text
// thread t of T = groups * threads_per_group visits t, t + T, t + 2T, ...
T = groups * threads_per_group             // all threads, not one group
for i in t..n step T:
    out[i] = in[general_index(i, dims, strides)]
// frequent case: swap of the two outer axes, inner rows stay contiguous
for each (a, b) assigned to this group:
    copy row in[a][b][..] to out[b][a][..]
```

## faiss-103 — Count bits with a 16-entry shuffle and reduce once

### Generic form
Before:
```text
total = 0
for i in 0..n step 8:
    total += popcount64(load64(a + i) xor load64(b + i))
```
After:
```text
// n is a multiple of the vector size W here; mask the last block otherwise
bits = [0,1,1,2, 1,2,2,3, 1,2,2,3, 2,3,3,4]
acc = zero_vector                          // 64-bit lanes
for i in 0..n step W:
    x = loadW(a + i) xor loadW(b + i)
    count = shuffle(bits, x & 15) + shuffle(bits, (x >> 4) & 15)   // per byte
    acc += sum_bytes_per_64bit_lane(count)
total = horizontal_sum(acc)                // once, not per block
```

## faiss-104 — Store small integers as bit planes and multiply with AND and popcount

### Generic form
Before:
```text
sum = 0
for i in 0..d:
    if bit(x, i):
        sum += u[i]                         // u[i] in 0..2^B
```
After:
```text
// once per query, d padded to a multiple of 64 with zeros
for j in 0..B:
    for i in 0..d:
        set_bit(plane[j], i, (u[i] >> j) & 1)
// per record
sum = 0
for j in 0..B:
    count = 0
    for w in 0..d/64:
        count += popcount64(plane[j][w] & x[w])
    sum += count << j
```

## faiss-106 — Convert a float to a short unsigned key that sorts the same way

### Generic form
Before:
```text
record = (distance: float32, id: int32)     // 8 bytes; NaN has no order
less(a, b) = a.distance < b.distance
```
After:
```text
function key16(x):                          // x is a 32-bit float
    if x is NaN:
        x = +infinity
    if x == 0:
        x = +0.0                            // merges -0 and +0
    b = top 16 bits of the bit pattern of x
    if b & 0x8000:
        return (~b) & 0xFFFF                // negative: reverse the order
    return b | 0x8000                       // non-negative: above negatives
// x < y implies key16(x) <= key16(y); compare ids when keys are equal
```

## faiss-107 — Number a constrained set of vectors by counting instead of listing

### Generic form
Before:
```text
codebook = list of all valid vectors      // huge
code = position_of(x, codebook)
```
After:
```text
// count(n, r): number of n-vectors of integers with squared norm r
// n is a power of two; cum(n, r, ra): halves with first norm below ra
function encode(x, n, r):                 // r = squared norm of x
    if n == 1:
        return x < 0 ? 1 : 0              // |x| = sqrt(r); 0 when r = 0
    ra = squared norm of the first half
    rb = r - ra
    a = encode(first half, n/2, ra)
    b = encode(second half, n/2, rb)
    return cum(n, r, ra) + a * count(n/2, rb) + b
// cum(n, r, ra) = sum over t in 0..ra of count(n/2, t) * count(n/2, r - t)
```

## faiss-108 — Compute the position in a packed layout once per record

### Generic form
Before:
```text
for m in 0..M:
    value[m] = get_packed(data, record, m)
// get_packed divides record by the block size on every call
```
After:
```text
// layout: blocks of W records, two fields per byte row, 4 bits each
block = record / W                         // integer division, once
lane = record % W
p = data + block * block_bytes + lane
for m in 0..M step 2:
    byte = *p
    value[m] = byte & 15
    if m + 1 < M:
        value[m + 1] = byte >> 4
    p += W                                 // next pair of fields, same lane
```

## faiss-109 — Replace a dense random matrix with sign flips and butterflies

### Generic form
Before:
```text
for i in 0..p:
    out[i] = dot(random_orthogonal[i], x)   // p * p values
```
After:
```text
// p is a power of two >= d; x padded with zeros to length p
for round in 0..3:
    for i in 0..p:
        x[i] = x[i] * sign[round][i]        // +1 or -1
    half = 1
    while half < p:
        for base in 0..p step 2*half:
            for i in base..base + half:
                (u, v) = (x[i], x[i + half])
                x[i] = u + v
                x[i + half] = u - v
        half = half * 2
multiply x by 1 / (p * sqrt(p))             // keeps lengths unchanged
```

## faiss-111 — Test that the fast path is really used

### Generic form
Before:
```text
test:
    assert result == expected             // passes with the slow fallback too
```
After:
```text
test:
    result = run(input)
    assert result == expected
    assert selected_kernel(operation) == expected_kernel(cpu_level())
// also list the kernels that each build is supposed to contain
```

### Opus 9b1da1fb 2024-02-15 · `silk/arm/NSQ_neon.h` · `silk_noise_shape_quantizer_short_prediction`
Signal: a runtime dispatch that compares a detected CPU feature level for equality with one specific level even though higher levels are supersets of it.
Source: https://github.com/xiph/opus/commit/9b1da1fb (BSD-3-Clause)
Before:
```c
#define silk_short_prediction_create_arch_coef(out, in, order) \
    do { if (arch == OPUS_ARCH_ARM_NEON) { silk_short_prediction_create_arch_coef_neon(out, in, order); } } while (0)

#define silk_noise_shape_quantizer_short_prediction(in, coef, coefRev, order, arch)  \
    (arch == OPUS_ARCH_ARM_NEON ? \
        silk_noise_shape_quantizer_short_prediction_neon(in, coefRev, order) : \
        silk_noise_shape_quantizer_short_prediction_c(in, coef, order))
```
After:
```c
#define silk_short_prediction_create_arch_coef(out, in, order) \
    do { if (arch >= OPUS_ARCH_ARM_NEON) { silk_short_prediction_create_arch_coef_neon(out, in, order); } } while (0)

#define silk_noise_shape_quantizer_short_prediction(in, coef, coefRev, order, arch)  \
    (arch >= OPUS_ARCH_ARM_NEON ? \
        silk_noise_shape_quantizer_short_prediction_neon(in, coefRev, order) : \
        silk_noise_shape_quantizer_short_prediction_c(in, coef, order))
```

### Opus a1ae821c 2016-09-07 · `celt/bands.c` · `compute_band_energies`
Signal: a call site that names the _c or reference variant of a function that has runtime- or compile-time-dispatched SIMD versions elsewhere.
Source: https://github.com/xiph/opus/commit/a1ae821c (BSD-3-Clause)
Before:
```c
void compute_band_energies(const CELTMode *m, const celt_sig *X, celt_ener *bandE, int end, int C, int LM)
{
   /* ... */
   sum = 1e-27f + celt_inner_prod_c(&X[c*N+(eBands[i]<<LM)], &X[c*N+(eBands[i]<<LM)],
                                    (eBands[i+1]-eBands[i])<<LM);
}
```
After:
```c
void compute_band_energies(const CELTMode *m, const celt_sig *X, celt_ener *bandE, int end, int C, int LM, int arch)
{
   /* ... */
   sum = 1e-27f + celt_inner_prod(&X[c*N+(eBands[i]<<LM)], &X[c*N+(eBands[i]<<LM)],
                                  (eBands[i+1]-eBands[i])<<LM, arch);
}
```
