# Before/after examples for libuv cards (48 cards)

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

## libuv-004 — Hash with chunked buckets whose first chunk is static, and size it to what is touched

### Generic form
Before:
```text
function new_table():
    return new_map()                     // a node on the heap for each file number
function add_file(t, id, file):          // ids are small numbers, mostly in sequence; not present yet
    set(t, id, file)
function file_of(t, id):
    return get(t, id)
function drop_file(t, id):
    remove(t, id)
```
After:
```text
function new_chunk():
    return {id: filled(16, -1), file: filled(16, none), next: none}
function new_table():
    t = []
    for b in 0..256:
        append(t, new_chunk())           // the first chunk of every bucket is static: no allocation
    return t
function add_file(t, id, file):
    c = t[id & 255]
    repeat:
        for k in 0..16:
            if c.id[k] == -1:
                c.id[k], c.file[k] = id, file
                return
        if c.next == none:
            c.next = new_chunk()
        c = c.next
function place_of(t, id):
    c = t[id & 255]
    while c != none:
        for k in 0..16:
            if c.id[k] == id:
                return c, k
        c = c.next
    return none, 0
function file_of(t, id):
    c, k = place_of(t, id)
    if c == none:
        return none
    return c.file[k]
function drop_file(t, id):
    c, k = place_of(t, id)
    if c != none:
        c.id[k], c.file[k] = -1, none
// timed: 2.2 to 5.7x faster than a hash map with 4 to 200 entries, 0.7 to 1.4x with 5,000
// an array indexed by the low bits of the id, grown when two ids meet, was faster still (3.5 to 6x)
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

## libuv-010 — Report synchronous completions through a pending phase, not on the caller's stack

### Generic form
Before:
```text
function write_async(l, s, data, done):
    if try_write(s, data):
        done(s)                          // runs inside the call of the user, who may not expect it
        return
    queue_write(l, s, data, done)
```
After:
```text
function write_async(l, s, data, done):
    if try_write(s, data):
        append(l.pending, {f: done, s: s})
        return
    queue_write(l, s, data, done)
function turn(l):
    list = l.pending
    l.pending = []                       // callbacks may add new ones: those run in the next turn
    for p in list:
        p.f(p.s)
    if len(l.pending) > 0:
        poll_events(l, 0)                // must not sleep with work waiting
    else:
        poll_events(l, next_timeout(l))
// counted, 500 writes, each started by the end of the one before: the stack is 1 instead of 500
// callbacks deep; no call into the system is added
```

## libuv-012 — Expose the loop's wait handle and timeout so another loop can drive it

### Generic form
Before:
```text
function run_both(host, l):
    start_thread(run_loop, l)            // each event crosses threads, and shared data needs locks
    run_loop(host)
```
After:
```text
function run_both(host, l):
    watch(host, l.poll_handle)           // readable as soon as l has an event
    repeat:
        t = wait_time(l)                 // 0 if l has work that is ready, none if it has no timer
        if t == none or (host.wait != none and host.wait < t):
            t = host.wait
        if not wait_and_handle(host, t): // false: the host ends
            return
        run_once(l, 0)                   // events, timers and pending work of l, without waiting
// simulated: 40 events and 4 timers of two loops served by one thread with 46 waits, none late
```

## libuv-017 — Ask only for the data you will use

### Generic form
Before:
```text
function receive(socket, buffer):
    from = new_address()
    n = receive_from(socket, buffer, from)    // the system copies an address nobody reads
    return n
```
After:
```text
function receive(socket, buffer, want_from):
    if not want_from:                    // a connected socket knows its peer already
        return receive_from(socket, buffer, none), none
    from = new_address()
    n = receive_from(socket, buffer, from)
    return n, from
// counted: 0 instead of 100 addresses filled in for 100 packets that do not need them
// small per call; look for it where a call is made for every packet or file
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

