# Before/after examples for tokio cards (73 cards)

Each `## <card id>` section holds one or more examples. A "Generic form" example is language-neutral pseudocode of the technique; the others are real changes, cut down to the lines that show the technique and distilled from the cited commits, not verbatim. Fetch one card's examples with:
awk '/^## tokio-NNN /{p=1;print;next} /^## /{p=0} p' tokio.md

## tokio-001 — Use a fixed-capacity, power-of-two, single-producer ring instead of a general concurrent deque

### Generic form
Before:
```text
function push(q, x):
    lock(q.mutex)
    append(q.items, x)                       // may grow, under the lock
    unlock(q.mutex)
function pop_one(q):
    lock(q.mutex)
    x = none
    if len(q.items) > 0:
        x = pop_front(q.items)
    unlock(q.mutex)
    return x
```
After:
```text
function push(q, x):                         // one producer; N slots, a power of two
    if q.tail - q.cached_head == N:
        q.cached_head = load_acquire(q.head)             // look at the other side only now
        if q.tail - q.cached_head == N:
            return false                     // full: the caller spills or waits
    q.slots[q.tail & (N - 1)] = x
    store_release(q.tail, q.tail + 1)
    return true
function pop_one(q):                         // one consumer; its fields on another cache line
    if q.head == q.cached_tail:
        q.cached_tail = load_acquire(q.tail)
        if q.head == q.cached_tail:
            return none
    x = q.slots[q.head & (N - 1)]
    store_release(q.head, q.head + 1)
    return x
// 15-25x when both threads run flat out (50 ns -> 2-3 ns), 7x when the consumer is slower
// the cached index gives 1.5x of that; differs: push can fail, so the caller needs a plan for it
```

## tokio-003 — Hierarchical timing wheel with per-level occupancy bitmaps instead of a heap

### Generic form
Before:
```text
function insert(heap, when, id):
    heappush(heap, (when, id))             // O(log n) moves
function pop_next(heap):
    return heappop(heap)
```
After:
```text
function insert(w, when, id):          // when >= w.now; 6 levels of 64 slots cover 2^36 ticks
    level = (bit_width((when xor w.now) | 1) - 1) div 6
    slot = (when >> (6 * level)) & 63
    w.slots[level][slot].append((when, id));  w.occupied[level] |= 1 << slot
function pop_next(w):
    for level in 0..6:
        if w.occupied[level] == 0: continue
        slot = ctz(w.occupied[level]);  due = w.slots[level][slot];  shift = 6 * level
        w.now = (w.now >> (shift + 6) << (shift + 6)) | (slot << shift)
        if level == 0: x = due.pop()
        if level > 0 or not due: w.occupied[level] &= ~(1 << slot);  w.slots[level][slot] = []
        if level == 0: return x
        for (when, id) in due: insert(w, when, id)    // cascade to lower levels
        return pop_next(w)
    return none    // order within a tick is lost; an array heap won at 8-64 timers, the wheel by 1.3-2.3x from 1000 up
```

## tokio-004 — Keep an occupancy bitmap so searches skip empty candidates

### Generic form
Before:
```text
find():
    for i in 0..n:
        if queue[i] is not empty: return i
    return NONE
```
After:
```text
# bit i of mask is set exactly while queue[i] is not empty
find():
    for w in 0..ceilDiv(n, WORD):
        if mask[w] != 0:
            return w*WORD + countTrailingZeros(mask[w])
    return NONE
# push into an empty queue sets the bit
# the pop that empties a queue clears it
```

## tokio-005 — Index-plus-generation handles (slabs, stacks, tokens), and know when a pointer is cheaper

### Generic form
Before:
```text
node = allocate(Node)
head = pointer                        # 64 bits, no room for a version
free(node)                            # late reader may crash
```
After:
```text
i = pool.allocateIndex()              # 32 bits
head = pack(i, version + 1)           # one 64-bit atomic
pool.recycle(i)                       # memory stays readable
```

## tokio-006 — Validate only the newly appended suffix

### Generic form
Before:
```text
function append(buf, chunk):
    buf.data += chunk
    return check(buf.data)                 // whole buffer again after every read
function check(data):                // (length of the valid part, broken?)
    return validate_utf8(data)
```
After:
```text
function append(buf, chunk):           // buf.valid = 0 at the start
    buf.data += chunk
    (n, broken) = validate_utf8(buf.data[buf.valid :])     // new bytes only
    buf.valid += n                         // a character cut off at the end stays unchecked
    return (buf.valid, broken)
// validate_utf8 returns the length of the valid part, and whether an error follows it
// (an incomplete last character is not an error yet; it is one at end of input)
// 8x for 4 KB in 16 reads, 125x for 256 KB in 256 reads; the same cost for a single read
```

## tokio-007 — Use a cheap sampled heuristic instead of full validation on a hot path

### Generic form
Before:
```text
function choose_mode(data):
    if is_valid_utf8(data): return TEXT      // reads everything, only to choose a strategy
    return BINARY
```
After:
```text
function choose_mode(data):                  // a guess: a wrong one may only cost time
    for i in 0..min(32, len(data)):
        if data[i] >= 128 or data[i] == 0: return BINARY
    return TEXT
// 188x for 100,000 bytes, 0.67x for 100 bytes, where the full test is vectorised and just as short
// takes text in other scripts for binary, and binary data behind a plain header for text
```

## tokio-008 — Private per-worker queues plus one shared injection queue, with an atomic length in front of its lock

### Generic form
Before:
```text
function next_task(p, me):
    lock(p.mutex)                        // every worker, for every task
    t = pop_front(p.tasks)
    unlock(p.mutex)
    return t
```
After:
```text
function next_task(p, me):               // me.own: queue of this worker, stealing takes its front
    me.n += 1
    if me.n % 61 == 0:                   // now and then the shared queue first, or it could starve
        t = take_shared(p)
        if t != none:
            return t
    t = pop(me.own)
    if t == none:
        t = take_shared(p)
    if t == none:
        t = steal(p, me)
    return t                             // none: look once more after announcing the sleep
function take_shared(p):
    if load(p.shared_len) == 0:          // the usual case, without the lock
        return none
    lock(p.mutex)
    t = pop_front(p.shared)              // may be empty by now
    store(p.shared_len, len(p.shared))
    unlock(p.mutex)
    return t
function add_task(p, me, t):             // me: none if the caller is no worker
    if me != none:
        append(me.own, t)
        return
    lock(p.mutex)
    append(p.shared, t)
    store(p.shared_len, len(p.shared))
    unlock(p.mutex)
// timed, tasks that make tasks, 4-12 workers: 5-6x over one queue for tasks without work, 1.3x (4)
// to 4.5x (12) for tasks of 1 us; 1.2x and nothing with one worker
```

## tokio-009 — Same-thread submissions skip synchronization

### Generic form
Before:
```text
function schedule(pool, t):                  // from any thread
    lock(pool.mutex)
    append(pool.queue, t)
    unlock(pool.mutex)
    wake_worker(pool)
```
After:
```text
function schedule(pool, t):                  // current: thread-local, none outside the pool
    if current != none and current.pool == pool:
        append(current.local, t)             // this thread looks here before it sleeps
        return
    lock(pool.mutex)
    append(pool.queue, t)
    unlock(pool.mutex)
    wake_worker(pool)
// one thread: 4-7x, eight: 33x per task (650 ns -> 20 ns)
// other threads do not see these tasks unless they can steal them
```

## tokio-011 — Steal half of the victim's queue in one claim, and run one stolen task immediately

