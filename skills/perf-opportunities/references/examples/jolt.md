# Before/after examples for jolt cards (37 cards)

Each `## <card id>` section holds one or more examples. A "Generic form" example is language-neutral pseudocode of the technique; the others are real changes, cut down to the lines that show the technique and distilled from the cited commits, not verbatim. Fetch one card's examples with:
awk '/^## jolt-NNN /{p=1;print;next} /^## /{p=0} p' jolt.md

## jolt-001 — Exploit that links point backwards to label and group everything in linear passes

### Generic form
Before:
```text
for i in 0..n:
    r = i
    while parent[r] != r: r = parent[r]
    root[i] = r
order = [0..n] sorted by (root, index)
```
After:
```text
// parent[i] <= i for all i
groups = 0
for i in 0..n:
    if parent[i] == i: label[i] = groups; groups += 1
    else:              label[i] = label[parent[i]]
start = array of groups + 1 zeros
for i in 0..n: start[label[i] + 1] += 1
for g in 0..groups: start[g + 1] += start[g]
next = copy of start
for i in 0..n:
    order[next[label[i]]] = i
    next[label[i]] += 1
// group g is order[start[g] .. start[g + 1]]
```

## jolt-002 — Leave out links through nodes that cannot carry influence

### Generic form
Before:
```text
for (a, b) in contacts:
    union(a, b)
```
After:
```text
for (a, b) in contacts:
    // a fixed node takes part in the contact but is never changed by it
    if is_mutable(a) and is_mutable(b):
        union(a, b)
```

## jolt-004 — Visit the nearest subtree first and check it again when it comes off the stack

### Generic form
Before:
```text
best = INF
stack = [root]
while stack is not empty:
    n = stack.pop()
    if n is leaf: best = min(best, hit_distance(n))
    else:
        for c in n.children:
            if entry_distance(c) < best: stack.push(c)
```
After:
```text
best = INF
stack = [(root, entry_distance(root))]
while stack is not empty:
    (n, d) = stack.pop()
    if d >= best: continue                // best may have improved
    if n is leaf: best = min(best, hit_distance(n))
    else:
        hits = [(c, entry_distance(c)) for c in n.children]
        remove entries with distance >= best
        sort hits by distance, farthest first
        push hits in that order           // nearest is popped first
// requires entry_distance(n) <= hit_distance of every leaf below n
```

## jolt-005 — Split a decoded leaf once more at query time

### Generic form
Before:
```text
block = decode(leaf)
for item in block:
    if test(query, item): report(item)
```
After:
```text
block = decode(leaf)
for part in split_into_4(block):          // empty parts are skipped
    lo = +INF; hi = -INF
    for item in part:
        lo = min(lo, item.lo); hi = max(hi, item.hi)
    if not overlaps(query, lo, hi): continue
    for item in part:
        if test(query, item): report(item)
// requires: test(query, item) implies overlap with item's bounds
// report order follows the parts
```

## jolt-006 — Apply an aggregate effect once at an average point instead of once per sample

### Generic form
Before:
```text
for g in groups:
    for p in g.points:
        solve_primary(p)
        solve_secondary_x(p)
        solve_secondary_y(p)
```
After:
```text
for g in groups:                       // g.points is not empty
    for p in g.points:
        solve_primary(p)
    centre = average(g.points)
    solve_secondary_x(centre)
    solve_secondary_y(centre)
    solve_secondary_twist(centre)      // restores the rotational part
// approximation: a different model, not the same numbers
```

## jolt-008 — Fill the histograms for all candidate keys in one pass over the data

### Generic form
Before:
```text
for k in 0..3:
    for e in elements:
        b = bin_of(centre(e)[k], k)
        bins[k][b].count += 1
        bins[k][b].box.include(bounds(e))
```
After:
```text
for e in elements:
    c = centre(e)
    box = bounds(e)                 // computed once
    for k in 0..3:
        b = bin_of(c[k], k)
        bins[k][b].count += 1
        bins[k][b].box.include(box)
```