## libuv-024 — Lay out your public buffer type to be binary-identical to the OS structure

### Generic form
Before:
```text
function send_all(socket, buffers):      // buffers: {base, length} of the library
    list = []                            // on the heap when there are many
    for b in buffers:
        append(list, system_buffer(b.length, b.base))
    return system_send(socket, list)
```
After:
```text
function make_buffer(base, n):           // the public type has the fields of the system's own type,
    return system_buffer(n, base)        // in its order; a test at build time compares sizes and places
function send_all(socket, buffers):
    return system_send(socket, buffers)
// timed without the system call: 1 instead of 4 to 7.5 ns for up to 16 buffers, 1 instead of 410 ns
// for 1,024; next to a call that takes microseconds small lists gain little
// the public type now differs between systems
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

## libuv-036 — Release growable global storage when its last user leaves

### Generic form
Before:
```text
function remove_loop(g, l):
    g.loops[l.index] = g.loops[g.count - 1]
    g.loops[l.index].index = l.index
    g.count -= 1                         // the storage stays, and leak checkers report it
```
After:
```text
function remove_loop(g, l):              // under the same lock as add_loop
    g.loops[l.index] = g.loops[g.count - 1]
    g.loops[l.index].index = l.index
    g.count -= 1
    if g.count == 0:
        g.loops = none
        g.capacity = 0                   // add_loop starts again from nothing
// calculated, a peak of 1,000 loops: 0 instead of 8 KB held after the last one
```

## libuv-037 — Route every internal allocation through a replaceable allocator hook

### Generic form
Before:
```text
function make_node(x):
    n = malloc(16)                       // a library that decides for the whole program
    n.x = x
    return n
```
After:
```text
HOOK = {allocate: malloc, release: free} // free: the one that belongs to malloc
STARTED = false
function set_allocator(allocate, release):
    if STARTED:
        return "too late"                // memory of one must not go back to the other
    HOOK.allocate, HOOK.release = allocate, release
    return "ok"
function make_node(x):                   // everywhere in the library, never malloc itself
    STARTED = true
    n = HOOK.allocate(16)
    if n != none:
        n.x = x
    return n
// counted: all requests can go to an arena, or be counted; one jump through a pointer for each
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

### curl eb9a604f8d 2019-07-26 · `lib/asyn-thread.c` · `Curl_resolver_getsock`
Signal: an event loop waiting for a background thread to finish has no descriptor to watch, so it re-arms a timer with a back-off schedule and repeatedly wakes to check a done flag
Source: https://github.com/curl/curl/commit/eb9a604f8d (curl)
Before:
```c
int Curl_resolver_getsock(struct connectdata *conn,
                          curl_socket_t *socks, int numsocks)
{
  timediff_t ms = Curl_timediff(Curl_now(), reslv->start);
  time_t milli;
  if(ms < 3)
    milli = 0;
  else if(ms <= 50)
    milli = ms/3;
  else if(ms <= 250)
    milli = 50;
  else
    milli = 200;
  Curl_expire(data, milli, EXPIRE_ASYNC_NAME);
  return 0;   /* no socket to wait on */
}
```
After:
```c
/* init */
  if(socketpair(AF_LOCAL, SOCK_STREAM, 0, &tsd->sock_pair[0]) < 0)
    goto err_exit;

/* worker thread, when done */
  if(tsd->sock_pair[1] != CURL_SOCKET_BAD) {
    buf[0] = 1;
    if(write(tsd->sock_pair[1], buf, sizeof(buf)) < 0)
      tsd->sock_error = SOCKERRNO;
  }
  tsd->done = 1;

int Curl_resolver_getsock(struct connectdata *conn,
                          curl_socket_t *socks, int numsocks)
{
  if(td) {
    /* event loop waits for the read end to become readable */
    socks[0] = td->tsd.sock_pair[0];
    return GETSOCK_READSOCK(0);
  }
  /* ... timer fallback as before ... */
}
```

