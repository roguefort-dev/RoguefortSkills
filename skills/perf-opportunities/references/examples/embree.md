# Before/after examples for embree cards (40 cards)

Each `## <card id>` section holds one or more examples. A "Generic form" example is language-neutral pseudocode of the technique; the others are real changes, cut down to the lines that show the technique and distilled from the cited commits, not verbatim. Fetch one card's examples with:
awk '/^## embree-NNN /{p=1;print;next} /^## /{p=0} p' embree.md

## embree-003 — Test the bounding interval of a whole group before testing its members

### Generic form
Before:
```text
// q = [lo, hi]; finds which queries touch which box
for b in 0..len(boxes) {
    for i in 0..len(qs) {
        if qs[i][0] <= boxes[b][1] && qs[i][1] >= boxes[b][0] {
            push(out, [b, i])
        }
    }
}
```
After:
```text
let glo = INFINITY, ghi = -INFINITY
for q in qs {
    glo = min(glo, q[0])
    ghi = max(ghi, q[1])
}
for b in 0..len(boxes) {
    if glo <= boxes[b][1] && ghi >= boxes[b][0] {
        for i in 0..len(qs) {
            if qs[i][0] <= boxes[b][1] && qs[i][1] >= boxes[b][0] {
                push(out, [b, i])
            }
        }
    }
}
```

## embree-004 — Remove candidates that a new best result has already beaten

### Generic form
Before:
```text
// mask: candidates with low[i] <= best at the start; exact(i) >= low[i]
while mask != 0 {
    let i = ctz(mask)
    mask = mask & (mask - 1)
    best = min(best, exact(i))
}
```
After:
```text
while mask != 0 {
    let i = ctz(mask)
    mask = mask & (mask - 1)
    let v = exact(i)
    if v < best {
        best = v
        for k in 0..WIDTH {           // one vector comparison
            if low[k] > best {
                mask = mask & ~(1 << k)
            }
        }
    }
}
```

## embree-005 — When comparing two trees, open the larger of the two nodes

### Generic form
Before:
```text
fn collide(a, b) {
    if overlap(a, b) {
        if a.leaf && b.leaf {
            push(out, [a.id, b.id])
        } else if !a.leaf {           // always the first tree
            for c in a.children {
                collide(c, b)
            }
        } else {
            for c in b.children {
                collide(a, c)
            }
        }
    }
}
```
After:
```text
fn collide(a, b) {
    if overlap(a, b) {
        if a.leaf && b.leaf {
            push(out, [a.id, b.id])
        } else if b.leaf || (!a.leaf && extent(a) >= extent(b)) {
            for c in a.children {
                collide(c, b)
            }
        } else {
            for c in b.children {
                collide(a, c)
            }
        }
    }
}
```

## embree-006 — Keep the stack of a halving search in one integer

### Generic form
Before:
```text
// visits the pieces from left to right; MAX levels at most, MAX <= 30
fn visit(pos, depth) {
    if keep(pos, depth) {
        if depth == MAX {
            push(out, pos)
        } else {
            visit(pos, depth + 1)
            visit(pos + (1 << (MAX - depth - 1)), depth + 1)
        }
    }
}
visit(0, 0)
```
After:
```text
let pos = 0, depth = 0                // pos counts pieces of the smallest size
while pos < (1 << MAX) {
    let ok = keep(pos, depth)
    if ok && depth < MAX {
        depth += 1                    // go on with the left half
    } else {
        if ok {
            push(out, pos)
        }
        pos += 1 << (MAX - depth)     // step over this piece
        depth = MAX - ctz(pos)        // the level of the next open piece
    }
}
```

## embree-007 — Reject with a cheap enclosing shape before the exact solver

