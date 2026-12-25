# Before/after examples for opencv cards (21 cards)

Each `## <card id>` section holds one or more examples. A "Generic form" example is language-neutral pseudocode of the technique; the others are real changes, cut down to the lines that show the technique and distilled from the cited commits, not verbatim. Fetch one card's examples with:
awk '/^## opencv-NNN /{p=1;print;next} /^## /{p=0} p' opencv.md

## opencv-001 — Shuffle the input of an incremental algorithm that repairs its answer

### Generic form
Before:
```text
// smallest range that covers all values; a miss rescans what came before
best = [INF, -INF]
for i in 0..len(v):
    if v[i] < best[0] or v[i] > best[1]:
        best = [v[i], v[i]]
        for k in 0..i:                   // sorted input: this runs every time
            best = [min(best[0], v[k]), max(best[1], v[k])]
            stat.steps += 1
```
After:
```text
p = copy(v)                              // leave the order of the caller alone
for i in 1..len(p):
    k = floor(random() * (i + 1))        // 0 <= random() < 1
    p[i], p[k] = p[k], p[i]
best = [INF, -INF]
for i in 0..len(p):
    if p[i] < best[0] or p[i] > best[1]:
        best = [p[i], p[i]]
        for k in 0..i:                   // rare now
            best = [min(best[0], p[k]), max(best[1], p[k])]
            stat.steps += 1
```

## opencv-004 — Find near neighbors with a grid or tree instead of testing all pairs

### Generic form
Before:
```text
// keep a point if no kept point is closer than d; x and y are >= 0
kept = []
for p in points:
    good = true
    for q in kept:                       // grows with every kept point
        if (p[0] - q[0]) ** 2 + (p[1] - q[1]) ** 2 < d * d: good = false
    if good: kept.push(p)
```
After:
```text
side = 0                                 // d > 0; x and y are >= 0 and bounded
for p in points: side = max(side, p[0], p[1])
w = floor(side / d) + 3                  // one row of empty cells on each side
head = new Array(w * w).fill(-1)         // the last kept point of each cell
next = []                                // the kept point before it in the same cell
kept = []
for p in points:
    c = ((floor(p[1] / d) + 1) * w) + floor(p[0] / d) + 1
    good = true
    for m in [c - w, c, c + w]:
        for cell in m - 1..=m + 1:
            k = head[cell]
            while k >= 0:
                if (p[0] - kept[k][0]) ** 2 + (p[1] - kept[k][1]) ** 2 < d * d: good = false
                k = next[k]
    if good:
        next.push(head[c])
        head[c] = len(kept)
        kept.push(p)
```

## opencv-009 — Replace a search over all sources by the lower envelope of their cost curves

### Generic form
Before:
```text
// d[x] = min over q of (x - q)^2 + f[q]
n = len(f)
d = zeros(n)
for x in 0..n:
    best = INF
    for q in 0..n: best = min(best, (x - q) * (x - q) + f[q])
    d[x] = best
```
After:
```text
// f must be finite (use a large number for "no source"); p < q
function cross(p, q): return (f[q] + (q * q) - f[p] - (p * p)) / (2 * (q - p))
n, m = len(f), 0                         // m parabolas are in the list
d, src, from = zeros(n), zeros(n), zeros(n)      // src[i] is lowest from from[i] on
for q in 0..n:
    while m > 0 and cross(src[m - 1], q) <= from[m - 1]: m -= 1   // nowhere lowest now
    from[m] = (m > 0) ? cross(src[m - 1], q) : -INF
    src[m] = q
    m += 1
k = 0
for x in 0..n:
    while k + 1 < m and from[k + 1] < x: k += 1
    d[x] = (x - src[k]) * (x - src[k]) + f[src[k]]
```

## opencv-013 — Label blocks of cells that must belong together anyway