## jolt-009 — Divide points spatially until all-pairs comparison is cheap

### Generic form
Before:
```text
for i in 0..n:
    for j in i + 1..n:
        if distance(p[i], p[j]) <= R: link(i, j)
```
After:
```text
solve(ids):
    if ids.count <= SMALL: compare all pairs in ids and link; return
    axis = longest side of bounding box of ids
    mid = centre of the box on that axis
    left  = [i in ids if p[i][axis] - R <= mid]
    right = [i in ids if p[i][axis] + R >= mid]
    if max(left.count, right.count) == ids.count:
        compare all pairs in ids and link; return      // cannot split
    solve(left)
    solve(right)
// link must accept the same pair twice
```

## jolt-010 — Offer a faster, lower-quality build for indexes used briefly

### Generic form
Before:
```text
index = build(items, splitter = best_cost_split)
```
After:
```text
// both indexes return the same query results
if expected_queries is small or items change often:
    index = build(items, splitter = mean_split)
else:
    index = build(items, splitter = best_cost_split)
```

## jolt-013 — Clean up finished entries only when an allocation finds the pool empty

### Generic form
Before:
```text
end_of_step():
    reclaim_finished(pool)     // paid every step

allocate():
    return pool.try_take()
```
After:
```text
allocate():
    loop:
        item = pool.try_take()
        if item exists: return item
        freed = reclaim_finished(pool)   // number of slots released
        if freed == 0:
            return none                  // truly full, caller decides
```

## jolt-015 — Stop processing a whole group once every member has settled

### Generic form
Before:
```text
for step in steps:
    for g in groups: simulate(g)
```
After:
```text
for step in steps:
    for g in active_groups:
        simulate(g)
        all_calm = true
        for item in g:
            if item moved more than TOLERANCE from item.anchor:
                item.anchor = item.state; item.calm_time = 0
            else: item.calm_time += dt
            all_calm = all_calm and item.calm_time >= CALM_LIMIT
        if all_calm: deactivate(g)
// contact with an active item activates the group again
// approximate: movement below TOLERANCE is dropped
```

## jolt-016 — End an iterative solve when a pass changes nothing, and set the pass count per group

### Generic form
Before:
```text
for g in groups:
    for k in 0..MAX_PASSES:
        for c in g.constraints: solve(c)
```
After:
```text
for g in groups:
    passes = max over c in g.constraints of
             (c.passes if c.passes > 0 else DEFAULT_PASSES)   // 0 if none
    for k in 0..passes:
        changed = false
        for c in g.constraints:
            changed = solve(c) or changed    // solve always runs
        if not changed: break
// requires: a pass that changes nothing would repeat identically
// same result if passes == MAX_PASSES, approximate if smaller
```

## jolt-017 — Sample an expensive query every few steps and extrapolate in between

### Generic form
Before:
```text
for step in steps:
    for i in 0..items.count:
        items[i].contact = full_query(items[i])
```
After:
```text
// every item has had one full query at the start
for step in steps:
    for i in 0..items.count:
        interval = ACTIVE_STEPS if items[i].active else IDLE_STEPS   // >= 1
        if (step + i) mod interval == 0:
            items[i].contact = full_query(items[i])
        else:
            items[i].contact = predict(items[i].contact, items[i].state)
// approximate; interval 1 gives the original result
```

## jolt-020 — Loosen an index in place now and rebuild the changed parts in the background

### Generic form
Before:
```text
move(item, new_box):
    tree.remove(item)
    tree.insert(item, new_box)     // restructures under a lock
```
After:
```text
move(item, new_box):
    item.box = new_box
    widen boxes from item.leaf up to the root and mark them changed

rebuild(old_root):                 // once per step, readers use old_root
    parts = []
    stack = [old_root]
    while stack is not empty:
        n = stack.pop()
        if n is item or not n.changed: parts.add(n)  // keep whole subtree
        else: push all children of n
    new_root = build tree over parts with tight boxes
    publish(new_root)              // free old nodes after readers are done
```

