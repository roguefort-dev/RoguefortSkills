# Before/after examples for esbuild cards (31 cards)

Each `## <card id>` section holds one or more examples. A "Generic form" example is language-neutral pseudocode of the technique; the others are real changes, cut down to the lines that show the technique and distilled from the cited commits, not verbatim. Fetch one card's examples with:
awk '/^## esbuild-NNN /{p=1;print;next} /^## /{p=0} p' esbuild.md

## esbuild-002 — Remember the last suffix tried for each colliding name

### Generic form
Before:
```text
// used: set of taken names
function unique(name):
    if name in used:
        n = 2
        while name + text(n) in used:
            n = n + 1
        name = name + text(n)
    add name to used
    return name
```
After:
```text
// count: map from taken name to last suffix tried, starts empty
function unique(name):
    if name in count:
        base = name
        n = count[base]
        repeat:
            n = n + 1
            name = base + text(n)
        until name not in count
        count[base] = n
    count[name] = 1
    return name
```

## esbuild-003 — Mark finished nodes so cycle detection visits each edge once

### Generic form
Before:
```text
function has_cycle(node, path):       // path: nodes from the root to here
    if node in path: return true
    for next in edges[node]:
        if has_cycle(next, path + [node]): return true
    return false
```
After:
```text
// state[node] starts as UNSEEN for every node
function has_cycle(node):
    if state[node] == ON_PATH: return true
    if state[node] == FINISHED: return false
    state[node] = ON_PATH
    for next in edges[node]:
        if has_cycle(next): return true
    state[node] = FINISHED
    return false
```

## esbuild-004 — Convert offsets to line numbers from the last position, not from the start

### Generic form
Before:
```text
function line_of(offset):
    line = 0
    for i in 0..offset:
        if text[i] == NEWLINE: line = line + 1
    return line
```
After:
```text
// cursor and line start at 0 and persist between calls
function line_of(offset):              // 0 <= offset <= length(text)
    while cursor < offset:
        if text[cursor] == NEWLINE: line = line + 1
        cursor = cursor + 1
    while cursor > offset:
        cursor = cursor - 1
        if text[cursor] == NEWLINE: line = line - 1
    return line
```

## esbuild-005 — Walk long one-sided chains with a reused explicit stack

### Generic form
Before:
```text
function visit(node):
    if node is a leaf: return leaf_value(node)
    left = visit(node.left)            // depth equals chain length
    right = visit(node.right)
    return combine(node.op, left, right)
```
After:
```text
// stack persists across calls and may already hold entries
function visit(node):
    bottom = length(stack)
    while node is not a leaf:
        push(stack, node)
        node = node.left
    value = leaf_value(node)
    while length(stack) > bottom:
        parent = pop(stack)
        value = combine(parent.op, value, visit(parent.right))
    return value
```

## esbuild-006 — Drop the sort when the traversal order is already deterministic

### Generic form
Before:
```text
order = depth_first_postorder(roots)
sort order by path                     // only for reproducibility
emit(order)
```
After:
```text
order = depth_first_postorder(roots)   // roots and edges in source order
emit(order)
// order differs from the sorted one by design, but is the same on every run
```

## esbuild-009 — Process everything uniformly, then subtract the exceptions

### Generic form
Before:
```text
for token in tokenize(text):
    if token is not a renamed symbol:
        for c in token:
            histogram[c] = histogram[c] + 1
```
After:
```text
for c in text:
    histogram[c] = histogram[c] + 1
for symbol in renamed_symbols:         // name and exact number of uses
    for c in symbol.name:
        histogram[c] = histogram[c] - symbol.uses
```

## esbuild-010 — Assign reusable slots by nesting depth, then count per slot

