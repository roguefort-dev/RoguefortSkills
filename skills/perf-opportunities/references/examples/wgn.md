# Before/after examples for wgn cards (13 cards)

Each `## <card id>` section holds one or more examples. A "Generic form" example is language-neutral pseudocode of the technique; the others are real changes, cut down to the lines that show the technique and distilled from the cited commits, not verbatim. Fetch one card's examples with:
awk '/^## wgn-NNN /{p=1;print;next} /^## /{p=0} p' wgn.md

## wgn-001 — Hash integer lattice points with a permutation polynomial instead of a lookup table

### Generic form
Before:
```text
table = shuffled(0..256)              # uploaded or cached
function hash2(x, y):
    a = table[x mod 256]              # dependent reads
    return table[(a + y) mod 256]
```
After:
```text
M = 289                               # 17 * 17
function shuffle(v):
    return ((34 * v + 10) * v) mod M
function hash2(x, y):
    return shuffle(shuffle(x mod M) + y mod M)
```

## wgn-002 — Search fewer neighbour cells and limit the jitter so errors become rare

### Generic form
Before:
```text
best = INFINITY
for dy in -1..=1:
    for dx in -1..=1:                  # 9 cells
        best = min(best, distance2(q, point(cell + [dx, dy])))
```
After:
```text
# the 4 cells around q; feature points stay near cell centres
base = floor(q - 0.5)
d = distance2_x4(q, points_x4(base, jitter = 0.8))
best = min_lane(d)
```

## wgn-003 — Return the analytic derivative with the value instead of sampling again

### Generic form
Before:
```text
v  = noise(x, y)
dx = (noise(x + EPS, y) - v) / EPS
dy = (noise(x, y + EPS) - v) / EPS
```
After:
```text
v = dx = dy = 0
for c in corners(x, y):                # hashed once
    t = max(R2 - dot(c.off, c.off), 0)
    w = dot(c.grad, c.off)
    v  += t^4 * w
    dx += t^4 * c.grad.x - 8 * t^3 * w * c.off.x
    dy += t^4 * c.grad.y - 8 * t^3 * w * c.off.y
```

## wgn-004 — Rank a few values by counting pairwise comparisons instead of sorting them

### Generic form
Before:
```text
# on a tie the later item counts as larger
order = indices_sorted_descending([x, y, z, w])
is_largest = [k == order[0] for k in 0..4]
in_top_two = [k == order[0] or k == order[1] for k in 0..4]
```
After:
```text
# on a tie the later item counts as larger
a = [x > y, x > z, x > w]               # 1 or 0 each
b = [y > z, y > w, z > w]
rank_x = a[0] + a[1] + a[2]
rank_y = (1-a[0]) + b[0] + b[1]
rank_z = (1-a[1]) + (1-b[0]) + b[2]
rank_w = (1-a[2]) + (1-b[1]) + (1-b[2])
is_largest = [clamp(r - 2, 0, 1) for r in ranks]
in_top_two = [clamp(r - 1, 0, 1) for r in ranks]
```

## wgn-005 — Get the opposite mask and the sign from values already computed

### Generic form
Before:
```text
greater = (a > b) ? 1 : 0
lesseq  = (a <= b) ? 1 : 0          # second comparison
sign_x  = (x < 0) ? -1 : 1
```
After:
```text
greater = (a > b) ? 1 : 0
lesseq  = 1 - greater
sign_x  = 2 * floor(x) + 1          # valid for -1 <= x < 1
```

## wgn-006 — Find the two smallest values with lane-wise min and max instead of a sort

### Generic form
Before:
```text
f1 = f2 = INFINITY
for d in distances:                    # 9 values
    if d < f1: f2 = f1; f1 = d
    else if d < f2: f2 = d
```
After:
```text
# r1, r2, r3 are vectors of 3 distances
lo = min(r1, r2); hi = max(r1, r2)
hi = min(hi, r3)                       # r3's largest are ruled out
a  = min(lo, hi); b = max(lo, hi)
swap_if_greater(a[0], a[1])
swap_if_greater(a[0], a[2])            # a[0] is the smallest
f1 = a[0]
f2 = min(a[1], a[2], b[0], b[1], b[2])
```

