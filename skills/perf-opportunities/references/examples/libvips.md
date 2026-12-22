# Before/after examples for libvips cards (36 cards)

Each `## <card id>` section holds one or more examples. A "Generic form" example is language-neutral pseudocode of the technique; the others are real changes, cut down to the lines that show the technique and distilled from the cited commits, not verbatim. Fetch one card's examples with:
awk '/^## libvips-NNN /{p=1;print;next} /^## /{p=0} p' libvips.md

## libvips-002 — Build all smaller levels while the base level streams past

### Generic form
Before:
```text
for level in 1..LEVELS {              // each level reads the whole base
    let k = 1 << level
    for y in 0..floor(height / k) {
        push(out[level], box_row(base, y * k, k))
    }
}
```
After:
```text
// sums instead of averages; divide by the box area at the end
fn add_row(level, row) {
    push(out[level], row)
    if level + 1 < LEVELS {
        if held[level] == none {
            held[level] = row
        } else {
            let half = add_pairs(held[level], row)   // 2x2 pixels to one
            held[level] = none
            add_row(level + 1, half)
        }
    }
}
for y in 0..height { add_row(0, base[y]) }
```

## libvips-004 — Compute which grid cells a tile touches instead of testing them all

### Generic form
Before:
```text
for i in 0..len(cells) {              // every cell for every tile
    let cx = (i % across) * cw, cy = floor(i / across) * ch
    if cx < x1 && cx + cw > x0 && cy < y1 && cy + ch > y0 {
        push(hit, i)
    }
}
```
After:
```text
// tile is x0..x1, y0..y1, not empty and inside the grid
for row in floor(y0 / ch)..ceil(y1 / ch) {
    for col in floor(x0 / cw)..ceil(x1 / cw) {
        let i = row * across + col
        if i < len(cells) {           // the last row may be short
            push(hit, i)
        }
    }
}
```

## libvips-005 — Track the rectangle of real content instead of testing pixels

### Generic form
Before:
```text
for t in tiles {
    if !is_background(render(t)) {
        write(t)
    }
}
```
After:
```text
// content is lo..hi; for the next level: floor(lo / 2)..ceil(hi / 2)
for t in tiles {
    if t.lo < content.hi && content.lo < t.hi {
        write(t)
    }
}
```

## libvips-006 — Slide a histogram along the row instead of sorting each window

### Generic form
Before:
```text
for x in 0..=(w - n) {
    let v = window_values(x)          // n * n values
    v.sort((a, b) => a - b)
    out[x] = v[rank]
}
```
After:
```text
let hist = histogram(window_values(0))   // 256 bins; needs w >= n
for x in 0..=(w - n) {
    if x > 0 {
        for y in 0..n {
            hist[img[y][x - 1]] -= 1
            hist[img[y][x + n - 1]] += 1
        }
    }
    let v = 0, seen = hist[0]
    while seen <= rank {
        v += 1
        seen += hist[v]
    }
    out[x] = v
}
```

## libvips-008 — Merge several close pairs after each full comparison

### Generic form
Before:
```text
loop {
    let p = closest_pair(items)
    if p == none || p.d > LIMIT {
        break
    }
    join(items, p)
}
```
After:
```text
// may group differently; every joined pair was within LIMIT when it was scanned
loop {
    let pairs = closest_pairs(items, BATCH, LIMIT)   // sorted by distance
    if len(pairs) == 0 {
        break
    }
    let used = new Set()
    for p in pairs {
        if !used.has(p.a) && !used.has(p.b) {
            join(items, p)
            used.add(p.a)
            used.add(p.b)
        }
    }
}
```

## libvips-010 — Flood fill by whole runs, not by single pixels