### curl 62a018762e 2014-12-26 · `tests/server/sockfilt.c` · `select_ws_wait_thread`
Signal: a helper thread that polls a pipe or file for new data and, when none is available, sleeps for a fixed 100 ms before checking again, adding up to that much latency to every event.
Source: https://github.com/curl/curl/commit/62a018762e (curl)
Before:
```c
if(PeekNamedPipe(handle, NULL, 0, NULL, &length, NULL)) {
  /* if there is no data available, sleep and continue waiting */
  if(length == 0) {
    SleepEx(100, FALSE);
    continue;
  }
}
else {
  if(GetLastError() == ERROR_BROKEN_PIPE) {
    SleepEx(100, FALSE);
    continue;
  }
}
```
After:
```c
if(PeekNamedPipe(handle, NULL, 0, NULL, &length, NULL)) {
  /* if there is no data available, yield and continue waiting */
  if(length == 0) {
    SleepEx(0, FALSE);
    continue;
  }
}
else {
  if(GetLastError() == ERROR_BROKEN_PIPE) {
    SleepEx(0, FALSE);
    continue;
  }
}
```

### curl 83baac43a8 2025-06-10 · `src/tool_cb_rea.c` · `tool_readbusy_cb`
Signal: a callback that, when its input source has delivered nothing, sleeps for a fixed interval computed from a rolling rate estimate instead of waiting on the input descriptor itself.
Source: https://github.com/curl/curl/commit/83baac43a8 (curl)
Before:
```c
if(config->readbusy) {
  static timediff_t rate = 500;
  static struct curltime prev;
  static curl_off_t ulprev;

  if(ulprev == ulnow) {
    struct curltime now = curlx_now();
    if(prev.tv_sec)
      rate -= rate/4 - curlx_timediff(now, prev)/4;
    prev = now;
  }
  else {
    rate = 50;
    ulprev = ulnow;
  }
  if(rate >= 50) {
    config->readbusy = FALSE;
    curl_easy_pause(per->curl, CURLPAUSE_CONT);
  }
  else
    /* sleep half a period */
    curlx_wait_ms(25);
}
```
After:
```c
static curl_off_t ulprev;

if(config->readbusy) {
  if(ulprev == ulnow) {
    fd_set bits;
    struct timeval timeout;
    /* wait this long at the most */
    timeout.tv_sec = 0;
    timeout.tv_usec = 1000;

    FD_ZERO(&bits);
    FD_SET(per->infd, &bits);
    select(per->infd + 1, &bits, NULL, NULL, &timeout);
  }

  config->readbusy = FALSE;
  curl_easy_pause(per->curl, CURLPAUSE_CONT);
}
ulprev = ulnow;
```

## libuv-055 — A small fixed worker pool with intrusive work items, instead of a general-purpose or per-item OS facility

### Generic form
Before:
```text
function run_async(job):
    start_thread(job.work, job)          // a stack and two system calls for each job
```
After:
```text
function submit(p, r):                   // r: the request of the caller, with a field r.link
    lock(p.mutex)
    push_link(p.queue, r)                // no memory needed
    unlock(p.mutex)
    signal(p.wake)
function worker(p):
    repeat:
        lock(p.mutex)
        while is_empty(p.queue) and not p.stop:
            wait(p.wake, p.mutex)
        if is_empty(p.queue):
            unlock(p.mutex)
            return                       // stop, and all work is done
        r = pop_link(p.queue)
        unlock(p.mutex)
        r.work(r)
        lock(p.done_mutex)
        push_link(p.done, r)
        unlock(p.done_mutex)
        if not swap(p.notified, true):
            wake_loop(p.loop)            // one wake-up for many results
function on_wake(p):                     // in the loop
    store(p.notified, false)             // before the list is taken
    lock(p.done_mutex)
    list = take_all(p.done)
    unlock(p.done_mutex)
    for r in list:
        r.after(r)
// simulated, 2,500 random schedules: every result arrives once, 0.6 wake-ups for each job; no
// thread and no memory for a job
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

## libuv-058 — Take the lock-free path first; use a shared/exclusive lock only for the rare conflicting operation

### Generic form
Before:
```text
function use_table(t, f):
    lock(t.mutex)                        // users exclude each other, although only the change of the
    f(t)                                 // table must be alone
    unlock(t.mutex)