### Generic form
Before:
```text
for item in all_items:
    count[item.id] = uses(item)
sort all item ids by count, highest first
name each item uniquely in that order
```
After:
```text
function assign(scope, first):         // returns the number of slots needed
    next = first
    for item in scope.items:
        slot[item.id] = next
        next = next + 1
    highest = next
    for child in scope.children:       // siblings all start at next
        highest = max(highest, assign(child, next))
    return highest
// then: count[slot[id]] += uses(id), sort slots, name slots
// names differ from the per-item scheme by design; both are collision-free
```

## esbuild-017 — Count during a scan you already do, and size the next table from it

### Generic form
Before:
```text
tokenize(text)
line_table = empty list
for line in split_lines(text):
    append(line_table, describe(line))     // repeated growth
```
After:
```text
newline_count = 0
tokenize(text, on newline: newline_count = newline_count + 1)
line_table = empty list with capacity newline_count + 1
for line in split_lines(text):
    append(line_table, describe(line))     // no growth if the count is right
// a wrong count changes only the capacity, never the contents
```

## esbuild-018 — Keep one helper process alive and send it requests

### Generic form
Before:
```text
function transform_sync(input):
    child = start_process(HELPER)
    write input to child; close its input
    return read all output of child
```
After:
```text
function transform_sync(input):        // helper starts as none
    if helper is none:
        helper = start worker that owns one HELPER process
    flag = 0
    post input to helper
    sleep until flag != 0              // worker sets it and wakes us
    return result left by the worker
```

## esbuild-019 — Cache facts per directory, built from the parent's cached facts, misses included

### Generic form
Before:
```text
function find_config(dir):             // dir itself exists
    while dir exists:
        if file_exists(dir + "/config"): return dir
        dir = parent(dir)              // none above the root
    return NONE
```
After:
```text
function info(dir):                    // cache starts empty
    if dir in cache: return cache[dir] // may be a stored miss
    if dir does not exist: result = NONE
    else:
        above = info(parent(dir)) if dir has a parent, else NONE
        result = new record
        if file_exists(dir + "/config"): result.config_dir = dir
        else: result.config_dir = above.config_dir if above else NONE
    cache[dir] = result
    return result
// find_config(dir) = info(dir).config_dir, or NONE when info is NONE
```

## esbuild-024 — Keep parsed data immutable and place changes in a small overlay

### Generic form
Before:
```text
function start_job(base):
    job.map = clone(base.map)          // copies every entry
function add(key, value): append(job.map[key], value)
function get(key): return job.map[key]
```
After:
```text
function start_job(base):
    job.base = base.map                // shared, never written
    job.overlay = empty map
function add(key, value):
    if key not in job.overlay:
        job.overlay[key] = clone(job.base[key])   // empty if absent
    append(job.overlay[key], value)
function get(key):
    if key in job.overlay: return job.overlay[key]
    return job.base[key]               // empty if absent
```

## esbuild-025 — Preprocess the constant part once and copy it only when customised

### Generic form
Before:
```text
function process(user_entries):
    table = empty map
    for entry in BUILT_IN + user_entries:
        insert_processed(table, entry)
    return table
```
After:
```text
// shared starts as none; guard its creation if threads can race
function process(user_entries):
    if shared is none:
        shared = empty map
        for entry in BUILT_IN: insert_processed(shared, entry)
    if user_entries is empty:
        return shared                  // read-only
    table = clone(shared)
    for entry in user_entries: insert_processed(table, entry)
    return table
```

## esbuild-028 — Find near matches by indexing every word with one character removed

### Generic form
Before:
```text
for word in dictionary where length(word) > 2:
    if one_edit_apart(word, typo):     // missing or replaced character
        return word
return NONE
```
After:
```text
index = empty map                      // built once, on first use
for word in dictionary where length(word) > 2:
    for i in 0..length(word):
        index[word without character i] = word
if typo in index: return index[typo]   // one character missing
for i in 0..length(typo):
    key = typo without character i
    if key in index: return index[key] // one replaced, or neighbours swapped
return NONE
// may pick a different word if several match; call only for unknown words
```

## esbuild-033 — Generate the construct that the target runtime executes fastest

