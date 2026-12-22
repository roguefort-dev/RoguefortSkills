# Before/after examples for box2d cards (39 cards)

Each `## <card id>` section holds one or more examples. A "Generic form" example is language-neutral pseudocode of the technique; the others are real changes, cut down to the lines that show the technique and distilled from the cited commits, not verbatim. Fetch one card's examples with:
awk '/^## box2d-NNN /{p=1;print;next} /^## /{p=0} p' box2d.md

## box2d-001 — Store the tree in depth-first order and refit it with one backward sweep

### Generic form
Before:
```text
for leaf in changed_leaves:
    node = parent[leaf]
    while node != NONE:
        box[node] = union(box[left[node]], box[right[node]])
        node = parent[node]
```
After:
```text
# precondition: index of a parent < index of its children
# precondition: dirty[] is set on every ancestor of a changed leaf
for node in reverse(0..node_count):
    if is_leaf(node): continue
    if not dirty[node]: continue
    box[node] = union(box[left[node]], box[right[node]])
    dirty[node] = false
```

## box2d-002 — Choose split points from a small histogram instead of sorting

### Generic form
Before:
```text
sort(items by center)
best = lowest split_cost(items[0..k], items[k..count]) for k in 1..count
left = items[0..best]
right = items[best..count]
```
After:
```text
# approximate: only borders between bins are considered
# precondition: high > low, otherwise split in the middle
scale = BIN_COUNT / (high - low)
for item in items:
    b = min(BIN_COUNT - 1, floor((item.center - low) * scale))
    bin_count[b] += 1                    # starts at 0
    bin_box[b] = union(bin_box[b], item.box)   # starts empty
best = lowest split_cost from prefix and suffix sums at the BIN_COUNT - 1 borders
(left, right) = partition(items, item -> bin_of(item) < best)
```

## box2d-003 — Find an insertion point by greedy descent with a lower bound instead of searching everywhere

### Generic form
Before:
```text
for node in all_nodes:
    cost = size(union(box[node], item)) + growth_of_ancestors(node, item)
    keep node with the lowest cost
```
After:
```text
# greedy: may miss the global optimum; precondition: the tree is not empty
node = root
inherited = 0
best_cost = INFINITY
loop:
    direct = size(union(box[node], item))
    if direct + inherited < best_cost:
        best_cost = direct + inherited
        best = node
    inherited += direct - size(box[node])
    # every deeper candidate costs at least size(item) + inherited
    if is_leaf(node) or size(item) + inherited >= best_cost: break
    node = child of node whose box grows least
```

## box2d-004 — Keep one index per update rate and skip the pairs that never matter

### Generic form
Before:
```text
for item in moved:
    for other in index.query(box(item)):
        if is_static(item) and is_static(other): continue
        report(item, other)
```
After:
```text
for item in moved:
    for other in dynamic_index.query(box(item)): report(item, other)
    if is_dynamic(item):
        for other in scripted_index.query(box(item)): report(item, other)
        for other in static_index.query(box(item)): report(item, other)
# scripted and static items never react to each other, so those pairs are not searched
```

## box2d-005 — Find all overlapping pairs by descending a tree against itself

### Generic form
Before:
```text
pairs = new_set()
for item in leaves:
    for other in query(root, box[item]):
        if other != item: pairs.add(ordered(item, other))   # found twice
```
After:
```text
stack = []
for node in internal_nodes:          # may be limited to nodes above changed leaves
    stack.push((left[node], right[node]))
while stack is not empty:
    (a, b) = stack.pop()
    if not overlaps(box[a], box[b]): continue
    if is_leaf(a) and is_leaf(b):
        report(a, b)
    else if is_leaf(b) or (not is_leaf(a) and size(box[a]) > size(box[b])):
        stack.push((left[a], b))
        stack.push((right[a], b))
    else:
        stack.push((a, left[b]))
        stack.push((a, right[b]))
```

## box2d-008 — Avoid duplicate pairs with an ownership rule instead of sorting them out later

