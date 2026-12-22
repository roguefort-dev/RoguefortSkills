# Before/after examples for entt cards (32 cards)

Each `## <card id>` section holds one or more examples. A "Generic form" example is language-neutral pseudocode of the technique; the others are real changes, cut down to the lines that show the technique and distilled from the cited commits, not verbatim. Fetch one card's examples with:
awk '/^## entt-NNN /{p=1;print;next} /^## /{p=0} p' entt.md

## entt-002 — Update a list and drop finished items in one backward pass

### Generic form
Before:
```text
update_all():
    any_done = false
    for i in 0..items.length:
        if step(items[i]):              // true when the item has finished
            items[i].done = true
            any_done = true
    if any_done:
        items = filter(items, item -> not item.done)
```
After:
```text
update_all():                           // step must not add items here
    kept = items.length
    for i in items.length - 1 down to 0:
        if step(items[i]):
            kept = kept - 1
            swap(items[i], items[kept])
    items.truncate(kept)
// by design, items run last to first and the survivors change order
```

## entt-003 — Sort small keys, then move the payloads along the cycles of the permutation

### Generic form
Before:
```text
sort_table(less):
    copy = copy_of(ids)                         // extra array
    sort(copy, less)
    for i in 0..count:
        if ids[i] != copy[i]:
            swap_rows(where[ids[i]], where[copy[i]])   // updates ids, where and values
```
After:
```text
sort_table(less):                    // less reads values through where, unchanged so far
    sort(ids, less)                  // where[] still holds the old positions
    for p in 0..count:
        curr = p
        next = where[ids[curr]]
        while curr != next:
            following = where[ids[next]]
            swap(values[next], values[following])
            where[ids[curr]] = curr
            curr = next
            next = following
```

## entt-004 — Copy another list's order with swaps instead of a comparison sort

### Generic form
Before:
```text
follow(a, b):
    rank = list of INFINITY, one per possible id
    for i in 0..b.count:
        rank[b.ids[i]] = i
    sort(a.ids, (x, y) -> rank[x] < rank[y])
    rebuild_index(a)
```
After:
```text
follow(a, b):
    front = 0
    for i in 0..b.count:
        id = b.ids[i]
        if a.contains(id):
            if a.ids[front] != id:
                a.swap_rows(front, a.where[id])
            front = front + 1
    return front                // rows 0..front follow b
// by design, rows that are missing in b end up behind in no particular order
```

## entt-007 — Let the caller choose the sort algorithm that fits the data

### Generic form
Before:
```text
sort_table(less):
    general_sort(ids, less)
```
After:
```text
insertion_sort(list, less):
    for i in 1..list.length:
        value = list[i]
        j = i
        while j > 0 and less(value, list[j - 1]):
            list[j] = list[j - 1]
            j = j - 1
        list[j] = value

sort_table(less, algorithm = general_sort):
    algorithm(ids, less)
// per frame, almost sorted already:  sort_table(by_depth, insertion_sort)
```

## entt-008 — Gather the doomed items into one range, then delete the range table by table

### Generic form
Before:
```text
destroy_all(ids):
    for id in ids:
        for t in 0..tables.length:
            tables[t].remove_if_present(id)
        release(id)
```
After:
```text
destroy_all(ids):                        // ids are live and unique
    live.move_to_front(ids)              // swaps only, linear in ids.length
    batch = live.ids[0..ids.length]      // a view of the list, not a copy
    for t in 0..tables.length:
        tables[t].remove_range(batch)
    live.release_range(batch)
```

## entt-010 — Give each type a small sequential number and index an array with it

### Generic form
Before:
```text
pool_for(type):
    for p in 0..pools.length:
        if pools[p].type_hash == type.hash:
            return pools[p]
    return pools.append(new_pool(type))
```
After:
```text
// index_of(type) returns 0, 1, 2, ... in order of first use
pool_for(type):
    i = index_of(type)
    if i >= pools.length:
        pools.resize(i + 1, fill = NULL)
    if pools[i] == NULL:
        pools[i] = new_pool(type)
    return pools[i]
```

## entt-011 — Save the list head with the data instead of rebuilding the list on load

### Generic form
Before:
```text
restore(saved):
    slots = copy(saved.slots)
    free_head = NONE
    for i in slots.length - 1 down to 0:
        if is_free(i, slots[i]):
            slots[i] = link_to(free_head)
            free_head = i
```
After:
```text
restore(saved):
    slots = copy(saved.slots)        // links between free slots come along
    free_head = saved.free_head
// by design, free slots are reused in the saved order, not in ascending order
```

## entt-012 — Walk tables in lockstep while their ids agree, then fall back

