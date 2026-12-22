# Before/after examples for libuv cards (17 cards)

Each `## <card id>` section holds one or more examples. A "Generic form" example is language-neutral pseudocode of the technique; the others are real changes, cut down to the lines that show the technique and distilled from the cited commits, not verbatim. Fetch one card's examples with:
awk '/^## libuv-NNN /{p=1;print;next} /^## /{p=0} p' libuv.md

## libuv-002 — Pick the priority structure that makes the hottest query O(1)

### Generic form
Before:
```text
function run(deadlines, steps, delay):       // one step: read the earliest deadline, sometimes re-arm it
    d = copy_of(deadlines)
    s = 0
    for i in 0..steps:
        k = 0
        for j in 1..len(d):
            if d[j] < d[k]: k = j            // asks every timer
        s += d[k]
        if i % 16 == 0: d[k] += delay
    return s
```
After:
```text
function run(deadlines, steps, delay):
    d = make_min_heap(deadlines)
    s = 0
    for i in 0..steps:
        s += d[0]                            // the earliest one, one load
        if i % 16 == 0:
            d[0] += delay
            sift_down(d, 0)
    return s
// 98-380x at 4,096 timers, 7.7-23x at 64, 1.7-2.0x at 4, with one of 16 steps firing a timer
// firing at every step: 16-59x, 2.1-2.9x, and a tie at 4 timers
// a balanced tree was 2-7x slower than the heap in every case
```

## libuv-003 — Replace linear lists with intrusive balanced trees for keyed lookups

### Generic form
Before:
```text
function find(first, key):                   // a linked list
    node = first
    while node != null and node.key != key: node = node.next
    return node
```
After:
```text
function find(root, key):                    // a balanced tree; the links are fields of the object
    node = root
    while node != null and node.key != key: node = if key < node.key then node.left else node.right
    return node
// 6.7x for 64 objects, 61-71x for 1,024, measured with a library B-tree map
// 0.73x for 8 objects
```

## libuv-005 — Keep a counter instead of a container when only the size is asked

### Generic form
Before:
```text
active = new_map()
function start(request): active.set(request, true)
function finish(request): active.remove(request)
function idle():
    return len(active) == 0
```
After:
```text
active = {count: 0}
function start(request): active.count += 1   // each request starts and finishes exactly once
function finish(request): active.count -= 1
function idle():
    return active.count == 0
// 49-53x against a hash set, for one start and one finish per question
```

## libuv-006 — Stop scanning once the known number of hits is found

### Generic form
Before:
```text
function dispatch(slots, ready):     // walks every slot although `ready` says how many are set
    out = []
    for i in 0..len(slots):
        if slots[i] != 0: out.append(i)
    return out
```
After:
```text
function dispatch(slots, ready):     // ready is the exact number of set slots
    out = []
    if ready == 0: return out
    for i in 0..len(slots):
        if slots[i] != 0:
            out.append(i)
            ready -= 1
            if ready == 0: return out
    return out
// 8-43x when the set slots are near the front, 1.6x when 3 are anywhere
// loses to a vectorised full scan: 0.3x with AVX-512 for 3 anywhere, 0.63x and 0.15x when all are set
```

## libuv-007 — Sort with a byte-wise comparator unless humans read the order

### Generic form
Before:
```text
function sort_names(names):
    return sort(names, by_locale)            // converts and folds both strings in every compare
```
After:
```text
function sort_names(names):
    return sort(names, by_bytes)             // compares the stored bytes
// 6.1-9.7x for 2,000 lowercase ASCII names, against folding the case of each character per compare
// the order differs for capitals and accented letters: only for lists that nobody reads
```

## libuv-018 — Stream results in caller-sized batches instead of materializing everything

### Generic form
Before:
```text
while it.has_value:
    consume(it.value)
    it.next()                  // dispatch and save per value
```
After:
```text
loop:
    got = it.read(buffer, BUFFER_SIZE)
    for i in 0..got: consume(buffer[i])
    if got < BUFFER_SIZE: break
// read(): per block, one dispatch and one tight copy loop
```