### Generic form
Before:
```text
# worker's own queue is empty
for victim in other_workers:
    task = victim.queue.take_one()     # back again after every task
    if task: run(task); break
```
After:
```text
# worker's own queue is empty
for victim in other_workers:
    n = victim.queue.length
    batch = victim.queue.take_oldest(n - n / 2)   # one claim, rounds up
    if batch is empty: continue
    task = batch.remove_last()
    own.queue.append_all(batch)        # publish the rest at once
    run(task)
    break
```

## tokio-012 — Spill and refill in batches: one lock per half-queue, and spill the newest half

### Generic form
Before:
```text
function push_local(w, pool, t):
    if len(w.items) == 256:
        lock(pool.mutex)
        append(pool.queue, t)                // full: from now on a lock for every task
        unlock(pool.mutex)
        return
    append(w.items, t)
```
After:
```text
function push_local(w, pool, t):
    if len(w.items) < 256:
        append(w.items, t)
        return
    batch = w.items[0..128]                  // room for 128 more without a lock
    w.items = w.items[128..256]
    append(batch, t)
    lock(pool.mutex)
    extend(pool.queue, batch)
    unlock(pool.mutex)
function refill(w, pool):                    // the local queue is empty
    lock(pool.mutex)
    n = min(ceil(len(pool.queue) / pool.workers), 128)   // leave some for the others
    for i in 0..n:
        append(w.items, pop_front(pool.queue))
    unlock(pool.mutex)
    return n
// 4 threads that overflow their queues: 13x per task (178 ns -> 14 ns)
// simulated, 1,000 tasks: 6 locks instead of 744
```

## tokio-013 — Check the shared queue first every N ticks, with N tuned from measured task cost

### Generic form
Before:
```text
function next_task(w):
    w.n += 1
    if w.n % 61 == 0:                    // 61 tasks of 1 ms: others wait for 61 ms
        t = take_shared()
        if t != none:
            return t
    return pop_front(w.own)
```
After:
```text
function next_task(w):                   // w.every: 61 at first; w.mean: 0; w.n: 0
    w.n += 1
    if w.n >= w.every:
        w.n = 0
        time = now()
        mean = (time - w.since) / w.every          // of the tasks since the last look
        w.since = time
        w.mean = 0.9 * w.mean + 0.1 * mean
        w.every = min(max(floor(GOAL / max(w.mean, 1)), 2), 255)   // GOAL: 200 us
        t = take_shared()
        if t != none:
            return t
    t = pop_front(w.own)
    if t == none:
        t = take_shared()
    return t
// simulated: with tasks of 1 ms work from outside waits up to 1 instead of 60 ms; with tasks of 2
// us the shared queue is looked at once per 102 instead of 61 tasks
// a time spent asleep must not count: set w.since after each sleep
```

## tokio-015 — Throttle idle-worker wakeups: cap searchers, wake only when nobody is searching, chain the rest

### Generic form
Before:
```text
finish(tasks):
  lock(queue_lock)
  for t in tasks:
    insert(queue, t)
    signal(worker_condition)   // sleeper wakes, hits the lock
  unlock(queue_lock)
```
After:
```text
take_task():                   // caller holds queue_lock
  task = remove_first_ready(queue)
  more = task != null and exists_ready(queue)
         and not wake_in_flight
  if more: wake_in_flight = true
  unlock(queue_lock)
  if more: signal(worker_condition)
  return task                  // null: caller sleeps
// a woken worker clears wake_in_flight under the lock
```

## tokio-016 — Signal a thread only if it is actually parked; coalesce repeated wakes into one

### Generic form
Before:
```text
post: publish(item);  kernel_post()           // even if the peer is running
```
After:
```text
post:
    publish(item)                    // sequentially consistent
    if exchange(parked, false): kernel_post()
consumer, when it finds nothing:
    store(parked, true)              // sequentially consistent
    if still nothing published:
        kernel_wait()
    else if not exchange(parked, false):
        kernel_wait()                // a post is on its way: consume it
```

## tokio-017 — Make the event poller the thread parker, and let one idle worker at a time own it

### Generic form
Before:
```text
function idle(p, w):
    wait_for_task(w)                     // and another thread that waits for events and timers
```
After:
```text
function idle(p, w):
    if try_lock(p.driver):               // one idle worker waits for events for all of them
        poll_events(p, next_timer(p))    // ends early when wake() is called for this worker
        unlock(p.driver)
        return
    wait_for_wake(w)                     // the others wait for a cheap signal
function wake(p, w):
    store(w.woken, true)                 // first, so that a worker about to wait sees it
    signal_event(p)                      // harmless if w is not the one that polls
    signal(w.wake)
// simulated, 3,000 random schedules of 3 workers: never two of them in the poller, no wake-up lost,
// and no extra thread that only waits for events
// a worker that stops polling because it got work must wake another idle one to poll instead
```

## tokio-018 — Spin briefly before parking, and measure how brief

### Generic form
Before:
```text
fn next_job() {
  loop {                               // spins for as long as the pool is idle
    let job = find_job()
    if job != NONE { return job }
  }
}
```
After:
```text
fn next_job() {
  let rounds = 0
  let ticket = 0
  loop {
    let job = find_job()
    if job != NONE { return job }
    rounds += 1
    if rounds == SEARCH_ROUNDS { ticket = announce_sleepy() }     // then search once more
    yield_cpu()
    if rounds > SEARCH_ROUNDS {
      sleep_unless_posted_since(ticket)
      rounds = 0
    }
  }
}
```

## tokio-019 — When a task must block, hand off the worker's queues, not the task

### Generic form
Before:
```text
function block_on(w, f):
    r = f()                              // tasks in w.queue wait for as long as this takes
    return r
```
After:
```text
function block_on(w, f):                 // f may block; w: the state of this worker
    if w.next != none:
        push_front(w.queue, w.next)      // a private place that no thief can see
        w.next = none
    c = w.core                           // queue, timers and the duty to poll
    w.core = none
    start_or_wake_thread(run_worker, c)  // goes on with them at once
    r = f()
    w.core = take_idle_core()            // none: this thread ends its work after the task
    return r
// simulated, a call that blocks for 1,000 steps with 4 tasks waiting: the last of them starts after
// 3 instead of 1003 steps
// each call may start a thread: only for calls that block for a while, not for short ones
```

## tokio-020 — An elastic blocking pool: reuse idle threads, count notifications exactly, scan shards fairly

### Generic form
Before:
```text
function run_blocking(pool, job):
    spawn_thread(job)                        // 50 us and a stack for each job
```
After:
```text
function run_blocking(pool, job):
    lock(pool.mutex)
    append(pool.jobs, job)
    if pool.idle > 0:
        pool.idle -= 1                       // counted here, not by the thread that wakes up
        pool.wakes += 1
        signal(pool.changed)
    else if pool.threads < pool.max_threads:
        pool.threads += 1
        spawn_worker(pool)
    unlock(pool.mutex)                       // else a busy thread takes it when it is done
function worker(pool):
    lock(pool.mutex)
    loop:
        while len(pool.jobs) > 0:
            job = pop_front(pool.jobs)
            unlock(pool.mutex)
            job()
            lock(pool.mutex)
        if pool.stopped:
            break
        pool.idle += 1
        while pool.wakes == 0 and not pool.stopped:
            wait(pool.changed, pool.mutex)   // may return without a reason: wakes decides
        if pool.wakes > 0:
            pool.wakes -= 1
    pool.threads -= 1
    unlock(pool.mutex)
// 200x per job when a thread is idle (80 us -> 0.4 us); simulated, 12 jobs: 3 threads instead of 12
// max_threads must cover jobs that wait for each other, or they hang
```

## tokio-021 — Cooperative preemption: a per-task operation budget in a thread-local counter