### Generic form
Before:
```text
let todo = [[sx, sy]]
while len(todo) > 0 {
    let [x, y] = todo.pop()
    if open(x, y) {
        fill(x, x, y)
        push(todo, [x - 1, y])
        push(todo, [x + 1, y])
        push(todo, [x, y - 1])
        push(todo, [x, y + 1])
    }
}
```
After:
```text
let todo = [[sx, sy]]
while len(todo) > 0 {
    let [x, y] = todo.pop()
    if open(x, y) {
        let [a, b] = open_run(x, y)   // widens both ways, a..=b
        fill(a, b, y)
        for ny in [y - 1, y + 1] {
            for s in run_starts(a, b, ny) {   // first pixel of each open stretch
                push(todo, [s, ny])
            }
        }
    }
}
```

## libvips-015 — Carry a finished analysis along with the data

### Generic form
Before:
```text
for f in frames {
    let table = analyse(f)            // for every frame
    write(f, table)
}
```
After:
```text
// another table by design; both must suit the frame
let shared = input_table              // none if the input has no table
for f in frames {
    let table = shared != none ? shared : analyse(f)
    write(f, table)
}
```

## libvips-016 — Look at the selector first and compute only the input it picks

### Generic form
Before:
```text
let a = prepare_a(area)
let b = prepare_b(area)
let m = prepare_mask(area)
let out = select(m, a, b)
```
After:
```text
let m = prepare_mask(area)
let out = none
if all_set(m) {
    out = prepare_a(area)
} else if none_set(m) {
    out = prepare_b(area)
} else {
    out = select(m, prepare_a(area), prepare_b(area))
}
```

## libvips-017 — Do not encode and store tiles that are blank

### Generic form
Before:
```text
for t in tiles {
    save(t.name, encode(t.pixels))
}
```
After:
```text
for t in tiles {
    let blank = true
    for v in t.pixels {
        if abs(v - background) > TOLERANCE {
            blank = false
            break
        }
    }
    if !blank {
        save(t.name, encode(t.pixels))
    }
}
```

## libvips-019 — Ask the stage before you for a block of lines, not for single lines

### Generic form
Before:
```text
// each request for h lines makes the source compute h + MARGIN lines
for y in 0..height {
    add_line(prepare(y, 1), 0)
}
```
After:
```text
for y in 0..height step CHUNK {
    let h = min(CHUNK, height - y)
    let block = prepare(y, h)
    for k in 0..h {
        add_line(block, k)
    }
}
```

## libvips-020 — Compute everything in one run and cut it into pages as it arrives

### Generic form
Before:
```text
for p in 0..pages {
    run(p * page_h, (p + 1) * page_h, add_lines)   // sets everything up again
    end_page()
}
```
After:
```text
let y = 0
fn on_block(lines) {
    for line in lines {
        add_line(line)
        y += 1
        if y % page_h == 0 {
            end_page()
        }
    }
}
run(0, pages * page_h, on_block)
```

## libvips-022 — Answer a request from any cached area that encloses it

### Generic form
Before:
```text
let e = cache.find(e => e.lo == lo && e.hi == hi)
if e == none {
    e = compute(lo, hi)
    push(cache, e)
}
let out = e.data.slice(lo - e.lo, hi - e.lo)
```
After:
```text
let e = cache.find(e => e.lo <= lo && e.hi >= hi)   // any enclosing range
if e == none {
    e = compute(lo, hi)
    push(cache, e)
}
let out = e.data.slice(lo - e.lo, hi - e.lo)
```

## libvips-023 — Skip forward by reading small chunks into the cache

### Generic form
Before:
```text
if top > pos {
    read_lines(pos, top - pos)        // one buffer as large as the gap
    pos = top
}
```
After:
```text
while pos < top {
    let h = min(CHUNK, top - pos)
    read_lines(pos, h)                // goes through the line cache
    pos += h
}
```

## libvips-028 — On a cache hit, refresh the entries the result depends on as well

### Generic form
Before:
```text
fn touch(e) {
    e.time = clock                    // only the entry that was hit
}
```
After:
```text
fn touch(e) {
    if e.time != clock {              // stops at entries reached twice
        e.time = clock
        for i in e.inputs {
            touch(i)
        }
    }
}
```