## libuv-020 — Store booleans as bits in one flags word, and overlap bits whose meanings are mutually exclusive

### Generic form
Before:
```text
function idle(h):                    // eight separate integers per handle, three tested here
    return h.closing == 0 and h.reading == 0 and h.writing == 0
function set_reading(h, on): h.reading = on
```
After:
```text
CLOSING = 1; READING = 2; WRITING = 4
function idle(h):                    // one load, one test for any of the three
    return (h.flags & (CLOSING | READING | WRITING)) == 0
function set_reading(h, on):
    h.flags = h.flags & ~READING
    if on != 0: h.flags = h.flags | READING
// testing three states: 3.3-14x over arrays of handles
// setting one flag becomes a read-modify-write, unsafe if another thread writes a different flag
```

## libuv-025 — Remove an index table whose mapping is always the identity

### Generic form
Before:
```text
for i in 0..n: order[i] = i                  // always the identity
s = 0
for i in 0..n: s += items[order[i]]
```
After:
```text
s = 0
for i in 0..n: s += items[i]
// 3-4x, 7-9x with wide vectors: the loop can be vectorised once the indirection is gone
// prove that nothing reorders the table first
```

## libuv-030 — Borrow the caller's memory for synchronous calls; copy only when the operation outlives the call

### Generic form
Before:
```text
function open_file(req, path, callback):
    req.path = copy(path)                    // needed only if the work runs later
    if callback == none:
        r = do_open(req.path)
        free(req.path)
        return r
    submit(req, callback)
    return 0
```
After:
```text
function open_file(req, path, callback):
    if callback == none:
        return do_open(path)                 // borrowed: the caller is waiting anyway
    req.path = copy(path)                    // freed after the callback
    submit(req, callback)
    return 0
// 23 ns saved per synchronous call; small next to a real open, larger for cheap operations
// the synchronous path must not change the borrowed bytes
```

## libuv-038 — Pass the user's entry point and argument straight through instead of boxing them

### Generic form
Before:
```text
function create_thread(entry, arg):
    box = allocate({entry: entry, arg: arg})
    return os_create_thread(trampoline, box)
function trampoline(box):
    entry = box.entry
    arg = box.arg
    free(box)
    entry(arg)
```
After:
```text
function create_thread(entry, arg):
    return os_create_thread(entry, arg)      // the system passes the argument through itself
// 38 ns -> 3 ns around the call, invisible next to starting a thread
// also applies to timers and callbacks; the two function types must have the same calling convention
```

## libuv-044 — Read before you write atomically, and use exchange when there is no retry loop

### Generic form
Before:
```text
poll():                              // called far more often than set
    if compareAndSwap(pending, true, false):
        doWork()
```
After:
```text
poll():
    if not loadRelaxed(pending): return      // line stays shared
    if exchange(pending, false):             // acquire and release
        doWork()                             // one thread wins
// a flag set a moment ago may be seen only by the next poll
```

## libuv-052 — One wakeup channel per loop, built on the cheapest kernel doorbell available

### Generic form
Before:
```text
function post(lp, x):                     // from any thread
    lock(lp.mutex)
    append(lp.items, x)
    unlock(lp.mutex)
    write_wakeup(lp)                      // a system call per item
function on_wakeup(lp):
    read_wakeup(lp)
    lock(lp.mutex)
    x = pop_front(lp.items)
    unlock(lp.mutex)
    handle(x)
```
After:
```text
function post(lp, x):                     // lp.signalled starts at 0
    lock(lp.mutex)
    append(lp.items, x)
    unlock(lp.mutex)
    if exchange(lp.signalled, 1) == 0:    // one wakeup for all the items before the drain
        write_wakeup(lp)                  // one channel per loop: a counter or an event
function on_wakeup(lp):
    read_wakeup(lp)                       // clears the channel
    store_ordered(lp.signalled, 0)        // before the items are taken, not after
    lock(lp.mutex)
    batch = lp.items
    lp.items = []
    unlock(lp.mutex)
    for x in batch:                          // may be empty: an earlier wakeup took them
        handle(x)
// counted, 15 items from 3 threads: 3 wakeups instead of 15
// handling the batch needs a limit if handle can post again
```