### Generic form
Before:
```text
function copy_all(src, dst):                 // a task; await gives up the thread only to wait
    loop:
        x = src.read()                       // always ready: other tasks never run
        if x == none:
            return
        dst.write(x)
```
After:
```text
budget = 128                                 // thread-local
function run_task(t):                        // scheduler: a new budget for every slice
    budget = 128
    return t.step()
function copy_step(src, dst):
    loop:
        if budget == 0:
            return AGAIN                     // back to the end of the queue, and wake it
        x = src.read()
        if x == none:
            return DONE
        budget -= 1                          // only for real progress
        dst.write(x)
// simulated, two tasks with 300 ready items each: the second starts after 128 items, not 300
// costs one test and one decrement per item; a source that does not count can still block all
```

## tokio-022 — Budget accounting rules: charge only for progress, after acquisition, and exempt watchdogs

### Generic form
Before:
```text
function poll_all(budget, sources):
    for s in sources:
        budget.left -= 1                 // also if there was nothing: 128 idle ones use it up
        if budget.left < 0:
            return "again later"
        x = try_receive(s)
        if x != none:
            return x
    return none
```
After:
```text
function poll_all(budget, sources):
    for s in sources:
        if budget.left <= 0:
            return "again later"
        x = try_receive(s)
        if x != none:
            budget.left -= 1             // only for real progress
            return x
    return none
function with_deadline(budget, deadline, work):
    r = work(budget)
    if r == "again later" and now() >= deadline:           // looks at the clock without the budget,
        return "timeout"                                   // or a busy task would never time out
    return r
// simulated, 128 idle sources and a ready one behind them, a budget of 128: its 3 items are
// received; before none was, however often the task ran
```

## tokio-023 — Yield to a deferred list that is flushed after the event driver runs

### Generic form
Before:
```text
function yield_now(w, task):
    push_front(w.queue, task)            // it runs again at once; events and others go on waiting
```
After:
```text
function yield_now(w, task):
    append(w.deferred, task)             // not in the queue yet
function turn(w):
    for i in 0..61:
        t = pop_front(w.queue)
        if t == none:
            break
        run(t)
    timeout = none
    if len(w.queue) > 0 or len(w.deferred) > 0:
        timeout = 0                      // there is work: look, but do not sleep
    poll_events(w, timeout)              // tasks that it wakes stand before the deferred ones
    for t in take_all(w.deferred):
        append(w.queue, t)
// simulated, a task yields 300 times: the task behind it starts after 2 instead of 301 steps, an
// event that came after 5 steps is seen after 6 instead of 302
// a worker that hands its queue to another one must hand over w.deferred too
```

## tokio-027 — Re-run work only when it was signalled, and drop signals that cannot matter

### Generic form
Before:
```text
function loop_pass(task):
    if task.done:
        return
    task.done = poll(task)                   // runs even if nothing changed since the last pass
```
After:
```text
function new_task():
    return {done: false, woken: true}        // true: the first pass must always poll
function wake(task):                         // from any thread, after the data is ready
    atomic_store(task, "woken", true)
function loop_pass(task):
    if task.done:
        return
    if not atomic_swap(task, "woken", false):        // cleared before polling: no wake is lost
        return
    task.done = poll(task)
// 8.6x for a poll of 12 ns that has nothing to do; the swap costs more than a load under contention
// everything that poll waits for must call wake
```

## tokio-028 — Cheap preflight checks before maintenance, and skip it if another thread is already on it

### Generic form
Before:
```text
function maintain(q):
    lock(q)                                  // on every pass, although the queue is mostly empty
    items = q.items
    q.items = []
    unlock(q)
    for x in items:
        process(x)
```
After:
```text
function push(q, x):
    lock(q)
    append(q.items, x)
    atomic_store(q, "count", len(q.items))
    unlock(q)
function maintain(q):
    while atomic_load(q, "count") > 0:       // one load when there is nothing to do
        if not try_lock(q):
            return                           // the holder checks the count again when it is done
        items = q.items
        q.items = []
        atomic_store(q, "count", 0)
        unlock(q)
        for x in items:
            process(x)
// 6-9x for an empty queue and a free lock (3.6 ns -> 0.6 ns), more under contention
// if a push may hold the lock at that moment, the next pass must run soon
```

## tokio-031 — One allocation per object, hot fields first, cold fields last

### Generic form
Before:
```text
function new_task(id, work):
    t = allocate({state: 0, id: id})
    t.body = allocate({step: 0, work: work})    // three allocations for each task
    t.rare = allocate({name: none, waker: none})
    return t
function run_task(t):
    t.state = 1
    t.body.step += t.body.work
    return t.body.step
```
After:
```text
function new_task(id, work):             // state and body first, rare fields last, all in one block
    return allocate({state: 0, id: id, step: 0, work: work, name: none, waker: none})
function run_task(t):
    t.state = 1
    t.step += t.work
    return t.step
// timed: 2.2 to 3.3x faster to make and drop; running them was equal (1.0 to 1.03x), also with the rare
// fields in the middle
// the whole block lives until the last user of any part has gone
```

## tokio-034 — Shrink the handle users embed; keep data in the shared node

### Generic form
Before:
```text
function new_timer(wheel, deadline, id):
    node = {deadline: deadline}
    add_timer(wheel, node)
    return {node: node, deadline: deadline, id: id, wheel: wheel, flags: 0}    // moved with its owner
function deadline_of(h):
    return h.deadline
```
After:
```text
function new_timer(wheel, deadline, id):
    node = {deadline: deadline, id: id, wheel: wheel, flags: 0}
    add_timer(wheel, node)
    return node                          // one pointer; the data stays in the shared node
function deadline_of(h):
    return h.deadline                    // through the pointer
// timed: moving the handles 3.1 to 6.7x faster (8, not 48 bytes), reading a deadline 0.65 to 0.95x
// for handles that are stored in other objects and moved; keep a copy of a field that is read in loops
```

## tokio-037 — Keep big values off the stack: heap-allocate early and construct in place

### Generic form
Before:
```text
function add_task(list, state):          // state: 64 KB, copied into each frame on the way
    prepare(list, state)
function prepare(list, state):
    append(list, make_box(state))
```
After:
```text
function add_task(list):
    s = allocate(STATE_SIZE)             // built where it stays
    init_state(s)
    prepare(list, s)                     // from here on only the pointer moves
function prepare(list, s):
    append(list, s)
// timed, passed through three calls: 65,536 bytes 9 to 10 instead of 16 us; no difference for 32
// bytes to 16 KB, so it is not worth it below that
```

## tokio-038 — Coalesce per-thread state into one constant-initialized context

### Generic form
Before:
```text
BUDGET = thread_variable(make_budget)    // each is made at its first use, tested at every use
RANDOM = thread_variable(make_random)
CURRENT = thread_variable(make_current)
function poll_once():
    BUDGET.get().left -= 1
    return RANDOM.get().seed + CURRENT.get().task + BUDGET.get().left
```
After:
```text
CONTEXT = thread_block({left: 128, seed: 1, task: 0})    // constants, so there is nothing to make
function poll_once():
    c = CONTEXT.get()                    // one address for all
    c.left -= 1
    return c.seed + c.task + c.left
// timed: 1.6 to 2x faster for four values; the read of a single value became a plain load (1 ns less)
// a value that needs work to make, or a clean-up at the end of the thread, brings the test back
```

## tokio-039 — Read into uninitialized memory and track an "initialized" watermark