### Generic form
Before:
```text
let best = limit
for s in shapes {
    best = min(best, exact_distance(s, p))
}
```
After:
```text
let best = limit
for s in shapes {
    // the shape lies inside this circle, so nothing in it can be nearer
    let bound = distance(s.center, p) - s.radius
    if bound < best {
        best = min(best, exact_distance(s, p))
    }
}
```

## embree-009 — When filling a wide node, always split the largest child next

### Generic form
Before:
```text
let parts = [all]
while len(parts) < WIDTH {
    let i = first_splittable(parts)   // simply the next one in line
    if i < 0 {
        break
    }
    let [l, r] = split(parts[i])
    parts.splice(i, 1)
    push(parts, l)
    push(parts, r)
}
```
After:
```text
// a different tree by design; both cover the same items
let parts = [all]
while len(parts) < WIDTH {
    let i = -1
    for k in 0..len(parts) {
        if can_split(parts[k]) && (i < 0 || extent(parts[k]) > extent(parts[i])) {
            i = k
        }
    }
    if i < 0 {
        break
    }
    let [l, r] = split(parts[i])
    parts.splice(i, 1, l, r)
}
```

## embree-010 — Try the expensive method only when the cheap one leaves something to gain

### Generic form
Before:
```text
let a = cheap_split(items)
let b = costly_split(items)           // always
let pick = a.cost <= b.cost ? a : b
```
After:
```text
// may keep a slightly worse split by design, but never one above good_enough
// unless the costly method was tried
let a = cheap_split(items), pick = a
if a.cost > good_enough {
    let b = costly_split(items)
    if b.cost < a.cost {
        pick = b
    }
}
```

## embree-012 — Move the items that cannot qualify aside before sorting

### Generic form
Before:
```text
sort_descending(items)
for x in items {
    if x < cutoff {
        break
    }
    push(out, x)
}
```
After:
```text
let kept = []
for x in items {
    if x >= cutoff {
        push(kept, x)
    }
}
sort_descending(kept)
for x in kept {
    push(out, x)
}
```

## embree-013 — Write the output as if nothing were filtered, and redo it only if something was

### Generic form
Before:
```text
let offsets = prefix_sum_of_valid(src)       // the first pass, always
parallel for i in 0..len(src) {
    if valid(src[i]) {
        dst[offsets[i]] = convert(src[i])
    }
}
```
After:
```text
let ok = new_array(len(src), 0)
parallel for i in 0..len(src) {
    if valid(src[i]) {
        dst[i] = convert(src[i])
        ok[i] = 1
    }
}
let count = total(ok)
if count < len(src) {                 // rare: repeat with exact places
    let offsets = prefix_sum_of_valid(src)
    dst = compact(src, offsets, count)
}
```

## embree-014 — Split a sorted run of codes at the highest differing bit

### Generic form
Before:
```text
// codes is sorted; finds the first index in lo..hi where the top bit differs
let cut = hi, bit = 31
while bit >= 0 && cut == hi {
    for i in reverse lo..hi {
        if ((codes[i] >>> bit) & 1) != ((codes[lo] >>> bit) & 1) {
            cut = i
        }
    }
    bit -= 1
}
```
After:
```text
let cut = hi
let diff = codes[lo] ^ codes[hi - 1]  // the run lo..hi is not empty
if diff != 0 {
    let bit = 31 - clz(diff), a = lo, b = hi - 1
    while b - a > 1 {                 // bit is 0 at a and 1 at b
        let m = (a + b) >>> 1
        if ((codes[m] >>> bit) & 1) != 0 {
            b = m
        } else {
            a = m
        }
    }
    cut = b
}
```

## embree-015 — Recompute short codes inside a crowded cell

### Generic form
Before:
```text
// one global grid; a crowded cell is cut without looking at the positions
fn build(run) {
    if len(run) <= LEAF {
        push(leaves, run)
    } else {
        for part in split_by_code(run) {     // equal codes: cut in the middle
            build(part)
        }
    }
}
```
After:
```text
// different groups by design, but the same items
fn build(run) {
    if len(run) <= LEAF {
        push(leaves, run)
    } else {
        if same_code(run) {
            let box = bounds_of(run)
            assign_codes(run, box)     // the full grid for this small box
            sort_by_code(run)
        }
        for part in split_by_code(run) {
            build(part)
        }
    }
}
```