### Generic form
Before:
```text
for p in 0..a.count:
    id = a.ids[p]
    if b.contains(id):
        visit(id, a.values[p], b.values[b.where[id]])
```
After:
```text
p = 0
while p < a.count and p < b.count and a.ids[p] == b.ids[p]:
    visit(a.ids[p], a.values[p], b.values[p])
    p = p + 1
while p < a.count:
    id = a.ids[p]
    if b.contains(id):
        visit(id, a.values[p], b.values[b.where[id]])
    p = p + 1
```

## entt-016 — Compact by filling known holes from the end in one pass

### Generic form
Before:
```text
compact():                             // stable shift
    out = 0
    for p in 0..count:
        if not is_dead(ids[p]):
            ids[out] = ids[p]
            where[ids[out]] = out
            out = out + 1
    count = out
```
After:
```text
// trim(end): lower end while end > 0 and ids[end - 1] is dead, then return it
compact():                             // by design, survivors are reordered
    end = trim(count)
    p = hole
    hole = NONE
    while p != NONE:
        next = next_hole(ids[p])       // read the link before overwriting it
        if p < end:
            end = end - 1
            ids[p] = ids[end]          // move the value along with it
            where[ids[p]] = p
            end = trim(end)
        p = next
    count = end
```

## entt-017 — Maintain a join result as members change instead of recomputing it

### Generic form
Before:
```text
each_match(visit):                    // runs every tick
    for id in a:
        if b.contains(id):
            visit(id)
```
After:
```text
// matches starts with the result of one full query
on_added(id):                         // called after id was added to a or b
    if a.contains(id) and b.contains(id):
        matches.add(id)               // no effect if already present

on_removed(id):                       // called when id leaves a or b
    matches.discard(id)               // no effect if absent

each_match(visit):                    // by design, order may differ
    for id in matches:
        visit(id)
```

## entt-019 — Take a queue as a batch and clear it once

### Generic form
Before:
```text
publish():
    n = queue.length                  // events added meanwhile wait for the next call
    for k in 0..n:
        event = queue[0]
        queue.remove_at(0)            // shifts all the remaining events
        deliver(event)
```
After:
```text
publish():
    batch = queue
    queue = []                        // listeners append here
    for k in 0..batch.length:
        deliver(batch[k])
```

## entt-020 — Copy the check value into the index so one load answers the membership test

### Generic form
Before:
```text
contains(handle):
    p = where[handle & INDEX_MASK]
    if p == NONE:
        return false
    return packed[p] == handle          // second, dependent load
```
After:
```text
// where[i] = version bits of the member | its position; EMPTY = all bits set
// handles never carry the all-ones version, positions are always < INDEX_MASK
contains(handle):
    entry = where[handle & INDEX_MASK]
    // equal version bits cancel out, leaving the position
    return ((handle & ~INDEX_MASK) xor entry) < INDEX_MASK      // unsigned compare
```

## entt-021 — Store the row positions with each cached match

### Generic form
Before:
```text
each_match(visit):
    for id in matches:
        visit(a.values[a.where[id]], b.values[b.where[id]])
```
After:
```text
// matches[k] = {id, pa, pb}; pa and pb are the rows of id in a and b
each_match(visit):
    for k in 0..matches.length:
        visit(a.values[matches[k].pa], b.values[matches[k].pb])

on_removing_from_a(id):               // before the swap-and-pop in a
    last = a.ids[a.count - 1]
    if matches.contains(last):
        matches.get(last).pa = a.where[id]
    matches.discard(id)
// the same hook exists for b; sorting a or b discards the cached matches
```

## entt-023 — Do not resolve again when the context is the same

### Generic form
Before:
```text
copy_into(context, other):
    return box{
        value: other.value,
        context: context,
        descriptor: resolve(context, other.type)
    }
```
After:
```text
copy_into(context, other):
    same = context == other.context
    return box{
        value: other.value,
        context: context,
        descriptor: same ? other.descriptor : resolve(context, other.type)
    }
```

## entt-028 — Split a mixed-source batch into one loop per source

### Generic form
Before:
```text
create_many(n):
    out = []
    for i in 0..n:
        if free_head != NONE:
            out.append(take_from_free_list())
        else:
            slots.append(slots.length)          // may grow each time
            out.append(slots.length - 1)
    return out
```
After:
```text
create_many(n):
    out = []
    while out.length < n and free_head != NONE:
        out.append(take_from_free_list())
    first = slots.length
    slots.resize(first + (n - out.length))      // grow once
    for slot in first..slots.length:
        slots[slot] = slot
        out.append(slot)
    return out
```

## entt-031 — Check one key against the smallest extent, then use unchecked lookups