### Generic form
Before:
```text
// generated top level
const helper = make_helper()
class Widget { ... }
let counter = 0
```
After:
```text
// generated top level, semantics relaxed by design:
// early reads give undefined, and const is no longer enforced
var helper = make_helper()
var Widget = class { ... }
var counter = 0
```

## esbuild-034 — Replace constant lookups with their values across module boundaries

### Generic form
Before:
```text
// module a: table Flag = {READ: 1, WRITE: 2}
if (mask & a.Flag.WRITE) != 0: ...
```
After:
```text
// the generator knows Flag.WRITE is 2 and never changes
if (mask & 2) != 0: ...
```

## esbuild-035 — Key per-item data by (owner, index) and store it as arrays of arrays

### Generic form
Before:
```text
table = hash map from item id to record
for owner in owners:
    for item in owner.items:
        table[item.id] = item.record      // hash, and one writer only
record = table[id]
```
After:
```text
table = array with one slot per owner
for owner in owners:                      // may run in parallel
    table[owner.number] = owner.records   // dense, indexed by item.index
record = table[id.owner][id.index]
```

## esbuild-036 — Do not give each item a table sized by its global index

### Generic form
Before:
```text
for i in 0..n:
    outer = array of i + 1 empty slots     // total about n * n / 2
    outer[i] = parse(files[i])
    parsed[i] = outer
```
After:
```text
for i in 0..n:
    parsed[i] = parse(files[i])            // only its own table
merged = array of n slots                  // built once
for i in 0..n:
    merged[i] = parsed[i]
```

## esbuild-037 — Store a mapping only where it differs from the identity

### Generic form
Before:
```text
for line in lines:
    line.columns = array of length(line) entries
    for b in 0..length(line):
        line.columns[b] = character_column(line, b)
column = line.columns[b]
```
After:
```text
for line in lines:
    line.first = index of first non-ASCII byte, or length(line)
    if line.first < length(line):
        line.columns = character_column(line, b)
                       for b in line.first..length(line)
function column(line, b):              // 0 <= b < length(line)
    if b < line.first: return b
    return line.columns[b - line.first]
```

## esbuild-038 — Store an optional index as a complemented integer whose zero value means absent

### Generic form
Before:
```text
record.slot = none                     // pointer field
record.slot = allocate_number(index)
if record.slot is not none:
    use(value at record.slot)
```
After:
```text
record.slot = 0                        // absent: what cleared memory holds
record.slot = bitwise_not(index)       // 32-bit, index < 0xFFFFFFFF
if record.slot != 0:
    use(bitwise_not(record.slot))
```

## esbuild-049 — Turn garbage collection off in a process that is about to exit

### Generic form
Before:
```text
main(arguments):
    run_build(arguments)               // collector runs repeatedly
    exit
```
After:
```text
main(arguments):
    one_shot = not (watching or serving or many builds)
    if one_shot:
        disable garbage collector
    run_build(arguments)
    exit
```

## esbuild-050 — Release per-job state when a job ends, including on cancellation

### Generic form
Before:
```text
stash[job.id] = job.data
result = run(job)
if cancelled: return                   // stash and producers remain
delete stash[job.id]
return result
```
After:
```text
stash[job.id] = job.data
on every exit from here:
    delete stash[job.id]
    stop timers of job
    start background: receive and drop results until producers finish
result = run(job)
if cancelled: return
return result
```

## esbuild-055 — Encode delta-coded chunks from zero and fix only the first entry when joining

### Generic form
Before:
```text
previous = 0
for chunk in chunks:
    for value in chunk:
        append(output, encode(value - previous))
        previous = value
```
After:
```text
for c in 0..length(chunks) in parallel:   // previous starts at 0 in each
    part[c] = encoded deltas of chunks[c]
    last[c] = last value of chunks[c]
end = 0
for c in 0..length(chunks):
    if chunks[c] is empty: skip to next c
    (first, rest) = split first entry off part[c]
    append(output, encode(decode(first) - end))
    append_all(output, rest)              // unchanged bytes
    end = last[c]
```