## libvips-033 — Read an expensive function from a table and interpolate

### Generic form
Before:
```text
let y = f(x)                          // cube root, exponential, ...
```
After:
```text
let table = []                        // once
for i in 0..=N {
    push(table, f(i / N))
}
// x is 0..=1; close to f(x) where f bends little
let p = x * N
let i = min(floor(p), N - 1)
let y = table[i] + (p - i) * (table[i + 1] - table[i])
```

## libvips-034 — Use the exponent and top bits of a float as the table index

### Generic form
Before:
```text
let y = f(x)                          // for example x to the power 0.45
```
After:
```text
// once: seg[k] = [start, rise, bow] for each segment from x0 to x1
//   rise = f(x1) - f(x0), bow = f((x0 + x1) / 2) - (f(x0) + f(x1)) / 2
// x is a normal float in LOW..HIGH, both powers of two
let u = float_bits(x)
let k = (u >> 17) - (float_bits(LOW) >> 17)       // 64 segments per power of two
let t = (u & 0x1ffff) / 131072                    // position inside, 0..1
let [start, rise, bow] = seg[k]
let y = start + t * (rise + 4 * bow * (1 - t))
```

## libvips-036 — Look up an angle from a few top bits of both coordinates

### Generic form
Before:
```text
let angle = angle_of(gx, gy)          // arc tangent of two values
```
After:
```text
// table, once: entry (a, b) = angle_of(a * 16 - 128, b * 16 - 128) for a, b in 0..16
// gx and gy are -128..=127 and get rounded down to a multiple of 16
let a = (gx + 128) >> 4
let b = (gy + 128) >> 4
let angle = table[a * 16 + b]
```

## libvips-039 — Test for opaque and empty pixels before undoing premultiplication

### Generic form
Before:
```text
for i in 0..n {
    if a[i] != 0 {
        out[i] = floor(255 * p[i] / a[i])
    } else {
        out[i] = background
    }
}
```
After:
```text
for i in 0..n {
    if a[i] == 255 {
        out[i] = p[i]
    } else if a[i] == 0 {
        out[i] = background
    } else {
        out[i] = floor(255 * p[i] / a[i])
    }
}
```

## libvips-043 — Choose the shape of a work unit by how the operation reads

### Generic form
Before:
```text
let shape = {w: 128, h: 128}          // the same for every pipeline
```
After:
```text
let need = 0                          // 0 thin strip, 1 tall strip, 2 square
for op in ops {
    need = max(need, op.need)
}
let shape = {w: width, h: 1}
if need == 1 {
    shape = {w: width, h: 16}
} else if need == 2 {
    shape = {w: 128, h: 128}
}
```

## libvips-049 — Get the four bilinear weights from one product

### Generic form
Before:
```text
// x and y are 0..=ONE in fixed point
let w11 = x * y
let w10 = x * (ONE - y)
let w01 = (ONE - x) * y
let w00 = (ONE - x) * (ONE - y)
```
After:
```text
let w11 = x * y
let w10 = x * ONE - w11               // ONE is a power of two, so this is a shift
let w01 = y * ONE - w11
let w00 = ONE * ONE - x * ONE - w01
```

## libvips-050 — Multiply 8-bit colour by alpha with integers only

### Generic form
Before:
```text
for i in 0..len(p) {
    out[i] = round(p[i] * a[i] / 255)
}
```
After:
```text
for i in 0..len(p) {                  // p and a are 0..=255
    let t = p[i] * a[i] + 128
    out[i] = (t + (t >> 8)) >> 8
}
```

## libvips-051 — Use the sum of absolute values where only a rough magnitude is needed