### Generic form
Before:
```text
for item in active:
    for other in neighbours(item):
        if other != item: buffer.push(ordered(item, other))
sort(buffer)
for pair in buffer without adjacent duplicates:
    report(pair)
```
After:
```text
# is_active[] is set for every member of active, and cleared afterwards
# precondition: neighbours() is symmetric, so both sides find each other
for item in active:
    for other in neighbours(item):
        if other == item: continue
        if is_active[other] and other > item: continue   # other will report it
        report(ordered(item, other))
```

## box2d-009 — Leave secondary terms out of the pass where they matter least

### Generic form
Before:
```text
repeat substeps:
    for c in constraints:              # biased pass
        solve_main(c)
        solve_secondary(c)
    integrate()
    for c in constraints:              # relaxing pass
        solve_main(c)
        solve_secondary(c)
```
After:
```text
# different result by design: the secondary term is solved once per substep
repeat substeps:
    for c in constraints:
        solve_main(c)
    integrate()
    for c in constraints:
        solve_main(c)
        solve_secondary(c)
```

## box2d-010 — Use open addressing with a power-of-two capacity and delete by shifting back

### Generic form
Before:
```text
function remove(key):
    i = find_slot(key)
    if slot[i] == EMPTY: return
    slot[i] = DELETED            # lookups must walk past these forever
```
After:
```text
function remove(key):            # capacity is a power of two, table is never full
    i = find_slot(key)
    if slot[i] == EMPTY: return
    slot[i] = EMPTY
    j = i
    loop:
        j = (j + 1) & (capacity - 1)
        if slot[j] == EMPTY: return
        home = hash(slot[j]) & (capacity - 1)
        # may the entry at j move to i? only if its home is not after i on the way to j
        if ((j - home) & (capacity - 1)) >= ((j - i) & (capacity - 1)):
            slot[i] = slot[j]
            slot[j] = EMPTY
            i = j
```

## box2d-011 — Find connected components with union-find over edge arrays instead of a graph search

### Generic form
Before:
```text
for seed in members:
    if visited[seed]: continue
    stack = [seed]
    while stack is not empty:           # follows linked adjacency lists
        ...
```
After:
```text
for i in 0..count: parent[i] = i
for edge in edges:
    a = find_root(edge.a)
    b = find_root(edge.b)
    if a != b: parent[max(a, b)] = min(a, b)
components = 0
for i in 0..count:
    parent[i] = find_root(i)
    if parent[i] == i: components += 1
if components <= 1: return              # still connected, nothing to move
# find_root(i): while parent[i] != i: parent[i] = parent[parent[i]]; i = parent[i]
```

## box2d-014 — Detect begin and end events by comparing sorted snapshots, and visit only what changed

### Generic form
Before:
```text
for id in now_inside:
    if members.contains(id): continue
    members.insert(id)
    emit_begin(id)
for id in copy_of(members):
    if now_inside.contains(id): continue
    members.remove(id)
    emit_end(id)
```
After:
```text
swap(old, current)              # both start empty
current = sorted_unique(now_inside)         # reuses the buffer of current
if current == old: return                   # the usual case
(i, j) = (0, 0)
while i < old.count or j < current.count:   # events come out in id order
    if j == current.count or (i < old.count and old[i] < current[j]):
        emit_end(old[i])
        i += 1
    else if i == old.count or current[j] < old[i]:
        emit_begin(current[j])
        j += 1
    else:
        i += 1
        j += 1
```

## box2d-015 — Hand consumers a list of what changed instead of letting them poll everything

### Generic form
Before:
```text
for entity in entities:
    entity.transform = engine.get_transform(entity.body_id)      # also for resting ones
```
After:
```text
# producer, while updating its active bodies
for i in 0..active.count:
    advance(active[i])
    moves[i] = (active[i].user_reference, active[i].transform)
# consumer; valid until the next step
for move in moves[0..active.count]:
    move.user_reference.transform = move.transform
```

## box2d-016 — Merge groups at once, smaller into larger, and postpone splits until they matter