### Generic form
Before:
```text
function read_some(conn, buf):       // buf.data keeps its allocation between reads
    fill(buf.data, 0)                // all of it, every time
    buf.len = read_into(conn, buf.data, len(buf.data))
```
After:
```text
function read_some(conn, buf):
    if not buf.initialised:          // the reader demands initialised memory: do it once
        fill(buf.data, 0)
        buf.initialised = true
    buf.len = read_into(conn, buf.data, len(buf.data))
// 22x for 100-byte reads, 1.3-2.1x when the buffer is filled
// use only data[0..len]: older bytes remain after it
```

## tokio-042 — Start small and don't inherit a grown capacity

### Generic form
Before:
```text
function next_buffer(old):
    return zeroed_buffer(capacity(old))      // one big message made it big for ever
```
After:
```text
function next_buffer(old, need):             // need: bytes that must fit now
    return zeroed_buffer(max(need, 1024))
// 18x after a message of 64 KB, 400x after 4 MB, when 200 bytes are needed
// if every message is large, starting small costs growth copies: measure the usual size
```

## tokio-043 — Pre-size from exact knowledge, and trust size hints only when they are reliable

### Generic form
Before:
```text
function frame(header, payload):
    out = []                         // grows several times on the way
    extend(out, header)
    extend(out, payload)
    return out
```
After:
```text
function frame(header, payload):
    out = with_capacity(len(header) + len(payload))      // one allocation of the exact size
    extend(out, header)
    extend(out, payload)
    return out
// 3.3-3.6x for 16 items, 1.7-2x for larger outputs, when items arrive one at a time
// cap any length that comes from a peer before reserving it
```

## tokio-044 — Probe with a tiny stack read before growing a full buffer

### Generic form
Before:
```text
buf = empty with capacity expected_size
loop:
    if buf is full: grow buf to twice its capacity (at least 1)
    n = read(source, free part of buf)
    if n == 0: return buf
    buf.length += n
```
After:
```text
buf = empty with capacity expected_size
loop:
    if buf is full:
        n = read(source, probe)        # probe: 32 bytes on the stack
        if n == 0: return buf          # no growth just to see the end
        grow buf to max(2 * capacity, length + n)
        append probe[0..n] to buf
        continue
    n = read(source, free part of buf)
    if n == 0: return buf
    buf.length += n
```

## tokio-045 — Buffer small transfers, bypass the buffer for large ones, and size it for the syscall

### Generic form
Before:
```text
function write(w, data):                     // w.buf holds up to 8192 bytes
    while len(data) > 0:
        n = min(len(data), 8192 - len(w.buf))
        w.buf.extend(data[0..n])
        data = data[n..len(data)]
        if len(w.buf) == 8192: w.sink(w.buf); w.buf.clear()
```
After:
```text
function write(w, data):
    if len(w.buf) + len(data) > 8192:
        if len(w.buf) > 0: w.sink(w.buf)     // first what came before, to keep the order
        w.buf.clear()
    if len(data) >= 8192: w.sink(data)       // no detour through the buffer
    else: w.buf.extend(data)
// into memory: 1.8-1.9x for writes of 8 KB, 1.1x for 64 KB, 1.0-1.2x for 100 bytes and 4 KB
// with a system call per sink() it also saves calls: 64 KB goes out in one instead of eight
```

## tokio-047 — Keep allocations out of frequent "status" paths

### Generic form
Before:
```text
function poll_read(s):
    if not s.ready: return Error(new string("would block: " + s.name))
    return s.take()
```
After:
```text
const WOULD_BLOCK = Error("would block")     // static, shared, never freed
function poll_read(s):
    if not s.ready: return WOULD_BLOCK
    return s.take()
// 32x when 3 of 4 polls are not ready
// the caller knows which source it polled, so the name can be added where the error is reported
```

## tokio-049 — Release references as soon as they are dead, not at final deallocation

### Generic form
Before:
```text
drop_last_reader(q):
    mark_closed(q)

drop_last_handle(q):
    destroy_all_items(q)
```
After:
```text
drop_last_reader(q):
    mark_closed(q)                   // new writes are refused from here on
    wait_for_writers_in_progress(q)
    destroy_all_items(q)

drop_last_handle(q):
    destroy_all_items(q)             // nothing left if the reader ended first
```

## tokio-050 — Clamp memory that grows with a configuration knob

### Generic form
Before:
```text
function new_histogram(max_error):
    bits = ceil(log2(1 / max_error))     // an error of 0.000001: 20 bits, 45 million buckets
    return array((65 - bits) * (1 << bits))
```
After:
```text
function new_histogram(max_error):
    bits = ceil(log2(1 / max_error))
    bits = max(0, min(bits, 10))         // 1 in 1,024 is the best that it offers; also right for 0
    return array((65 - bits) * (1 << bits))
// counted, an error of 0.000001: 56,320 instead of 47 million buckets
```

## tokio-052 — Resolve bindings once at construction, not on every use

### Generic form
Before:
```text
function start_timer(t, when):
    if t.driver == none:
        t.driver = current_context().driver  // thread-local lookup and a counted reference
    t.driver.arm(t, when)
```
After:
```text
function new_timer():
    return {driver: current_context().driver}        // fails here when there is no context
function start_timer(t, when):
    t.driver.arm(t, when)
// 5x against a context lookup per use (3.7 ns -> 0.7 ns); against the test above only a branch is saved
// not for objects that are often created and never used
```

## tokio-056 — Use a CPU spin hint, not a yield syscall, for nanosecond waits

### Generic form
Before:
```text
function wait_for_link(n):               // the other thread is between two of its instructions
    while load(n.next) == none:
        yield_to_system()
    return load(n.next)
```
After:
```text
function wait_for_link(n):
    k = 0
    while load(n.next) == none:
        k += 1
        if k <= 1000:
            cpu_relax()
        else:
            yield_to_system()            // the other thread may have lost its core
    return load(n.next)
// timed, two threads that take turns: 0.07 instead of 0.25 us for a round trip; with 48 busy
// threads on 24 cores 0.07 us instead of 3 to 4 ms
```

## tokio-057 — Tell the optimizer invariants it cannot prove

### Generic form
Before:
```text
inline function find(data, key):
  return raw_find(data, key)       // range unknown to the caller

end = find(data, 0) or length(data)
part = data[0 .. end]              // bounds check stays
```
After:
```text
inline function find(data, key):
  i = raw_find(data, key)
  if i != none:
    assume(i < length(data))       // guaranteed by raw_find
  return i

end = find(data, 0) or length(data)
part = data[0 .. end]              // check proven redundant
```

## tokio-058 — Dismiss guards on the success path instead of checking a flag in the destructor

### Generic form
Before:
```text
function poll(task):
    guard = {task: task, done: false}        // cleanup(guard) runs at every exit, also when run throws
    result = run(task)
    guard.done = true                        // a store here
    cleanup(guard)
    return result
function cleanup(guard):
    if not guard.done: guard.task.state = "failed"        // and a test here
```
After:
```text
function poll(task):
    guard = {task: task}                     // cleanup(guard) runs only when run throws
    result = run(task)
    forget(guard)                            // no cleanup on this path: no flag, no test
    return result
function cleanup(guard):
    guard.task.state = "failed"
// 1.00-1.01x: a compiler that sees both functions removes the flag itself
// a forgotten guard must own nothing, or it leaks
```

## tokio-059 — Hoist type-independent logic out of generic code

### Generic form
Before:
```text
generic wait<Clock>(lock, deadline):
    scan slots for readers               # same code for each Clock
    sleepUntil<Clock>(deadline)
```
After:
```text
scanSlots(lock):                         # one copy, not inlined
    scan slots for readers
generic wait<Clock>(lock, deadline):
    scanSlots(lock)
    sleepUntil<Clock>(deadline)
```

## tokio-063 — Skip re-registering a callback that is identical to the stored one