## jolt-021 — Build a subtree for a batch and attach it with one link

### Generic form
Before:
```text
for item in batch:
    lock(tree)
    tree.insert(item)
    unlock(tree)
```
After:
```text
if batch is empty: return
sub = build_balanced(batch)          // private, no lock
loop:
    if tree.root has a free child slot:
        if claim_slot(tree.root, sub): break    // compare-and-swap
    else:
        // new root with the old root and sub as children
        if replace_root(tree, new_node(tree.root, sub)): break
// a later rebuild merges the subtree properly
```

## jolt-024 — Reuse last step’s result for a pair, validate cheapest test first, and cache negatives too

### Generic form
Before:
```text
for (a, b) in candidate_pairs:
    result = expensive(a, b)
    use(result)
```
After:
```text
// old = results of the previous step (read only), new = empty map
for (a, b) in candidate_pairs:
    rel = relative_state(a, b)
    e = old.find(a, b)
    if e exists
       and squared_distance(rel.pos, e.rel.pos) <= POS_TOL_SQ    // cheap
       and abs(dot(rel.rot, e.rel.rot)) >= MIN_COS_HALF_ANGLE:   // next
        new[a, b] = e                        // keeps e.rel: no drift
    else:
        new[a, b] = {rel, expensive(a, b)}   // stored even when empty
    use(new[a, b].result)
swap(old, new); new.clear()                  // unused pairs vanish
// approximate within the tolerances
```

## jolt-026 — Find the lowest free slot with a bit scan and claim it with an atomic OR

### Generic form
Before:
```text
for i in 0..slot_count:
    bit = 1 << i
    if (used.load() & bit) == 0:
        if (used.fetch_or(bit) & bit) == 0:
            return i
return none
```
After:
```text
// slot_count <= word size; count_trailing_zeros(0) returns the word size
mask = used.load(relaxed)
loop:
    i = count_trailing_zeros(~mask)
    if i >= slot_count: return none
    bit = 1 << i
    mask = used.fetch_or(bit, acquire)     // acquire pairs with the release
    if (mask & bit) == 0: return i         // that cleared the bit
```

## jolt-027 — Take the precise path only for items that exceed a safe limit

### Generic form
Before:
```text
for item in items:
    move_with_sweep(item, item.velocity * dt)
```
After:
```text
fast = []
for item in items:
    d = item.velocity * dt
    // below this distance the item cannot pass through anything unnoticed
    limit = THRESHOLD * item.inner_radius
    if dot(d, d) > limit * limit: fast.append(item)
    else: item.position += d
if fast is not empty:
    parallel for item in fast: move_with_sweep(item, item.velocity * dt)
// approximate for slow items: small overlaps are resolved later
```

## jolt-033 — Subtract a local origin in double precision and continue in single precision

### Generic form
Before:
```text
// all in float64
for p in points:
    total += work(rotate(q, p - centre_a), p - centre_b)
```
After:
```text
base = centre_a                                  // float64
offset_b = float32(centre_b - base)              // small difference
for p in points:
    r = float32(p - base)                        // the only float64 step
    total += work(rotate(q, r), r - offset_b)    // float32
// approximate: accurate while all points are near base
```

## jolt-035 — Convert an operator to its fast form when applying it more than once

### Generic form
Before:
```text
for v in vectors:
    out.append(rotate_by_quaternion(q, v))
back = rotate_by_quaternion(conjugate(q), u)
```
After:
```text
M = matrix_from_quaternion(q)          // q has length 1
for v in vectors:
    out.append(M * v)
back = transpose_multiply(M, u)        // no transposed copy needed
// equal up to rounding; for a single vector keep the quaternion
```

## jolt-042 — Fill the last group with items that can never match