### Generic form
Before:
```text
for i in 0..len(gx) {
    out[i] = sqrt(gx[i] * gx[i] + gy[i] * gy[i])
}
```
After:
```text
// larger by design: 1 to 1.4142 times the true length
for i in 0..len(gx) {
    out[i] = abs(gx[i]) + abs(gy[i])
}
```

## libvips-059 — Put the loop over filter taps outside and a block of pixels inside

### Generic form
Before:
```text
for x in 0..w {
    let s = 0
    for t in 0..taps {
        s += c[t] * rows[t][x]
    }
    out[x] = s
}
```
After:
```text
for x0 in 0..w step BLOCK {
    let n = min(BLOCK, w - x0)
    let s = new_array(BLOCK, 0)
    for t in 0..taps {
        for k in 0..n {
            s[k] += c[t] * rows[t][x0 + k]
        }
    }
    for k in 0..n {
        out[x0 + k] = s[k]
    }
}
```

## libvips-060 — Use narrow integer weights only if a test shows they are accurate enough

### Generic form
Before:
```text
let s = 0.0
for i in 0..len(k) {
    s += k[i] * v[i]
}
let out = clamp(round(s), 0, 255)
```
After:
```text
// may differ from the exact path, by at most two steps for each weight
let q = k.map(c => round(c * 64))
let flat = 0, exact = 0
for i in 0..len(k) {
    flat += q[i] * 128
    exact += k[i] * 128
}
let out = 0
if abs(flat / 64 - exact) <= 2 {
    out = narrow_filter(q, v)         // small integers, many lanes
} else { out = wide_filter(k, v) }
```

## libvips-061 — Turn the loop over channels into one flat loop when all constants are equal

### Generic form
Before:
```text
for x in 0..w {
    for b in 0..bands {
        q[x * bands + b] = p[x * bands + b] * scale[b] + offset[b]
    }
}
```
After:
```text
if all_equal(scale) && all_equal(offset) {
    let s = scale[0], o = offset[0]
    for i in 0..w * bands {
        q[i] = p[i] * s + o
    }
} else {
    for x in 0..w {
        for b in 0..bands {
            q[x * bands + b] = p[x * bands + b] * scale[b] + offset[b]
        }
    }
}
```

## libvips-064 — Keep a short list for each class next to the large common table

### Generic form
Before:
```text
for p in all_properties {
    if belongs_to(cls, p) {           // a lookup by name
        visit(p)
    }
}
```
After:
```text
// when cls is set up: cls.own = copy of parent.own, then add new properties
for p in cls.own {
    visit(p)
}
```

## libvips-067 — Close each input as soon as the scan has passed it

### Generic form
Before:
```text
for y in 0..height step TILE {
    render_row(y)
}
for i in 0..n {
    close(inputs[i])
}
```
After:
```text
for y in 0..height step TILE {
    render_row(y)
    for i in 0..n {
        if !closed[i] && y > inputs[i].bottom + MARGIN {
            closed[i] = true
            close(inputs[i])
        }
    }
}
for i in 0..n {
    if !closed[i] { close(inputs[i]) }
}
```

## libvips-071 — Use the ready pieces, compute one missing piece, then look again

### Generic form
Before:
```text
for t in wants {                      // in fixed order
    lock(m)
    get_or_wait(t)                    // may sleep while other pieces are free
    unlock(m)
    use(t)
}
```
After:
```text
lock(m)
while len(wants) > 0 {
    wants = use_ready(wants)          // copies finished pieces, returns the rest
    let t = first_missing(wants)
    if t != none {
        claim(t)
        unlock(m)
        render(t)
        lock(m)
        publish(t)
    } else if len(wants) > 0 {
        wait(ready, m)                // others compute all that is left
    }
}
unlock(m)
```

## libvips-073 — Grow and shrink a pool by how many workers are blocked

### Generic form
Before:
```text
fn adjust(workers, waiting) {
    return CORES                      // the same for every pipeline
}
```
After:
```text
// called by the coordinating thread from time to time
fn adjust(workers, waiting) {
    if waiting > 3 && workers > 1 {
        return workers - 1            // ask one worker to leave
    }
    if waiting < 2 && workers < CORES {
        return workers + 1
    }
    return workers
}
```