### Generic form
Before:
```text
function poll_ready(s, waker):
    if s.ready:
        return true
    s.waker = clone(waker)               // two atomic counts at every poll: the new and the old one
    return false
```
After:
```text
function poll_ready(s, waker):           // s.waker starts as none; only this task touches it here
    if s.ready:
        return true
    if s.waker == none or not same_target(s.waker, waker):
        s.waker = clone(waker)
    return false
// counted, a task polls 100 times before it is ready: 1 copy instead of 100
// if another thread can take the waker, change it only under the protocol of the state word
```

## tokio-064 — Lend a borrowed handle during a call; refcount only when it escapes

### Generic form
Before:
```text
function poll(task, io):
    task.refs += 1                       // atomic: the waker counts as an owner
    waker = {task: task, owned: true}
    ready = io.poll(waker)
    release(waker)
    return ready
function keep(io, waker):
    waker.task.refs += 1
    io.waiting = {task: waker.task, owned: true}
function release(waker):
    if waker.owned:
        waker.task.refs -= 1
```
After:
```text
function poll(task, io):
    waker = {task: task, owned: false}   // lent: the poller holds the task during the call
    return io.poll(waker)                // nothing to give back
function keep(io, waker):                // only who keeps it counts
    waker.task.refs += 1
    io.waiting = {task: waker.task, owned: true}
function release(waker):
    if waker.owned:
        waker.task.refs -= 1
// timed: 2.5 to 3x faster for a call that does nothing else (1.4 ns less), 1.24 to 1.39x when 1 call in 64 keeps
// it in a list; a count that is not atomic gains 2.2x where one thread owns everything
```

## tokio-065 — Make every wake carry new information

### Generic form
Before:
```text
function fire(event, queue):             // event.waiting: tasks that asked for this event
    event.count += 1
    for t in event.waiting:
        if not t.queued:
            t.queued = true
            queue.push(t)
```
After:
```text
function fire(event, queue):
    event.count += 1
    list = event.waiting
    event.waiting = []                   // each entry is used once; who still waits enters itself again
    for t in list:
        if not t.queued:
            t.queued = true
            queue.push(t)
// timed with 4 events: 1.0 to 1.2x faster, 14% fewer tasks were run for nothing (counted)
// a task must enter itself before it looks at the event for the last time, or a wake is lost
```

## tokio-066 — One static vtable per concrete type, with thin handles to a single block

### Generic form
Before:
```text
// every handle carries its own copies of the function pointers
struct Handle:
    data, poll_fn, drop_fn, wake_fn

poll(handle):
    return handle.poll_fn(handle.data)
```
After:
```text
// one constant table per concrete type T, created at compile time
constant TABLE_T = { poll: poll_T, drop: drop_T, wake: wake_T }

struct Header:                 // first field of the single allocated block
    table                      // points to TABLE_T; must match the block's type

poll(block):                   // every handle is just the block's address
    return block.table.poll(block)
```

## tokio-067 — Prefer concrete types and enum dispatch over boxed trait objects

### Generic form
Before:
```text
// it.next is an indirect call for every element
let it = data.make_iterator()
let sum = 0
let v = it.next()
while v != null {
    sum += v
    v = it.next()
}
```
After:
```text
let sum = 0
for chunk in data.chunks {        // choose the chunk once
    for v in chunk {              // plain array loop, can be vectorised
        sum += v
    }
}
```

## tokio-068 — Allocation-free combinators: state on the stack, a bitmask for bookkeeping

### Generic form
Before:
```text
function join_all(tasks, cx):            // called again at each wake-up
    done = true
    for t in tasks:
        if not t.finished:
            t.finished = poll(t, cx)     // all that are left, whoever has sent the wake-up
            done = done and t.finished
    return done
```
After:
```text
function join_all(j, tasks, cx):         // j.left: a bit for each task, all set; at most 64
    now = swap(j.woken, 0)             // starts with all bits set; before polling, or a wake-up is lost
    now = now & j.left
    while now != 0:
        k = count_trailing_zeros(now)
        now = now & (now - 1)
        if poll(tasks[k], cx):
            j.left = j.left ^ (1 << k)
    return j.left == 0
function wake(j, k, waker):              // each task gets a waker of its own that knows k
    fetch_or(j.woken, 1 << k)
    wake_task(waker)
// counted, 40 tasks, one ready after the other: 80 polls instead of 860
// cheap tasks: polling all of them is as good and needs no wakers of its own
```

## tokio-070 — Put a single-atomic fast path in front of every lock

### Generic form
Before:
```text
await(row):
  lock(m)
  while progress < row: wait(cond, m)
  unlock(m)
```
After:
```text
await(row):
  if atomic_load(progress) >= row: return     # fast path, no lock
  lock(m)
  while atomic_load(progress) < row: wait(cond, m)
  unlock(m)
report(row):
  if atomic_load(progress) >= row: return
  lock(m); atomic_store(progress, row); broadcast(cond); unlock(m)
```

## tokio-071 — Shard a hot lock, then give each owner its own instance

### Generic form
Before:
```text
function put(key, value):
    lock(mutex)                              // every thread waits here
    table.set(key, value)
    unlock(mutex)
```
After:
```text
// 32 shards, each with its own lock, table and cache line
function put(key, value):
    s = shards[hash(key) & 31]
    lock(s.mutex)
    s.table.set(key, value)
    unlock(s.mutex)
function count():                            // exact only while nobody writes
    n = 0
    for s in shards:
        lock(s.mutex)
        n += len(s.table)
        unlock(s.mutex)
    return n
// insert and remove: 4-7x with 4 threads, 8x with 12, 0.93x with one
// a table owned by one thread, no lock at all: 13-14x and 20-22x, where each key has a natural owner
```

## tokio-078 — When a load is not enough, use a no-op RMW

### Generic form
Before:
```text
function before_sleep(worker, shared):   // with single loads, two threads can each miss what the other has just done
    shared.sleeping.store(true)
    if shared.queue_length.load() > 0:   // may be an old value
        worker.stay_awake()
```
After:
```text
function before_sleep(worker, shared):   // the side that adds work: queue_length.fetch_add(1), then looks at sleeping
    shared.sleeping.store(true)
    if shared.queue_length.fetch_add(0) > 0:     // a change by nothing: always sees the latest value
        worker.stay_awake()
// measured: 1.1-1.8 instead of 0.4-0.5 ns, 6.0-7.5 instead of 0.8-1.3 beside a thread that writes the counter:
// only before going to sleep, not in every turn
```

## tokio-082 — Per-waiter atomic status so waiters check and cancel without the shared lock

### Generic form
Before:
```text
function is_notified(list, w):
    lock(list.mutex)                         // for each look, against all other waiters
    r = w.notified
    unlock(list.mutex)
    return r
```
After:
```text
function notify_one(list):
    lock(list.mutex)
    w = none
    if len(list.waiters) > 0:
        w = pop_front(list.waiters)          // unlinked first
        wake = w.wake
        store_release(w.state, NOTIFIED)     // last access to w: its owner may free it now
    unlock(list.mutex)
    if w != none:
        wake()
function is_notified(list, w):
    return load_acquire(w.state) == NOTIFIED
function cancel(list, w):                    // true if w was still waiting
    if load_acquire(w.state) == NOTIFIED:
        return false                         // not in the list any more: no lock
    lock(list.mutex)
    was_waiting = load(w.state) != NOTIFIED
    if was_waiting:
        unlink(list.waiters, w)
    unlock(list.mutex)
    return was_waiting
// 2x per check with one thread, 15-20x with eight
// wake is copied out first: after the store, w may be gone
```

## tokio-083 — Detach the waiter set in O(1) before waking it