## wgn-007 — Replace modulo by a constant with a reciprocal multiply, a floor and a subtraction

### Generic form
Before:
```text
for i in 0..n:
    r[i] = x[i] mod 289.0
    g[i] = fraction(x[i] / 41.0)
```
After:
```text
INV_M = 1.0 / 289.0
INV_G = 1.0 / 41.0
for i in 0..n:
    r[i] = x[i] - floor(x[i] * INV_M) * 289.0
    g[i] = fraction(x[i] * INV_G)
```

## wgn-008 — Reduce the input range once at the entrance and drop the guards inside the hot helper

### Generic form
Before:
```text
function shuffle(v):
    v = v mod M                   # guard in every call
    return floor(((A*v + B) * v) mod M)
h = shuffle(shuffle(shuffle(z) + y) + x)
```
After:
```text
function shuffle(v):              # expects a small integer v
    return ((A*v + B) * v) mod M
x = x mod M; y = y mod M; z = z mod M
h = shuffle(shuffle(shuffle(z) + y) + x)
```

## wgn-009 — Compute directions from the hash by folding a grid onto a simple solid, not from a table

### Generic form
Before:
```text
angle = 2 * PI * (hash mod 41) / 41
gx = cos(angle)
gy = sin(angle)
# or: (gx, gy) = direction_table[hash mod 41]
```
After:
```text
x = 2 * fraction(hash * (1/41)) - 1     # point on a line
gy = abs(x) - 0.5                       # fold into a diamond
gx = x - floor(x + 0.5)
```

## wgn-010 — Use a first-order fit of the inverse square root when the length range is known

### Generic form
Before:
```text
for k in 0..4:
    len2 = dot(g[k], g[k])
    g[k] = g[k] / sqrt(len2)
```
After:
```text
C0 = 1.79284291400159
C1 = 0.85373472095314
len2 = [dot(g[0],g[0]), dot(g[1],g[1]), dot(g[2],g[2]), dot(g[3],g[3])]
scale = C0 - C1 * len2             # 4 lanes, no root, no division
for k in 0..4: g[k] = g[k] * scale[k]
```

## wgn-011 — Apply a scale factor to the scalar result instead of to every vector component

### Generic form
Before:
```text
for c in 0..corners:
    g[c] = g[c] * norm[c]              # 4 multiplications
    value[c] = dot(g[c], offset[c])
```
After:
```text
for c in 0..corners:
    value[c] = norm[c] * dot(g[c], offset[c])   # 1 multiplication
```

## wgn-012 — Write derived constants as literals when the compiler may not fold them

### Generic form
Before:
```text
C = 0.211324865405187
for each sample:
    offsets = [x, y, x, y] + [C, C, -1 + 2*C, -1 + 2*C]
    u = fraction(p / 41.0)
```
After:
```text
# (3-sqrt3)/6,  -1 + 2*C,  1/41
K = [0.211324865405187, -0.577350269189626, 0.024390243902439]
for each sample:
    offsets = [x, y, x, y] + [K[0], K[0], K[1], K[1]]
    u = fraction(p * K[2])
```

## wgn-013 — Evaluate all neighbours of a sample together, one neighbour per vector lane

### Generic form
Before:
```text
total = 0
for corner in corners:                  # 8 corners of a cube
    h = hash(hash(hash(cx) + cy) + cz)
    total += weight(corner) * contribution(h, corner)
```
After:
```text
hxy = hash4(hash4([x0,x1,x0,x1]) + [y0,y0,y1,y1])
low  = hash4(hxy + z0)                  # 4 corners of one layer
high = hash4(hxy + z1)                  # hxy reused
total = sum4(weight4(z0) * contribution4(low, z0))
      + sum4(weight4(z1) * contribution4(high, z1))
```
