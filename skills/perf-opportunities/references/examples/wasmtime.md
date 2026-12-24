# Before/after examples for wasmtime cards (25 cards)

Each `## <card id>` section holds one or more examples. A "Generic form" example is language-neutral pseudocode of the technique; the others are real changes, cut down to the lines that show the technique and distilled from the cited commits, not verbatim. Fetch one card's examples with:
awk '/^## wasmtime-NNN /{p=1;print;next} /^## /{p=0} p' wasmtime.md

## wasmtime-001 — Follow aliases to the original before you test for equality

### Generic form
Before:
```text
// alias_of[x] is another entry, or none
function merge_inputs(inputs):
    first = inputs[0]
    for v in inputs:
        if v != first:           // two names for one thing look different
            return new_join(inputs)
    return first
```
After:
```text
function resolve(x):             // links never form a cycle
    while alias_of[x] is not none:
        x = alias_of[x]
    return x

function merge_inputs(inputs):   // inputs is not empty
    first = resolve(inputs[0])
    for v in inputs:
        if resolve(v) != first:
            return new_join(inputs)
    return first                 // the join becomes an alias of first
```

## wasmtime-002 — Number an ordered list with gaps and renumber everything when a repair gets long

### Generic form
Before:
```text
// numbers were given out in steps of 10
function insert_after(prev, item):
    link(prev, item)
    n = prev.number + 1
    cur = item
    while cur is not none and (cur is item or cur.number < n):
        cur.number = n             // may walk through all crowded items
        n += 1
        cur = cur.next
```
After:
```text
function insert_after(prev, item):
    link(prev, item)
    n = prev.number + 1
    limit = prev.number + 100
    cur = item
    while cur is not none and (cur is item or cur.number < n):
        if n > limit:
            renumber_all(step = 10)    // new gaps everywhere
            return
        cur.number = n
        n += 1
        cur = cur.next
```

## wasmtime-003 — Test "is an ancestor of" with two integer compares

### Generic form
Before:
```text
function is_ancestor(a, b):       // a node counts as its own ancestor
    while b is not none:
        if b == a:
            return true
        b = parent[b]
    return false
```
After:
```text
// preparation: children have larger numbers than their parents
order = nodes in depth-first order from the root
for i in 0..order.length:
    first[order[i]] = i;  last[order[i]] = i
for i in order.length - 1 down to 1:         // children before parents
    p = parent[order[i]]
    last[p] = max(last[p], last[order[i]])

function is_ancestor(a, b):       // a node counts as its own ancestor
    return first[a] <= first[b] and first[b] <= last[a]
```

## wasmtime-004 — In nested data, check each item only against its nearest enclosing one

### Generic form
Before:
```text
// spans either nest or are apart; same start or end is allowed
for i in 0..spans.length:
    for j in 0..spans.length:
        if i != j and encloses(spans[j], spans[i]):
            if spans[i].level <= spans[j].level:
                report conflict
```
After:
```text
// spans either nest or are apart, no two are equal;
// levels must rise strictly from outside to inside
sort spans by start, then by end descending      // outer ones first
stack = empty
for s in spans:
    while stack not empty and not encloses(stack.top, s):
        stack.pop()
    if stack not empty and s.level <= stack.top.level:
        report conflict           // stop here: later spans may rely on it
        return
    stack.push(s)
```

## wasmtime-006 — Leave a scope by making its entries invalid, not by deleting them

### Generic form
Before:
```text
function enter():   scopes.push(empty list)
function leave():
    for key in scopes.pop():         // one deletion per entry
        map.remove(key)
function insert(key, value):         // key has no valid entry yet
    map.put(key, value)
    scopes.top.append(key)
function find(key):  return map.get(key)
```
After:
```text
next_gen = 0;  gen_at = [0]          // one number per open depth
function enter():   next_gen += 1;  gen_at.push(next_gen)
function leave():   gen_at.pop()
function insert(key, value):         // key has no valid entry yet
    d = gen_at.length - 1
    map.put(key, { value, depth: d, gen: gen_at[d] })
function find(key):
    e = map.get(key)
    if e is none or e.depth >= gen_at.length or gen_at[e.depth] != e.gen:
        return none
    return e.value
```