### Generic form
Before:
```text
function notify_all(event):
    lock(event.mutex)
    while len(event.waiters) > 0:
        wake(pop_front(event.waiters))       // 15 ns or more each, with the lock held
    unlock(event.mutex)
```
After:
```text
function notify_all(event):
    lock(event.mutex)
    batch = event.waiters                    // take the whole list: one pointer
    event.waiters = []
    unlock(event.mutex)
    for w in batch:
        wake(w)                              // a woken task can take the lock at once
// 100 waiters: the lock is held for less than 100 ns instead of 1.5 us
// whoever starts to wait during the wake-ups is in the new list and waits for the next event
// if waiters can give up, their nodes must stay valid: cancel under a lock, or count references
```

## tokio-084 — Epoch counter instead of pre-registration for "notify all"

### Generic form
Before:
```text
function make_wait(bell):                    // must see a ring that comes before the first poll
    w = {done: false}
    lock(bell)
    append(bell.waiting, w)
    unlock(bell)
    return w
function poll(bell, w):
    return w.done
function ring_all(bell):
    lock(bell)
    for w in bell.waiting:
        w.done = true
    bell.waiting = []
    unlock(bell)
```
After:
```text
function make_wait(bell):
    return {epoch: atomic_load(bell.epoch), listed: false, done: false}
function poll(bell, w):
    lock(bell)
    if bell.epoch.v != w.epoch:              // a ring since make_wait
        w.done = true
    else if not w.listed:
        w.listed = true
        append(bell.waiting, w)              // for the wake-up only
    unlock(bell)
    return w.done
function ring_all(bell):
    lock(bell)
    bell.epoch.v += 1
    bell.waiting = []                        // wake each of them
    unlock(bell)
// 7.3-7.6x when 1 of 10 waits is really polled
// a wait dropped while listed must leave the list; the counter may wrap: make it wide
```

## tokio-085 — Block-linked MPSC queue: claim slots with one fetch_add, recycle blocks

### Generic form
Before:
```text
enqueue(x):
    node = allocate(x)                  # per element
    tail.next = node; tail = node
```
After:
```text
enqueue(x):
    if tail.used == SEG:
        next = allocateSegment(); tail.next = next; tail = next
    tail.items[tail.used] = x
    tail.used += 1                      # published with release order
# initial tail is a segment stored inside the queue object
```

## tokio-086 — Broadcast as one bounded ring that overwrites the oldest, with per-slot locking

### Generic form
Before:
```text
function send(subscribers, x):
    for s in subscribers:
        lock(s.mutex)
        append(s.queue, x)                   // a slow reader's queue grows without a limit
        unlock(s.mutex)
```
After:
```text
function send(ring, x):                      // one sender at a time; ring.end starts at 0
    s = ring.slots[ring.end % len(ring.slots)]
    lock(s.mutex)                            // only against readers of this very slot
    s.value = x                              // overwrites the oldest
    s.pos = ring.end                         // starts at -1
    unlock(s.mutex)
    store_release(ring.end, ring.end + 1)
function receive(ring, r):                   // returns the value and the number of missed ones
    end = load_acquire(ring.end)
    if r.next == end:
        return none, 0
    missed = 0
    loop:
        s = ring.slots[r.next % len(ring.slots)]
        lock(s.mutex)
        ok = s.pos == r.next
        x = s.value
        unlock(s.mutex)
        if ok:
            r.next += 1
            return x, missed
        oldest = max(r.next + 1, load_acquire(ring.end) - len(ring.slots))
        missed += oldest - r.next            // overtaken: go on with the oldest one left
        r.next = oldest
// one sender: 4x for 4 subscribers, 23x for 16; memory no longer grows with a slow one
// differs: slow readers lose messages and learn how many
```

## tokio-087 — Conflate to the latest value when only current state matters

### Generic form
Before:
```text
// producer                                  // the consumer wants the current state only
lock(m); queue.push(state); unlock(m)
// consumer
for s in take_all(queue): show(s)
```
After:
```text
// producer
lock(m); latest = state; version += 1; unlock(m)
// consumer
lock(m); s = latest; v = version; unlock(m)
if v != seen:
    seen = v
    show(s)
// consumer looks after every 64 updates: 32x on 1 thread, 2.5-3x on 4, 3.7-4x on 12
// intermediate values are lost: not for events or differences; memory stays constant
```

## tokio-090 — Try-lock first to skip the lock-ordering retry dance

### Generic form
Before:
```text
function lock_parent(node):                  // called with node locked; order: parent, child
    loop:
        p = node.parent
        unlock(node.mutex)                   // always give up the child first
        lock(p.mutex)
        lock(node.mutex)
        if node.parent == p:
            return p
        unlock(p.mutex)                      // moved to another parent meanwhile
```
After:
```text
function lock_parent(node):
    loop:
        p = node.parent
        if try_lock(p.mutex):                // cannot deadlock: it does not wait
            return p                         // node stayed locked, so p is still its parent
        unlock(node.mutex)
        lock(p.mutex)
        lock(node.mutex)
        if node.parent == p:
            return p                         // the rest of node may have changed: look again
        unlock(p.mutex)
// 1.5x when the parent is free, one more failed try when it is not
// taking a lock against the order is safe only with a try that never waits
```

## tokio-095 — Keep a copy pipeline full, and flush when the source stalls

### Generic form
Before:
```text
function pump(c):                        // called when either side is ready
    loop:
        if len(c.buf) == 0:
            b = try_read(c.from, CAP)
            if b == WOULD_BLOCK:
                return                   // data may still sit in the writer's own buffer
            if len(b) == 0:
                c.done = true
                flush(c.to)
                return
            append_bytes(c.buf, b)
        n = try_write(c.to, c.buf)       // as small as that one read was
        if n == WOULD_BLOCK:
            return
        drop_front(c.buf, n)
```
After:
```text
function pump(c):                        // c.ended, c.unflushed and c.done start as false
    loop:
        moved = false
        if not c.ended and len(c.buf) < CAP:
            b = try_read(c.from, CAP - len(c.buf))   // also while the writer is stuck
            if b != WOULD_BLOCK:
                moved = true
                c.ended = len(b) == 0
                append_bytes(c.buf, b)
        if len(c.buf) > 0:
            n = try_write(c.to, c.buf)
            if n != WOULD_BLOCK:
                moved = true
                c.unflushed = true
                drop_front(c.buf, n)
        if not moved or (c.ended and len(c.buf) == 0):
            if c.unflushed and len(c.buf) == 0:
                flush(c.to)              // the far side may need this before it sends more
                c.unflushed = false
            c.done = c.ended and len(c.buf) == 0
            return
// simulated: 1.2x fewer writes; the first version left bytes unsent whenever the source paused
// more flushes on a connection where both sides talk in small pieces
```

## tokio-096 — Do more work per hand-off to a blocking thread pool

### Generic form
Before:
```text
function list_folder(pool, dir):
    out = []
    loop:
        e = wait_for(run_on(pool, next_entry, dir))      // there and back for each entry
        if e == none:
            return out
        append(out, e)
```
After:
```text
function next_entries(dir):              // runs on the pool
    batch = []
    while len(batch) < 32:
        e = next_entry(dir)
        if e == none:
            break
        append(batch, e)
    return batch
function list_folder(pool, dir):
    out = []
    loop:
        batch = wait_for(run_on(pool, next_entries, dir))
        for e in batch:
            append(out, e)
        if len(batch) < 32:
            return out
// 320 entries: 33x (136 us -> 4 us)
```

## tokio-097 — Submit blocking syscalls asynchronously to the kernel instead of to a thread pool