## libuv-056 — Size worker pools from the deployment: a clamped knob, and CPU counts from affinity and quota

### Generic form
Before:
```text
# every library brings its own copy of the runtime
library_a -> pool-core 1.2      # starts one thread per physical core
library_b -> pool-core 1.5      # starts one thread per physical core again
```
After:
```text
# pool-core manifest: a unique resource name, so that two copies cannot be linked
links = "pool-core"

# default pool size, first match wins
1. explicit setting in code
2. environment variable, if it is a number above zero
3. CPUs available to this process (affinity mask, container quota)
4. 1
```

## libuv-057 — Cap a slow work class to a fraction of the pool so it cannot starve fast work

### Generic form
Before:
```text
function next_job(pool):                     // a worker, holding pool.mutex
    if len(pool.jobs) == 0:
        return none
    return pop_front(pool.jobs)              // slow jobs can occupy every worker
```
After:
```text
function next_job(pool):                     // holding pool.mutex
    may_run_slow = len(pool.slow) > 0 and pool.slow_running < pool.max_slow
    if may_run_slow and (pool.slow_turn or len(pool.fast) == 0):
        pool.slow_turn = false
        pool.slow_running += 1
        return pop_front(pool.slow)
    pool.slow_turn = true                    // the two classes take turns
    if len(pool.fast) > 0:
        return pop_front(pool.fast)
    return none                              // sleep; slow jobs may still wait for a slot
function job_done(pool, was_slow):           // holding pool.mutex; then ask for the next job
    if was_slow:
        pool.slow_running -= 1
// simulated, 4 workers, 8 jobs of 100 ms, then 20 of 1 ms: the fast ones end after 10 ms, not 205
// idle workers may stand by while slow jobs wait; a wrong label removes the protection
```

## libuv-064 — Create helper threads lazily, with explicit stacks reserved rather than committed

### Generic form
Before:
```text
worker = create_thread(run)      // size chosen by the OS
```
After:
```text
attributes.stack_size = 1 MiB    // measured maximum + margin
worker = create_thread(run, attributes)
```

## libuv-102 — Recompute the remaining timeout from real elapsed time after an interrupted wait

### Generic form
Before:
```text
function wait_for(fd, timeout_ms):
    loop:
        r = poll_fd(fd, timeout_ms)
        if r != INTERRUPTED:
            return r
                                             // a signal every second: a timeout never ends
```
After:
```text
function wait_for(fd, timeout_ms):           // clock: monotonic, never the time of day
    if timeout_ms < 0:                       // no limit
        r = poll_fd(fd, timeout_ms)
        while r == INTERRUPTED:
            r = poll_fd(fd, timeout_ms)
        return r
    deadline = clock_ms() + timeout_ms
    left = timeout_ms
    loop:
        r = poll_fd(fd, left)
        if r != INTERRUPTED:
            return r
        left = max(0, deadline - clock_ms()) // 0: one last look without waiting
// simulated, a signal every 300 ms: a wait of 1,000 ms ends after 1,000 ms instead of never
// no gain without interruptions
```

## libuv-104 — Collect expired timers before running any callback

### Generic form
Before:
```text
function run_timers(lp, now):
    while heap_min(lp.heap) != none and heap_min(lp.heap).due <= now:
        t = heap_pop(lp.heap)
        t.run()                              // starts a timer of 0 ms: this never ends
```
After:
```text
function run_timers(lp, now):
    ready = []
    while heap_min(lp.heap) != none and heap_min(lp.heap).due <= now:
        t = heap_pop(lp.heap)
        t.ready = true
        append(ready, t)
    for t in ready:
        if t.ready:                          // stop(t) clears it, also from another callback
            t.ready = false                  // new timers wait for the next turn
            t.run()
// no gain in speed: a timer of 0 ms that starts itself again no longer blocks the loop
// timers that a callback starts wait for the next turn, even if they are due
```