### Generic form
Before:
```text
on link_added(a, b): recompute_groups()
on link_removed(a, b): recompute_groups()
```
After:
```text
on link_added(a, b):
    big = group_of[a]
    small = group_of[b]
    if big == small: return
    if count(small) > count(big): swap(big, small)
    for m in members[small]: group_of[m] = big
    append(members[big], members[small])
    removed[big] += removed[small]
    delete(small)
on link_removed(a, b):
    removed[group_of[a]] += 1            # the group may be too large from now on
when group g could go idle and removed[g] > 0:
    split_by_connectivity(g)             # at most one per cycle
```

## box2d-020 — Rebuild only the stale part of an index, treating untouched subtrees as single items

### Generic form
Before:
```text
items = all_leaves(root)
root = build(items)
```
After:
```text
# stale[node] is set on every ancestor of a changed leaf
items = []
stack = [root]          # empty tree: skip this whole step
while stack is not empty:
    node = stack.pop()
    if is_leaf(node) or not stale[node]:
        items.push(node)        # the subtree below stays as it is
    else:
        stack.push(left[node])
        stack.push(right[node])
root = build(items)
```

## box2d-021 — Improve a tree with local rotations on the ancestor walk you already do

### Generic form
Before:
```text
insert(leaf)
refresh_ancestors(leaf)
if height(root) > limit:
    rebalance_many_nodes()        # occasional long pause
```
After:
```text
insert(leaf)
node = parent[leaf]
while node != NONE:
    if want_quality:              # false for items that will move again soon
        node = rotate_if_cheaper(node)      # swap a child with a grandchild
    refresh(node)                 # box and height from its two children
    node = parent[node]
```

## box2d-022 — Store padded keys in an index so that small movements need no update

### Generic form
Before:
```text
for item in moving_items:
    index.remove(item)
    index.insert(item, exact_box(item))
```
After:
```text
for item in moving_items:
    box = exact_box(item)
    if contains(stored_box[item], box): continue
    margin = min(MAX_MARGIN, FRACTION * size(item))
    stored_box[item] = expand(box, margin)
    index.move(item, stored_box[item])
# queries use the stored boxes, so recheck each hit against exact_box(item)
```

## box2d-023 — Stop propagating a dirty mark at the first ancestor that already has it

### Generic form
Before:
```text
for leaf in changed:
    node = leaf
    while node != NONE:
        atomic_or(flags[node], DIRTY)
        node = parent[node]
```
After:
```text
# invariant once all marking has finished: a marked node has only marked ancestors
for leaf in changed:
    node = leaf
    while node != NONE:
        if (atomic_load(flags[node]) & DIRTY) != 0: break
        previous = atomic_or(flags[node], DIRTY)
        if (previous & DIRTY) != 0: break       # another thread got here first
        node = parent[node]
```

## box2d-029 — Replace an unpredictable branch by loading from a valid dummy index and storing through a mask

### Generic form
Before:
```text
for i in 0..count:
    if needs_update[i]:
        child = first_child[i]
        value[i] = combine(value[child], value[child + 1])
```
After:
```text
# slot i is a safe source when no update is needed: the result is discarded
# precondition: value[] has one padding element, so i + 1 is readable
for i in 0..count:
    source = select(needs_update[i], first_child[i], i)
    candidate = combine(value[source], value[source + 1])
    value[i] = select(needs_update[i], candidate, value[i])
```

## box2d-030 — Guard a rare vector path with one test for all lanes, and a rare stage with one flag

### Generic form
Before:
```text
for block in blocks:
    apply_optional_effect(block)      # computed even where the coefficient is zero
```
After:
```text
any_active = false
for block in blocks:                  # during the preparation pass
    any_active = any_active or any(block.coefficient != 0)
if any_active:
    for block in blocks:
        if all(block.coefficient == 0): continue
        apply_optional_effect(block)
# precondition: the effect changes nothing where the coefficient is zero
```

## box2d-033 — Test a segment against boxes with its bounding box and one perpendicular axis