## wasmtime-009 — Simplify each expression when it is created and look it up before adding it

### Generic form
Before:
```text
nodes = [make(op, a, b) for each source expression]
do:
    changed = fold_constants(nodes)          // each walks all nodes
    changed = remove_duplicates(nodes) or changed
    changed = apply_identities(nodes) or changed
while changed
```
After:
```text
function add_node(op, a, b):                 // a and b are finished nodes
    if a and b are constants:
        return constant(evaluate(op, a, b))
    if op == ADD and b is constant 0:        // simpler form is always better
        return a
    n = seen.get((op, a, b))
    if n is none:
        n = append_node(op, a, b)
        seen.put((op, a, b), n)
    return n

nodes = [add_node(op, a, b) for each source expression, operands first]
```

## wasmtime-010 — Clean up the end of the output while you write it

### Generic form
Before:
```text
for block in blocks:
    start[block] = out.length
    emit_all(out, block.code)
    emit(out, JUMP, block.next)
remove_jumps_to_next(out)               // moves all code behind each one
recompute_positions(out, start)
```
After:
```text
tail = none                             // jump that ends the output, if any
for block in blocks:                    // each jump waits for its target
    if tail is not none and tail.target == block:
        out.length = tail.position      // drop the jump, nothing follows it
    tail = none
    start[block] = out.length
    emit_all(out, block.code)
    tail = { position: out.length, target: block.next }
    emit(out, JUMP, block.next)         // targets are filled in at the end
```

## wasmtime-011 — Keep the earliest deadline of open references instead of measuring twice

### Generic form
Before:
```text
all references are short
do:
    positions = layout(items)
    changed = false
    for r in references:
        if r is short and distance(r, positions) > REACH:
            make r long                     // moves all later items
            changed = true
while changed
```
After:
```text
deadline = infinity                         // over all open short references
for block in blocks:
    room = block.size + relay_size * (open.length + block.refs + 1)
    if out.length + room > deadline:
        emit relays for all open references     // long form, never expires
        open.clear()
        deadline = infinity
    bind(block)                             // completes references to it
    for each reference r written while emitting block:
        open.add(r)
        deadline = min(deadline, r.position + REACH)
```

## wasmtime-013 — Move the survivors to a fresh area instead of releasing the dead

### Generic form
Before:
```text
for obj in all_objects:                  // also visits every dead object
    if not obj.marked:                   // marked by a pass before
        free_list.insert(obj.start, obj.size)
```
After:
```text
function move(obj):
    if obj.forward is none:              // first time seen
        obj.forward = copy obj to other[next];  next += obj.size
        obj.forward.forward = none
    return obj.forward

next = 0;  scan = 0
for root in roots:
    root.ref = move(root.ref)            // no root or field is null here
while scan < next:                       // copied but not scanned yet
    obj = other[scan]
    for field in reference fields of obj:
        obj[field] = move(obj[field])
    scan += obj.size
swap(active, other)
```

## wasmtime-016 — Leave a cheap note and build the full context only when someone asks

### Generic form
Before:
```text
function enter(callee):
    ctx = registry.create(callee, current)   // table entry, allocation
    old = current;  current = ctx
    callee.run()
    current = old
    registry.remove(ctx)
```
After:
```text
function enter(callee):
    note = { callee, parent: current_note, ctx: none }   // on the stack
    current_note = note
    callee.run()                             // also reset when it fails
    current_note = note.parent
    if note.ctx is not none:
        registry.remove(note.ctx)

function get_context(note):                  // rare
    if note is none:  return root_context
    if note.ctx is none:
        note.ctx = registry.create(note.callee, get_context(note.parent))
    return note.ctx
```

## wasmtime-024 — Choose between cleaning and growing by the size of the last survivors

### Generic form
Before:
```text
function make_room(size):
    if heap.capacity < LIMIT:
        grow(heap)                       // garbage fills all memory first
    else:
        collect(heap)
```
After:
```text
function make_room(size):
    if heap.capacity > 2 * heap.live_after_last:
        collect(heap)
        heap.live_after_last = heap.used
        if heap.capacity - heap.used >= size:
            return ok
    while heap.capacity - heap.used < size:
        if heap.capacity >= LIMIT:
            return out_of_memory
        heap.capacity = min(LIMIT, max(1, heap.capacity * 2))
    return ok
```