## libvips-075 — Run small low-priority jobs beside the main queue, not in it

### Generic form
Before:
```text
for j in jobs {
    push(queue, j)                    // one job is active at a time
}
```
After:
```text
for j in jobs {
    if j.priority < 0 {
        start_thread(render_alone, j) // one tile, so one thread is enough
    } else {
        push(queue, j)
    }
}
```

## libvips-076 — Do not let fast workers run more than one row ahead

### Generic form
Before:
```text
parallel for w in 0..WORKERS {
    loop {
        let t = atomic_add(next, 0, 1)
        if t >= n {
            break
        }
        work(t)
    }
}
```
After:
```text
parallel for w in 0..WORKERS {
    loop {
        lock(m)
        let t = atomic_add(next, 0, 1)
        let row = floor(t / COLUMNS)
        wait_until(t >= n || row < 2 || left[row - 2] == 0)
        unlock(m)
        if t >= n {
            break
        }
        work(t)
        atomic_add(left, row, -1)     // tiles of this row not yet done
    }
}
```

## libvips-077 — Ask for the largest of several overlapping areas first

### Generic form
Before:
```text
for i in 0..len(inputs) {
    out[i] = prepare(inputs[i].margin)
}
```
After:
```text
let order = sort_down_by_margin(inputs)   // once, when the pipeline is built
for i in order {
    out[i] = prepare(inputs[i].margin)    // later requests lie inside the first
}
```

## libvips-079 — Map a file window with a wide margin around the request

### Generic form
Before:
```text
if at < lo || at + n > hi {
    unmap(lo, hi)
    lo = round_down(at, PAGE)
    hi = min(file_size, at + n)
    map(lo, hi)
}
```
After:
```text
if at < lo || at + n > hi {
    unmap(lo, hi)
    lo = round_down(max(0, at - MARGIN), PAGE)
    hi = min(file_size, at + n + MARGIN)   // MARGIN depends on the address width
    map(lo, hi)
}
```

## libvips-084 — Approximate a large filter by a few boxes with running sums

### Generic form
Before:
```text
for x in 0..=(len(a) - n) {
    let s = 0
    for i in 0..n {
        s += k[i] * a[x + i]
    }
    out[x] = s
}
```
After:
```text
// boxes {lo, hi, f} approximate k; equal only if they add up to k exactly
let sums = boxes.map(b => sum_of(a, b.lo, b.hi))   // needs len(a) >= n
for x in 0..=(len(a) - n) {
    let s = 0
    for j in 0..len(boxes) {
        let b = boxes[j]
        if x > 0 {
            sums[j] += a[x + b.hi - 1] - a[x + b.lo - 1]
        }
        s += b.f * sums[j]
    }
    out[x] = s
}
```

## libvips-086 — Shrink by a whole factor with boxes, then finish with the good filter

### Generic form
Before:
```text
for x in 0..ow {
    out[x] = kernel_at(a, (x + 0.5) * f - 0.5, f)     // support grows with f
}
```
After:
```text
// differs slightly by design; a larger GAP comes closer to the kernel alone
let k = max(1, floor(f / GAP))
let b = []
for i in 0..floor(len(a) / k) {       // len(a) is a multiple of k here
    let s = 0
    for j in 0..k {
        s += a[i * k + j]
    }
    push(b, s / k)
}
for x in 0..ow {
    out[x] = kernel_at(b, (x + 0.5) * f / k - 0.5, f / k)
}
```

## libvips-089 — Count only the fast cores when choosing the default thread number

### Generic form
Before:
```text
let workers = logical_cores()
```
After:
```text
let fast = fast_cores()               // 0 when the system cannot tell
let workers = fast > 0 ? fast : logical_cores()
```