## embree-016 — Let each child return its summary and merge at the parent

### Generic form
Before:
```text
fn build(lo, hi) {
    let node = {sum: 0, kids: []}
    for i in lo..hi {                 // each level reads all items again
        node.sum += value(i)
    }
    if hi - lo > LEAF {
        let mid = (lo + hi) >> 1
        node.kids = [build(lo, mid), build(mid, hi)]
    }
    return node
}
```
After:
```text
fn build(lo, hi) {
    let node = {sum: 0, kids: []}
    if hi - lo > LEAF {
        let mid = (lo + hi) >> 1
        node.kids = [build(lo, mid), build(mid, hi)]
        node.sum = node.kids[0].sum + node.kids[1].sum
    } else {
        for i in lo..hi {
            node.sum += value(i)
        }
    }
    return node
}
```

## embree-017 — Put very small parts straight into the top level

### Generic form
Before:
```text
for p in parts {
    push(tops, {tree: build(p.items), count: len(p.items)})
}
```
After:
```text
for p in parts {
    if len(p.items) <= SMALL {
        for x in p.items {
            push(tops, {item: x})     // no own tree, no own allocation
        }
    } else {
        push(tops, {tree: build(p.items), count: len(p.items)})
    }
}
```

## embree-018 — Break up only those entries that are large compared with the whole

### Generic form
Before:
```text
let i = 0
while i < len(list) && len(list) + FANOUT <= room {
    if has_children(list[i]) {
        replace_by_children(list, i)  // opens whatever comes first
    } else {
        i += 1
    }
}
```
After:
```text
// a different list by design; both cover the same leaves
let whole = extent_of_all(list), i = 0
while i < len(list) && len(list) + FANOUT <= room {
    if has_children(list[i]) && extent(list[i]) > 0.1 * whole {
        replace_by_children(list, i)
    } else {
        i += 1
    }
}
```

## embree-019 — Find neighbours by a combined key of the two ends

### Generic form
Before:
```text
for i in 0..len(edges) {
    for j in i + 1..len(edges) {
        let [a, b] = edges[i], [c, d] = edges[j]
        if (a == c && b == d) || (a == d && b == c) {
            push(out, [i, j])
        }
    }
}
```
After:
```text
// ids are below N, and N * N fits in the integer type
let seen = new_map()
for j in 0..len(edges) {
    let [a, b] = edges[j]
    let key = min(a, b) * N + max(a, b)
    for i in get_or(seen, key, []) {
        push(out, [i, j])
    }
    append_to(seen, key, j)
}
```

## embree-020 — Make tree nodes as wide as the vector unit

### Generic form
Before:
```text
// sorted keys; how many of them are below x?
let lo = 0, hi = len(keys)
while lo < hi {
    let m = (lo + hi) >> 1
    if keys[m] < x {
        lo = m + 1
    } else {
        hi = m
    }
}
let rank = lo
```
After:
```text
let lo = 0, size = SPAN               // a power of WIDTH, larger than len(keys)
while size > 1 {
    size = size / WIDTH
    let c = 0
    for k in 1..WIDTH {               // one vector comparison
        c += key_or_inf(lo + k * size - 1) < x ? 1 : 0
    }
    lo += c * size
}
let rank = lo
```

## embree-023 — Keep the structure and refresh only its values when just the values changed

### Generic form
Before:
```text
fn update(set) {
    set.tree = build_tree(set.items)  // sorts and allocates every time
}
```
After:
```text
fn update(set) {
    if set.structure_changed || set.tree == none {
        set.tree = build_tree(set.items)
    } else if set.values_changed {
        refresh(set.tree, set.items)  // children before parents
    }
    set.structure_changed = false
    set.values_changed = false
}
```

