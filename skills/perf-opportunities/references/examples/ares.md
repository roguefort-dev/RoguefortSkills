# Before/after examples for ares cards (12 cards)

Each `## <card id>` section holds one or more examples. A "Generic form" example is language-neutral pseudocode of the technique; the others are real changes, cut down to the lines that show the technique and distilled from the cited commits, not verbatim. Fetch one card's examples with:
awk '/^## ares-NNN /{p=1;print;next} /^## /{p=0} p' ares.md

## ares-018 — Store comparison operands in the form the hot test needs

### Generic form
Before:
```text
contains(c, p):
  return p >= c.start and p < c.start + c.count * c.item_size
```
After:
```text
grow(c, n):
  c.count += n
  c.byte_limit = c.count * c.item_size    # updated with the count

contains(c, p):
  return unsigned(p - c.start) < c.byte_limit
```

## ares-021 — Remove type-erased callbacks from hot paths

### Generic form
Before:
```text
class Register { value, on_write: optional callable }
write(r, v):
    if r.on_write exists: v = r.on_write(v)  // tested and called through a pointer
    r.value = v
```
After:
```text
// only one register has a special case, so test for it directly
write(index, v):
    if index == SPECIAL: v = adjust(v)
    value[index] = v
```

## ares-048 — Key a compilation cache by content hash so swapped-in code is reused

### Generic form
Before:
```text
on overwrite of the code region:
    drop all compiled code
on run:
    if compiled is missing: compiled = translate(region)
    run(compiled)
```
After:
```text
store = map from hash to compiled code      // survives overwrites
on run:
    h = hash(region bytes)
    if h not in store: store[h] = translate(region)
    run(store[h])
// pays when translation costs much more than the hash and the same programs return
```

## ares-051 — Two-level lookup: a direct-mapped fast path backed by a content-hashed store, with dirty bits

### Generic form
Before:
```text
on run:
    h = hash(region bytes)                  // hashed on every run
    if h not in store: store[h] = translate(region)
    run(store[h])
```
After:
```text
on write to the region:
    dirty = dirty | bits of the chunks written
on run at entry e:
    if dirty != 0:
        for each front[k]: if chunks(front[k]) and dirty: front[k] = none
        dirty = 0
    if front[e] is none:
        h = hash(the bytes this block covers, and e)
        if h not in store: store[h] = translate(block at e)
        front[e] = store[h]
    run(front[e])
```

## ares-083 — Move the loop inside the callee

### Generic form
Before:
```text
function kernel(d, base, m):
    for j in 0..m:
        t = d[base + m + j] * tw[j]
        if inverse: t = -t
        d[base + m + j] = d[base + j] - t
        d[base + j] = d[base + j] + t
for g in 0..groups:
    kernel(d, g * 2 * m, m)
```
After:
```text
function kernel(d, groups, m):
    s = 1
    if inverse: s = -1                # decided once
    for g in 0..groups:
        base = g * 2 * m
        for j in 0..m:
            t = d[base + m + j] * tw[j] * s
            d[base + m + j] = d[base + j] - t
            d[base + j] = d[base + j] + t
kernel(d, groups, m)
```

## ares-096 — Compute small calendar facts arithmetically

### Generic form
Before:
```text
function f(year, month):             // days in the month, 1 to 12
    days = [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]    // built on every call
    if leap(year): days[1] = 29
    return days[month - 1]
```
After:
```text
function f(year, month):
    if month == 2: return 29 if leap(year) else 28
    return 30 + ((month + (month >> 3)) & 1)
// 31 for odd months up to July and for even months from August on
// 1.4-2.3x, 2.2-5.8x where the compiler vectorises the loop over dates
// a constant table that is not rebuilt gains about the same (1.3-3.4x)
```

## ares-108 — Raise the ISA baseline and check it before startup

### Generic form
Before:
```text
compile -O3 alloc.c
# atomic_or -> loop: load exclusive, or, store exclusive, retry
```
After:
```text
if target == arm64 and not user_disabled:
  flags += -march=armv8.1-a        # single-instruction atomics
if target == x64 and user_enabled:
  flags += -march=haswell -mavx2   # fast bit scans, vector compare
compile -O3 flags alloc.c
```

## ares-109 — Unity builds for whole-module optimization

### Generic form
Before:
```text
library(name, sources = [alloc.c, free.c, page.c, arena.c, ...])
```
After:
```text
# all.c:  #include "alloc.c"  #include "free.c"  #include "page.c" ...
if release: library(name, sources = [all.c])
else:       library(name, sources = [alloc.c, free.c, page.c, ...])
```

## ares-138 — Overlap work and wait only when its result is consumed

### Generic form
Before:
```text
cull_objects()
cull_lights()
render_shadows()
cells = assign_lights_to_cells()
render_colors(cells)
```
After:
```text
lights = start(cull_lights)
cull_objects()
wait(lights)
cells = start(assign_lights_to_cells)
render_shadows()
render_colors(wait(cells))
```

## ares-140 — Precompute resampling weights once

### Generic form
Before:
```text
for channel in 0..3:
    for x in 0..out_width:
        a = x * ratio;  b = min(a + ratio, in_width)
        sum = 0;  total = 0
        for i in floor(a) .. ceil(b):
            w = overlap of [i, i+1) with [a, b)
            sum += in[i][channel] * w;  total += w
        out[x][channel] = sum / total
```
After:
```text
// once per pair of widths
for x in 0..out_width: col[x] = { first, weights[], total }
// every line
for x in 0..out_width:
    sum = [0, 0, 0]
    for j in 0..length(col[x].weights):
        for c in 0..3: sum[c] += in[col[x].first + j][c] * col[x].weights[j]
    for c in 0..3: out[x][c] = sum[c] / col[x].total
```

## ares-141 — Use fixed-point instead of float for normalized blending

### Generic form
Before:
```text
for each pixel:
    w = alpha / 255.0
    for each channel:
        out = to_byte((a/255.0 * w + b/255.0 * (1 - w)) * 255 + 0.5)
```
After:
```text
expand(v) = (v << 8) or v                      // 0..255 -> 0..65535
mul(x, y) = (64-bit x * y) >> 16
for each pixel:
    w = expand(alpha);  u = 65535 - w
    for each channel:
        s = mul(expand(a), w) + mul(expand(b), u)
        out = min(s + 128, 65535) >> 8
// differs from the float result by at most 1
```

## ares-152 — Fixed-capacity binary heap with wraparound-safe compares

### Generic form
Before:
```text
function insert(events, t):          // t: 32-bit clock value that wraps
    events.append(t)
function pop(events):
    k = 0
    for i in 1..length(events):        // scan all for the earliest
        if before(events[i], events[k]): k = i
    return events.pop(k)
```
After:
```text
function insert(h, t):                 // h.at: fixed array with room for t
    i = h.n;  h.n += 1
    while i > 0 and before(t, h.at[(i-1) div 2]):
        h.at[i] = h.at[(i-1) div 2];  i = (i-1) div 2
    h.at[i] = t
function pop(h):                       // h.n >= 1
    top = h.at[0];  h.n -= 1;  t = h.at[h.n];  i = 0
    while 2*i+1 < h.n:
        c = 2*i+1
        if c+1 < h.n and before(h.at[c+1], h.at[c]): c += 1
        if not before(h.at[c], t): break
        h.at[i] = h.at[c];  i = c
    h.at[i] = t
    return top      // before(a, b) = 0 < (b - a) mod 2^32 < 2^31; the scan won at 8 events (0.87x), heap 3x at 64
```