### Generic form
Before:
```text
i = 0
while i + 4 <= n: test4(q, items[i .. i + 4]); i += 4
while i < n:      test1(q, items[i]);          i += 1
```
After:
```text
// at build time; groups are stored for n rounded up to 4
padded = items
while padded.count mod 4 != 0:
    padded.append(NEVER_MATCHES)       // zero area, empty range, ...
// at query time
for g in 0 .. padded.count / 4:
    test4(q, padded[4 * g .. 4 * g + 4])
```

## jolt-043 — Replace high-latency convenience instructions by short sequences

### Generic form
Before:
```text
d = dot_product_instruction(a, b)       // one slow instruction
```
After:
```text
m = a * b                               // lanes x, y, z, unused
s = add_lane0(m, shuffle(m, lane 1))    // x + y
s = add_lane0(s, shuffle(m, lane 2))    // (x + y) + z
d = lane 0 of s
// rounding may differ slightly from the single instruction
```

## jolt-045 — Move the selected lanes to the front with a few conditional shifts

### Generic form
Before:
```text
count = 0
for i in 0..4:
    if hit[i]:
        out[count] = id[i]
        count += 1
```
After:
```text
v = id
v = hit[2] ? v : (v[0], v[1], v[3], v[3])
v = hit[1] ? v : (v[0], v[2], v[3], v[3])
v = hit[0] ? v : (v[1], v[2], v[3], v[3])
store4(address of out[0], v)       // always writes 4 entries
count = hit[0] + hit[1] + hit[2] + hit[3]
// out[0..count] is valid; out needs room for 4
```

## jolt-049 — Store bounds in a smaller format, rounded outwards

### Generic form
Before:
```text
node.lo = float32(lo)
node.hi = float32(hi)
```
After:
```text
// a value beyond the format becomes infinite only on the outward side
node.lo = to_float16_round_down(lo)     // result <= lo
node.hi = to_float16_round_up(hi)       // result >= hi

// may report extra overlaps, never misses one
overlaps(node, q_lo, q_hi):
    return node.lo <= q_hi and node.hi >= q_lo
```

## jolt-050 — Store references as small offsets from a base per block

### Generic form
Before:
```text
block.index[i] = global_index(item[i])            // 32 bits each
```
After:
```text
// block has count references; out = targets written so far, count <= 256
base = clamp(out.count - 256 + count, 0, out.count)
block.base = base
for i in 0..count:
    pos = position.find(item[i])                  // where it was written
    if pos does not exist or pos < base:
        pos = out.count
        out.append(target[item[i]])
        position[item[i]] = pos
    block.offset[i] = pos - base                  // always 0..=255
// read: out[block.base + block.offset[i]]
```

## jolt-052 — Work in tiles with a small overlap to cap temporary memory

### Generic form
Before:
```text
normal = array of w * h
for y in 0..h: for x in 0..w: normal[x, y] = compute(x, y)
for y in 0..h: for x in 0..w:
    out[x, y] = combine(normal[x, y],
                        normal[x - 1, y] if x > 0 else NONE)
```
After:
```text
normal = array of (T + 1) * T
for ty in 0..h step T: for tx in 0..w step T:
    x_end = min(tx + T, w); y_end = min(ty + T, h)
    x0 = max(tx - 1, 0)                     // one extra column
    for y in ty..y_end: for x in x0..x_end:
        normal[x - x0, y - ty] = compute(x, y)
    for y in ty..y_end: for x in tx..x_end:
        out[x, y] = combine(normal[x - x0, y - ty],
                            normal[x - 1 - x0, y - ty] if x > 0 else NONE)
```

## jolt-053 — Keep the free list in the empty slots and mark it with the low pointer bit

### Generic form
Before:
```text
slots:     array of pointer or null
free_ids:  array of index                 // separate stack
```
After:
```text
// objects are aligned to 2 or more, so real pointers have bit 0 clear
END = all bits set
is_object(w): return (w & 1) == 0
remove(i):
    slots[i] = free_head                  // END or (index << 1) | 1
    free_head = (i << 1) | 1
insert(p):
    if free_head == END: slots.append(p); return slots.count - 1
    i = free_head >> 1                    // unsigned shift
    free_head = slots[i]
    slots[i] = p
    return i
```