### Generic form
Before:
```text
// arr(n, f) fills n places with f(i); root(p, i) follows the parents of i to the end
function at(x, y): return x >= 0 and x < w and y >= 0 and y < h and c[(y * w) + x]
p = arr(w * h, i => i)
for y in 0..h:
    for x in 0..w:
        if not at(x, y): continue
        for (dx, dy) in [[-1, 0], [-1, -1], [0, -1], [1, -1]]:
            if at(x + dx, y + dy): unite(p, (y * w) + x, ((y + dy) * w) + x + dx)
out = arr(w * h, i => c[i] ? root(p, i) : -1)
```
After:
```text
// w and h are even; one label per 2x2 block, numbered (by * B) + bx
function at(x, y): return x >= 0 and x < w and y >= 0 and y < h and c[(y * w) + x]
B = w / 2
p = arr(B * h / 2, i => i)
for by in 0..h / 2:
    for bx in 0..B:
        x, y, i = 2 * bx, 2 * by, (by * B) + bx
        l, r = at(x, y), at(x + 1, y)    // the upper two cells of the block
        if (l or at(x, y + 1)) and (at(x - 1, y) or at(x - 1, y + 1)): unite(p, i, i - 1)
        if l and at(x - 1, y - 1): unite(p, i, i - B - 1)
        if (l or r) and (at(x, y - 1) or at(x + 1, y - 1)): unite(p, i, i - B)
        if r and at(x + 2, y - 1): unite(p, i, i - B + 1)
out = arr(w * h, i => c[i] ? root(p, (((i / w) >> 1) * B) + ((i % w) >> 1)) : -1)
// label numbers differ, the groups are the same
```

## opencv-014 — Eliminate independent unknowns first and solve a small system for the shared ones

### Generic form
Before:
```text
// d[i]*x[i] + e[i]*s = f[i]  for each i;  sum(e[i]*x[i]) + c*s = g
n = len(d)
A = lists(n + 1)                         // full matrix, mostly zeros
for i in 0..=n: A[i] = zeros(n + 1)
for i in 0..n:
    A[i][i] = d[i]
    A[i][n] = e[i]
    A[n][i] = e[i]
A[n][n] = c
r = solve(A, f.concat([g]))              // cubic cost
s, x = r[n], r.slice(0, n)
```
After:
```text
// needs d[i] != 0; with groups of unknowns, d[i] is a small matrix to factor
n = len(d)
C = c
G = g
for i in 0..n:                           // can run in parallel with private sums
    C -= e[i] * e[i] / d[i]
    G -= e[i] * f[i] / d[i]
s = G / C                                // small system: shared unknowns only
x = zeros(n)
for i in 0..n: x[i] = (f[i] - (e[i] * s)) / d[i]
// equal up to rounding
```

## opencv-015 — Count raw values first and map them to bins afterwards

### Generic form
Before:
```text
// v: bytes; binOf(x) returns a bin number or -1
count = zeros(bins)
for x in v:
    b = binOf(x)                         // range tests or search for each item
    if b >= 0: count[b] += 1
```
After:
```text
raw = zeros(256)
for x in v: raw[x] += 1                  // nothing else in the hot loop
count = zeros(bins)
for x in 0..256:
    b = binOf(x)
    if b >= 0: count[b] += raw[x]
```

## opencv-018 — Fuse the row and column pass of a very small filter

### Generic form
Before:
```text
W = w - 2                                // w >= 3 and h >= 3
tmp = zeros(W * h)                       // row sums go to memory
for y in 0..h:
    for x in 0..W:
        p = (y * w) + x
        tmp[(y * W) + x] = v[p] + v[p + 1] + v[p + 2]
out = zeros(W * (h - 2))
for p in 0..W * (h - 2):
    out[p] = tmp[p] + tmp[p + W] + tmp[p + (2 * W)]      // and are read again
```
After:
```text
W = w - 2                                // w >= 3 and h >= 3
out = zeros(W * (h - 2))
for x in 0..W:                           // really a strip of one register width
    r0 = v[x] + v[x + 1] + v[x + 2]
    r1 = v[w + x] + v[w + x + 1] + v[w + x + 2]
    for y in 0..h - 2:
        q = ((y + 2) * w) + x
        r2 = v[q] + v[q + 1] + v[q + 2]
        out[(y * W) + x] = r0 + r1 + r2  // all three are in registers
        r0, r1 = r1, r2
```