## embree-024 — Keep one structure per part and rebuild only the parts that changed

### Generic form
Before:
```text
fn commit(parts) {
    let all = []
    for p in parts {
        append_all(all, p.items)
    }
    return build(all)                 // everything, after any change
}
```
After:
```text
fn commit(parts) {
    let tops = []
    for p in parts {
        if p.changed || p.index == none {
            p.index = build(p.items)
            p.changed = false
        }
        push(tops, p.index)
    }
    return build_top(tops)            // one entry for each part
}
```

## embree-026 — Expire a shared cache segment by segment with a time stamp

### Generic form
Before:
```text
fn put(id, value) {
    if used + 1 > SIZE {
        for k in all_ids() {
            tag[k] = none             // visits every possible entry
        }
        used = 0
    }
    used += 1
    tag[id] = {value: value}
}
fn get(id) {
    return tag[id] == none ? none : tag[id].value
}
```
After:
```text
// other entries survive by design; no answer is ever wrong
fn put(id, value) {
    if used == SEGMENT_SIZE {
        time += 1                     // this drops the oldest segment
        used = 0
    }
    used += 1
    tag[id] = {value: value, time: time}
}
fn get(id) {
    let t = tag[id]                   // valid in the last SEGMENTS segments
    return t != none && t.time + SEGMENTS > time ? t.value : none
}
```

## embree-028 — Walk a hit mask by its set bits, with short paths for one and two hits

### Generic form
Before:
```text
// dist[i] is the entry distance of lane i; equal distances keep lane order
let hits = [], next = -1
for i in 0..WIDTH {
    if ((mask >> i) & 1) != 0 {
        push(hits, i)
    }
}
sort_by_distance(hits)
for k in reverse 1..len(hits) {
    push(stack, hits[k])              // the farthest goes in first
}
if len(hits) > 0 {
    next = hits[0]
}
```
After:
```text
let next = -1
if mask != 0 {
    let a = ctz(mask), rest = mask & (mask - 1)
    if rest == 0 {
        next = a                      // one hit: the stack is not touched
    } else if (rest & (rest - 1)) == 0 {
        let b = ctz(rest)
        let b_first = dist[b] < dist[a]
        push(stack, b_first ? a : b)
        next = b_first ? b : a
    } else {
        next = push_sorted(stack, mask)    // three or more: the general case
    }
}
```

## embree-030 — Choose the near and far side once from the sign, not with a minimum in every test

### Generic form
Before:
```text
// box = [lo0, lo1, lo2, hi0, hi1, hi2]; inv values are finite and not zero
for b in 0..len(boxes) {
    let enter = 0, leave = limit
    for a in 0..3 {
        let t0 = (boxes[b][a] - org[a]) * inv[a]
        let t1 = (boxes[b][a + 3] - org[a]) * inv[a]
        enter = max(enter, min(t0, t1))
        leave = min(leave, max(t0, t1))
    }
    hit[b] = enter <= leave
}
```
After:
```text
let near = [0, 0, 0], far = [0, 0, 0]
for a in 0..3 {
    near[a] = inv[a] >= 0 ? a : a + 3
    far[a] = inv[a] >= 0 ? a + 3 : a
}
for b in 0..len(boxes) {
    let enter = 0, leave = limit
    for a in 0..3 {
        enter = max(enter, (boxes[b][near[a]] - org[a]) * inv[a])
        leave = min(leave, (boxes[b][far[a]] - org[a]) * inv[a])
    }
    hit[b] = enter <= leave
}
```

## embree-034 — Prefetch a line for writing when you will change it