### Generic form
Before:
```text
in_all(tables, id):
    for t in 0..tables.length:
        if id >= tables[t].extent or tables[t].where[id] == NONE:
            return false
    return true
```
After:
```text
// smallest = minimum of tables[t].extent, computed before the loop over the ids
in_all(tables, id):                    // tables is not empty
    if id >= smallest:
        return false
    for t in 0..tables.length:
        if tables[t].where[id] == NONE:
            return false
    return true
```

## entt-033 — Apply a batch table by table, not item by item

### Generic form
Before:
```text
remove_from_all(items, tables):
    for id in items:
        for t in 0..tables.length:
            tables[t].remove_if_present(id)
```
After:
```text
remove_from_all(items, tables):
    for t in 0..tables.length:
        // the table whose own list is being iterated must change last
        if tables[t].ids is items:
            swap(tables[t], tables[tables.length - 1])
        tables[t].remove_range(items)
```

## entt-038 — Read the driving column through the cursor and look up only the others

### Generic form
Before:
```text
for p in 0..a.count:
    id = a.ids[p]
    if b.contains(id):
        visit(a.values[a.where[id]], b.values[b.where[id]])
```
After:
```text
for p in 0..a.count:
    id = a.ids[p]
    if b.contains(id):
        visit(a.values[p], b.values[b.where[id]])
```

## entt-039 — Overwrite with a move when the old value is about to die

### Generic form
Before:
```text
erase(p):
    last = count - 1
    swap(values[p], values[last])        // three moves
    destroy(values[last])
    count = last
```
After:
```text
erase(p):
    last = count - 1
    if p != last:
        values[p] = move(values[last])   // one move
    destroy(values[last])
    count = last
```

## entt-041 — Put an element in its final place instead of placing and then swapping

### Generic form
Before:
```text
create_with_id(wanted):              // ids 0..n exist, wanted >= n
    while ids.length < wanted:
        append_dead(ids.length)
    append_dead(wanted)
    swap_entries(ids.length - 1, live)       // bring it to the live prefix
    live = live + 1
```
After:
```text
create_with_id(wanted):              // ids 0..n exist, wanted >= n
    fresh = ids.length
    displaced = live < fresh ? ids[live] : NONE
    ids.resize(wanted + 1)
    set_entry(live, wanted)                  // writes ids[] and where[]
    for id in fresh..wanted:
        set_entry(id == live ? wanted : id, id)
    if displaced != NONE:
        set_entry(wanted, displaced)
    live = live + 1
```

## entt-043 — Do not hash a key that is already a hash

### Generic form
Before:
```text
bucket_of(id):                       // id = hash(name), computed earlier
    return mix(id) & (bucket_count - 1)
```
After:
```text
bucket_of(id):
    return id & (bucket_count - 1)
// by design, entries can land in other buckets than before
```

## entt-045 — Hash constant strings at compile time and compare integers at run time

### Generic form
Before:
```text
find_resource("player_texture")

find_resource(name):
    return table.get(hash(name))        // walks the characters on every call
```
After:
```text
PLAYER_TEXTURE = compile_time_hash("player_texture")

find_resource(PLAYER_TEXTURE)

find_resource(id):
    return table.get(id)
```

## entt-048 — Use one operation function per type instead of a set of function pointers

### Generic form
Before:
```text
box = {copy_fn, move_fn, destroy_fn, compare_fn, value}

destroy(box):
    box.destroy_fn(box.value)
```
After:
```text
box = {operate, value}

operate_for_type_T(operation, value, other):
    switch operation:
        COPY:    return copy_T(value, other)
        MOVE:    return move_T(value, other)
        DESTROY: return destroy_T(value)
        COMPARE: return equal_T(value, other)

destroy(box):
    box.operate(DESTROY, box.value, NONE)
```

## entt-049 — Pair a sparse index with a packed array so lookup and iteration are both cheap

### Generic form
Before:
```text
// payload[id] is a slot per possible id; used[id] says if it is live
for id in 0..capacity:
    if used[id]:
        visit(id, payload[id])
```
After:
```text
// where[id] = position in the packed arrays, or NONE
// ids[p] and values[p] hold the member at position p, for p in 0..count
for p in 0..count:
    visit(ids[p], values[p])

lookup(id):
    p = where[id]
    return p == NONE ? NONE : values[p]
// by design the visiting order is insertion order, changed by removals, not id order
```

## entt-051 — Grow a packed array by adding fixed-size pages instead of reallocating it

### Generic form
Before:
```text
push(value):
    if count == capacity:
        bigger = allocate(max(1, capacity * 2))
        for i in 0..count:
            bigger[i] = move(items[i])      // every element changes address
        release(items)
        items = bigger
        capacity = max(1, capacity * 2)
    items[count] = value
    count = count + 1
```
After:
```text
// PAGE is a power of two; pages starts empty
push(value):
    if count == pages.length * PAGE:
        pages.append(allocate(PAGE))        // existing elements stay where they are
    pages[count / PAGE][count & (PAGE - 1)] = value
    count = count + 1

at(i):                                      // precondition: i < count
    return pages[i / PAGE][i & (PAGE - 1)]
```