## opencv-019 — Remove fixed unknowns from a system instead of zeroing them

### Generic form
Before:
```text
for i in 0..n:
    if not free[i]:
        b[i] = 0
        for j in 0..n: A[i][j], A[j][i] = 0, 0
x = solveAny(A, b)                       // singular now: needs the slow method
```
After:
```text
keep = []
for i in 0..n:
    if free[i]: keep.push(i)
M = []
r = []
for i in keep:
    line = []
    for j in keep: line.push(A[i][j])
    M.push(line)
    r.push(b[i])
y = solveRegular(M, r)                   // smaller, regular if the rest was
x = zeros(n)
for k in 0..len(keep): x[keep[k]] = y[k]
```

## opencv-026 — Recompute how many trials are still needed after each better result

### Generic form
Before:
```text
best = 0                                 // number of matching elements
for i in 0..maxTrials:
    best = max(best, score(i))           // expensive: checks all n elements
    stat.trials += 1
```
After:
```text
best = 0
limit = maxTrials
i = 0
while i < limit:
    s = score(i)
    stat.trials += 1
    if s > best:
        best = s
        miss = 1 - pow(s / n, m)         // chance that one sample is spoiled
        if miss <= 0: limit = 0
        else if miss < 1: limit = min(limit, ceil(log(1 - confidence) / log(miss)))
    i += 1
// may stop before the very best trial; the risk is 1 - confidence
```

## opencv-039 — Cache the blocks that overlapping windows have in common

### Generic form
Before:
```text
// window i consists of the blocks i .. i+w-1
out = []
for i in 0..n - w + 1:
    parts = []
    for k in 0..w: parts.push(block(i + k))      // almost all were known already
    out.push(score(parts))
```
After:
```text
out = []
ring = zeros(w)                          // w >= 1
owner = filled(w, -1)                    // which block sits in each slot
for i in 0..n - w + 1:
    parts = []
    for k in 0..w:
        b = i + k
        if owner[b % w] != b:
            ring[b % w] = block(b)       // first use
            owner[b % w] = b
        parts.push(ring[b % w])
    out.push(score(parts))
```

## opencv-050 — Replace a two-dimensional table by one row and a cyclic index

### Generic form
Before:
```text
// real part of the transform of x: out[i] = sum of x[k] * cos(2 pi i k / n)
n = len(x)
table = zeros(n * n)
for i in 0..n:
    for k in 0..n: table[(i * n) + k] = cos(2 * PI * ((i * k) % n) / n)
out = zeros(n)
for i in 0..n:
    for k in 0..n: out[i] += x[k] * table[(i * n) + k]
```
After:
```text
n = len(x)                               // n >= 1
row = zeros(n)
for k in 0..n: row[k] = cos(2 * PI * k / n)
h = floor((n - 1) / 2)
both = zeros(h + 1)
for k in 1..=h: both[k] = x[k] + x[n - k]   // both have the same cosine
out = zeros(n)
for i in 0..=floor(n / 2):               // in lanes: four values of i side by side
    s = x[0]
    if n % 2 == 0: s += (i % 2 == 0) ? x[n / 2] : -x[n / 2]
    j = 0
    for k in 1..=h:
        j += i
        if j >= n: j -= n                // i < n, so one step is enough
        s += both[k] * row[j]
    out[i] = s
    if i > 0: out[n - i] = s
```

## opencv-063 — Compute the score directly instead of testing and scoring