```
After:
```text
function use_table(t, me, f):            // t.busy: one flag for each thread, on lines of their own
    repeat:
        store(t.busy[me], true)          // sequentially consistent, as is the load below
        if not load(t.changing):
            break
        store(t.busy[me], false)
        wait_until_false(t.changing)
    f(t)
    store(t.busy[me], false)
function change_table(t, g):             // rare, and slow: it looks at all threads
    lock(t.mutex)
    store(t.changing, true)
    for i in 0..len(t.busy):
        while load(t.busy[i]):
            cpu_relax()
    g(t)
    store(t.changing, false)
    unlock(t.mutex)
// timed, 4-12 threads: 20-60x over one lock for a use of 10 ns, 4-13x for 1 us and more; nothing
// with one thread; a shared lock gains only 1.1-1.6x at 10 ns
// calls of use_table must not be nested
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

## libuv-068 — Completion-port I/O: handle inline successes inline and suppress packets nobody will dequeue

### Generic form
Before:
```text
function start(loop, handle, op):
    handle.begin(op)                     // reports to the port, also if it has finished already
    loop.waiting += 1
function turn(loop, finish):
    while loop.waiting > 0:
        for op in loop.port.take():
            loop.waiting -= 1
            finish(op)
```
After:
```text
function on_open(loop, handle):          // false: an older system, or a layer that does not keep to it
    handle.quiet = loop.port.no_report_if_finished(handle)
function start(loop, handle, op):
    finished = handle.begin(op)
    if finished and handle.quiet:
        append(loop.ready, op)           // not handled here: the caller does not expect that yet
    else:
        loop.waiting += 1
function turn(loop, finish):             // loop.ready: empty at the start
    while loop.waiting > 0 or length(loop.ready) > 0:
        now = loop.ready
        loop.ready = []                  // finish may start more
        for op in now:
            finish(op)
        if loop.waiting > 0:
            for op in loop.port.take():
                loop.waiting -= 1
                finish(op)
// measured on Windows with small sends over TCP that all finished at once: 0.98 to 1.09x for one send in a turn, 0.90 to 1.2x for 32
// no gain for reads of a file: none finished at once there, although the data was in the cache (0.96 to 1.05x)
```

## libuv-069 — Use a zero-byte probe to wait for data on completion-based I/O, then read what is available

### Generic form
Before:
```text
function start_reading(c):
    c.buffer = allocate(65536)           // bound to the request until something arrives
    post_read(c, c.buffer)
function on_read(c, n):
    handle(c, c.buffer, n)
    start_reading(c)
```
After:
```text
function start_reading(c):
    post_read(c, none)                   // 0 bytes: completes when there is something to read
function on_ready(c):
    for k in 0..32:                      // a limit: other connections want their turn too
        b = take_buffer()
        n = read_now(c, b)               // does not wait
        if n == WOULD_BLOCK:
            give_back(b)
            break
        if n <= 0:                       // end of the stream, or an error
            give_back(b)
            close(c)
            return
        handle(c, b, n)
        give_back(b)
    start_reading(c)
// simulated, 10,000 connections, 1% active: 1 buffer in use at a time instead of 10,000
// one step more for each message: for a few very busy connections the first way is better
```

## libuv-071 — Query system state with the narrowest direct call, not a heavyweight library or a whole-system snapshot