## jolt-056 — Run the encoder once without output to learn the exact size

### Generic form
Before:
```text
out = growing buffer
for item in items:
    out.append(encode(item))
```
After:
```text
size = 0
for item in items:
    size += encoded_size(item)       // same rules as encode
out = allocate(size)
pos = 0
for item in items:
    pos += encode_into(out + pos, item)
assert(pos == size)
```

## jolt-062 — Use the old value of an atomic flag update to pick the one thread that does the work

### Generic form
Before:
```text
mark(item):
    lock(m)
    if not item.marked:
        item.marked = true
        list.append(item)
    unlock(m)
```
After:
```text
mark(item):
    if (item.flags.load(relaxed) & MARKED) != 0: return    // no write
    old = item.flags.fetch_or(MARKED, relaxed)
    if (old & MARKED) != 0: return                         // someone else won
    lock(m)                  // the lock orders the list contents
    list.append(item)
    unlock(m)
```

## jolt-065 — Update a shared minimum or maximum only when the value improves it

### Generic form
Before:
```text
widen(node, lo, hi):
    while node exists:
        lock(node)
        node.lo = min(node.lo, lo)
        node.hi = max(node.hi, hi)
        unlock(node)
        node = node.parent
```
After:
```text
atomic_min(cell, v):                     // returns true if stored
    cur = cell.load(relaxed)
    while v < cur:
        if cell.cas_weak(cur, v): return true    // failure reloads cur
    return false

widen(node, lo, hi):      // precondition: parents contain their children
    while node exists:
        changed = atomic_min(node.lo, lo)
        changed = atomic_max(node.hi, hi) or changed
        if not changed: return           // ancestors already contain it
        node = node.parent
```

## jolt-066 — Order the writes so that a half-written record looks empty

### Generic form
Before:
```text
set(r, lo, hi):   lock(r); r.lo = lo; r.hi = hi; unlock(r)
clear(r):         lock(r); r.lo = +BIG; r.hi = -BIG; unlock(r)
hits(r, x):
    lock(r)
    result = r.lo <= x and x <= r.hi
    unlock(r)
    return result
```
After:
```text
// empty: lo = +BIG, hi = -BIG; no query has |x| >= BIG
set(r, lo, hi):               // r is empty, no reader still has its old lo
    r.hi.store(hi, relaxed)
    r.lo.store(lo, release)   // record becomes valid here
clear(r):
    r.lo.store(+BIG, relaxed) // in whatever order these become visible,
    r.hi.store(-BIG, relaxed) // the reader sees the old record or an empty one
hits(r, x):
    if r.lo.load(acquire) > x: return false
    return x <= r.hi.load(acquire)
```

## jolt-067 — Merge sets from many threads by linking the higher root to the lower one

### Generic form
Before:
```text
union(a, b):
    lock(m)
    a = root(a); b = root(b)
    if a < b: parent[b] = a
    else:     parent[a] = b
    unlock(m)
```
After:
```text
// parent[i] = i at the start; links only ever point to lower indices
root(i):
    while parent[i].load() != i: i = parent[i].load()
    return i
union(a, b):
    x = a; y = b
    loop:
        x = root(x); y = root(y)
        if x == y: break
        if x < y: swap(x, y)               // x is the higher root
        if parent[x].cas(expect = x, new = y): break
    low = min(x, y)
    atomic_min(parent[a], low)
    atomic_min(parent[b], low)             // shorten both input paths
```

## jolt-073 — Split conflicting updates into parallel groups with one bitmask per resource

### Generic form
Before:
```text
for u in updates:              // one thread
    apply(u.a, u.b)
```
After:
```text
used[r] = 0 for every resource         // 32-bit masks
OVERFLOW = 31
for u in updates:
    free = ~(used[u.a] | used[u.b])
    // count_trailing_zeros(0) returns 32
    g = min(count_trailing_zeros(free), OVERFLOW)
    used[u.a] |= 1 << g
    used[u.b] |= 1 << g
    group[g].append(u)
for g in 0..OVERFLOW:
    parallel for u in group[g]: apply(u.a, u.b)   // no shared resource
for u in group[OVERFLOW]: apply(u.a, u.b)         // sequential
// updates run in a different order than before
```