### Generic form
Before:
```text
function read_all(pool, file, requests, done):
    for r in requests:
        pool.push(() => done(r, file.read(r.at, r.size)))    // a blocked thread for each read under way
```
After:
```text
function read_all(port, file, requests, done):
    next = 0
    open = 0
    while next < length(requests) or open > 0:
        while next < length(requests) and open < 32:
            port.start_read(file, requests[next])            // returns at once
            next += 1
            open += 1
        for c in port.wait():            // one call can bring many results
            done(c.request, c.data)
            open -= 1
// timed on Windows, 2,048 scattered reads of 16 KB: one thread is as fast as 32 blocked ones
// (0.89 to 13x and 0.78 to 13x over one read at a time; no gain in runs with a busy disk)
// the buffer belongs to the system until the result is there
```

## tokio-098 — Size the event batch to what the consumer can absorb, and reuse the array

### Generic form
Before:
```text
function poll_events(poller, worker, shared):    // worker.queue holds worker.capacity tasks
    events = wait_events(poller, 1024, 0)    // into a new array each time
    for e in events:
        if len(worker.queue) < worker.capacity:
            append(worker.queue, e)
        else:
            push_shared(shared, e)       // takes a lock that all workers use
```
After:
```text
function poll_events(poller, worker, shared):    // worker.events: one array for ever
    room = worker.capacity - len(worker.queue)
    if room == 0:
        return                           // the kernel keeps them for the next poll
    n = wait_events_into(poller, worker.events, min(room, len(worker.events)), 0)
    for i in 0..n:
        append(worker.queue, worker.events[i])
// simulated under overload: no event goes through the shared queue any more
// take many events in the poll that sleeps; the small limit is for polls between tasks
```

## tokio-099 — Pack readiness, an event tick, a slot generation and a shutdown flag into one atomic

### Generic form
Before:
```text
function set_ready(r, gen, bits):        // the poller has an event for this slot
    lock(r.mutex)
    if r.gen == gen:                     // else: meant for a former owner of the slot
        r.ready = r.ready | bits
        r.tick += 1
    unlock(r.mutex)
function look(r):
    lock(r.mutex)
    seen = {ready: r.ready, tick: r.tick}
    unlock(r.mutex)
    return seen
function clear_ready(r, seen, bits):     // an operation said "would block"
    lock(r.mutex)
    if r.tick == seen.tick:
        r.ready = r.ready - (r.ready & bits)
    unlock(r.mutex)
```
After:
```text
function set_ready(r, gen, bits):        // word: ready 0-7, tick 8-15, gen 16-23; starts at 0
    loop:
        old = load_acquire(r.word)
        if ((old >> 16) & 255) != gen:
            return
        tick = (((old >> 8) & 255) + 1) & 255
        next = (gen << 16) | (tick << 8) | (old & 255) | bits
        if compare_exchange(r.word, old, next):
            return
function look(r):
    return load_acquire(r.word)          // everything at one moment, with one load
function clear_ready(r, seen, bits):
    old = load(r.word)
    while (old >> 8) == (seen >> 8):     // else a newer event came: its bits must stay
        if compare_exchange(r.word, old, old - (old & bits)):
            return
        old = load(r.word)
// look: 1.3 ns instead of 3.4 on one thread, 2 ns instead of 160 with 4 threads; change: 1.4x and 3x
// an 8-bit tick or gen can come round again: give them more bits if events can be very late
```

## tokio-100 — Keep the registration path thin: owner-held handles, pointer tokens, no syscalls under locks

### Generic form
Before:
```text
function register(t, c):
    lock(t.lock)
    c.token = t.slots.insert(c)
    t.poller.add(c.socket, c.token)      // a system call while all others wait for the lock
    unlock(t.lock)
function on_event(t, token):
    c = t.slots.find(token)              // none if the slot has been used again
    if c != none:
        c.wake()
```
After:
```text
function register(t, c):
    lock(t.lock)
    add(t.all, c)                        // keeps c alive
    unlock(t.lock)
    t.poller.add(c.socket, address_of(c))
function close(t, c):
    c.socket.close()                     // the system forgets it, unless the socket was duplicated
    lock(t.lock)
    append(t.gone, c)                    // not freed yet: an event of this turn may still name it
    unlock(t.lock)
function turn(t):                        // one thread
    lock(t.lock)
    old = t.gone
    t.gone = []
    for c in old:
        remove(t.all, c)
    unlock(t.lock)
    for c in old:
        c.free()                         // closed before this wait begins, so no event can name it
    for token in t.poller.wait():
        object_at(token).wake()
// measured: the way from the event to the object is 1.3 to 3.0 times as fast as through an array of slots with version numbers
```

## tokio-102 — Turn asynchronous OS notifications into one coalesced event-loop wakeup

### Generic form
Before:
```text
function on_signal(s, number):           // runs inside the interrupted code
    write_byte(s.pipe, number)           // one per signal; what if the pipe is full?
function on_pipe_readable(s):
    for number in read_bytes(s.pipe):
        handle(number)
```
After:
```text
function on_signal(s, number):           // pending (32 bits) and woken start at 0
    atomic_or(s.pending, 1 << number)
    if exchange(s.woken, 1) == 0:
        write_byte(s.pipe, 1)            // at most one byte is ever in the pipe
function on_pipe_readable(s):
    read_bytes(s.pipe)
    store_ordered(s.woken, 0)            // FIRST this, then take the bits, or one gets lost
    bits = exchange(s.pending, 0)
    for number in 0..32:
        if (bits & (1 << number)) != 0:
            handle(number)
// simulated: 3 wake-ups for 10 signals in bursts, and the pipe can never be full
// differs: signals of one kind that come together are handled once; needs a counter if each matters
```

## tokio-103 — Make child-process exit an event, not a scan

### Generic form
Before:
```text
function turn(events, children):
    dispatch_all(events)
    for c in copy_of(children):          // every child, in every turn
        code = try_wait(c.pid)
        if code != none:
            remove(children, c)
            c.on_exit(code)
```
After:
```text
function watch(poller, c):               // called when somebody starts to wait for the child
    c.fd = open_process_fd(c.pid)        // becomes readable when the process ends
    poller_add(poller, c.fd, c)          // reports it too if the child has ended already
function on_process_fd(poller, c):       // only for the child that has ended
    poller_remove(poller, c.fd)
    close(c.fd)
    c.on_exit(try_wait(c.pid))
// counted for 8 children over 100 turns: 10x fewer system calls, none in turns without an exit
// without process descriptors: scan all children, but only after SIGCHLD has set a flag
```

## tokio-104 — Register a timer only when someone actually waits on it

### Generic form
Before:
```text
function make_timeout(clock, duration):
    t = {deadline: clock.now + duration, registered: true}
    timer_insert(t)                          // lock and insert, although most operations finish first
    return t
function poll(clock, t):
    return clock.now >= t.deadline
function drop(t):
    timer_remove(t)
```
After:
```text
function make_timeout(clock, duration):      // the deadline counts from here, not from the first poll
    return {deadline: clock.now + duration, registered: false}
function poll(clock, t):
    if clock.now >= t.deadline:
        return true
    if not t.registered:                     // only now somebody really waits
        t.registered = true
        timer_insert(t)
    return false
function drop(t):
    if t.registered:
        timer_remove(t)
// 26-28x when 1 of 50 operations has to wait
```

## tokio-106 — Reset an existing timer instead of dropping it and creating a new one

### Generic form
Before:
```text
function next_tick(state, now, period):
    cancel_timer(state.timer)                // leave the wheel, free
    state.timer = make_timer(now + period)   // allocate, initialise, enter the wheel
```
After:
```text
function next_tick(state, now, period):
    if state.timer == none:                  // first use
        state.timer = make_timer(now + period)
        return
    move_deadline(state.timer, now + period) // later: store it, the wheel moves the entry when it fires
// 61x for the bookkeeping of 1,000 timeouts; an earlier deadline still has to move in the wheel
// the timer may be firing at this moment: change it under the lock or with an atomic state
```