### Generic form
Before:
```text
for i in 0..len(order) {
    let n = order[i]
    let v = combine(n)                // reads the children of n
    node[n].value = v                 // a second trip to own the line
}
```
After:
```text
for i in 0..len(order) {
    if i + AHEAD < len(order) {
        prefetch_exclusive(node, order[i + AHEAD])
    }
    let n = order[i]
    let v = combine(n)
    node[n].value = v
}
```

## embree-040 — Drop a normalisation whose factor cannot change the answer

### Generic form
Before:
```text
// which side of the axis is each point on? axis is not the zero vector
let s = 1 / sqrt(ax * ax + ay * ay)
let ux = ax * s, uy = ay * s
for i in 0..n {
    let d = px[i] * ux + py[i] * uy
    side[i] = d > 0
}
```
After:
```text
for i in 0..n {
    let d = px[i] * ax + py[i] * ay    // the length of the axis cancels
    side[i] = d > 0
}
```

## embree-042 — Shrink the bin scale slightly so that the largest value needs no clamp

### Generic form
Before:
```text
let scale = hi > lo ? BINS / (hi - lo) : 0
for i in 0..n {
    bin[i] = min(BINS - 1, floor((x[i] - lo) * scale))     // x in lo..=hi
}
```
After:
```text
// borders lie about 1% higher by design; BINS below 100 leaves all bins in use
let scale = hi > lo ? 0.99 * BINS / (hi - lo) : 0
for i in 0..n {
    bin[i] = floor((x[i] - lo) * scale)
}
```

## embree-044 — Hide the lane number in the lowest bits of the sort key

### Generic form
Before:
```text
// dist holds non-negative floats, at most eight
let pairs = []
for i in 0..n {
    push(pairs, [dist[i], i])
}
sort_by_first(pairs)
let order = []
for p in pairs {
    push(order, p[1])
}
```
After:
```text
// The order differs by design among distances equal in all but the last 3 bits:
// those come out in lane order.
let keys = []
for i in 0..n {
    push(keys, (bits_of(dist[i]) & ~7) | i)
}
sort_integers(keys)
let order = []
for k in keys {
    push(order, k & 7)
}
```

## embree-045 — Switch from batch steps to single steps when few members are still active

### Generic form
Before:
```text
// step(q, node) returns the children q must visit; a task is [node, mask of queries]
while len(tasks) > 0 {
    let [node, mask] = tasks.pop()
    for c in batch_step(node, mask) {
        push(tasks, c)
    }
}
```
After:
```text
while len(tasks) > 0 {
    let [node, mask] = tasks.pop()
    if popcount(mask) <= FEW {
        while mask != 0 {
            finish_single(ctz(mask), node)
            mask = mask & (mask - 1)
        }
    } else {
        for c in batch_step(node, mask) {
            push(tasks, c)
        }
    }
}
```

## embree-046 — Take answered queries out of the active mask before the next stage

### Generic form
Before:
```text
for s in stages {
    for i in 0..n {
        if test(s, i) {
            done[i] = true
        }
    }
}
```
After:
```text
for s in stages {
    let active = lanes_not(done)      // read again before every stage
    if active == 0 {
        break
    }
    while active != 0 {
        let i = ctz(active)
        active = active & (active - 1)
        if test(s, i) {
            done[i] = true
        }
    }
}
```

## embree-049 — Compute value and derivatives together in different lanes

### Generic form
Before:
```text
let value = 0, slope = 0, bend = 0
for k in 0..4 {
    value += point[k] * w_value[k]
}
for k in 0..4 {
    slope += point[k] * w_slope[k]
}
for k in 0..4 {
    bend += point[k] * w_bend[k]
}
```
After:
```text
let acc = [0, 0, 0]
for k in 0..4 {
    let w = [w_value[k], w_slope[k], w_bend[k]]      // stored ready as one vector
    for lane in 0..3 {                 // one vector multiply-add
        acc[lane] += point[k] * w[lane]
    }
}
let value = acc[0], slope = acc[1], bend = acc[2]
```