## entt-052 — Store membership only when the attached value carries no data

### Generic form
Before:
```text
tag(id):
    where[id] = count
    ids[count] = id
    values[count] = EMPTY_VALUE         // an allocated array of meaningless values
    count = count + 1
```
After:
```text
tag(id):
    where[id] = count
    ids[count] = id
    count = count + 1
// reading the value of a tagged id returns the constant EMPTY_VALUE
```

## entt-053 — Keep hash-map entries in a packed array and chain them by index

### Generic form
Before:
```text
insert(key, value):                   // key is not present
    node = allocate_node(key, value)
    b = hash(key) mod bucket_count
    node.next = bucket[b]
    bucket[b] = node

each(visit):
    for b in 0..bucket_count:
        for (node = bucket[b]; node != NULL; node = node.next):
            visit(node.key, node.value)
```
After:
```text
insert(key, value):                   // key is not present; bucket_count is a power of two
    b = hash(key) & (bucket_count - 1)
    entries.append({next: bucket[b], key, value})
    bucket[b] = entries.length - 1
    if entries.length > bucket_count * MAX_LOAD:
        rebuild_buckets(bucket_count * 2)

each(visit):                          // by design another order than the bucket walk
    for i in 0..entries.length:
        visit(entries[i].key, entries[i].value)
```

## entt-056 — Keep live items as a prefix and recycle the tail

### Generic form
Before:
```text
// free slots are interleaved with live ones and marked
each_live(visit):
    for p in 0..items.length:
        if is_live(items[p]):
            visit(items[p])

live_count():
    n = 0
    for p in 0..items.length:
        n = n + (is_live(items[p]) ? 1 : 0)
    return n
```
After:
```text
// items[0..live] are in use, items[live..] are free
release(p):                         // precondition: p < live
    live = live - 1
    swap(items[p], items[live])     // also swap their index entries

each_live(visit):                   // by design, order changes after a release
    for p in 0..live:
        visit(items[p])

live_count():
    return live
```

## entt-057 — Keep matching rows in the same leading positions of several arrays

### Generic form
Before:
```text
for p in 0..a.count:
    id = a.ids[p]
    if b.contains(id):
        update(a.values[p], b.values[b.where[id]])
```
After:
```text
// rows 0..matched of a and b hold the same ids in the same order
on_insert(id):                     // called after id was added to a or to b
    if a.contains(id) and b.contains(id):
        a.swap_rows(a.where[id], matched)
        b.swap_rows(b.where[id], matched)
        matched = matched + 1
// removal is the mirror image: matched = matched - 1, then swap the row to position matched

for p in 0..matched:               // by design, same pairs in another order
    update(a.values[p], b.values[p])
```

## entt-066 — Find the used pages from the live items when shrinking

### Generic form
Before:
```text
shrink():
    for k in 0..pages.length:
        used = false
        for j in 0..PAGE:                   // reads whole pages
            used = used or (pages[k] != NULL and pages[k][j] != NONE)
        if not used:
            release_page(k)                 // sets pages[k] = NULL; no-op if already NULL
```
After:
```text
shrink():
    kept = list of NULL, pages.length long
    claimed = 0
    for i in 0..ids.length:
        k = ids[i] / PAGE
        if pages[k] != NULL:
            kept[k] = pages[k]
            pages[k] = NULL
            claimed = claimed + 1
            if claimed == pages.length:
                break
    for k in 0..pages.length:
        release_page(k)                     // only unclaimed pages are left here
    pages = kept
```

## entt-069 — Make synchronisation opt-in when most users run a single thread

### Generic form
Before:
```text
next_id = atomic(0)

make_id():
    return next_id.fetch_add(1)
```
After:
```text
if BUILD_WITH_THREADS:
    next_id = atomic(0)
else:
    next_id = 0

make_id():
    id = next_id
    next_id = next_id + 1       // one atomic fetch-and-add in the threaded build
    return id
```

## entt-070 — Derive a parallel schedule from declared reads and writes

### Generic form
Before:
```text
run_all(tasks):
    for t in 0..tasks.length:
        run(tasks[t])
```
After:
```text
build(tasks):
    for r in each resource:
        writer = NONE
        readers = []
        for t in tasks that use r, in order:
            if t writes r:
                for s in (readers.empty() ? [writer] : readers):
                    add_edge(s, t)          // add_edge ignores NONE
                writer = t
                readers = []
            else:
                add_edge(writer, t)
                readers.append(t)
    return transitive_reduction(edges)
// a task starts when all its predecessors are done; build runs once
```