### Generic form
Before:
```text
function parent_of(system, me):
    for p in system.list_processes():    // a copy of facts about every process
        if p.id == me:
            return p.parent
    return 0
```
After:
```text
function parent_of(system, me):
    return system.query(me).parent       // one call about one process
// timed on Windows: 0.23 to 0.26 us instead of 3.0 to 8.7 ms
```

## libuv-072 — Multiplex many watchers onto one kernel notification object

### Generic form
Before:
```text
function watch(w, path, handler):
    o = open_notifier()                  // one descriptor for each path; the system limits their number
    add_path(o, path)
    register(w.loop, o, handler)
```
After:
```text
function watch(w, path, handler):        // w.notifier starts as none; w.by_number: map
    if w.notifier == none:
        w.notifier = open_notifier()
        register(w.loop, w.notifier, w)
    n = add_path(w.notifier, path)       // the same path gives the same number again
    if w.by_number[n] == none:
        w.by_number[n] = []
    append(w.by_number[n], handler)
function on_events(w, events):
    for e in events:
        list = w.by_number[e.number]
        if list != none:                 // may have been removed since the event was queued
            for h in copy_of(list):
                h.call(e)
// counted, 1,000 paths: 1 descriptor instead of 1,000
// one queue for all: when it overflows, every path has to be looked at again
```

## libuv-073 — Tune OS change-notification coalescing and buffer sizes to the workload

### Generic form
Before:
```text
function watch(dir):
    return open_watch(dir, {delay: 150, buffer: 4096})   // milliseconds, bytes
function on_overflow(w):
    scan_everything(w.dir)
```
After:
```text
function watch(dir, whole_tree, over_network):
    size = 4096
    if whole_tree:
        size = 64 * 1024                 // a build or an unpacked archive changes thousands of files at once
    return open_watch(dir, {delay: 50, buffer: size})    // network shares take no more than 64 KB
function on_overflow(w):                 // can still happen
    scan_everything(w.dir)
// simulated for a burst of 500 changes of 100 bytes each: no scan of the whole tree instead of one
// memory for each watch: keep the small size for thousands of single folders
```

## libuv-074 — Narrow OS event subscriptions to your own source and throttle the handler

### Generic form
Before:
```text
function on_hook(e):                     // called for every window of every program
    if e.process == WANTED:
        v = read_title(e.window)
        tell_listeners(v)
```
After:
```text
function start(s):
    subscribe(WANTED, s)                 // the system leaves out all other programs
function on_hook(s, e):
    s.pending = true                     // nothing else in here
function on_timer(s):                    // at most every 50 ms, on another thread
    if s.pending:
        s.pending = false                // first: a change from now on is seen next time
        v = read_title(s.window)
        if v != s.last:
            s.last = v
            tell_listeners(v)
// simulated, bursts of 100 events, 1 program in 20 is the wanted one: 493 -> 115 calls to listeners
// a value that changes and changes back within 50 ms is never reported
```

## libuv-075 — Spawn processes without copying the parent's address space

### Generic form
Before:
```text
function run(system, command, folder):
    child = system.fork()                // copies the page tables of the whole process
    if child == 0:
        system.change_folder(folder)
        system.exec(command)
    return child
```
After:
```text
function run(system, command, folder):   // system.spawn_works: none before the first use
    if system.spawn_works == none:
        system.spawn_works = system.child_shares_memory()        // one trial: some emulators only pretend
    if system.spawn_works and (folder == none or system.spawn_can_change_folder):
        return system.spawn(command, {folder: folder})   // shares the memory until the program starts
    child = system.fork()                // still needed for everything that spawn cannot do
    if child == 0:
        if folder != none:
            system.change_folder(folder)
        system.exec(command)
    return child
// computed for a process that uses 8 GB in pages of 4 KB: no page tables to copy instead of 16 MB
// a small process gains little
```

## libuv-077 — Pick the cheapest flush primitive that still gives the durability or ordering you promised