## tokio-108 — Give each worker its own timer structure; send cross-thread changes as messages

### Generic form
Before:
```text
function set_timer(shared, worker, t):
    lock(shared)
    shared.wheel.insert(t)
    unlock(shared)
function cancel(shared, worker, t):
    lock(shared)
    shared.wheel.remove(t)
    unlock(shared)
```
After:
```text
function set_timer(shared, worker, t):   // runs on the worker's own thread
    t.owner = worker
    worker.wheel.insert(t)               // nobody else touches this wheel
function cancel(shared, worker, t):
    if t.owner == worker:
        worker.wheel.remove(t)
    else:
        t.owner.inbox.push(t)            // a queue for several senders; its owner empties it
        wake(t.owner)
function before_sleep(worker):
    for t in worker.inbox.take_all():
        worker.wheel.remove(t)           // may have fired meanwhile: then nothing happens
// timed with 8 threads: 84 to 124x faster than one lock; 8 wheels with locks chosen by timer only 2.4 to 4.4x
// cancels from other threads were not timed
```

## tokio-109 — Hold one global timer for a whole collection of deadlines

### Generic form
Before:
```text
function insert_item(cache, k, v, ttl):
    put(cache.items, k, v)
    timers.start(ttl, k)                     // 100,000 entries in the timer of the whole program
```
After:
```text
function insert_item(cache, k, v, ttl):      // cache.armed: due time of its one timer, or none
    put(cache.items, k, v)
    due = clock_ms() + ttl
    heap_push(cache.deadlines, due, k)
    if cache.armed == none or due < cache.armed:
        cache.armed = due
        timers.set(cache, due)               // moves the one timer
function on_timer(cache):
    now = clock_ms()
    while heap_top(cache.deadlines) != none and heap_top(cache.deadlines).due <= now:
        remove(cache.items, heap_pop(cache.deadlines).key)
    cache.armed = none
    if heap_top(cache.deadlines) != none:
        cache.armed = heap_top(cache.deadlines).due
        timers.set(cache, cache.armed)
// simulated, 500 items: 184 calls to the shared timer instead of 500, and one entry in it
// an item that is removed early leaves its deadline behind: compare before removing by key
```

## tokio-110 — Quantize time to integer ticks at the API edge

### Generic form
Before:
```text
function add_timer(timers, deadline, t):     // nanoseconds, in a heap
    heap_push(timers, deadline, t)
function expire(timers, now, fire):
    while heap_min(timers) <= now:           // a wake-up of its own for nearly every timer
        fire(heap_pop(timers))
```
After:
```text
function to_tick(ns):
    return ceil(ns / 1000000)                // round up: never too early
function add_timer(wheel, deadline, t):      // {tick: 0, slots: SLOTS empty lists}
    k = max(to_tick(deadline), wheel.tick + 1)       // less than SLOTS ticks ahead
    append(wheel.slots[k % SLOTS], t)
function expire(wheel, now, fire):
    while wheel.tick < floor(now / 1000000):
        wheel.tick += 1
        s = wheel.slots[wheel.tick % SLOTS]
        wheel.slots[wheel.tick % SLOTS] = []
        for t in s:
            fire(t)
// 3.4-3.7x for 2,000 timers within 100 ms, and at most 100 wake-ups instead of nearly 2,000
// differs: up to 1 ms late, and no order within one tick
```

## tokio-111 — Guard a rarely used time mode with a global "ever used" flag

### Generic form
Before:
```text
function now(clock):
    t = thread_context().stopped_clock   // a test may have stopped the time
    if t != none:
        lock(t)
        x = t.time
        unlock(t)
        if x != none:
            return x
    return system_now()
```
After:
```text
EVER_STOPPED = false                     // set by stop_time() and never cleared
function now(clock):
    if EVER_STOPPED:
        t = thread_context().stopped_clock
        if t != none:
            lock(t)
            x = t.time
            unlock(t)
            if x != none:
                return x
    return system_now()
// timed: 1.1 to 1.4x faster, the clock itself takes most of the time
```

## tokio-112 — When firing everything, walk occupied slots directly instead of simulating time

### Generic form
Before:
```text
function shut_down(wheel, fire):             // slots of level k cover 64^k ticks each
    while wheel.count > 0:
        for t in advance_one_tick(wheel):    // millions of empty ticks up to a far timer
            wheel.count -= 1
            fire(t)
```
After:
```text
function shut_down(wheel, fire):             // occupied[k]: bit s set if slot s of level k has entries
    for k in 0..len(wheel.occupied):
        for s in bits_of(wheel.occupied[k]):
            for t in wheel.slots[k][s]:
                fire(t)
            wheel.slots[k][s] = []
        wheel.occupied[k] = 0
    wheel.count = 0
// 3 timers, the last 245,760 ticks away: 10 ns instead of 307-334 us; grows with the distance
// differs: not in time order, and entries fire before their time: report it as cancelled
```

## tokio-113 — Assume a fresh socket is ready; let one failed attempt correct you

### Generic form
Before:
```text
function on_accepted(loop_, c):
    c.readable = false
    poller_add(loop_.poller, c.fd)       // the data that is there already waits a whole turn
function read_from(c):
    if not c.readable:
        return NOT_YET                   // on_event will try again
    b = try_read(c.fd)
    if b == WOULD_BLOCK:
        c.readable = false
        return NOT_YET
    return b
```
After:
```text
function on_accepted(loop_, c):
    c.readable = true                    // a guess: most clients send at once
    poller_add(loop_.poller, c.fd)       // first, so that nothing gets lost after a wrong guess
function read_from(c):
    if not c.readable:
        return NOT_YET
    b = try_read(c.fd)
    if b == WOULD_BLOCK:                 // the guess was wrong: costs one call
        c.readable = false
        return NOT_YET
    return b
// simulated, 90% of the clients have sent when they are accepted: 0.1 waits per client, not 1
// clients that connect and stay silent: only the useless call is left; measure how often it is right
```

## tokio-114 — Wait for readiness once, then run many non-blocking operations

### Generic form
Before:
```text
function receive_all(s):
    loop:
        b = wait_for(receive_async(s.socket))    // a task switch for each datagram
        take(s, b)
```
After:
```text
function receive_all(s):
    loop:
        wait_until_readable(s.socket)    // once per burst; only a hint
        loop:
            b = try_receive(s.socket)
            if b == WOULD_BLOCK:
                break                    // empty, or another waiter was faster
            take(s, b)
// simulated, bursts of 1 to 20: 11x fewer task switches
// give way to other tasks after some 100 datagrams, or a steady stream keeps the thread for itself
```

## tokio-116 — Count locally, publish occasionally, in cache-line-separated single-writer slots

### Generic form
Before:
```text
function on_event(s):
    atomic_add(s.total, 1)               // all threads fight for one cache line
```
After:
```text
function on_event(w):                    // w: this thread's own; w.count starts at 0
    w.count += 1                         // a plain number, nobody else looks at it
    w.since += 1
    if w.since == 64:                    // also before the thread goes to sleep
        publish(w)
function publish(w):
    store(w.slot, w.count)               // 128 bytes of its own; one writer, so no atomic add
    w.since = 0
function read_total(slots):
    n = 0
    for s in slots:
        n += load(s)                     // up to 63 behind for each thread
    return n
// 1 thread 6.8x, 4 threads 65x, 8 threads 150x
// decisions that need the exact number must ask the threads
```