### Generic form
Before:
```text
# slab test: axis-parallel rays (direction == 0) need separate treatment
for axis in 0..2:
    t1 = (box.min[axis] - start[axis]) * inverse_direction[axis]
    t2 = (box.max[axis] - start[axis]) * inverse_direction[axis]
    near = max(near, min(t1, t2))     # near starts at 0
    far = min(far, max(t1, t2))       # far starts at 1
hit = near <= far
```
After:
```text
# once per segment; a zero-length segment gives normal (0, 0), which still works
normal = (-direction.y, direction.x)
abs_normal = (abs(normal.x), abs(normal.y))
segment_box = bounds(start, start + direction)
# per box:
offset = abs(dot(normal, start - box.center))
reach = dot(abs_normal, box.half_size)
hit = overlaps(segment_box, box) and offset <= reach
```

## box2d-034 — Iterate in the reduced space of a coupled group and apply the result once

### Generic form
Before:
```text
for row in rows:
    residual = dot(row.jacobian, state)
    change = clamp_step(row, residual)
    state += row.response * change
```
After:
```text
# coupling[j][i] = dot(rows[j].jacobian, rows[i].response), prepared once
for i in 0..row_count: residual[i] = dot(rows[i].jacobian, state)
for i in 0..row_count:
    change[i] = clamp_step(rows[i], residual[i])
    for j in i + 1..row_count:
        residual[j] += coupling[j][i] * change[i]
for i in 0..row_count: state += rows[i].response * change[i]
# equal in exact arithmetic; rounding differs
```

## box2d-035 — Replace a per-step exponential decay by a rational approximation

### Generic form
Before:
```text
for body in bodies:
    body.velocity *= exp(-body.damping * step)
```
After:
```text
# approximate: relative error grows with (damping * step) squared
# precondition: damping >= 0 and step >= 0
for body in bodies:
    body.velocity *= 1 / (1 + body.damping * step)
```

## box2d-036 — Bring both operands into one local frame before an iterative geometric query

### Generic form
Before:
```text
repeat until converged:
    p = to_world(frame_a, support(a, to_local(frame_a, direction)))
    q = to_world(frame_b, support(b, to_local(frame_b, -direction)))
    direction = next_direction(p, q)
return result(p, q)
```
After:
```text
relative = inverse(frame_a) * frame_b
for i in 0..b.count: local_b[i] = relative * b.points[i]
repeat until converged:
    p = support(a, direction)
    q = support(local_b, -direction)
    direction = next_direction(p, q)
return to_world(frame_a, result(p, q))
# rounding differs slightly from the world-space version
```

## box2d-037 — Store rotations as a cosine and sine pair and advance them without trigonometry

### Generic form
Before:
```text
angle += speed * step
c = cos(angle)
s = sin(angle)
```
After:
```text
# approximate for small (speed * step); the pair stays unit length
turn = speed * step
new_c = c - turn * s
new_s = s + turn * c
length = sqrt(new_c * new_c + new_s * new_s)       # always >= 1 for a unit input
c = new_c / length
s = new_s / length
```

## box2d-044 — Turn a four-way box overlap into a single vector compare

### Generic form
Before:
```text
hit = a.min_x <= b.max_x
  and a.min_y <= b.max_y
  and b.min_x <= a.max_x
  and b.min_y <= a.max_y
```
After:
```text
# box stored as four floats: [min_x, min_y, max_x, max_y]
lowers = [a.min_x, a.min_y, b.min_x, b.min_y]     # low half of a, low half of b
uppers = [b.max_x, b.max_y, a.max_x, a.max_y]     # high half of b, high half of a
hit = all_lanes(lowers <= uppers)
```

## box2d-045 — Choose encodings in which all-zero bytes are the neutral element

### Generic form
Before:
```text
# null is -1 and state holds an absolute position
if task.b != -1:
    push = compute(state[task.a], state[task.b])
    state[task.b].position += push * inverse_mass_b
else:
    push = compute(state[task.a], FIXED_STATE)
state[task.a].position -= push * inverse_mass_a
```
After:
```text
# null is index 0 and slot 0 is all zero: no movement so far, inverse mass 0
# state holds the change since the start of the step
push = compute(state[task.a], state[task.b])
delta_b = state[task.b].change + push * task.inverse_mass_b    # 0 for a null partner
state[task.a].change -= push * task.inverse_mass_a
if task.b != 0: state[task.b].change = delta_b      # do not touch the shared zero slot
```