## jolt-074 — Cut a connected problem into dense clusters and leave only the border sequential

### Generic form
Before:
```text
for step in steps:
    for c in constraints: solve(c)     // one thread
```
After:
```text
// once
cluster[v] = none for all v
while a vertex without cluster exists:
    grow a new cluster from it, up to SIZE vertices, always adding the
    unassigned neighbour with the most links into the cluster
for c in constraints:
    if all vertices of c are in one cluster k: inside[k].append(c)
    else: border.append(c)
// every step (constraint order differs from the sequential version)
for step in steps:
    parallel for k in clusters:
        for c in inside[k]: solve(c)
    for c in border: solve(c)
```

## jolt-079 — Simulate a few guide elements and derive the visible ones from them

### Generic form
Before:
```text
for each frame:
    parallel for s in all_strands: simulate(s)
    draw(all_strands)
```
After:
```text
// at build time: for each visible vertex v, K guide vertices
// with weights that sum to 1 and an offset in the guide's frame
for each frame:
    parallel for g in guides: simulate(g)
    parallel for v in visible_vertices:
        p = 0
        for k in 0..K:
            i = influence[v][k]
            p += i.weight * (guide_pos[i.vertex]
                             + rotate(guide_rot[i.vertex], i.offset))
        out[v] = p
// approximate: visible strands do not act on their own
```

## jolt-080 — Replace pairwise interactions by averages in a grid, added up in fixed point

### Generic form
Before:
```text
parallel for i in 0..n:
    sum = 0; weight = 0
    for j in 0..n:
        w = kernel(pos[i] - pos[j])
        sum += w * vel[j]; weight += w
    mean[i] = sum / weight              // weight > 0 as j includes i
```
After:
```text
clear grid
parallel for i in 0..n:
    for (cell, w) in neighbour_cells(pos[i]):    // 8 in 3D, sum 1
        atomic_add(grid[cell].v, round(w * vel[i] * SCALE))
        atomic_add(grid[cell].w, round(w * SCALE))
parallel for cell in grid:
    if grid[cell].w > 0: cell_mean[cell] = grid[cell].v / grid[cell].w
    else: cell_mean[cell] = 0
parallel for i in 0..n:
    mean[i] = sum of w * cell_mean[cell] over neighbour_cells(pos[i])
// approximate: smoothing at the scale of a cell
```

## jolt-081 — Do not store address bits that are always zero

### Generic form
Before:
```text
word = (count << 28) | offset            // offset < 2^28 bytes
```
After:
```text
// offset is a multiple of 4, count < 16
if (offset & 3) != 0 or (offset >> 2) >= 1 << 28: return error
word = (count << 28) | (offset >> 2)     // reaches 2^30 bytes

count  = word >> 28                      // unsigned shift
offset = (word & ((1 << 28) - 1)) << 2
```

## jolt-082 — Drop the largest component of a unit vector and rebuild it from the others

### Generic form
Before:
```text
stored = (v.x, v.y, v.z)               // 96 bits
```
After:
```text
// v has length 1; K = 1 / sqrt(2), M = 2^14 - 1
m = index of the component with the largest absolute value
s = 1 if v[m] < 0 else 0
if s == 1: v = -v
(a, b) = the other two components in order
qa = clamp(floor((a + K) * M / (2 * K) + 0.5), 0, M)
qb = clamp(floor((b + K) * M / (2 * K) + 0.5), 0, M)
word = (s << 31) | (m << 29) | (qb << 14) | qa
// decode: a = qa * 2 * K / M - K, b the same,
// v[m] = sqrt(max(0, 1 - a * a - b * b)), negate all if s == 1
// approximate
```