### Generic form
Before:
```text
function append_log(file, bytes):
    file.write(bytes)
    file.flush_all()                     // data, facts about the file and the disk's own cache
```
After:
```text
function append_log(file, bytes, promise):
    file.write(bytes)
    if promise == "survives power loss":
        file.flush_all()
    else if promise == "survives a crash of the system":
        file.flush_to_disk()             // leaves the disk's cache alone
    // otherwise nothing: written data survives a crash of the program
// timed for 4 KB on Windows: 11 to 14x faster without the disk's cache, 14 to 34x if the file's facts go along
// never take the weaker form where the caller was promised the stronger one
```

## libuv-080 — Report I/O sizes that match the physical device

### Generic form
Before:
```text
function file_info(file):
    return {size: file.size, best_block: 2048}
```
After:
```text
function file_info(file):
    b = file.disk.physical_sector        // asked once for each disk
    if b == none:
        b = 4096
    return {size: file.size, best_block: max(b, 4096)}
// counted for a file of 1 MB on a disk with sectors of 4,096 bytes, written in such blocks:
// 256 plain writes instead of 512 that each read a sector first
```

## libuv-084 — Harvest many events per wait, and keep polling while the buffer comes back full

### Generic form
Before:
```text
function turn(poller, timeout):
    events = wait_events(poller, 1, timeout)     // one event per system call
    for e in events:
        handle(e)
    run_timers()
```
After:
```text
function turn(poller, timeout):
    events = wait_events(poller, 1024, timeout)
    for round in 0..8:                   // a limit, or a flood would starve the timers
        for e in events:
            handle(e)
        if len(events) < 1024:
            break                        // not full: nothing more was waiting
        events = wait_events(poller, 1024, 0)    // 0: do not sleep
        if round == 7:
            for e in events:
                handle(e)
    run_timers()
// counted for bursts of 0-9,000 events: 800x fewer wait calls
// no gain when one event comes at a time; 1,024 entries take 12 KB
```

## libuv-088 — Copy file data inside the kernel, with an ordered downgrade chain

### Generic form
Before:
```text
function copy_file(from, to):
    while true:
        block = read(from, 8192)
        if len(block) == 0:
            return
        write(to, block)
```
After:
```text
function copy_file(from, to):
    if try_clone(from, to):              // shares the blocks, on some file systems only
        return
    done = 0
    while true:                          // in the kernel; the call may copy less than it was asked
        n = kernel_copy(from, to, done, 1 << 30)
        if n == "unsupported":
            break                        // other file system, or an old kernel
        if n == 0:
            return
        done += n
    while true:                          // goes on where the kernel stopped
        block = read_at(from, done, 1 << 20)
        if len(block) == 0:
            return
        write_at(to, done, block)
        done += len(block)
// timed, NVMe, cached file: against a loop with 8 KB 3-4.5x faster, against one with 1 MB as fast
// up to 16 MB and 1.2-1.4x faster at 256 MB
```

## libuv-089 — Mask delivered events by current interest and fold error/hang-up into read/write

### Generic form
Before:
```text
function dispatch(w, bits):
    handle(w, bits)                      // also for things that w did not ask for
```
After:
```text
function dispatch(w, bits):              // w.want: some of READ and WRITE
    if (bits & (ERROR | HANGUP)) != 0 and (bits & (READ | WRITE)) == 0:
        bits = bits | READ | WRITE       // a bare error: let the read or write path find it
    bits = bits & w.want
    if bits != 0:
        handle(w, bits)                  // it reads or writes, sees the error and closes
// no gain in speed by itself: it stops the loop from spinning on an event that nobody handles
// a watcher with want = 0 has to leave the poller, or an error on it is reported for ever
```

## libuv-090 — Disarm lazily on stop, but deregister eagerly when the kernel's identity can outlive yours