## box2d-046 — Load whole records and transpose them instead of gathering field by field

### Generic form
Before:
```text
for field in 0..8:
    for lane in 0..8:
        wide[field][lane] = records[index[lane]].fields[field]
```
After:
```text
# a record is exactly 8 floats, aligned to 32 bytes
for lane in 0..8:
    row[lane] = load_vector(records[index[lane]])
wide = transpose_8x8(row)          # wide[field] holds that field for all lanes
```

## box2d-047 — Write back only the part of a record that the step modified

### Generic form
Before:
```text
wide = transpose(load records[index[0..8]])       # 8 fields each
wide.velocity = solve(wide)
rows = transpose(wide)
for lane in 0..8: store_8_floats(records[index[lane]], rows[lane])
```
After:
```text
# record layout: [velocity x, y, angular, flags | position change, rotation change]
wide = transpose(load records[index[0..8]])
wide.velocity = solve(wide)
rows = transpose_first_half(wide)                # 4 fields each
for lane in 0..8: store_4_floats(records[index[lane]], rows[lane])
```

## box2d-049 — Allocate the two children of a tree node side by side in one cache line

### Generic form
Before:
```text
# the two children may live anywhere in the pool
left = nodes[node.left]
right = nodes[node.right]
if overlaps(left.box, query): stack.push(node.left)
if overlaps(right.box, query): stack.push(node.right)
```
After:
```text
# children are allocated as a pair at an even index
# two nodes fill one cache-line-aligned line; the root's partner slot is unused
pair = node.first_child
if overlaps(nodes[pair].box, query): stack.push(pair)
if overlaps(nodes[pair + 1].box, query): stack.push(pair + 1)
# the sibling of any node except the root needs no lookup:
sibling = id ^ 1
```

## box2d-050 — Keep filter bits and payload out of traversal nodes and test them at the leaves

### Generic form
Before:
```text
# node = box, children, parent, category_bits, user_data
node = nodes[id]
if (node.category_bits & mask) == 0: continue
if not overlaps(node.box, query): continue
if is_leaf(node): report(node.user_data)
```
After:
```text
# node = box, packed child index and flags
# leaves[] = category_bits, user_data (parallel array)
node = nodes[id]
if not overlaps(node.box, query): continue
if is_leaf(node):
    leaf = leaves[node.leaf_index]
    if (leaf.category_bits & mask) != 0: report(leaf.user_data)
```

## box2d-053 — Move inactive records out of the arrays the hot loop walks

### Generic form
Before:
```text
for item in all_items:
    if not item.active: continue         # still loaded into cache
    simulate(item)
```
After:
```text
for item in active: simulate(item)
function deactivate(id):                 # precondition: id is in active
    i = position[id]
    position[id] = asleep.count
    asleep.push(active[i])
    last = active.pop()
    if last.id != id:
        active[i] = last
        position[last.id] = i
```

## box2d-058 — Rebuild a structure into a spare buffer with bump allocation, then swap

### Generic form
Before:
```text
for node in old_internal_nodes: pool.free(node)
function build(items):
    id = pool.allocate()          # any free slot, scattered in memory
    ...
```
After:
```text
# precondition: spare.capacity >= 2 * leaf_count
next = 0
function build(items):
    id = next
    next += 1
    write spare[id], then build the children right after it
    ...
build(all_items)
swap(nodes, spare)
node_count = next
```

## box2d-063 — Expand a search breadth-first into enough seeds, then run them in parallel

### Generic form
Before:
```text
search(root)          # one long serial traversal
```
After:
```text
queue = [root]        # empty input: queue is empty and nothing runs
done = []             # leaves reached during expansion
while queue is not empty and done.count + queue.count < SEED_TARGET:
    node = queue.pop_front()
    if is_leaf(node):
        done.push(node)
    else:
        for child in children(node): queue.push_back(child)
seeds = done + queue
parallel for i in 0..seeds.count:
    result[i] = search(seeds[i])
output = concatenate(result in seed order)      # not the serial visiting order
```

## box2d-066 — Let workers claim blocks by compare-and-swap, starting from staggered home positions

