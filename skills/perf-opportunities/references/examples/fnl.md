# Before/after examples for fnl cards (9 cards)

Each `## <card id>` section holds one or more examples. A "Generic form" example is language-neutral pseudocode of the technique; the others are real changes, cut down to the lines that show the technique and distilled from the cited commits, not verbatim. Fetch one card's examples with:
awk '/^## fnl-NNN /{p=1;print;next} /^## /{p=0} p' fnl.md

## fnl-001 — Replace chained random-table reads by one multiply-and-mix hash

### Generic form
Before:
```text
# table: 512 shuffled bytes built per seed
h = table[(x & 255) + table[(y & 255) + table[(z & 255)]]]
value = value_table[h]
```
After:
```text
h = seed ^ (x * PX) ^ (y * PY) ^ (z * PZ)
value = (h * h * h * K) / 2^31          # wrapping multiplications
```

## fnl-004 — Apply linear coordinate transforms once, before the loop that rescales the input

### Generic form
Before:
```text
for o in 0..octaves:
    q = skew(p)                     # same linear map each time
    total += amp * lattice_noise(q)
    p = p * lacunarity
    amp *= gain
```
After:
```text
q = skew(p)                         # once
for o in 0..octaves:
    total += amp * lattice_noise(q)
    q = q * lacunarity
    amp *= gain
```

## fnl-005 — Branch once on the region and evaluate only the neighbours that region needs

### Generic form
Before:
```text
i = to_mask(y0 > x0)                  # 0 or all ones
dx = offset_x(i); dy = offset_y(i)    # generic arithmetic
x1 = x0 - dx + G; y1 = y0 - dy + G
b = R - x1*x1 - y1*y1
if b > 0: total += b^4 * grad(cell + select(i), x1, y1)
```
After:
```text
if y0 > x0:
    x1 = x0 + G;       y1 = y0 + (G - 1)
    b = R - x1*x1 - y1*y1
    if b > 0: total += b^4 * grad(cell + [0, 1], x1, y1)
else:
    x1 = x0 + (G - 1); y1 = y0 + G
    b = R - x1*x1 - y1*y1
    if b > 0: total += b^4 * grad(cell + [1, 0], x1, y1)
```

## fnl-010 — Turn a sign test into a +1/-1 factor and a mask with integer conversion

### Generic form
Before:
```text
if fx >= 0: dir = -1; ax = fx
else:       dir = 1;  ax = -fx
if dir < 0: base = base + PRIME
```
After:
```text
dir  = trunc_to_int(-1.0 - fx) | 1      # fx in [-0.5, 0.5]
ax   = dir * -fx                        # |fx|
base = base + ((dir >> 1) & PRIME)      # adds PRIME if dir < 0
```

## fnl-011 — Multiply the grid index by the hash constant once, then step by adding the constant

### Generic form
Before:
```text
for xi in x0-1 ..= x0+1:
    for yi in y0-1 ..= y0+1:
        h = mix(seed ^ (xi * PX) ^ (yi * PY))
        visit(xi, yi, h)
```
After:
```text
xp = (x0 - 1) * PX
yp_first = (y0 - 1) * PY
for xi in x0-1 ..= x0+1:
    yp = yp_first
    for yi in y0-1 ..= y0+1:
        h = mix(seed ^ xp ^ yp)
        visit(xi, yi, h)
        yp += PY
    xp += PX
```

## fnl-012 — Slice several independent choices out of one hash

### Generic form
Before:
```text
i1 = hash(seed,     x, y) & 127
i2 = hash(seed + 1, x, y) & 255
```
After:
```text
h  = hash(seed, x, y)
i1 = h & 127                       # bits 0..6
i2 = (h >> 7) & 255                # bits 7..14
```

## fnl-013 — Compute the next point's falloff from the previous one with a linear correction

### Generic form
Before:
```text
a = R - x0*x0 - y0*y0 - z0*z0
step = x0 >= 0 ? -1 : 1               # towards the neighbour
x1 = x0 + step
b = R - x1*x1 - y0*y0 - z0*z0
if b > 0: total += b^4 * grad(cell - step, x1, y0, z0)
```
After:
```text
a = R - x0*x0 - y0*y0 - z0*z0
step = x0 >= 0 ? -1 : 1               # never 0
ax0 = |x0|                            # b = a + 2*ax0 - 1
b = a + ax0 + ax0
if b > 1:
    b -= 1
    total += b^4 * grad(cell - step, x0 + step, y0, z0)
```

## fnl-014 — Mark tiny hot helpers for inlining and heavy bodies for full optimisation

### Generic form
Before:
```text
function lerp(a, b, t): return a + t * (b - a)
function cellular(p): ...long numeric body...
```
After:
```text
@always_inline
function lerp(a, b, t): return a + t * (b - a)
@fully_optimise
function cellular(p): ...long numeric body...
```

## fnl-015 — Store small vector tables as flat number arrays indexed by a masked hash

### Generic form
Before:
```text
rows = [Vec3(..), Vec3(..), ...]        # 16 records
v = rows[(hash >> 2) & 15]
d = v.x * dx + v.y * dy + v.z * dz
```
After:
```text
flat = [x0, y0, z0, 0,  x1, y1, z1, 0, ...]     # 16 rows of 4
o = hash & (15 << 2)                    # row number * 4
d = flat[o] * dx + flat[o | 1] * dy + flat[o | 2] * dz
```