### Generic form
Before:
```text
function start(poller, w):
    w.active = true
    poller_add(poller, w.fd)
function stop(poller, w):
    w.active = false
    poller_remove(poller, w.fd)          // often started again a moment later
function on_event(poller, w):
    handle(w)
```
After:
```text
function start(poller, w):               // w.known: the kernel watches it; starts as false
    w.active = true
    if not w.known:
        poller_add(poller, w.fd)
        w.known = true
function stop(poller, w):
    w.active = false                     // no system call
function on_event(poller, w):
    if w.active:
        handle(w)
    else:
        poller_remove(poller, w.fd)      // it does fire: pay now, or it fires for ever
        w.known = false
function close_watcher(poller, w):       // the kernel may keep the file longer than you do
    w.active = false
    if w.known:
        poller_remove(poller, w.fd)      // before close: afterwards the number is not yours
        w.known = false
    close(w.fd)
// counted for watchers that stop and start again at once: 3x fewer system calls
// no gain for watchers that stay stopped
```

## libuv-093 — Use the scalar syscall when there is exactly one item

### Generic form
Before:
```text
fn send_all(sock, buffers) {
  let msg = { list: buffers.map(b => ({ base: b, len: b.length })), control: null };
  return sys_send_message(sock, msg);        // structure is copied and checked
}
```
After:
```text
fn send_all(sock, buffers) {
  if (buffers.length == 1) {
    return sys_send(sock, buffers[0], buffers[0].length);
  }
  let msg = { list: buffers.map(b => ({ base: b, len: b.length })), control: null };
  return sys_send_message(sock, msg);
}
```

## libuv-094 — Change descriptor flags with the fewest syscalls, and skip changes that change nothing

### Generic form
Before:
```text
function set_blocking(h, on):
    flags = get_flags(h.fd)
    if on:
        flags = flags & (ALL_BITS - NONBLOCKING)
    else:
        flags = flags | NONBLOCKING
    set_flags(h.fd, flags)
```
After:
```text
function set_blocking(h, on):            // h.blocking: known since h was opened
    if h.blocking == on:
        return                           // no system call at all
    set_nonblocking_mode(h.fd, not on)   // the one call that changes only this flag
    h.blocking = on                      // wrong if other code changes the flag as well
// counted: 2 system calls -> 1, and none if nothing changes
```

## libuv-095 — Defer only operations that tolerate being late; run destructive ones immediately

### Generic form
Before:
```text
function change(batch, op, fd, token):   // op: "add" or "remove"
    append(batch, {op: op, fd: fd, token: token})
function flush(poller, batch):           // once per loop turn
    for x in batch:
        apply_change(poller, x)          // fd may belong to somebody else by now
    clear(batch)
```
After:
```text
function change(poller, batch, op, fd, token):
    if op == "add":
        append(batch, {op: op, fd: fd, token: token})    // late does no harm
        return
    keep = []
    for x in batch:
        if x.fd != fd:
            append(keep, x)
    was_new = len(keep) < len(batch)     // the kernel has not heard of it yet
    clear(batch)
    for x in keep:
        append(batch, x)
    if not was_new:
        apply_change(poller, {op: "remove", fd: fd, token: token})   // before fd is closed
function flush(poller, batch):
    for x in batch:
        apply_change(poller, x)
    clear(batch)
// no gain in speed: a late remove can hit a new file that has got the same number
// the add and change calls still go out in one batch
```

## libuv-096 — Make one read syscall per request and return the partial result

### Generic form
Before:
```text
function read_some(fd, want):            // fills the request, or tries to
    out = []
    while len(out) < want:
        b = try_read(fd, want - len(out))
        if b == WOULD_BLOCK or len(b) == 0:
            break                        // one more call, just to be told no
        append_bytes(out, b)
    return out
```
After:
```text
function read_some(fd, want):            // may return less; an empty list is the end
    return try_read(fd, want)            // the caller handles short reads anyway
// counted: 1.6x fewer read calls when data comes in small pieces
// only for reads: a write has to go on, or later data would overtake the rest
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

## libuv-103 — Stop early timed-wait returns from turning into spin loops

### Generic form
Before:
```text
function run_timers(l):
    repeat:
        left = l.next - l.time
        if left <= 0:
            break
        wait_events(left)                // may come back before the clock has moved on
        l.time = clock()
    fire_due(l)