## embree-052 — Keep a count in the block and fill spare lanes with valid ids

### Generic form
Before:
```text
let n = 0
for k in 0..WIDTH {
    if ids[k] != INVALID {
        n += 1
    }
}
for k in 0..n {
    sum += table[ids[k]]
}
```
After:
```text
// when the block is written; at least one lane is in use
for k in 1..WIDTH {
    ids[k] = k < count ? ids[k] : ids[k - 1]
}
// in the hot test: load all lanes, then use the first count lanes
for k in 0..WIDTH {
    let v = table[ids[k]]             // always a valid address
    sum += k < count ? v : 0
}
```

## embree-054 — Keep results that can be recomputed out of the work records

### Generic form
Before:
```text
push(queue, {range: all, split: find_split(all)})
while len(queue) > 0 {
    let r = queue.pop()               // a large record is copied
    if len(r.range) <= LEAF {
        push(leaves, r.range)
    } else {
        for part in apply(r.range, r.split) {
            push(queue, {range: part, split: find_split(part)})
        }
    }
}
```
After:
```text
push(queue, {range: all})
while len(queue) > 0 {
    let r = queue.pop()
    if len(r.range) <= LEAF {
        push(leaves, r.range)
    } else {
        let split = find_split(r.range)     // lives for this step only
        for part in apply(r.range, split) {
            push(queue, {range: part})
        }
    }
}
```

## embree-060 — Allocate the last block only as long as its content

### Generic form
Before:
```text
fn leaf_bytes(n) {
    return ceil(n / WIDTH) * (HEADER + WIDTH * ITEM)
}
```
After:
```text
// fewer bytes by design; every item still has its place
fn leaf_bytes(n) {
    let full = floor(n / WIDTH), rest = n % WIDTH
    let bytes = full * (HEADER + WIDTH * ITEM)
    if rest > 0 {
        bytes += HEADER + rest * ITEM
    }
    return bytes
}
```

## embree-062 — Offer a leaf with copied data and a leaf with item numbers

### Generic form
Before:
```text
// one format: every leaf repeats the coordinates of its corners
for t in tris {
    push(leaves, [pos[t[0]], pos[t[1]], pos[t[2]]])
}
fn corner(i, k) {
    return leaves[i][k]
}
```
After:
```text
for t in tris {
    push(leaves, compact ? t : [pos[t[0]], pos[t[1]], pos[t[2]]])
}
fn corner(i, k) {
    return compact ? pos[leaves[i][k]] : leaves[i][k]
}
```

## embree-064 — Accept the rest of a nearly full block before opening a new one

### Generic form
Before:
```text
fn take(want) {
    if big.size - big.used < want {
        open_new_big()                // the rest of the old one is lost
    }
    let at = big.used
    big.used += want
    return [at, want]
}
```
After:
```text
// may return fewer bytes than wanted; the caller uses what it gets
fn take(want) {
    if big.used == big.size {
        open_new_big()
    }
    let got = min(want, big.size - big.used)
    let at = big.used
    big.used += got
    return [at, got]
}
```

## embree-068 — Write output into input memory that is no longer needed

### Generic form
Before:
```text
let out = new_array(n, 0)             // a second array next to the input
let k = 0
for r in runs {
    out[k] = summarize(items, r[0], r[1])
    k += 1
}
```
After:
```text
// runs are not empty, in order, and do not overlap: k never passes a run's start
let out = items, k = 0
for r in runs {
    let s = summarize(items, r[0], r[1])     // read the whole run first
    out[k] = s
    k += 1
}
```

## embree-069 — Update a tree in parallel by subtrees and finish the top serially