## wasmtime-026 — Do not count references that live only on the stack

### Generic form
Before:
```text
function use_local(obj):
    obj.count += 1                       // for every copy in a variable
    work(obj)
    obj.count -= 1
    if obj.count == 0:  free(obj)
```
After:
```text
function use_local(obj):                 // obj comes from the heap or a caller
    if table.is_full():
        sweep(references found on the stack, obj)
    obj.count += 1;  table.append(obj)   // once when it enters running code
    work(obj)                            // copies inside are not counted

function sweep(live):
    old = table.take_all()
    for obj in live without duplicates:
        obj.count += 1;  table.append(obj)
    for obj in old:
        obj.count -= 1
        if obj.count == 0:  free(obj)
```

## wasmtime-031 — Prefer the free slot that last held the same thing

### Generic form
Before:
```text
function take_slot(kind):
    slot = free.pop_first()                // any slot
    if slot.kind != kind:
        prepare(slot, kind)                // almost always needed
    return slot
```
After:
```text
// MAX_WARM limits how many unused slots stay prepared
function take_slot(kind):
    if free_by_kind[kind] not empty:
        slot = free_by_kind[kind].newest()
    else if warm_count > MAX_WARM or no cold slot is free:
        slot = warm.oldest()               // give up another kind's slot
    else:
        slot = cold.first()
    remove slot from its lists             // no free slot at all: fail
    if slot.kind != kind:
        prepare(slot, kind)
    return slot
```

## wasmtime-034 — Put the default at the end of the table and clamp the index to it

### Generic form
Before:
```text
function handler_for(key):              // key is unsigned
    if key >= table.length:
        return default_handler
    return table[key]
```
After:
```text
// table has one more entry: table[last] = default_handler
last = table.length - 1

function handler_for(key):              // key is unsigned
    return table[min(key, last)]        // min without a branch
```

## wasmtime-038 — Split scattered cases into runs, search the run, then index

### Generic form
Before:
```text
function find(value):
    for (v, target) in cases:            // one compare per case
        if v == value:
            return target
    return default_target
```
After:
```text
// runs: sorted, no overlap, each has first and targets[];
// gaps lie between runs
function find(value):
    lo = 0;  hi = runs.length
    while lo < hi:                       // first run that starts after value
        mid = (lo + hi) / 2              // rounds down
        if runs[mid].first <= value:  lo = mid + 1
        else:                         hi = mid
    if lo == 0:
        return default_target
    k = value - runs[lo - 1].first
    return runs[lo - 1].targets[k] if k < runs[lo - 1].targets.length else default_target
```

## wasmtime-040 — Turn a list of rules into a decision tree

### Generic form
Before:
```text
for rule in rules:                       // highest precedence first
    if node.op == rule.op and node.size == rule.size and rule.matches(node):
        return rule.apply(node)
return none
```
After:
```text
// built once: rules_by[op][size] holds the fitting rules, precedence kept
for rule in rules_by[node.op][node.size]:
    if rule.matches(node):               // only the remaining condition
        return rule.apply(node)
return none
```

## wasmtime-044 — Build on a result that is still needed anyway

### Generic form
Before:
```text
sum = a + b
p = table + a + b + 64           // a and b must stay alive until here
use(sum, load(p))
```
After:
```text
sum = a + b                      // a and b may be dropped after this
p = table + sum + 64
use(sum, load(p))
```

## wasmtime-058 — Check that a buffer holds one value by comparing blocks

### Generic form
Before:
```text
function all_equal_to(buf, v):
    for i in 0..buf.length:
        if buf[i] != v:
            return false
    return true
```
After:
```text
pattern = array of 4096 bytes, all v        // built once

function all_equal_to_v(buf):
    pos = 0
    while pos < buf.length:
        n = min(4096, buf.length - pos)
        if not equal_bytes(buf + pos, pattern, n):
            return false
        pos += n
    return true                              // also for an empty buffer
```