## esbuild-056 — Hold one lock for the whole operation when fine-grained locks cost more

### Generic form
Before:
```text
function resolve(path):
    for dir in parents(path):
        lock(cache); entry = cache[dir]; unlock(cache)
        if entry is missing:
            entry = read(dir)
            lock(cache); cache[dir] = entry; unlock(cache)
        use(entry)
```
After:
```text
function resolve(path):
    lock(resolver)
    for dir in parents(path):
        entry = cache[dir]
        if entry is missing:
            entry = read(dir)
            cache[dir] = entry
        use(entry)
    unlock(resolver)
```

## esbuild-057 — Replace a collector thread and channel with a locked append

### Generic form
Before:
```text
start thread:
    while message = receive(channel):
        append(messages, message)
    signal done
producers: send(channel, message)
at end: close(channel); wait for done; return messages
```
After:
```text
producers:
    lock(mutex)
    append(messages, message)
    unlock(mutex)
at end (all producers finished):
    return messages
// order between producers is unspecified in both versions
```

## esbuild-062 — Test for trivial work before starting a task

### Generic form
Before:
```text
for item in items:
    start task:
        if is_trivial(item): return
        process(item)
wait for all
```
After:
```text
for item in items:
    if is_trivial(item): skip to next item
    start task:
        process(item)
wait for all
// is_trivial must read only data that no running task modifies
```

## esbuild-063 — Poll a random slice each tick and always re-check recent changes

### Generic form
Before:
```text
every INTERVAL:
    for item in all_items:             // full scan each time
        if changed(item): report item
```
After:
```text
every INTERVAL:
    if queue is empty:
        queue = random_shuffle(all_items)
        batch = max(MIN_BATCH, round_up(length(queue) / TICKS))
    for item in recent:
        if changed(item): move item to end of recent; report; stop tick
    for item in take up to batch items from queue:
        if changed(item):
            append(recent, item); drop oldest if over MAX_RECENT
            report item; stop tick
// by design a change is seen within one cycle, not at the next tick
```

## esbuild-068 — Send large payloads through a temporary file and small ones through the pipe

### Generic form
Before:
```text
send(pipe, {kind: INLINE, data: input})
```
After:
```text
if length(input) > THRESHOLD:
    path = write_temporary_file(input)
    if path is valid:
        send(pipe, {kind: FILE, path: path})
        return
send(pipe, {kind: INLINE, data: input})
// receiver reads and deletes the file for FILE messages
```

## esbuild-069 — Register a remote callback only if needed, and filter on the near side

### Generic form
Before:
```text
on event(e):
    reply = remote_call("event", e)    // always
    apply(reply)                       // often an empty reply
```
After:
```text
setup: filters = remote filters, received once
on event(e):
    if any filter in filters matches e:
        reply = remote_call("event", e)
        apply(reply)
```

## esbuild-071 — Use synchronous module compilation in a command-line process

### Generic form
Before:
```text
bytes = read_file(MODULE)
instance = await instantiate_async(bytes, imports)
run(instance)
```
After:
```text
bytes = read_file(MODULE)
module = compile_sync(bytes)
instance = instantiate_sync(module, imports)
run(instance)
```

## esbuild-072 — End the process explicitly when only optimisation work remains

### Generic form
Before:
```text
result = run(arguments)
write(result)
return                                 // runtime waits for background jobs
```
After:
```text
result = run(arguments)
write(result)
flush all output
exit_process(result.status)            // drops background jobs
```

## esbuild-073 — Install the real program in place of its launcher script

### Generic form
Before:
```text
command -> launcher script (starts an interpreter)
              -> pick the binary for this platform
              -> start it and relay its output
```
After:
```text
at install:
    pick the binary for this platform
    if commands can run binaries directly here:
        replace the launcher file with the binary (atomic rename)
command -> binary
// the launcher stays where the replacement is not possible
```