### Generic form
Before:
```text
// kids of node i: 2i+1 and 2i+2; all nodes with index below n exist
fn refit(i) {
    if 2 * i + 1 < n {
        node[i] = refit(2 * i + 1)
        if 2 * i + 2 < n {
            node[i] = max(node[i], refit(2 * i + 2))
        }
    }
    return node[i]
}
refit(0)
```
After:
```text
// refit as before; TOP nodes with index 0..TOP lie above the cut, TOP = 2^d - 1
if n <= SMALL {
    refit(0)
} else {
    parallel for i in TOP..min(n, 2 * TOP + 1) {
        refit(i)                      // subtrees share no node
    }
    for i in reverse 0..min(n, TOP) {
        if 2 * i + 1 < n {
            node[i] = max(node[2 * i + 1], node[min(2 * i + 2, n - 1)])
        }
    }
}
```

## embree-076 — Partition chunks separately, then swap only what landed on the wrong side

### Generic form
Before:
```text
let l = [], r = []                    // a second copy of all items
for x in a {
    if goes_left(x) {
        push(l, x)
    } else {
        push(r, x)
    }
}
let mid = len(l)
a = concat(l, r)
```
After:
```text
// the order inside the two sides differs by design
let cut = new_array(TASKS, 0), mid = 0, bad_left = [], bad_right = []
parallel for t in 0..TASKS {
    cut[t] = partition_range(a, start(t), start(t + 1))    // first right item
}
for t in 0..TASKS {
    mid += cut[t] - start(t)
}
for t in 0..TASKS {
    append_range(bad_left, cut[t], min(start(t + 1), mid))
    append_range(bad_right, max(start(t), mid), cut[t])
}
parallel for i in 0..len(bad_left) {
    swap(a, bad_left[i], bad_right[i])
}
```

## embree-079 — Give each reader thread its own counter and let the writer check them all

### Generic form
Before:
```text
// count: number of readers for all threads; writer: 0 or 1
fn try_enter(t) {
    count[0] += 1                     // atomic, on one shared line
    if writer[0] == 0 {
        return true
    }
    count[0] -= 1
    return false
}
fn readers_gone() {
    return count[0] == 0
}
```
After:
```text
fn try_enter(t) {
    count[t] += 1                     // atomic, but on this thread's own line
    if writer[0] == 0 {
        return true
    }
    count[t] -= 1                     // a writer is active: step back
    return false
}
fn readers_gone() {
    return all_zero(count)            // the rare writer pays for the search
}
```

## embree-081 — Collect queries in a few buckets by kind and run each bucket when it is full

### Generic form
Before:
```text
for at in 0..len(qs) step BATCH {
    run_batch(slice(qs, at, min(at + BATCH, len(qs))))     // mixed kinds
}
```
After:
```text
let bucket = new_lists(KINDS)
for q in qs {
    let k = kind(q)                   // e.g. the signs of the direction
    push(bucket[k], q)
    if len(bucket[k]) == BATCH {
        run_batch(bucket[k])
        bucket[k] = []
    }
}
for b in bucket {
    if len(b) > 0 {
        run_batch(b)
    }
}
```

## embree-086 — Give the most-used element its own variable

### Generic form
Before:
```text
// level 0 is the root; deeper levels are rare
let chain = new_array(MAX_LEVELS + 1, none)
chain[0] = root
for step in steps {
    let s = chain[step.level]
    if step.enter {
        chain[step.level + 1] = step.child
    }
    sum += work(s, step)
}
```
After:
```text
let inner = new_array(MAX_LEVELS, none)      // only the deeper levels
for step in steps {
    let s = step.level == 0 ? root : inner[step.level - 1]
    if step.enter {
        inner[step.level] = step.child
    }
    sum += work(s, step)
}
```

## embree-087 — Keep a host copy of the few device results that the host reads

### Generic form
Before:
```text
let total = empty_range()
for obj in objects {
    let r = read_device(obj.tree)     // one trip for each object
    total = merge(total, r)
}
```
After:
```text
// obj.range was saved on the host when obj.tree was built
let total = empty_range()
for obj in objects {
    total = merge(total, obj.range)
}
```