## wasmtime-065 — Clear the first part of a buffer by hand and give the rest back

### Generic form
Before:
```text
function reset(region):
    discard_pages(region.base, region.size)     // next touch faults again
```
After:
```text
// KEEP is a multiple of the page size; the region is private zeroed memory
function reset(region):
    kept = min(KEEP, region.size)
    fill(region.base, 0, kept)                  // pages stay present
    if region.size > kept:
        discard_pages(region.base + kept, region.size - kept)
```

## wasmtime-067 — Put a small description of the contents into the object header

### Generic form
Before:
```text
function scan(obj):
    info = info_by_type.get(obj.type)        // hash lookup per object
    for offset in info.offsets:
        visit(obj, offset)
```
After:
```text
// bit i of map: word i after the header is a reference
function scan(obj):
    if obj.header.wide:                      // rare: too many fields
        for offset in info_by_type.get(obj.type).offsets:
            visit(obj, offset)
        return
    map = obj.header.map
    while map != 0:
        i = count_trailing_zeros(map)
        visit(obj, HEADER_SIZE + i * 4)
        map = map & (map - 1)                // clears the lowest set bit
```

## wasmtime-082 — Store with fast compression and improve entries that prove useful

### Generic form
Before:
```text
function store(key, data):
    write_file(key, compress(data, level = 20))     // the caller waits
```
After:
```text
function store(key, data):
    write_file(key, compress(data, level = 3))
function on_hit(key):
    background.send(key)                 // may be dropped when busy
// low-priority thread
function improve(key):
    s = stats(key);  s.uses += 1
    if s.uses >= THRESHOLD and s.level < 20:
        data = decompress(read_file(key))
        write_file(temp, compress(data, level = 20))
        rename(temp, key)                // readers see old or new, not half
        s.level = 20
    save(s)
```

## wasmtime-092 — Ask the system which pages changed and restore only those

### Generic form
Before:
```text
function reset(mem, image):
    copy(mem, image, mem.length)                // also unchanged pages
```
After:
```text
function reset(mem, image):
    at = 0
    while at < mem.length:
        // up to 64 runs of written pages from position at, and where the
        // scan stopped; that point always lies behind at
        runs, at = scan_written_pages(mem, at, max_runs = 64)
        for run in runs:
            copy(mem + run.start, image + run.start, run.length)
    mark all pages as not written
```

## wasmtime-094 — Let neighbours serve as each other's guard zone

### Generic form
Before:
```text
// each region is followed by a guard of the full reach
slot_step = region_size + guard_size
address(i) = base + i * slot_step
```
After:
```text
// keys 0..k-1 take turns; a user of slot i may access only key i % k
// sizes are multiples of the page size
slot_step = max(region_size,
                round_up_to_page((region_size + guard_size) / k))
address(i) = base + i * slot_step
key(i) = i % k                // the next slot with the same key starts
                              // at least region + guard further on
                              // the area ends with one full guard
```

## wasmtime-095 — Capture a stack trace once and pass it along with the error

### Generic form
Before:
```text
function layer(n):
    result = n == 0 ? new_error("failed") : layer(n - 1)
    if result is error:
        result.trace = capture_stack()       // again in each layer
    return result
```
After:
```text
function layer(n):
    result = n == 0 ? new_error("failed") : layer(n - 1)
    if result is error and result.trace is none:
        result.trace = capture_stack()       // deepest layer only;
    return result                            // the before form keeps the outermost
```

## wasmtime-096 — Walk only your own frames through a simple chain

### Generic form
Before:
```text
function trace():
    out = empty list
    for frame in unwind_all_frames():        // reads tables per frame
        if is_ours(frame.code_address):
            out.append(frame.code_address)
    return out
```
After:
```text
// at each change between foreign and own code a record is kept:
// { exit_frame, entry_frame, older_record }
function trace(record):
    out = empty list
    while record is not none:
        f = record.exit_frame                // newest own frame
        while f != record.entry_frame:       // one past the oldest own frame
            out.append(f.return_address)
            f = f.caller_frame
        record = record.older_record
    return out
```