### Generic form
Before:
```text
next = atomic(0)               # one contended counter, reset for every stage
worker:
    loop:
        block = fetch_add(next, 1)
        if block >= block_count: break
        run(block)
```
After:
```text
# claimed[b] holds the number of the last stage that ran block b
worker(id, stage):
    b = home_index(id)         # evenly spread over the blocks; block_count > 0
    completed = 0
    for i in 0..block_count:
        if load(claimed[b]) == stage - 1:
            if compare_and_swap(claimed[b], stage - 1, stage):
                run(b)
                completed += 1
        b = b + 1 if b + 1 < block_count else 0
    fetch_add(completed_total, completed)      # one shared update per worker
```

## box2d-067 — Run one parallel loop over many lists with a table of prefix offsets

### Generic form
Before:
```text
for list in lists:
    parallel for item in list: process(item)      # a join after every list
```
After:
```text
total = 0
for k in 0..list_count:
    start[k] = total
    total += lists[k].count
start[list_count] = total                  # sentinel
parallel for block begin..end of 0..total:       # blocks are not empty
    k = 0
    while start[k + 1] <= begin: k += 1    # also steps over empty lists
    i = begin
    while i < end:
        for j in i..min(end, start[k + 1]): process(lists[k][j - start[k]])
        i = min(end, start[k + 1])
        k += 1
```

## box2d-069 — Collect parallel results in a bitset per worker and merge them with OR

### Generic form
Before:
```text
parallel for item in items:
    if interesting(item):
        lock(list)
        list.push(item.id)        # the order depends on timing
        unlock(list)
sort(list)
```
After:
```text
parallel for item in items on worker w:
    if interesting(item): set_bit(bits[w], item.id)       # bits start cleared
for w in 1..worker_count:
    for k in 0..word_count: bits[0][k] |= bits[w][k]
for k in 0..word_count:
    word = bits[0][k]
    while word != 0:
        handle(64 * k + count_trailing_zeros(word))
        word &= word - 1
```

## box2d-074 — Limit the number of refinement steps per item and carry on

### Generic form
Before:
```text
loop:
    event = earliest(events of all items)
    if event is NONE: break
    resolve(event)                 # may create new events for the same item
```
After:
```text
count[...] = 0
loop:
    event = earliest(events of items with count[item] < LIMIT)
    if event is NONE: break
    resolve(event)
    count[event.item] += 1
# jammed items keep a small remaining error until the next cycle
```

## box2d-076 — Save and restore state as raw arrays guarded by a layout fingerprint

### Generic form
Before:
```text
for body in bodies:
    write(body.x)
    write(body.y)
    write(body.angle)
    ...
...
```
After:
```text
header = (MAGIC, VERSION, fingerprint(record sizes and constants))
write(header)
write(bodies.count)
write_bytes(bodies.data, bodies.count * size_of(Body))
# reading
if read_header() != header: return INCOMPATIBLE
n = read_count()
if n < 0 or n * size_of(Body) > bytes_left: return CORRUPT
bodies.resize(n)
read_bytes(bodies.data, n * size_of(Body))
```

## box2d-078 — Wrap native vector instructions per platform instead of emulating a foreign set

### Generic form
Before:
```text
# kernel written against one instruction set, translated elsewhere by a library
d = fused_negate_multiply_add(a, b, c)      # slow emulation without the hardware feature
```
After:
```text
# simd_ops, one small version per target: AVX2, SSE2, NEON, scalar
function multiply_subtract(a, b, c): native_subtract(a, native_multiply(b, c))
# kernel
d = multiply_subtract(a, b, c)
# a fused operation rounds once and this one rounds twice: last bits may differ
```

## box2d-080 — Record the inputs of a deterministic system instead of its state

### Generic form
Before:
```text
each step:
    write(full copy of state)               # large, and shows no cause
```
After:
```text
on api_call(name, arguments):
    log.append(name, arguments)
each step:
    log.append(STEP, step_length)
    log.append(HASH, hash(state))
# replay
state = initial_state()
for entry in log:
    if entry is HASH: compare(entry.value, hash(state))
    else: apply(entry, state)
```