```
After:
```text
function run_timers(l):
    repeat:
        left = l.next - l.time
        if left <= 0:
            break
        start = l.time
        timed_out = wait_events(left)    // true: nothing happened during the whole time
        l.time = clock()
        if timed_out:
            l.time = max(l.time, start + left)     // it has slept that long, whatever the clock says
    fire_due(l)
// simulated with a clock that moves every 15.6 ms: 300 instead of 1402 waits for 300 timers
// only for waits that never end early without a reason; otherwise wait 1 ms, 2 ms, 4 ms, ...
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

## libuv-108 — Accept one connection per readiness notification

### Generic form
Before:
```text
function on_readable(server):            // the poller reports a socket as long as something waits
    repeat:
        c = accept(server.socket)
        if c == none:                    // a call only to hear that there is none
            return
        server.handle(c)
```
After:
```text
function on_readable(server):
    c = accept(server.socket)
    if c != none:                        // another process may have been faster
        server.handle(c)
// counted for 1,000 connections that come one by one: 1,000 instead of 2,000 calls
// not with a poller that reports only changes; for bursts take a fixed number at most
```

## libuv-110 — Keep a spare descriptor to shed load at the fd limit

### Generic form
Before:
```text
function on_incoming(l):
    fd = accept(l.fd)
    if fd == TOO_MANY_FILES:
        return                           // still waiting in the queue: reported at once again
    start_session(l, fd)
```
After:
```text
function on_incoming(l):                 // l.spare: a descriptor on nothing, opened at start
    fd = accept(l.fd)
    if fd != TOO_MANY_FILES:
        start_session(l, fd)
        return
    if l.spare == none:
        return
    close(l.spare)                       // makes room for exactly one
    loop:
        fd = accept(l.fd)
        if fd < 0:
            break                        // nobody left, or another thread took the place
        close(fd)                        // the client hears "no" at once
    l.spare = open_nothing()             // none if that fails: try again later
// simulated: the queue of 19 is empty after 2 turns; before it kept the loop spinning
// the clients are turned away, not served; other threads can take the free place
```

## libuv-111 — Keep several accepts outstanding on completion-based APIs

### Generic form
Before:
```text
function listen(server):
    server.start_accept(make_socket())
function on_accepted(server, s):
    server.handle(s)
    server.start_accept(make_socket())   // until then nobody waits for the next one
```
After:
```text
function listen(server):                 // an interface where the system fulfils waiting requests
    for i in 0..32:
        server.start_accept(make_socket())       // sockets are ready before anybody comes
function on_accepted(server, s):
    server.handle(s)
    server.start_accept(make_socket())
// simulated for a burst of 32 connections: 1 instead of 32 turns of the loop until all are accepted
// one request only if several processes share the socket: else the first one takes everything
```

## libuv-113 — Fail loopback connects immediately instead of waiting for SYN retries

### Generic form
Before:
```text
function connect_to(address):
    s = new_socket()
    return start_connect(s, address)     // Windows repeats a refused attempt for 2 s
```
After:
```text
function connect_to(address):
    s = new_socket()
    if is_loopback(address):             // nothing can be lost on the way, so do not try again
        set_option(s, "SYN_RETRIES", 0)  // Windows: SIO_TCP_INITIAL_RTO; an error does no harm
    return start_connect(s, address)
// timed on Windows, a local port where nobody listens: refused after 0.1 ms instead of 2,020 ms
// only for addresses of this machine: across a network a lost first packet must be sent again
```