### Generic form
Before:
```text
function passes(d, t):                   // ARC neighbors in a row on a ring of 16
    run = 0
    for k in 0..15 + ARC:
        run = d[k % 16] > t ? run + 1 : 0
        if run == ARC: return true
    return false
score = -1
if passes(d, t):                         // whole numbers, t >= 0
    score = t
    while passes(d, score + 1): score += 1       // the same test again and again
```
After:
```text
best = -INF
for s in 0..16:                          // no branches: many candidates at once
    low = INF
    for k in s..s + ARC: low = min(low, d[k % 16])
    best = max(best, low)
score = best > t ? best - 1 : -1         // whole numbers, t >= 0
```

## opencv-066 — Compute the addresses for a small block first, then fetch the data

### Generic form
Before:
```text
// out[i] = src at position a*i + b, or 0 outside; a and b are integers
out = zeros(n)
for i in 0..n:
    p = (a * i) + b                      // arithmetic and scattered loads mixed
    if p >= 0 and p < len(src): out[i] = src[p]
```
After:
```text
out = zeros(n)
pos = zeros(BLOCK)                       // small: stays in the first cache level
for start in 0..n step BLOCK:
    m = min(BLOCK, n - start)
    for i in 0..m:
        pos[i] = (a * (start + i)) + b   // arithmetic only, can be vectorized
    for i in 0..m:
        p = pos[i]
        if p >= 0 and p < len(src): out[start + i] = src[p]   // one loop per method
```

## opencv-075 — Shift by the nearest power of two and put the correction into the table

### Generic form
Before:
```text
// weight(a) gives a factor for the average difference a
out = []
for s in sums:
    avg = floor(s / count)               // a division for each entry
    out.push(weight(avg))
```
After:
```text
k = 0
while (1 << k) < count: k += 1           // the power of two that is not smaller
scale = (1 << k) / count                 // 1 <= scale < 2
table = []
for i in 0..=floor(maxAvg * count / (1 << k)): table.push(weight(i * scale))
out = []
for s in sums:                           // 0 <= s <= maxAvg * count, 32-bit integers
    out.push(table[s >> k])
// the weight belongs to a slightly different average; the error is less than 2 steps
```

## opencv-076 — Compute in small tiles with local coordinates and move the result afterwards

### Generic form
Before:
```text
// sums of v, x*v and x*x*v; the last one soon needs 64 bits or doubles
m0, m1, m2 = 0, 0, 0
for x in 0..len(v):
    m0 += v[x]
    m1 += x * v[x]
    m2 += x * x * v[x]
```
After:
```text
m0, m1, m2 = 0, 0, 0
for start in 0..len(v) step 32:
    a, b, c = 0, 0, 0                    // 32-bit integers are enough for bytes
    for i in 0..min(32, len(v) - start):
        p = v[start + i]
        a += p
        b += i * p
        c += i * i * p
    m0 += a                              // wide numbers, once per tile
    m1 += b + (start * a)
    m2 += c + (2 * start * b) + (start * start * a)
```

## opencv-077 — Find the direction sector by comparing products, without an angle

### Generic form
Before:
```text
// integers; 0: near horizontal, 1: near vertical, 2 and 3: the two diagonals
angle = abs(atan2(dy, dx)) * 180 / PI
if angle > 90: angle = 180 - angle
if angle < 22.5: sector = 0
else if angle > 67.5: sector = 1
else: sector = (dx * dy > 0) ? 2 : 3
```
After:
```text
// |dx|, |dy| <= 2047, so every value fits into 16 bits
a = abs(dx)
b = abs(dy)
hi = max(a, b)
lo = min(a, b)
limit = ((hi << 5) * 27146) >> 16        // 32 * hi * tan(22.5 degrees): upper half of a 16-bit product
if (lo << 5) > limit: sector = (dx * dy > 0) ? 2 : 3
else: sector = (b > a) ? 1 : 0
```

## opencv-079 — Compute the powers of each input once and share them between all terms

### Generic form
Before:
```text
// terms: [exponent of x, exponent of y, weight]
out = zeros(len(xs))
for (a, b, w) in terms:                  // one pass over all data per term
    for i in 0..len(xs):
        out[i] += w * pow(xs[i], a) * pow(ys[i], b)
```
After:
```text
out = zeros(len(xs))
top = 2                                  // largest exponent
px = [1, 0, 0]
py = [1, 0, 0]
for i in 0..len(xs):                     // one pass in total
    for e in 1..=top:
        px[e] = px[e - 1] * xs[i]
        py[e] = py[e - 1] * ys[i]
    s = 0
    for (a, b, w) in terms: s += w * px[a] * py[b]
    out[i] = s
```

## opencv-091 — Add up tiny windows directly instead of keeping a running sum

### Generic form
Before:
```text
// sums of 3 neighbors
out = []
if len(v) >= 3:
    s = v[0] + v[1] + v[2]
    out.push(s)
    for i in 3..len(v):
        s += v[i] - v[i - 3]             // waits for the previous s
        out.push(s)
```
After:
```text
out = []
for i in 0..len(v) - 2:
    out.push(v[i] + v[i + 1] + v[i + 2]) // independent: many at a time
```

## opencv-119 — Solve stripes on their own, then join only along the borders

### Generic form
Before:
```text
// unite(parent, a, b) joins two groups; the smaller root stays the root
parent = zeros(w * h)
for i in 0..w * h: parent[i] = i
for y in 0..h:
    for x in 0..w:
        i = (y * w) + x
        if cell[i] and x > 0 and cell[i - 1]: unite(parent, i, i - 1)
        if cell[i] and y > 0 and cell[i - w]: unite(parent, i, i - w)
```
After:
```text
parent = zeros(w * h)
parallel for s in 0..stripes:
    first = floor(h * s / stripes)
    for i in first * w..floor(h * (s + 1) / stripes) * w:
        parent[i] = i
        if cell[i] and i % w > 0 and cell[i - 1]: unite(parent, i, i - 1)
        if cell[i] and i >= (first + 1) * w and cell[i - w]: unite(parent, i, i - w)
for s in 1..stripes:                     // serial, one row per border
    top = floor(h * s / stripes) * w
    for i in top..top + w:
        if i >= w and i < w * h and cell[i] and cell[i - w]: unite(parent, i, i - w)
```

## opencv-121 — Split a parallel sum into a fixed number of parts

### Generic form
Before:
```text
total = {sum: 0}
parallel for t in 0..T:
    for i in floor((t * n) / T)..floor(((t + 1) * n) / T):
        x = work(v[i])
        lock m:                          // all threads meet here
            total.sum = total.sum + x    // the order changes from run to run
out = total.sum
```
After:
```text
P = min(n, 16)                           // must not depend on T
part = zeros(P)
next = {k: 0}
parallel for t in 0..T:
    while true:
        p = fetch_add(next, "k", 1)      // atomic; relaxed order is enough
        if p >= P: break
        for i in floor((p * n) / P)..floor(((p + 1) * n) / P):
            part[p] = part[p] + work(v[i])
out = 0                                  // after all threads were joined
for p in 0..P: out = out + part[p]       // always the same order
```

## opencv-137 — Store three-valued patterns as two bit masks

### Generic form
Before:
```text
// cells: 0, 1 or -1 for unknown (at most 32); dictionary: lists of 0 and 1
found = -1
best = limit + 1
for e in 0..len(dictionary):
    wrong = 0
    for i in 0..len(cells):
        if cells[i] >= 0 and cells[i] != dictionary[e][i]: wrong += 1
    if wrong < best: best, found = wrong, e
```
After:
```text
value, known = 0, 0
for i in 0..len(cells):                  // once per pattern
    if cells[i] == 1: value = value | (1 << i)
    if cells[i] >= 0: known = known | (1 << i)
words = dictionary.map(d => d.reduce((w, bit, i) => w | (bit << i), 0))   // once
found = -1
best = limit + 1
for e in 0..len(words):
    wrong = popcount((value ^ words[e]) & known)
    if wrong < best: best, found = wrong, e
```
