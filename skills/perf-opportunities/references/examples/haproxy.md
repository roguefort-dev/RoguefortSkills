# Before/after examples for haproxy cards (146 cards)

Each `## <card id>` section holds one or more examples. A "Generic form" example is language-neutral pseudocode of the technique; the others are real changes, cut down to the lines that show the technique and distilled from the cited commits, not verbatim. Fetch one card's examples with:
awk '/^## haproxy-NNN /{p=1;print;next} /^## /{p=0} p' haproxy.md

## haproxy-003 — Don't restart a search from the beginning: seek once, then iterate or resume from a hint

### Generic form
Before:
```text
function lowest_free(used):          // from id 1 every time
    id = 1
    while used.has(id): id += 1
    used.add(id)
    return id
function release(used, id): used.remove(id)
```
After:
```text
first = [1]                          // every id below first[0] is in use
function lowest_free(used):
    id = first[0]
    while used.has(id): id += 1
    used.add(id)
    first[0] = id + 1
    return id
function release(used, id):
    used.remove(id)
    first[0] = min(first[0], id)
// 16-21x with 200 ids in use, 177-231x with 3,000
// every path that releases an id must lower the hint
```

## haproxy-004 — Augment tree nodes with a subtree summary so filtered lookups prune whole branches

### Generic form
Before:
```text
function visit(e, wanted, out):      // e.mask: attribute bits of this entry
    if e.mask & wanted: out.append(e.id)
    for c in e.child: visit(c, wanted, out)    // walks the whole tree
```
After:
```text
function visit(e, wanted, out):        // e.below = e.mask OR the below of all children
    if (e.below & wanted) == 0: return       // nothing in this subtree
    if e.mask & wanted: out.append(e.id)
    for c in e.child: visit(c, wanted, out)
// insert: OR the new mask into every ancestor
// delete or change: recompute below upwards until it stays the same
// 100k entries: 7x if 1 in 64 matches, 20x if 1 in 200
// if half of them match, the extra test made it slower (0.6x)
```

## haproxy-005 — Pick by sampling two candidates (power of two choices), not by scanning all of them

### Generic form
Before:
```text
best = NONE
for i in 0..n:
    if best == NONE or load[i] < load[best]: best = i
return best
```
After:
```text
if n == 0: return NONE
if n == 1: return 0
a = random(0..n)
b = random(0..n-1)
if b >= a: b += 1               # two distinct draws
return b if load[b] < load[a] else a
# near-minimal load, not always the minimum
```

## haproxy-006 — Keep weighted selection in trees keyed by "next position", with bounded probing

### Generic form
Before:
```text
function pick(s):                    // smooth weighted round-robin
    best = 0
    for i in 0..length(s.w):           // touches every server per pick
        s.score[i] += s.w[i]
        if s.score[i] > s.score[best]: best = i
    s.score[best] -= sum(s.w)
    return best
```
After:
```text
function pick(s):                      // s.heap: min-heap (or tree) of (next position, server)
    (at, i) = s.heap[0]
    heapreplace(s.heap, (at + 1 / s.w[i], i))      // heavier servers come round sooner
    return i
// start each server at 1 / (2 * w); a weight change repositions one entry
// use scaled integers for positions and rebase them now and then
// a tie with the scan up to 32 servers (1.0-1.1x), 13x at 1000
```

## haproxy-007 — Engineer hash tables: measured multipliers, short probes, per-key probe steps

### Generic form
Before:
```text
i = digest[0] mod size
while occupied(i) and key(i) != k:
    i = (i + 1) mod size
```
After:
```text
i    = digest[0] mod size          # size is prime
step = 1 + digest[1] mod (size - 1)
while occupied(i) and key(i) != k:
    i = i + step
    if i >= size: i = i - size
```

## haproxy-008 — Use a seeded 64-bit hash as the identity instead of a registry or string compare

### Generic form
Before:
```text
function find(items, name):
    for i in 0..len(items):
        if items[i].name == name: return i   // follows a pointer, compares a long common prefix
    return -1
```
After:
```text
// ids[i] = hash64(SEED, items[i].name), stored side by side; SEED is chosen at start-up
function find(items, name):
    id = hash64(SEED, name)
    for i in 0..len(ids):
        if ids[i] == id: return i
    return -1
// 6-10x in a list of 5,000 names of 44 bytes that differ at the end
// two of n names collide with a chance of about n * n / 2^65; compare the names too where that is not acceptable
```

## haproxy-009 — Look up fixed key sets with a perfect hash or a length-bucketed table

### Generic form
Before:
```text
for i in 0..K:
    if s == key[i]: return i
return none
```
After:
```text
// offline: search for M so that slot(key[i]) is unique for all i
slot(s) = top_bits((s[0] | s[last]<<8 | len(s)<<16 | s[mid]<<24) * M)
lookup(s):
    i = table[slot(s)]
    return i if i != none and s == key[i] else none   // at most one compare
```

## haproxy-010 — Right-size the container: compact trees, bitmasks for tiny sets, lists for duplicates

### Generic form
Before:
```text
function next_member(set, x):                // set: a balanced tree with at most 64 small numbers
    n = set.first_at_least(x)
    if n == null: return -1
    return n.key
```
After:
```text
function next_member(mask, x):               // bit k set: k is a member; 0 <= x < 64
    rest = (mask >> x) << x                  // unsigned; clears the bits below x
    if rest == 0: return -1
    return ctz(rest)
// 7-8x with 5 members, 13-23x with 40, and 8 bytes instead of a node for each
// only for keys in 0..64, or a few words more; it keeps no value and no order of insertion
```

## haproxy-011 — After an exact lookup, iterate only the matching key's duplicates

### Generic form
Before:
```text
function values_of(index, key):              // sorted, may hold a key several times
    out = []
    i = first_at_least(index, key)
    while i < len(index):
        if index[i].key == key: out.append(index[i].value)
        i += 1                               // goes on through all the greater keys
    return out
```
After:
```text
function values_of(index, key):
    out = []
    i = first_at_least(index, key)
    while i < len(index) and index[i].key == key:
        out.append(index[i].value)
        i += 1
    return out
// 46-91x with 20,000 entries and 5,000 keys. Equal keys must be neighbours (or linked to each other)
```

## haproxy-012 — Iterate only the items that need work: keep explicit active lists and dense survivors

### Generic form
Before:
```text
for i in 0..n:                     // every slot, every pass
    if dirty[i]: dirty[i] = false; process(i)
```
After:
```text
mark(i): if not dirty[i]: dirty[i] = true; list.append(i)
for i in list: dirty[i] = false; process(i)
list.clear()                       // cost follows active items only
```

## haproxy-013 — Keep indexes minimal: coalesce ranges, and drop structures that only reorder

### Generic form
Before:
```text
function f(intervals):               // intervals arrive one at a time
    out = []
    for (s, e) in intervals:
        i = 0
        while i < length(out):             // look at every stored interval
            (a, b) = out[i]
            if a <= e and s <= b:
                s = min(s, a);  e = max(e, b);  out.pop(i);  i = 0
            else: i += 1
        out.append((s, e))
    return sorted(out)
```
After:
```text
function f(intervals):
    end = ordered_map()                    // start -> end, disjoint at all times
    for (s, e) in intervals:
        a = end.last_at_most(e)            // greatest start <= e, or none
        while a is not none and end[a] >= s:
            s = min(s, a);  e = max(e, end[a])
            end.pop(a)                     // absorb the neighbour
            a = end.last_at_most(e)
        end[s] = e
    return sorted(end.items())
// keys stay unique, and a point query is one last_at_most(x)
// the identity of the original intervals is lost
// 8x at 1000 intervals, slower below about 100; if all are known up front, sort once instead
```

## haproxy-014 — Use the O(1) operation your list allows: splice with known tails, append instead of reverse

### Generic form
Before:
```text
function move_all(dst, src):         // singly linked lists with head and last
    n = src.head
    while n != none:
        next = n.next
        n.next = none
        if dst.last == none: dst.head = n
        else: dst.last.next = n
        dst.last = n
        n = next
    src.head = none; src.last = none
```
After:
```text
function move_all(dst, src):
    if src.head == none: return
    if dst.last == none: dst.head = src.head
    else: dst.last.next = src.head
    dst.last = src.last
    src.head = none; src.last = none
// 1.9x for 4 nodes, several hundred times for 1,000
// only when nothing in a node has to change, such as an owner pointer
```

## haproxy-015 — Replace an iterated update with a closed-form approximation

### Generic form
Before:
```text
function decay(v, ticks):                    // lose 1/512 for every tick that passed
    for i in 0..ticks: v = v * (511 / 512)
    return v
```
After:
```text
function decay(v, ticks):
    return v - (v * ticks) / (512 + ticks)   // close to the exponential while ticks is small
// 42x for 0 to 63 ticks, where the error stays below 0.8%; an exact power: 4.8-5.0x
// 0.2-0.5x when there are only 0 or 1 ticks to apply: the loop is then just one multiply
```

## haproxy-016 — Mark the end in-band and let the iterator skip structural filler

### Generic form
Before:
```text
function total(slots):
    sum = 0
    for i in 0..len(slots):
        if slots[i].type == UNUSED: continue
        sum += slots[i].size
        more = false                         // is this the last used one?
        for j in i + 1..len(slots):
            if slots[j].type != UNUSED: more = true; break
        if not more: return finish(sum)
    return null                              // the end has not arrived yet
```
After:
```text
// the writer sets slot.last on the final element, on error paths as well
function next_used(slots, i):                // the one place that knows about unused slots
    while i < len(slots) and slots[i].type == UNUSED: i += 1
    return i
function total(slots):
    sum = 0
    i = next_used(slots, 0)
    while i < len(slots):
        sum += slots[i].size
        if slots[i].last: return finish(sum)
        i = next_used(slots, i + 1)
    return null
// 1.2-1.4x with 6 to 11 slots, a quarter of them unused
// differs when the end is missing: the first version took the last slot it had seen for the end
```

## haproxy-018 — Keep timers and run queues in ordered intrusive trees

### Generic form
Before:
```text
function set_timer(timers, t, deadline):     // list in time order
    if t.listed:
        remove_item(timers, t)
    i = 0
    while i < len(timers) and timers[i].deadline <= deadline:
        i += 1                               // walks over all earlier timers
    t.deadline = deadline
    t.listed = true
    insert_at(timers, i, t)
function first_timer(timers):
    if len(timers) == 0:
        return none
    return timers[0]
```
After:
```text
function set_timer(timers, t, deadline):     // ordered tree, key (deadline, id)
    if t.listed:
        tree_remove(timers, t)
    t.deadline = deadline
    t.listed = true
    tree_insert(timers, t)
function first_timer(timers):
    return tree_first(timers)
// 9x per change with 2,000 timers, but 0.45x with 10: keep a list for a handful
// keep the tree links inside the timer, so that setting one never allocates
```

## haproxy-019 — Requeue timers lazily: treat the tree key as a lower bound

### Generic form
Before:
```text
on activity: remove t from the timer queue;  insert t at now + timeout
```
After:
```text
on activity:
    t.deadline = now + timeout
    if t is not queued or t.deadline < t.key: requeue t with key = t.deadline
expiry, for the earliest t with t.key <= now:
    remove t
    if t.deadline > now: insert t with key = t.deadline   // was extended
    else: fire(t)
```

## haproxy-020 — Use a lightweight FIFO lane for callbacks that need no priority or timer

### Generic form
Before:
```text
function wake(sched, t):
    lock(sched.mutex)
    tree_insert(sched.tree, t.priority, t)   // also for a plain "read is done"
    unlock(sched.mutex)
function run_some(sched, n):
    for i in 0..n:
        lock(sched.mutex)
        t = tree_pop_first(sched.tree)       // none if empty
        unlock(sched.mutex)
        if t == none:
            return
        t.run()
```
After:
```text
function wake_callback(me, t):               // on the thread that runs it; no order needed
    if not t.queued:
        t.queued = true
        append(me.fifo, t)
function run_callbacks(me, n):
    for i in 0..min(n, len(me.fifo)):        // those that come in now wait for the next pass
        t = pop_front(me.fifo)
        t.queued = false                     // before run, which may wake it again
        t.run()
// 20-35x per wake and run (40-50 ns -> 2 ns), tree and lock against a plain queue
// no priorities here: urgent work can wait behind a long line of callbacks
```

## haproxy-021 — Split runnable work into classes with CPU budgets; isolate heavy and self-requeuing work

### Generic form
Before:
```text
function run_pass(q, budget):
    while budget > 0 and len(q) > 0:
        t = pop_front(q)                     // one bulk copy after the other, urgent work waits
        t.run()
        budget -= 1
```
After:
```text
function run_pass(classes, budget):          // {items, share}, most urgent first; shares sum to 1
    left = budget
    for round in 0..2:                       // the second round spends what is left over
        for c in classes:
            n = min(left, ceil(budget * c.share))
            if round == 1:
                n = left
            while n > 0 and len(c.items) > 0:
                t = pop_front(c.items)
                t.run()
                n -= 1
                left -= 1
// no gain in speed: 50/30/20% of a pass for each class, and all of it for one that is alone
// one long task still delays the rest: split it
```

## haproxy-023 — Give long operations a per-call budget and make them yield

### Generic form
Before:
```text
function on_frame():
    if settings_changed:
        for y in 0..height: compute_row(y)     # blocks the interface
        upload(image)
        settings_changed = false
```
After:
```text
function on_frame():
    if settings_changed:
        next_row = 0; running = true; settings_changed = false
    if not running: return
    start = now()
    while next_row < height:
        compute_row(next_row); next_row += 1
        if next_row % 8 == 0 and now() - start >= 80 ms: break
    if next_row == height:
        upload(image); running = false
```

## haproxy-024 — Run newly woken follow-up work in the same pass, right after its producer

### Generic form
Before:
```text
fn run(queue) {
  while queue.length > 0 {
    task = queue.shift()
    for follow_up in task() {        // a task returns the tasks it schedules
      queue.push(follow_up)
    }
  }
}
```
After:
```text
fn run(queue) {                      // a different order by design
  while queue.length > 0 {
    task = queue.shift()
    at = 0                           // insertion point, reset for every task
    for follow_up in task() {
      insert_at(queue, at, follow_up)
      at += 1                        // follow-ups keep their own order
    }
  }
}
```

## haproxy-025 — Summarize "who has work" in per-thread or per-queue bits

### Generic form
Before:
```text
function next_queue(queues):
    for i in 0..len(queues):                 // reads the header of every queue
        if len(queues[i]) > 0:
            return i
    return -1
```
After:
```text
pending = 0                                  // bit i: queue i is not empty; at most 64 queues
function push(queues, i, x):
    append(queues[i], x)
    pending = pending | (1 << i)
function pop_from(queues, i):
    x = pop_front(queues[i])
    if len(queues[i]) == 0:
        pending = pending xor (1 << i)
    return x
function next_queue(queues):
    if pending == 0:
        return -1                            // nothing to do: the thread may sleep
    return lowest_bit(pending)
// 6-7x with 64 queues of which one has work
// shared by several threads, the word is a contended cache line: use a flag per thread then
```

## haproxy-027 — Make wakeups readiness-driven, not speculative

### Generic form
Before:
```text
function on_data(p, data):
    append(p.buffer, data)
    wake(p.reader)                       // also if it cannot go on: it looks and sleeps again
```
After:
```text
function subscribe(p, task):             // the task calls it when it can use more data
    if len(p.buffer) > 0 or p.closed:
        wake(task)                       // it is there already
    else:
        p.waiting = task
function on_data(p, data):
    append(p.buffer, data)
    notify(p)
function on_close(p):
    p.closed = true                      // forgotten often: the reader would sleep for ever
    notify(p)
function notify(p):
    t = p.waiting
    p.waiting = none
    if t != none:
        wake(t)
// simulated, a reader that is busy for 5 steps after each read: 498 instead of 1749 wake-ups, 0
// instead of 1096 of them for nothing
```

## haproxy-030 — Admit expensive operations through a bounded, load-aware queue

### Generic form
Before:
```text
function start_handshake(t, c):
    run(c)                               // 200 at once: all of them are late
```
After:
```text
function start_handshake(t, c):          // t: state of this thread
    if t.running < MAX_RUNNING:
        t.running += 1
        run(c)
    else:
        c.since = now()
        append(t.waiting, c)
function on_handshake_done(t, c):        // also after an error
    t.running -= 1
    while t.running < MAX_RUNNING:
        n = pop_front(t.waiting)
        if n == none:
            return
        if now() - n.since > LIMIT:
            close(n)                     // the client has given up already
        else:
            t.running += 1
            run(n)
// simulated, 200 handshakes of 2 ms arrive together: 148 instead of 0 are done within 300 ms; the
// last one takes as long as before
```

## haproxy-032 — Make unused features cost nothing: one cheap test at the call site

### Generic form
Before:
```text
function on_chunk(stream, filters, chunk):
    event = make_event(stream, chunk)        // built even when nobody listens
    for f in filters:
        if not f(event):
            return 0
    return forward(stream, chunk)
```
After:
```text
function on_chunk(stream, filters, chunk):
    if stream.has_filters:                   // kept equal to "filters is not empty"
        event = make_event(stream, chunk)
        for f in filters:
            if not f(event):
                return 0
    return forward(stream, chunk)
// 5.4x per chunk when no filter is configured (2 ns to 0.4 ns); one predictable branch when one is
// the flag must follow every change of the configuration at run time
```

## haproxy-033 — Re-run only what changed: gate re-evaluation on change flags

### Generic form
Before:
```text
function on_wakeup(conn):
    conn.result = analyse(conn.buffer)       // also after a wakeup that changed nothing
    return conn.result
```
After:
```text
function on_wakeup(conn):
    if conn.changed or conn.result == none:  // the reader sets changed when it adds bytes
        conn.changed = false
        conn.result = analyse(conn.buffer)
    return conn.result
// 3.8x when 1 wakeup in 4 brings new data
// every writer of the buffer must set the flag; when in doubt set it
```

## haproxy-034 — Test for "nothing to do" before calling the expensive routine

### Generic form
Before:
```text
crc = slowBytes(crc, head, headLength)
crc = fastBlocks(crc, middle)
crc = slowBytes(crc, tail, tailLength)      # set-up even for 0
```
After:
```text
if headLength > 0: crc = slowBytes(crc, head, headLength)
crc = fastBlocks(crc, middle)
if tailLength > 0: crc = slowBytes(crc, tail, tailLength)
```

## haproxy-036 — Derive values when read instead of maintaining them on every write

### Generic form
Before:
```text
on write(v):
    input = v
    rebuild(table, input)          // O(n) on every write
on read(i):
    return table[i]
```
After:
```text
on write(v):
    input = v                      // raw input only
on read(i):
    return derive(source[i], input)   // compute just the value asked for
// best when one value can be derived without building the whole table
```

## haproxy-038 — Skip the search when state already proves the answer

### Generic form
Before:
```text
function pick(servers):                      // first server with a free slot
    for i in 0..len(servers):
        if servers[i].active < servers[i].limit: return i
    return none
```
After:
```text
function pick(servers, free_count):          // free_count changes when a server fills or frees a slot
    if free_count == 0: return none
    for i in 0..len(servers):
        if servers[i].active < servers[i].limit: return i
    return none
// all servers full: 32x with 256 servers, 1.15x with 8
// no gain when a slot is free (0.76x in one measured build)
```

## haproxy-039 — Give the common or trivial case its own minimal path

### Generic form
Before:
```text
function count_lines(text):
    n = 0
    fields = []
    previous = " "
    for i in 0..len(text):
        c = text[i]
        if c == "\n":
            n += 1
            fields = []
            previous = " "
        else:
            if c != " " and previous == " ":
                append(fields, i)            // field positions that a count never uses
            previous = c
    return n
```
After:
```text
function count_lines(text):                  // own loop for the "count only" mode
    n = 0
    for i in 0..len(text):
        if text[i] == "\n":
            n += 1
    return n
// 2x in a baseline x86-64 build, 14.6x when the loop may use wide vectors
// the full parser stays for every other mode
```

## haproxy-040 — Abandon doomed work early and skip preparation for objects about to die

### Generic form
Before:
```text
function finish(pool, conn):
    drain_input(conn)
    reset_state(conn)
    if len(pool.idle) >= pool.limit or conn.failed or pool.stopping:
        close_connection(conn)           // all the cleaning was for nothing
    else:
        append(pool.idle, conn)
```
After:
```text
function finish(pool, conn):
    if len(pool.idle) >= pool.limit or conn.failed or pool.stopping:
        close_connection(conn)           // as it is
        return
    drain_input(conn)                    // may fail
    if conn.failed:
        close_connection(conn)
        return
    reset_state(conn)
    append(pool.idle, conn)
// counted, most connections find the pool full: 657 instead of 2,000 steps of cleaning
// closing must not depend on what the cleaning would have done, such as counting the bytes
```

## haproxy-041 — Carry resolved references and built objects forward instead of recomputing them

### Generic form
Before:
```text
function on_request(req):
    check_limits(find_server(req.server_name))
    connect(find_server(req.server_name))
    log_start(find_server(req.server_name))
```
After:
```text
function on_request(req):
    s = find_server(req.server_name)         // looked up once, handed to every phase
    check_limits(s)
    connect(s)
    log_start(s)
// 2.6x for three phases and a hash lookup of 18 ns
// if s can be deleted while the request waits, hold a reference or compare a generation number
```

## haproxy-042 — Pay once at ingest: index, canonicalize and parse a single time

### Generic form
Before:
```text
function find(headers, name):
    for (i, h) in indexed(headers):
        if len(h) == len(name) and lower(h) == lower(name): return i    // folds case on every compare
    return -1
```
After:
```text
function ingest(headers):                 // once per message
    out = []
    for h in headers: append(out, lower(h))
    return out
function find(headers, name):             // headers from ingest, name written in lower case
    for (i, h) in indexed(headers):
        if h == name: return i            // plain byte compare
    return -1
// 20 headers, 40 lookups: 2.4-2.8x; 8 lookups: 1.6-2.1x; a single lookup: 0.1-0.2x
// store the original too if it has to be forwarded unchanged
```

### liquid-dsp 2409e6bc6 2009-02-15 · `src/framing/src/framesync.c` · `FRAMESYNC(_correlate)`
Signal: a loop over a sliding window that recomputes an absolute value or magnitude of every stored element each time one new sample is pushed.
Source: https://github.com/jgaeddert/liquid-dsp/commit/2409e6bc6 (MIT)
Before:
```c
WINDOW(_push)(_fs->sym,  _sym);
WINDOW(_push)(_fs->sym2, _sym*_sym);

TI * r;
WINDOW(_read)(_fs->sym2, &r);
float e=0.0f;
for (i=0; i<_fs->n; i++)
    e += ABS(r[i]) * ABS(r[i]);
e /= _fs->n;
```
After:
```c
WINDOW(_push)(_fs->sym,  _sym);
WINDOW(_push)(_fs->sym2, ABS(_sym)*ABS(_sym));

TI * r2;
WINDOW(_read)(_fs->sym2, &r2);
float e=0.0f;
for (i=0; i<_fs->n; i++)
    e += r2[i];
e /= _fs->n;
```

## haproxy-043 — Size batches for the cache, not for the maximum

### Generic form
Before:
```text
function process(items):                     // 16,384 items of 256 bytes, three stages
    tmp = [decode(x) for x in items]         // 4 MB: each stage reads it from the outer cache
    for t in tmp: transform(t)
    for t in tmp: emit(t)
```
After:
```text
function process(items):
    for start in 0..len(items) step 64:      // 16 KB per batch: stays in the first-level cache
        tmp = [decode(x) for x in items[start .. min(start + 64, len(items))]]
        for t in tmp: transform(t)
        for t in tmp: emit(t)
// 1.2-1.3x with batches of 16 or 64, 1.0-1.2x with 1,024
// batches of 1 ran at 0.94x to 5.9x depending on what the compiler merged: measure the whole range
```

## haproxy-044 — Do more per wakeup: receive and demux several rounds before notifying consumers

### Generic form
Before:
```text
function on_readable(conn):
    n = receive(conn, conn.buffer)
    for f in parse_frames(conn, n):
        notify(conn.consumer, f)         // a task is woken for each frame
```
After:
```text
function on_readable(conn):
    frames = []
    for i in 0..MAX_ROUNDS:              // others want their turn as well
        if free_space(conn.consumer) <= len(frames):
            conn.want_read = true        // come back when the consumer has made room
            break
        n = receive(conn, conn.buffer)
        if n == 0:                       // nothing there now
            break
        extend(frames, parse_frames(conn, n))
        if i == MAX_ROUNDS - 1:
            conn.want_read = true        // there may be more
    if len(frames) > 0:
        notify(conn.consumer, frames)    // woken once
// counted: 582 instead of 3,900 wake-ups; timed between threads, taking all that is there: 1.0 to
// 1.3x with one sender, 0.8 to 2.3x with three,
// and the shortest wait for an item (2 to 3 instead of 3.3 to 3.9 us)
// one round can bring more frames than free_space promised: the consumer has to take one round too
// many
```

## haproxy-045 — Defer contended updates and let one owner apply them in batches

### Generic form
Before:
```text
update(x):
    lock(m); apply(set, x); unlock(m)          # waits for long scans
```
After:
```text
update(x):
    if tryLock(m):
        drain(pending, set); apply(set, x); unlock(m)
    else:
        pending.push(x)
scan():
    lock(m); drain(pending, set); visit(set); unlock(m)
```

## haproxy-046 — Do expensive bookkeeping once per interval or per batch

### Generic form
Before:
```text
function access(cache, key):
    purge_expired(cache, clock())         // walks the expiry list on every access
    return cache.get(key)
```
After:
```text
last_purge = -1
function access(cache, key):
    now = clock()                         // a coarse clock; better one reading per loop pass
    if now != last_purge:                 // at most once per tick
        last_purge = now
        purge_expired(cache, now)
    return cache.get(key)
// 1,000 accesses with a list of 64: 2.6-6.1x, the clock read included
// expired entries can stay for one tick: check the time of the entry itself where that matters
```

## haproxy-047 — Process a batch in one context and flush only at the end

### Generic form
Before:
```text
function send_chunks(z, conn):
    while len(z.waiting) > 0:
        chunk = pop_front(z.waiting)
        write(conn, compress(z, chunk, FLUSH))    // ends a block every time
```
After:
```text
function send_chunks(z, conn):
    out = []
    while len(z.waiting) > 0:
        chunk = pop_front(z.waiting)
        mode = CONTINUE
        if len(z.waiting) == 0:
            mode = FLUSH                 // the receiver can read all of it now
        extend(out, compress(z, chunk, mode))
    if len(out) > 0:
        write(conn, out)
// counted with deflate, 200 chunks of 50 bytes: 1,933 instead of 4,272 bytes, 1 instead of 200
// writes
// the receiver sees nothing until the flush: flush as soon as nothing more is waiting
```

## haproxy-048 — Coalesce small pieces whenever you copy them anyway

### Generic form
Before:
```text
function duplicate(blocks):
    out = []
    for b in blocks:                         // 200 blocks of 12 bytes stay 200 blocks
        append(out, copy(b))
    return out
```
After:
```text
function duplicate(blocks):
    out = []
    room = 0
    for b in blocks:
        if len(out) == 0 or len(b) > room:   // start a new block
            append(out, new_block(max(4096, len(b))))
            room = max(4096, len(b))
        append_bytes(out[len(out) - 1], b)
        room -= len(b)
    return out
// 5-11x for the copy and three later passes over 200 blocks of 8 to 16 bytes
// start a new block at every boundary that a reader relies on, such as the end of a message
```

## haproxy-049 — Put the fields used together on the hot path in the same cache line

### Generic form
Before:
```text
struct Session: id: u64, name: 80 bytes, refs: u32, peer: 100 bytes, state: u32, stats: 56 bytes      // three cache lines
function active(sessions, order):
    n = 0
    for i in order:
        x = sessions[i]
        if x.state == 1 and x.refs != 0: n += x.id & 1
    return n
```
After:
```text
struct Session: id: u64, refs: u32, state: u32, name: 80 bytes, peer: 100 bytes, stats: 56 bytes      // hot fields in the first line
function active(sessions, order):    // the array starts on a cache-line boundary
    n = 0
    for i in order:
        x = sessions[i]
        if x.state == 1 and x.refs != 0: n += x.id & 1
    return n
// three hot fields of 256-byte records in random order: 2.0-2.4x with 2,000 records, 1.8-1.9x with 400,000
// only 1.1-1.2x with 32 records, which stay in the first cache level
```

## haproxy-050 — Remove padding holes and narrow over-wide fields

### Generic form
Before:
```text
struct Item: a: u8, p: u64, b: u8, q: u64, c: u16, r: u64, d: u32      // 56 bytes, 24 of them padding
function sum(items):
    s = 0
    for x in items: s += (x.p xor x.d) + x.a
    return s
```
After:
```text
struct Item: p: u64, q: u64, r: u64, d: u32, c: u16, a: u8, b: u8      // 32 bytes, no padding
function sum(items):
    s = 0
    for x in items: s += (x.p xor x.d) + x.a
    return s
// 1.2-1.8x once the array is larger than the first cache level
// a tie (0.97-1.3x) while both layouts fit in it
```

### Opus 86dd9840 2011-08-12 · `libcelt/modes.h`
Signal: A struct definition that alternates int-sized fields with pointer fields or pointer-containing sub-structs, leaving alignment holes on 64-bit platforms.
Source: https://github.com/xiph/opus/commit/86dd9840 (BSD-3-Clause)
Before:
```c
struct CELTMode {
   int          effEBands;
   opus_val16   preemph[4];
   const opus_int16 *eBands;
   int          nbAllocVectors;
   const unsigned char *allocVectors;
   mdct_lookup  mdct;
   const opus_val16 *window;
   int          maxLM;
   int          nbShortMdcts;
   int          shortMdctSize;
   const opus_int16 *logN;
   PulseCache   cache;
};
```
After:
```c
struct CELTMode {
   int          effEBands;
   opus_val16   preemph[4];
   const opus_int16 *eBands;
   int          maxLM;
   int          nbShortMdcts;
   int          shortMdctSize;
   int          nbAllocVectors;
   const unsigned char *allocVectors;
   const opus_int16 *logN;
   const opus_val16 *window;
   mdct_lookup  mdct;
   PulseCache   cache;
};
```

## haproxy-051 — Size storage to what is actually used: unions, real bounds, no worst-case arrays

### Generic form
Before:
```text
struct Worker:
  pointer levels        // separate heap blocks
  pointer edge_pixels
  pointer blend_input
```
After:
```text
struct Worker:
  union scratch aligned(64):
    struct { levels }                 // parse step
    struct { edge_pixels, filtered }  // predict step
    struct { blend_input, mask }      // combine step
// each step initialises what it reads
```

## haproxy-052 — Use small fixed-size codes in place of strings and general containers

### Generic form
Before:
```text
function count_active(servers):              // server.state: text
    n = 0
    for s in servers:
        if s.state == "running" or s.state == "backup" or s.state == "draining":
            n += 1
    return n
```
After:
```text
ACTIVE = 14                                  // bits 1, 2, 3 = running, backup, draining
function count_active(servers):              // server.state: code 0..31, set once when parsed
    n = 0
    for s in servers:
        n += (ACTIVE >> s.state) & 1
    return n
// 3.6x (baseline) to 9.9x (native vectors) for 1,000 states
// a 64-bit mask holds at most 64 members
```

## haproxy-053 — Represent time as one wrapping integer, not a multi-field struct

### Generic form
Before:
```text
function earliest(times):            // {sec, usec} with usec in 0..1000000; not empty
    m = times[0]
    for t in times:
        if t.sec < m.sec or (t.sec == m.sec and t.usec < m.usec): m = t
    return m
```
After:
```text
function pack(t): return t.sec * 1000000 + t.usec         // once, when the clock is read
function earliest(times):            // one signed 64-bit count of microseconds each
    m = times[0]
    for t in times:
        if t < m: m = t
    return m
// 2.2x for the minimum, 12-30x once vectorised with AVX-512; 2.2-6.6x for add-then-compare
// a 32-bit tick wraps: compare it with signed(a - b) < 0, not a < b
```

## haproxy-054 — Shrink lookup tables until they fit in L1

### Generic form
Before:
```text
function count_ident(text):          // three 256-entry tables of one byte each: is_alpha, is_digit, is_mark
    n = 0
    for c in text:
        if is_alpha[c] or is_digit[c] or is_mark[c]: n += 1
    return n
```
After:
```text
function count_ident(text):          // one 256-entry table: bit 0 alpha, bit 1 digit, bit 2 mark
    n = 0
    for c in text:
        if (class_of[c] & 7) != 0: n += 1
    return n
// three classes tested together: 1.6x, 4.7x with AVX-512
// a tie when only one class is tested: 0.96x, 1.28x with AVX-512
```

## haproxy-055 — Embed small children and keys inline instead of pointing to them

### Generic form
Before:
```text
record Node:
    left: pointer
    right: pointer
    key: pointer to a separate allocation    // one more cache miss on every level
    key_length: 32 bits
```
After:
```text
record Node:                                 // allocated with sizeof(Node) + key_length
    left: pointer
    right: pointer
    key_length: 32 bits
    key: bytes, stored right here
// 1.9-2.3x per lookup in trees of 1,000 and 200,000 keys of 16 bytes; one allocation less per node
// keep a pointer for large or rarely present children: every node pays for the space
```

## haproxy-056 — Keep queue and ring entries small: pass pointers, trim per-message metadata

### Generic form
Before:
```text
function push(ring, record):                 // slot: a complete record of 512 bytes
    copy(ring.slots[ring.tail % SLOTS], 0, record)
    ring.tail += 1
function pop_record(ring):
    r = ring.slots[ring.head % SLOTS]
    ring.head += 1
    return r
```
After:
```text
function push(ring, record):                 // slot: 8 bytes, and the record changes its owner
    ring.slots[ring.tail % SLOTS] = record
    ring.tail += 1
function pop_record(ring):
    r = ring.slots[ring.head % SLOTS]
    ring.head += 1
    return r
// both: the caller checks tail - head < SLOTS first
// 8-10x for records of 512 bytes, but 0.5-0.7x for 16-byte records: copy those
// the producer must not touch the record after the push
```

## haproxy-057 — Align buffers and pooled objects at the allocator, not in the type

### Generic form
Before:
```text
function size_of_connection():           // the type itself asks for lines of 64 bytes
    return round_up(72, 64)              // so every array and every object that contains it grows
function new_connection():
    return allocate_aligned(size_of_connection(), 64)
```
After:
```text
function size_of_connection():
    return 72                            // the type stays small
function new_connection():               // only separate objects start on a line of their own
    return allocate_aligned(size_of_connection(), 64)
// counted: an array of 1,000 takes 72,000 instead of 128,000 bytes
// timed: random reads from an array of 1 million were 1.2x faster with 72 than with 128 bytes
// code that needs aligned access must now get its memory from this function
```

## haproxy-058 — Store bookkeeping inside the free space it describes

### Generic form
Before:
```text
function add_piece(b, at, bytes):            // out-of-order data; gaps: a sorted side list
    copy_into(b.data, at, bytes)
    b.gaps = remove_range(b.gaps, at, at + len(bytes))   // allocates and moves entries
```
After:
```text
function first_gap(b):                       // a gap holds its size and where the next one starts
    return b.first                           // -1: complete
function init(b):                            // len(b.data) is a multiple of 8, pieces as well
    b.first = 0
    write_u32(b.data, 0, len(b.data))
    write_u32(b.data, 4, NONE)
function add_piece(b, at, bytes):            // the piece lies within one gap
    prev = -1
    g = b.first
    while g + read_u32(b.data, g) <= at:
        prev = g
        g = read_u32(b.data, g + 4)
    end = g + read_u32(b.data, g)
    next = read_u32(b.data, g + 4)
    stop = at + len(bytes)
    if stop < end:                           // a gap remains behind the piece
        write_u32(b.data, stop, end - stop)
        write_u32(b.data, stop + 4, next)
        next = stop
    if at > g:                               // and one before it
        write_u32(b.data, g, at - g)
        write_u32(b.data, g + 4, next)
    else if prev >= 0:
        write_u32(b.data, prev + 4, next)
    else if next == NONE:
        b.first = -1
    else:
        b.first = next
    copy_into(b.data, at, bytes)
// no side list: no allocation, and any number of gaps; needs gaps of 8 bytes or more
// a walk over many gaps touches the data itself: slower than a list when there are thousands
```

## haproxy-059 — Typed free-list pools, with pools of similar size merged

### Generic form
Before:
```text
get():  return heap_allocate(OBJECT_SIZE)
put(p): heap_free(p)
```
After:
```text
get():
    if free_head is null: return heap_allocate(OBJECT_SIZE)
    p = free_head;  free_head = p.next        // link lives in the freed object
    return p
put(p): p.next = free_head;  free_head = p
```

## haproxy-060 — A per-thread hot-object cache in front of the shared pool, sized to L2

### Generic form
Before:
```text
function get():      lock(m); x = pool.pop();  unlock(m); return x
function put(x):     lock(m); pool.push(x);    unlock(m)
```
After:
```text
thread_local cache = []                      // at most 64
function get():
    if cache is empty: refill(cache)         // from the shared pool, several at once
    return cache.pop()                       // the one freed last: still in the CPU cache
function put(x):
    if len(cache) == 64: spill(cache)
    cache.push(x)
// get + put: 8x on 1 thread, 300-770x on 4, 460-880x on 12
// each thread keeps up to 64 objects from the others; give them back when the thread ends
```

## haproxy-061 — Recycle memory while it is still hot: LIFO reuse, evict the coldest, free early

### Generic form
Before:
```text
// free: list of unused buffers
fn get() {
  if free.is_empty() { return new_buffer() }
  return free.take_first()                 // the one unused for longest, no longer in the cache
}
fn put(b) {
  if free.len() == LIMIT { release(b); return }   // drops the buffer that is still in the cache
  free.append(b)
}
```
After:
```text
// free: double-ended list, oldest in front; LIMIT >= 1
fn get() {
  if free.is_empty() { return new_buffer() }
  return free.take_last()                  // freed most recently, probably still in the cache
}
fn put(b) {
  if free.len() == LIMIT { release(free.take_first()) }   // the oldest goes
  free.append(b)
}
```

## haproxy-062 — Move objects between local and shared pools in clusters

### Generic form
Before:
```text
function get():
    if cache is not empty: return cache.pop()
    lock(m); x = pool.pop(); unlock(m)       // one lock per object
    return x
function put(x):
    if len(cache) < 64: cache.push(x)
    else: lock(m); pool.push(x); unlock(m)
```
After:
```text
function get():
    if cache is empty:
        lock(m); move up to 32 objects from pool to cache; unlock(m)
        if cache is empty: return allocate()
    return cache.pop()
function put(x):
    if len(cache) == 64:
        lock(m); move 32 objects from cache to pool; unlock(m)
    cache.push(x)
// taking and returning 200 at a time: 3.3-3.8x on 1 thread, 16-20x on 4, 7-9.5x on 12
// no gain while the cache never runs empty or full
```

## haproxy-063 — Drop your own global pool layer when the system allocator already caches per thread

### Generic form
Before:
```text
function take(t):
    if len(t.local) > 0:
        return pop(t.local)
    lock(global.mutex)                   // own list for all threads behind the lists of the threads
    o = pop(global.free)                 // none if it is empty
    unlock(global.mutex)
    if o == none:
        o = allocate(SIZE)
    return o
function give(t, o):
    if len(t.local) < LIMIT:
        append(t.local, o)
        return
    lock(global.mutex)
    append(global.free, o)
    unlock(global.mutex)
```
After:
```text
function take(t):
    if len(t.local) > 0:
        return pop(t.local)
    return allocate(SIZE)                // the allocator has lists for each thread already
function give(t, o):
    if len(t.local) < LIMIT:
        append(t.local, o)
    else:
        release(o)                       // and other sizes can use the memory now
// timed: with one thread the locked pool takes 6 ns and the Windows allocator 22-24; with 8 threads
// the pool takes 510-680 ns, the allocator 44-45
// measure with your own allocator: one that locks for each call would lose here
```

## haproxy-064 — Allocate optional parts lazily, only for the objects and phases that use them

### Generic form
Before:
```text
function new_server(name):
    return {name: name, check_buf: array(256)}       // also for servers without health checks
function run_check(s):
    s.check_buf[0] += 1
    return s.check_buf[0]
```
After:
```text
function new_server(name):
    return {name: name, check_buf: none}
function run_check(s):
    if s.check_buf == none:
        s.check_buf = array(256)             // can fail under load: handle that here
    s.check_buf[0] += 1
    return s.check_buf[0]
// 2x per object and the memory saved when few use it; no loss measured when all of them do
```

## haproxy-066 — Do not zero or poison memory that is about to be overwritten

### Generic form
Before:
```text
function receive(conn, size):
    buf = allocate_zeroed(size)      // clears bytes that the read replaces
    n = read_into(conn, buf, size)
    return {data: buf, len: n}
```
After:
```text
function receive(conn, size):
    buf = allocate(size)             // contents undefined
    n = read_into(conn, buf, size)
    return {data: buf, len: n}       // only data[0..len] may ever be read
// 64 KB buffer: 6.2-6.8x for a 100-byte read, 1.5x when filled; 1.3x for 4 KB filled
// no gain at 4 MB, where a fresh allocation is zeroed by the operating system anyway
// never let the bytes after len reach a peer or a file: they hold old data
```

## haproxy-067 — Reuse per-thread scratch space instead of allocating per call

### Generic form
Before:
```text
function render(parts):
    buf = new_buffer()             // allocated, grown, discarded
    for p in parts: buf.append(p)
    return buf.to_string()
```
After:
```text
scratch = new_buffer()             // one per thread
function render(parts):
    scratch.used = 0
    for p in parts: scratch.append(p)
    return scratch.to_string()     // copies the content
```

## haproxy-068 — Move data by swapping buffer ownership, not by copying

### Generic form
Before:
```text
function forward(dst, src):                  // {data, start, end}; the caller checked the room
    n = src.end - src.start
    copy(src.data[src.start..src.end], dst.data[dst.end..dst.end + n])
    dst.end += n
    src.start = 0; src.end = 0
```
After:
```text
function forward(dst, src):
    if dst.start == dst.end and len(dst.data) == len(src.data):
        swap(dst, src)                       // three words each
        src.start = 0; src.end = 0
        return
    n = src.end - src.start
    copy(src.data[src.start..src.end], dst.data[dst.end..dst.end + n])
    dst.end += n
    src.start = 0; src.end = 0
// 2.3-2.5x for 1,400 bytes, 19-20x for 16,000; 0.75x for 100
// nobody may hold a pointer into either buffer across the call
```

## haproxy-069 — Reserve headroom and align reads so data lands where its final container expects it

### Generic form
Before:
```text
function frame(buf, payload):
    buf.clear()
    buf.extend(payload)
    buf.insert_front(header(len(payload)))   // moves the payload by 9 bytes
```
After:
```text
HEAD = 9                                     // the largest header that can follow
function frame(buf, payload):
    buf.clear()
    buf.resize(HEAD)                         // room in front
    buf.extend(payload)
    h = header(len(payload))                 // may be shorter than HEAD
    copy(h, buf[HEAD - len(h)..HEAD])
    buf.start = HEAD - len(h)
// 1.3-1.5x for 64 bytes, 2.0-2.3x for 1,400, 2.0-2.6x for 16 KB
// worth it when the payload is received straight into place; the consumer must honour buf.start
```

## haproxy-070 — Produce directly into the final destination; remove intermediate buffers

### Generic form
Before:
```text
size = decode(block, staging)
copy(dst, o, staging, 0, size)          # every byte moves twice
o = o + size
```
After:
```text
if room >= MAX_BLOCK:
  o = o + decodeAt(block, dst, o)       # final location
else:
  size = decode(block, staging)
  copy(dst, o, staging, 0, size)        # flushed in parts if needed
  o = o + size
```

### liquid-dsp aeb381fcf 2011-10-25 · `src/fec/src/fec_secded.c` · `fec_secded7264_decode_symbol`
Signal: a per-item routine that computes a full intermediate array, copies part of it to a second temporary array, then copies that to the output.
Source: https://github.com/jgaeddert/liquid-dsp/commit/aeb381fcf (MIT)
Before:
```c
// compute estimated transmit vector
v_hat[0] = _sym_enc[0] ^ e_hat[0];
v_hat[1] = _sym_enc[1] ^ e_hat[1];
v_hat[2] = _sym_enc[2] ^ e_hat[2];
// estimated original message (last 64 bits)
m_hat[0] = v_hat[1];
m_hat[1] = v_hat[2];
// copy and return
_sym_dec[0] = m_hat[0];
_sym_dec[1] = m_hat[1];
```
After:
```c
// first element holds the parity bits, so skip it
_sym_dec[0] = _sym_enc[1] ^ e_hat[1];
_sym_dec[1] = _sym_enc[2] ^ e_hat[2];
```

### liquid-dsp 5980d7fc4 2012-04-17 · `sandbox/fft_recursive_test.c` · `fft_recursion`
Signal: a loop that writes results row-wise into a temporary matrix, immediately followed by a nested loop whose only job is to copy that matrix transposed into the output.
Source: https://github.com/jgaeddert/liquid-dsp/commit/5980d7fc4 (MIT)
Before:
```c
for (i=0; i<p; i++) {
    for (k=0; k<q; k++) t0[k] = _x[q*i+k];
    fft_recursion(q, t0, t1, _dir);
    // copy
    for (k=0; k<q; k++)
        _x[q*i+k] = t1[k];
}

// transpose...
for (i=0; i<p; i++) {
    for (k=0; k<q; k++)
        _y[k*p+i] = _x[i*q+k];
}
```
After:
```c
for (i=0; i<p; i++) {
    for (k=0; k<q; k++) t0[k] = _x[q*i+k];
    fft_recursion(q, t0, t1, _dir);
    // copy and transpose
    for (k=0; k<q; k++)
        _y[k*p+i] = t1[k];
}
```

### Opus dbeb86fd 2011-08-15 · `libcelt/celt.c` · `compute_inv_mdcts`
Signal: A loop that copies every B-th element of an interleaved buffer into a temporary array solely to pass that temporary to a function that then reads it sequentially once.
Source: https://github.com/xiph/opus/commit/dbeb86fd (BSD-3-Clause)
Before:
```c
ALLOC(tmp, N, opus_val32);
for (b=0;b<B;b++)
{
   /* De-interleaving the sub-frames */
   for (j=0;j<N2;j++)
      tmp[j] = X[(j*B+b)+c*N2*B];
   clt_mdct_backward(&mode->mdct, tmp, x+N2*b, mode->window, overlap, shift);
}
/* in clt_mdct_backward pre-rotate: */
const kiss_fft_scalar *xp1 = in;
const kiss_fft_scalar *xp2 = in+N2-1;
for (i=0;i<N4;i++) { /* ... use *xp1, *xp2 ... */ xp1+=2; xp2-=2; }
```
After:
```c
for (b=0;b<B;b++)
{
   /* IMDCT on the interleaved the sub-frames */
   clt_mdct_backward(&mode->mdct, &X[b+c*N2*B], x+N2*b, mode->window, overlap, shift, B);
}
/* in clt_mdct_backward pre-rotate: */
const kiss_fft_scalar *xp1 = in;
const kiss_fft_scalar *xp2 = in+stride*(N2-1);
for (i=0;i<N4;i++) { /* ... use *xp1, *xp2 ... */ xp1+=2*stride; xp2-=2*stride; }
```

### Opus 783ad767 2016-06-16 · `celt/celt_lpc.c` · `celt_fir_c`
Signal: a filter function that allocates a temporary buffer each call, copies saved state and the whole input into it, and copies the tail back out to the state array.
Source: https://github.com/xiph/opus/commit/783ad767 (BSD-3-Clause)
Before:
```c
void celt_fir_c(const opus_val16 *_x, const opus_val16 *num, opus_val16 *_y,
                int N, int ord, opus_val16 *mem, int arch)
{
   VARDECL(opus_val16, x);
   ALLOC(x, N+ord, opus_val16);
   for(i=0;i<ord;i++) x[i] = mem[ord-i-1];
   for (i=0;i<N;i++)  x[i+ord] = _x[i];
   for(i=0;i<ord;i++) mem[i] = _x[N-i-1];
   for (i=0;i<N-3;i+=4) {
      opus_val32 sum[4]={0,0,0,0};
      xcorr_kernel(rnum, x+i, sum, ord, arch);
      _y[i] = SATURATE16(ADD32(EXTEND32(_x[i]), PSHR32(sum[0], SIG_SHIFT)));
      /* ... */
   }
}
```
After:
```c
/* caller guarantees x[-ord..-1] holds the history */
void celt_fir_c(const opus_val16 *x, const opus_val16 *num, opus_val16 *y,
                int N, int ord, int arch)
{
   for (i=0;i<N-3;i+=4) {
      opus_val32 sum[4]={0,0,0,0};
      xcorr_kernel(rnum, x+i-ord, sum, ord, arch);
      y[i] = SATURATE16(ADD32(EXTEND32(x[i]), PSHR32(sum[0], SIG_SHIFT)));
      /* ... */
   }
}
```

## haproxy-071 — Avoid compaction that moves more bytes than it saves

### Generic form
Before:
```text
function before_read(b, want):
    n = b.end - b.start
    move(b.data[b.start..b.end], to b.data[0..n])    // before every read
    b.start = 0; b.end = n
```
After:
```text
function before_read(b, want):
    if b.start == b.end:
        b.start = 0; b.end = 0               // empty: nothing to move
    else if len(b.data) - b.end < want:      // no room behind the data
        n = b.end - b.start
        move(b.data[b.start..b.end], to b.data[0..n])
        b.start = 0; b.end = n
// 1.8x for a stream read 100 bytes at a time with up to 8 KB waiting in a 16 KB buffer
// 1.0-1.05x with reads of 1,400 bytes and more, where the copy is small beside the work
```

## haproxy-072 — A small bounded ring of buffers per multiplexed connection

### Generic form
Before:
```text
function can_write(c):
    return c.out.used < c.out.size       // one buffer for 100 streams: all wait for the socket
```
After:
```text
function buffer_for_write(c):            // c.ring: RING slots; c.first, c.count; buffers from a pool
    if c.count > 0:
        b = c.ring[(c.first + c.count - 1) % RING]
        if b.used < b.size:
            return b
    if c.count == RING or c.count >= max(1, c.active_streams):
        return none                      // the stream waits; wake it when one is sent
    b = take_from_pool()
    if b == none:
        return none
    c.ring[(c.first + c.count) % RING] = b
    c.count += 1
    return b
function first_was_sent(c):
    give_to_pool(c.ring[c.first])
    c.first = (c.first + 1) % RING
    c.count -= 1
// simulated, 8 streams, the socket takes up to 3 buffers every 8 steps: 3.0x as many bytes sent
```

## haproxy-073 — Tiered buffer sizes: small for small or waiting payloads, large only on demand

### Generic form
Before:
```text
function queue_request(q, b):
    append(q, b)                         // 16 KB for a request of 600 bytes, while it waits
```
After:
```text
function queue_request(q, b):
    if b.used <= SMALL:                  // SMALL: 1 KB
        s = take_from_pool(SMALL)
        if s != none:
            copy_into(s.data, 0, b.data[0..b.used])
            s.used = b.used
            give_to_pool(b)
            b = s
    append(q, b)
// counted, 1,000 waiting requests of which 95% fit in 1 KB: 1.9 instead of 16.4 MB
```

## haproxy-074 — Trim pools adaptively, and reclaim only when something was freed

### Generic form
Before:
```text
function release(pool, x):
    append(pool.items, x)                    // keeps the peak for ever
```
After:
```text
function acquire(pool):
    pool.used += 1
    pool.peak = max(pool.peak, pool.used)
    if len(pool.items) > 0:
        return pop(pool.items)
    return allocate(pool.size)
function release(pool, x):
    pool.used -= 1
    if pool.used + len(pool.items) >= floor(pool.need * 5 / 4):
        free(x)                              // more than recent demand asks for
    else:
        append(pool.items, x)
function on_tick(pool):                      // now and then; pool.need starts at 0
    if pool.peak > pool.need:
        pool.need = pool.peak                // up at once
    else:
        pool.need = pool.need - floor((pool.need - pool.peak) / 4)   // down slowly
    pool.peak = pool.used
// simulated: after a peak of 1,000 objects, 68 are kept for a use of 50; then no allocation at all
// a release that calls free is slower than one that keeps: tick slowly
```

## haproxy-075 — Give allocations under memory pressure priority classes and a reserve

### Generic form
Before:
```text
function get_buffer(p, kind):
    if p.free == 0:
        return false                         // requests took all; the replies cannot go out
    p.free -= 1
    return true
```
After:
```text
function get_buffer(p, kind):                // kind 0 is the most critical: it frees memory
    allowed = p.free - (kind * p.reserve)    // class k leaves k * reserve for those above it
    for k in 0..kind:
        if len(p.waiting[k]) > 0:
            allowed = 0                      // somebody more important waits already
    if allowed <= 0:
        return false                         // the caller joins p.waiting[kind]
    p.free -= 1
    return true
function put_buffer(p):                      // returns who goes on, or none
    p.free += 1
    for k in 0..len(p.waiting):
        if len(p.waiting[k]) > 0 and p.free > k * p.reserve:
            p.free -= 1
            return pop_front(p.waiting[k])   // gets this buffer
    return none
// no gain in speed: the most critical class can always go on, so the others get memory back
// reserve times the number of classes must stay well below the total
```

## haproxy-076 — Create hot-path resources at startup instead of lazily under a lock

### Generic form
Before:
```text
function on_request(r):
    lock(table_mutex)                    // each request asks whether the table exists
    if table == none:
        table = build_table()            // the first one waits for it, and it may fail here
    t = table
    unlock(table_mutex)
    return serve(t, r)
```
After:
```text
function start_program(app):
    app.table = build_table()            // before the threads start, so they see it finished
    if app.table == none:
        return "cannot start"            // now, and not in the middle of the traffic
    start_threads(app)
function on_request(app, r):
    return serve(app.table, r)
// timed, 8 threads: the look-up costs 1.4-1.5 instead of 320 ns; no request pays the 68 us for
// making the table. A look-up that needs one load only (made once, then published) is as fast
// what most runs never need is better made at its first use
```

### Opus f7cec83c 2008-04-18 · `libcelt/stack_alloc.h`
Signal: A macro or prologue at the top of many hot functions that tests whether a global buffer is null and allocates it if so.
Source: https://github.com/xiph/opus/commit/f7cec83c (BSD-3-Clause)
Before:
```c
#define ALLOC_STACK(stack) (stack = (stack==0) ? celt_alloc_scratch(25000) : stack)
#define SAVE_STACK char *_saved_stack; ALLOC_STACK(global_stack);_saved_stack = global_stack;
/* every processing function: */
SAVE_STACK;
```
After:
```c
#define SAVE_STACK char *_saved_stack = global_stack;
#define ALLOC_STACK (global_stack = (global_stack==0) ? celt_alloc_scratch(25000) : global_stack)
/* celt_mode_create (setup path only): */
ALLOC_STACK;
/* every processing function: */
SAVE_STACK;
```

### curl 5c22bd5384 2025-11-27 · `lib/vtls/mbedtls_threadlock.c` · `Curl_mbedtlsthreadlock_thread_setup`
Signal: a fixed-size, compile-time-known array of process-wide locks that is heap-allocated at setup through a global pointer and freed at cleanup
Source: https://github.com/curl/curl/commit/5c22bd5384 (curl)
Before:
```c
#define NUMT 2
static MBEDTLS_MUTEX_T *mutex_buf = NULL;

int Curl_mbedtlsthreadlock_thread_setup(void)
{
  int i;
  mutex_buf = calloc(1, NUMT * sizeof(MBEDTLS_MUTEX_T));
  if(!mutex_buf)
    return 0;
  for(i = 0; i < NUMT; i++) {
    if(pthread_mutex_init(&mutex_buf[i], NULL))
      return 0;
  }
  return 1;
}
/* cleanup: destroy each, then free(mutex_buf); mutex_buf = NULL; */
```
After:
```c
#define NUMT 2
static MBEDTLS_MUTEX_T mutex_buf[NUMT];

int Curl_mbedtlsthreadlock_thread_setup(void)
{
  int i;
  for(i = 0; i < NUMT; i++) {
    if(pthread_mutex_init(&mutex_buf[i], NULL))
      return 0;
  }
  return 1;
}
/* cleanup: destroy each, nothing to free */
```

## haproxy-077 — Grow buffers in rounded steps, not by the exact few bytes needed

### Generic form
Before:
```text
function append(s, x):
    need = s.len + len(x)
    if need > s.cap: resize(s, need)           // exact: reallocates for nearly every append
    copy(s.data, s.len, x, 0, len(x))
    s.len = need
```
After:
```text
function append(s, x):
    need = s.len + len(x)
    if need > s.cap: resize(s, (need + 63) & ~63)        // multiples of 64
    copy(s.data, s.len, x, 0, len(x))
    s.len = need
// 2.9-4.2x for pieces of a few bytes even when rounding only to multiples of 8
// long strings still cost quadratic copying: double the capacity instead
```

## haproxy-078 — Resolve static decisions once at load time, not per event

### Generic form
Before:
```text
function may_reuse(srv):                     // for every request
    if not (srv.always or srv.mode == SAFE):
        return false
    if srv.private and srv.mode == NEVER:
        return false
    return srv.max - srv.min > 8
```
After:
```text
function finish_config(srv):                 // after parsing, and after every runtime change
    srv.may_reuse = compute_may_reuse(srv)
function compute_may_reuse(srv):
    if not (srv.always or srv.mode == SAFE):
        return false
    if srv.private and srv.mode == NEVER:
        return false
    return srv.max - srv.min > 8
function may_reuse(srv):
    return srv.may_reuse
// 3.5-4x for four option checks (1.8 ns -> 0.5 ns); more when the check follows pointers
```

### Opus 4ce9205f 2008-04-23 · `libcelt/quant_bands.c` · `quant_energy_mono`
Signal: A per-frame loop over bands that calls a helper which divides by an expression of the loop index and constant parameters, giving the same result every frame.
Source: https://github.com/xiph/opus/commit/4ce9205f (BSD-3-Clause)
Before:
```c
static int ec_laplace_get_start_freq(int decay)
{
   return (((ec_uint32)32767)*(16384-decay))/(16384+decay);
}
void ec_laplace_encode(ec_enc *enc, int value, int decay)
{
   int fs = ec_laplace_get_start_freq(decay);
   /* ... encode with fs ... */
}
/* per frame, per band */
for (i=0;i<m->nbEBands;i++)
   ec_laplace_encode(enc, qi, 6000-i*200);
```
After:
```c
int *quant_prob_alloc(const CELTMode *m)
{
   int *prob = celt_alloc(2*m->nbEBands*sizeof(int));
   for (i=0;i<m->nbEBands;i++) {
      prob[2*i] = 6000-i*200;
      prob[2*i+1] = ec_laplace_get_start_freq(prob[2*i]);
   }
   return prob;
}
/* per frame, per band */
for (i=0;i<m->nbEBands;i++)
   ec_laplace_encode_start(enc, qi, prob[2*i], prob[2*i+1]);
```

## haproxy-079 — Memoize expensive non-indexable results, but gate the cache on cost

### Generic form
Before:
```text
function classify(text, patterns):           // first pattern contained in the text, or none
    for i in 0..len(patterns):
        if contains(text, patterns[i]): return i
    return none
```
After:
```text
function classify(text, patterns, cache):    // 256 slots; clear it when the patterns change
    if len(patterns) < 8: return search(text, patterns)    // cheaper than the hash; measure your limit
    h = hash64(text) | 1                     // 0 marks an empty slot
    e = cache[(h >> 8) & 255]
    if e.hash != h:
        e.hash = h
        e.result = search(text, patterns)    // the loop above
    return e.result
// 100 patterns, texts of 100 bytes: 5x with 64 distinct texts, 0.98x when texts never repeat
// one pattern through the cache ran at 0.52x: that is what the limit is for
// two texts with one 64-bit hash share a result: use a seeded hash if clients choose the text
```

## haproxy-080 — A one-entry "last lookup" cache in front of a search

### Generic form
Before:
```text
for key in keys:
    use(search(index, key))
```
After:
```text
last_key = none
for key in keys:
    if key != last_key:
        last_val = search(index, key); last_key = key
    use(last_val)
on remove(key): if key == last_key: last_key = none
// pays off for runs of equal keys; no gain when keys alternate
```

## haproxy-081 — Resolve derived positions and pointers once per context and carry them

### Generic form
Before:
```text
w = tls.wrapper
if w != null: return addressOf(w.object)      # extra add or load
return slowPath()
```
After:
```text
p = tls.object                                # final address
if p != null: return p
return slowPath()                             # sets tls.object
```

## haproxy-082 — Cache expensive clock reads and time conversions, refreshed by a cheap key

### Generic form
Before:
```text
function log_time(now_sec):
    return format_date(now_sec)              // calendar arithmetic and formatting for each line
```
After:
```text
// per thread: last_sec = -1, last_text = ""
function log_time(now_sec):
    if now_sec != last_sec:
        last_sec = now_sec
        last_text = format_date(now_sec)
    return last_text
// 9x with 10 lines per second, about 100x with 1,000 (3.4 ns instead of 330 ns)
// no gain with one line per second; keep the state per thread, and clear it when the time zone changes
```

## haproxy-085 — Lay out branches for the common case, and verify hints by measurement

### Generic form
Before:
```text
while k < n:
  if a[k] == b[k]:
    k = k + 1
    continue              # some compilers read this as "unlikely"
  return k
return n
```
After:
```text
while k < n:
  if a[k] != b[k]:        # the exit is the branch
    return k
  k = k + 1               # the common path falls through
return n
```

## haproxy-086 — Scan several bytes per instruction with SWAR word tricks

### Generic form
Before:
```text
for i in 0..n:
    if data[i] == key: return i
return none
```
After:
```text
ones = 0x0101010101010101;  high = 0x8080808080808080
repeated = key * ones
i = 0
while i + 8 <= n:
    x = load_8_bytes(data, i) xor repeated   # match -> zero byte
    if (x - ones) and (not x) and high != 0: break
    i += 8                                   # subtraction wraps
while i < n:                                 # exact place, or tail
    if data[i] == key: return i
    i += 1
return none
# the mask proves a zero byte exists; it does not count them
```

## haproxy-087 — Pad buffers with a sentinel so inner loops skip bound checks

### Generic form
Before:
```text
function skip_digits(input, length, pos):
    while pos < length and is_digit(input[pos]):
        pos += 1
    return pos
```
After:
```text
# setup, once per document
buffer = allocate(length + 4)
copy(buffer, input, length)
fill(buffer, from = length, count = 4, value = 0)   # 0 is not a digit

function skip_digits(buffer, pos):
    while is_digit(buffer[pos]):
        pos += 1
    return pos
```

## haproxy-088 — Specialise the hot loop for the common input shape

### Generic form
Before:
```text
function total(ring, start, n):              // len(ring) is a power of two
    s = 0
    for i in 0..n: s += ring[(start + i) & (len(ring) - 1)]
    return s
```
After:
```text
function total(ring, start, n):              // start < len(ring), n <= len(ring)
    s = 0
    if start + n <= len(ring):               // does not wrap: a plain run of memory
        for v in ring[start..start + n]: s += v
        return s
    for i in 0..n: s += ring[(start + i) & (len(ring) - 1)]
    return s
// 1.1-1.95x when the data does not wrap, 0.98-1.0x when it does
```

### Opus f512c920 2023-10-20 · `dnn/nnet.c` · `conv2d_3x3_float`
Signal: A generic convolution with runtime kernel width/height loops nested innermost, while nearly all call sites use one small fixed kernel size.
Source: https://github.com/xiph/opus/commit/f512c920 (BSD-3-Clause)
Before:
```c
/* generic conv2d_float: kernel loops are runtime-sized */
for (i=0;i<out_channels;i++) {
   OPUS_CLEAR(&out[i*hstride], height);
   for (m=0;m<in_channels;m++)
      for (t=0;t<ktime;t++)
         for (h=0;h<kheight;h++)
            for (j=0;j<height;j++)
               out[i*hstride + j] += weights[i*in_channels*ktime*kheight + m*ktime*kheight + t*kheight + h]
                                   * in[t*in_channels*in_stride + m*in_stride + j + h];
}
```
After:
```c
void conv2d_3x3_float(float *out, const float *weights, int in_channels, int out_channels, const float *in, int height, int hstride)
{
   int kheight, ktime;
   kheight = ktime = 3;
   in_stride = height+kheight-1;
   for (i=0;i<out_channels;i++) {
      OPUS_CLEAR(&out[i*hstride], height);
      for (m=0;m<in_channels;m++) {
         for (j=0;j<height;j++) {
            out[i*hstride + j] += weights[i*in_channels*ktime*kheight + m*ktime*kheight + 0*kheight + 0]*in[0*in_channels*in_stride + m*in_stride + j + 0]
                                + weights[i*in_channels*ktime*kheight + m*ktime*kheight + 0*kheight + 1]*in[0*in_channels*in_stride + m*in_stride + j + 1]
                                /* ... all 9 taps ... */
                                + weights[i*in_channels*ktime*kheight + m*ktime*kheight + 2*kheight + 2]*in[2*in_channels*in_stride + m*in_stride + j + 2];
         }
      }
   }
}
/* dispatch */
if (conv->kheight == 3 && conv->ktime == 3)
  conv2d_3x3_float(out, conv->float_weights, conv->in_channels, conv->out_channels, in_buf, height, hstride);
else
  conv2d_float(out, conv->float_weights, conv->in_channels, conv->out_channels, conv->ktime, conv->kheight, in_buf, height, hstride);
```

## haproxy-089 — Write incremental parsers as resumable state machines with direct jumps

### Generic form
Before:
```text
on_data(chunk):
    all = all + chunk
    result = parse(all)              // from the first byte every time
    if result is complete: finish(result)
```
After:
```text
on_data(s, buf, pos, end):           // s.state, s.value and s.length survive between calls
    jump to the block named s.state
  START:  if pos == end: return suspend(START)
          if buf[pos] == QUOTE: s.length = 0; pos += 1; jump TEXT
          s.value = 0; jump NUMBER
  NUMBER: if pos == end: return suspend(NUMBER)
          if buf[pos] is a digit: s.value = s.value * 10 + digit(buf[pos]); pos += 1; jump NUMBER
          emit(s.value); jump AFTER
  TEXT:   if pos == end: return suspend(TEXT)
          if buf[pos] != QUOTE: s.length += 1; pos += 1; jump TEXT
          emit(s.length); pos += 1; jump AFTER
  AFTER:  if pos == end: return suspend(AFTER)
          pos += 1; jump START       // skips the separator
// suspend(x) stores x in s.state and returns pos; 7-260x with 4 KB to 1 MB in small pieces
```

## haproxy-090 — Use the hardware's single instructions for bit and checksum work

### Generic form
Before:
```text
function bits_set(x):
    n = 0
    while x != 0:
        n += x & 1
        x = x >> 1
    return n
function lowest_bit(x):                      // x is not 0
    n = 0
    while (x & 1) == 0:
        x = x >> 1
        n += 1
    return n
```
After:
```text
function bits_set(x): return popcount(x)
function lowest_bit(x): return trailing_zeros(x)      // one instruction; many are undefined for 0
// bits set 110-300x (shifts and masks alone 38x), lowest set bit 39-127x, and 1.7-4.2x when it is bit 0
// checksum instruction against a table per byte 22-29x, against eight tables 5-18x
```

### CMSIS-DSP 9e4b2a93 2020-06-25 · `Source/TransformFunctions/arm_cfft_radix4_q15.c` · `arm_radix4_butterfly_q15`
Signal: an expression that merges two 32-bit values by masking one with 0xFFFF0000 and the other with 0x0000FFFF and OR-ing them together.
Source: https://github.com/ARM-software/CMSIS-DSP/commit/9e4b2a93 (Apache-2.0)
Before:
```c
out1 = __SMUAD(C2, R) >> 16U;
out2 = __SMUSDX(C2, R);
write_q15x2_ia(&pSi1, (q31_t)((out2) & 0xFFFF0000) | (out1 & 0x0000FFFF));
/* ... */
write_q15x2_ia(&pSi2, ((out2) & 0xFFFF0000) | ((out1) & 0x0000FFFF));
```
After:
```c
out1 = __SMUAD(C2, R) >> 16U;
out2 = __SMUSDX(C2, R);
write_q15x2_ia(&pSi1, (q31_t)__PKHBT(out1, out2, 0));
/* ... */
write_q15x2_ia(&pSi2, __PKHBT(out1, out2, 0));
```

### CMSIS-DSP 365d9108 2016-09-14 · `Source/MatrixFunctions/arm_mat_mult_fast_q31.c` · `arm_mat_mult_fast_q31`
Signal: an inner loop that shifts a 32-bit accumulator into a 64-bit value, adds a 64-bit product, and shifts back down by 32 on every iteration.
Source: https://github.com/ARM-software/CMSIS-DSP/commit/365d9108 (Apache-2.0)
Before:
```c
while (colCnt > 0u) {
  inB1 = *pIn2; pIn2 += numColsB;
  inA1 = pIn1[0];
  inA2 = pIn1[1];
  inB2 = *pIn2; pIn2 += numColsB;
  sum = (q31_t)((((q63_t)sum << 32) + ((q63_t)inA1 * inB1)) >> 32);
  sum = (q31_t)((((q63_t)sum << 32) + ((q63_t)inA2 * inB2)) >> 32);
  /* ... two more terms ... */
  pIn1 += 4u;
  colCnt--;
}
```
After:
```c
/* fallback for cores without the instruction */
static inline int32_t __SMMLA(int32_t x, int32_t y, int32_t sum)
{
  return (sum + (int32_t)(((int64_t)x * y) >> 32));
}

while (colCnt > 0u) {
  inA1 = *pInA++;
  inB1 = pInB[0];
  inA2 = *pInA2++;
  inB2 = pInB[1];
  pInB += numColsB;
  sum  = __SMMLA(inA1, inB1, sum);
  sum2 = __SMMLA(inA1, inB2, sum2);
  sum3 = __SMMLA(inA2, inB1, sum3);
  sum4 = __SMMLA(inA2, inB2, sum4);
  colCnt--;
}
```

## haproxy-091 — Move small, fixed-size data with direct loads and stores, not generic calls

### Generic form
Before:
```text
block_copy(window + 512, window, 32 floats)          # call, size dispatch
for i in 0..len: dst[i] = dst[i - distance]          # LZ match, byte by byte
```
After:
```text
8 aligned 16-byte vector loads + 8 stores                # unrolled, no call
if distance == 1: fill(dst, dst[-1], len)
elif distance == 2 or 4: build 32-bit repeating pattern; store words
elif distance == 3: build 12-byte repeating pattern; store three words at a time
else (distance > 4): copy 32 bits at a time; plain loop for len < 16
```

## haproxy-092 — Use the platform's tuned primitives for bulk byte work

### Generic form
Before:
```text
function line_ends(data):
    ends = []
    for i in 0..len(data):
        if data[i] == 10: append(ends, i)    // one byte per step
    return ends
```
After:
```text
function line_ends(data):
    ends = []
    i = find_byte(data, 0, 10)               // library search: 16 or more bytes per step, -1 if none
    while i >= 0:
        append(ends, i)
        i = find_byte(data, i + 1, 10)
    return ends
// 3.9-6x with lines of 40 bytes, 7.6-8x with 400
// with lines of 6 bytes the call costs as much as the loop: 0.67-2.1x
```

## haproxy-094 — Take the dominant case out of indirect dispatch

### Generic form
Before:
```text
function run(ops, handlers, x):
    for op in ops:
        x = handlers[op](x)                  // an indirect call per item
    return x
```
After:
```text
function run(ops, handlers, x):              // op 0, "add one", is by far the most frequent
    for op in ops:
        if op == 0: x = x + 1                // its body, inline
        else: x = handlers[op](x)
    return x
// 2.5-2.7x when 90 to 100% of the items are of the frequent kind and its body is one operation
// still 1.4x when four kinds are equally frequent; larger bodies gain less
```

## haproxy-095 — Remove branches and dependency steps with arithmetic

### Generic form
Before:
```text
function sum_window(ring, start, n):     // n <= length(ring)
    size = length(ring)
    s = 0
    for k in 0..n:
        s += ring[(start + k) % size]    // a division for each item
    return s
```
After:
```text
function sum_window(ring, start, n):     // 0 <= start < size, size below 2^30
    size = length(ring)
    s = 0
    for k in 0..n:
        i = start + k - size
        s += ring[i + ((i >> 31) & size)]    // the sign is all ones while i is negative
    return s
// timed: 1.5 to 2x faster than the remainder, about the same as "add 1, reset at the end"
// faster still: a size that is a power of two (up to 4.7x), or two straight loops (up to 35x)
```

## haproxy-096 — Use native-width, unsigned types in hot arithmetic

### Generic form
Before:
```text
function walk(table, input):
    state = as_int8(0)
    i = as_int32(0)
    total = as_uint32(0)
    while i < as_int32(len(input)):
        state = as_int8(table[state * 16 + (input[i] & 15)])   // sign-extends state and i each time
        total += state
        i += 1
    return total
```
After:
```text
function walk(table, input):
    state = 0                                // all three: unsigned, native word size
    i = 0
    total = 0
    while i < len(input):
        state = table[state * 16 + (input[i] & 15)]
        total += state
        i += 1
    return total
// 1.33x when the narrow value is on the critical path of the loop (load, extend, index, load)
// keep narrow types in stored arrays; a compiler removes most other extensions by itself
```

## haproxy-097 — Classify bytes with small lookup tables, and keep the tables small

### Generic form
Before:
```text
function is_info_marker(m):
    if m == A or m == B or m == C or m == D or m == E: return false
    return m > BASE
function hex_value(c):
    if c in '0'..'9': return c - '0'
    if c in 'a'..'f': return c - 'a' + 10 ...
```
After:
```text
function is_info_marker(m):
    return m < BASE ? false : MARKER_TABLE[m & 255]
function hex_value(c):
    return HEX_TABLE[c]                  # 255 means "not a hex digit"
```

## haproxy-098 — Carry string lengths, compare lengths first, normalise once

### Generic form
Before:
```text
equal(a, b):
    return compareOrder(a, b) == 0         # scans the common prefix
```
After:
```text
equal(a, b):
    if a.length != b.length: return false
    if a.data == b.data: return true
    return sameBytes(a.data, b.data, a.length)
```

## haproxy-099 — Format hot output without printf, and parse numbers without per-digit multiplies

### Generic form
Before:
```text
function parse8(s):                  // exactly 8 characters
    v = 0
    for i in 0..8:
        d = s[i] - 48
        if d < 0 or d > 9: return none
        v = v * 10 + d
    return v
```
After:
```text
function parse8(s):
    w = load_le64(s, 0)              // unsigned 64-bit throughout; first digit in the low byte
    high = 0xF0F0F0F0F0F0F0F0
    if ((w & high) | ((u64(w + 0x0606060606060606) & high) >> 4)) != 0x3333333333333333: return none
    w = w - 0x3030303030303030
    w = u64(w * 10) + (w >> 8)       // pairs, in bytes 0, 2, 4, 6
    a = u64((w & 0x000000FF000000FF) * 0x000F424000000064)
    b = u64(((w >> 16) & 0x000000FF000000FF) * 0x0000271000000001)
    return u64(a + b) >> 32
// 1.5-1.9x over a digit loop; the same idea on "HH:MM:SS" gave 3.1-3.5x
```

## haproxy-100 — Replace several running counters with one pointer and a precomputed limit

### Generic form
Before:
```text
function f(data, batch):             // batch >= 1
    left = length(data);  total = 0;  in_batch = 0;  p = 0;  c = 0;  ends = []
    while left > 0:
        c = mix(c, data[p])
        p += 1;  left -= 1;  total += 1;  in_batch += 1        // four counters per byte
        if in_batch == batch:
            ends.append(total)
            in_batch = 0
    return (c, ends)
```
After:
```text
function f(data, batch):
    n = length(data);  p = 0;  c = 0;  ends = []
    while p < n:
        stop = min(p + batch, n)     // nearest point where something must happen
        full = (stop - p) == batch
        while p < stop:              // one pointer, one compare
            c = mix(c, data[p])
            p += 1
        if full: ends.append(p)      // total and bytes left follow from p
    return (c, ends)
// 2x with batches of 256
```

## haproxy-101 — Shrink the binary: cold diagnostics, optional subsystems, lean headers

### Generic form
Before:
```text
function check(ok, value, line):         // inlined at thousands of places
    if not ok:
        text = "FATAL: bug condition, value "
        text = text + number_text(value) + " in " + FILE + ":" + number_text(line)
        report(text)
        stop()
```
After:
```text
function die(place, value):              // never inlined, marked as cold
    text = "FATAL: bug condition, value " + number_text(value)
    report(text + " in " + place.file + ":" + number_text(place.line))
    stop()
function check(ok, value, place):        // place: a constant record {file, line}
    if not ok:
        die(place, value)                // only a test and a jump remain at each place
// timed with 1,000 checks: the code that contains them ran 1.3x faster, the program was 60 KB smaller
```

## haproxy-102 — Benchmark optimisation flags; higher is not always faster

### Generic form
Before:
```text
function release_options():
    return ["-O3"]                       // the highest level must be the fastest
```
After:
```text
function release_options(candidates, run_time):
    best = candidates[0]                 // start with the usual one, for example "-O2"
    for c in candidates:
        if run_time(c) < run_time(best) * 0.98:    // the median of several runs of your own load
            best = c
    return [best]
// timed: levels 1, 2 and 3 differed by 2 to 12% in a parser and in loops over 0 to 6 items; long loops
// were 1.5x slower at level 1 and 6x slower when optimised for size
// measure again after each change of the compiler
```

### curl 51083a197c 2022-09-06 · `m4/curl-compilers.m4` · `CURL_CHECK_COMPILER_CLANG`
Signal: the build configuration picks a size-oriented optimization level as the default for a general-purpose compiler target, trading run-time speed for smaller binaries
Source: https://github.com/curl/curl/commit/51083a197c (curl)
Before:
```m4
    flags_dbg_yes="-g"
    flags_opt_all="-O -O0 -O1 -O2 -Os -O3 -O4"
    flags_opt_yes="-Os"
    flags_opt_off="-O0"
```
After:
```m4
    flags_dbg_yes="-g"
    flags_opt_all="-O -O0 -O1 -O2 -Os -O3 -O4"
    flags_opt_yes="-O2"
    flags_opt_off="-O0"
```

## haproxy-103 — Give each thread its own copy; combine only on the rare read

### Generic form
Before:
```text
on event, any thread:
    atomic_add(total, 1)             // one line bounces between all cores
read: return total
```
After:
```text
slot = array[threads], each padded to its own cache line
on event, thread t:
    slot[t] = slot[t] + 1            // only t writes it: relaxed load + store
read (rare): return sum of slot[t] for all t
// loses to one shared atomic when the total is read on every event
```

## haproxy-105 — Skip locks and atomics when ownership proves nobody else can touch the data

### Generic form
Before:
```text
fill(q, items):                      // nobody else knows q yet
    for item in items:
        loop:
            tail = atomic_load(q.tail)
            if compare_and_swap(q.tail, tail, tail + 1):
                break
        q.slots[tail & mask] = item
        atomic_store(q.stamps[tail & mask], tail + 1)
```
After:
```text
fill(q, items):                      // exclusive access required, room checked
    tail = q.tail                    // plain load
    for item in items:
        q.slots[tail & mask] = item
        q.stamps[tail & mask] = tail + 1
        tail = tail + 1
    q.tail = tail
// make q visible to other threads with a release operation afterwards
```

## haproxy-107 — Separate write-hot fields from read-mostly fields

### Generic form
Before:
```text
struct Server:
    config: 4 x u32                          // read by every thread, almost never written
    hits: atomic u64                         // written all the time
```
After:
```text
struct Server:
    align(128) config: 4 x u32
    align(128) hits: atomic u64              // 128: neighbouring lines are fetched in pairs
// reading config while one thread counts: 1.0x on 1 thread, 3-3.7x on 4, 4-4.3x on 12
// costs up to 256 bytes per object: not for millions of small objects
```

## haproxy-108 — Read before writing shared memory; write only on a real change

### Generic form
Before:
```text
atomic_or(flags, BIT)                // takes the line exclusive every time
```
After:
```text
if (load(flags) & BIT) == 0:         // shared read, no line transfer
    atomic_or(flags, BIT)
// pays when the bit is usually set already
```

## haproxy-109 — Replace locks with atomic operations on independent fields

### Generic form
Before:
```text
lock(m)
count += 1
unlock(m)
```
After:
```text
atomic_add(count, 1, relaxed)      // no lock for one independent field
// keep the lock when several fields must change together
```

## haproxy-110 — Pack related state into one word so one atomic op updates it

### Generic form
Before:
```text
lock(m)
active += 1
peak = max(peak, active & 255)
unlock(m)
```
After:
```text
// one 64-bit word: low half active, high half peak
old = word.load(relaxed)
loop:
    a = (low32(old) + 1) mod 2^32            // must not carry into the high half
    p = max(high32(old), a & 255)
    if word.compare_exchange_weak(old, (p << 32) | a, acq_rel, relaxed): break
    // a failed exchange has put the current value in old
// 1.1x on 1 thread, 4-5x on 4, 1.7-2.1x on 12
// one load gives both fields from the same moment; each field must fit its half
```

## haproxy-111 — Make each CAS count: small window, good guess, use the returned value

### Generic form
Before:
```text
loop:
    old = sum.load(acquire)
    d = expensive(item)                      // redone after every failure, and widens the window
    if sum.compare_exchange(old, old + d): break
```
After:
```text
d = expensive(item)                          // does not depend on old
old = sum.load(relaxed)
while not sum.compare_exchange_weak(old, old + d, acq_rel, relaxed):
    pass                                     // the failed exchange has already reloaded old
// with 165 ns of work: 1.0x on 1 thread, 4x on 4, 4.3-4.9x on 12
// for a plain sum fetch_add needs no loop at all
```

## haproxy-112 — Use native atomic instructions instead of CAS retry loops

### Generic form
Before:
```text
old = load(x)
while not compare_and_swap(x, old, old + 1):
    old = load(x)                    // retries grow with contention
```
After:
```text
atomic_add(x, 1)                     // one instruction, never retries
```

## haproxy-113 — Use the weakest memory ordering that is still correct

### Generic form
Before:
```text
store(progress, row)             // sequentially consistent
if load(progress) >= needed: use(rows)
add(reference_count, 1)          // sequentially consistent
```
After:
```text
store(progress, row, release)    // rows visible before progress
if load(progress, acquire) >= needed: use(rows)
add(reference_count, 1, relaxed) // caller already owns one
// the final decrement still needs acquire + release
```

## haproxy-115 — Prepare outside the lock, publish or detach with one pointer swap

### Generic form
Before:
```text
function reload(source):
    lock(mutex)
    config = build(source)                   // slow, and all readers wait
    unlock(mutex)
```
After:
```text
function reload(source):
    fresh = build(source)                    // nobody can see it yet
    lock(mutex)
    old = config
    config = fresh                           // only the swap is locked
    unlock(mutex)
    release(old)                             // freed here, outside, once its last reader lets go
// 1.6-2.2x with 4 threads that all rebuild, 1.0-2.8x with 12, 1.0x with one; other threads wait far less
// readers must hold a reference taken under the lock. Two reloads at once: the last swap wins, so if
// build() reads the current config, check under the lock that it is still the same
```

## haproxy-116 — Give independent sub-structures their own locks

### Generic form
Before:
```text
lock(server.lock); server.stats += 1; unlock(server.lock)    // some threads
lock(server.lock); server.queue.push(x); unlock(server.lock) // other threads
```
After:
```text
lock(server.stats_lock); server.stats += 1; unlock(server.stats_lock)
lock(server.queue_lock); server.queue.push(x); unlock(server.queue_lock)
// each lock and its data on a cache line of its own
// 1.0x on 1 thread, 4.8x on 4, 1.7x on 12
// only if no operation needs both to match; if one takes both, fix the order
```

## haproxy-117 — Use read locks for lookups and upgrade only when a change is needed

### Generic form
Before:
```text
function get_or_create(key):
    lock(mutex)                              // one at a time, although nearly all calls only read
    v = table.get(key)
    if v == null:
        v = create(key)
        table.set(key, v)
    unlock(mutex)
    return v
```
After:
```text
function get_or_create(key):
    read_lock(rw)                            // many readers at once
    v = table.get(key)
    read_unlock(rw)
    if v != null: return v                   // entries are never freed, else take a reference while locked
    write_lock(rw)
    v = table.get(key)                       // again: another thread may have been faster
    if v == null:
        v = create(key)
        table.set(key, v)
    write_unlock(rw)
    return v
// 8 lookups per lock, one change in 4,000: 2.6-3.6x with 4 threads, 2.0-3.7x with 12, 1.0x with one
// 0.7-0.8x with 12 threads when every second call writes. For very short reads the lock word itself is the limit
```

## haproxy-118 — Decide without the lock whether you need the lock at all

### Generic form
Before:
```text
lock(m)
if pending > 0: take one
unlock(m)
```
After:
```text
if load(pending_hint) > 0:           // plain atomic read
    lock(m)
    if pending > 0:                  // re-check under the lock
        take one
        store(pending_hint, pending)
    unlock(m)
// producers update pending and pending_hint under the lock
```

## haproxy-120 — Combine many writers into one: queue them, let a leader do one operation

### Generic form
Before:
```text
function add(total, n):                      // many threads, one hot location
    lock(total.mutex)
    apply(total, n)
    unlock(total.mutex)
```
After:
```text
function add(total, n):
    node = {n: n, next: none}
    loop:                                    // push on a lock-free list
        old = load(total.waiting)
        node.next = old
        if compare_exchange(total.waiting, old, node):
            break
    if old != none:
        return                               // the leader takes it along
    lock(total.mutex)                        // we found the list empty: we are the leader
    node = exchange(total.waiting, none)
    sum = 0
    while node != none:
        sum += node.n
        node = node.next
    apply(total, sum)                        // one operation for the whole batch
    unlock(total.mutex)
// 8 threads: 3.3-4x when apply costs 40 ns, 0.8-1.2x when it is one addition
// one thread: 0.2-0.6x; differs: add may return before its n has been applied
```

## haproxy-121 — Elect a single doer with one atomic bit; everyone else leaves

### Generic form
Before:
```text
function on_drop():
    dropped.fetch_add(1, relaxed)
    lock(m)                                  // every thread queues up to report
    report(dropped.exchange(0, relaxed))
    unlock(m)
```
After:
```text
function on_drop():
    dropped.fetch_add(1, seq_cst)
    while dropped.load(seq_cst) != 0:        // looks again after clearing busy: nothing is stranded
        if busy.exchange(1, seq_cst) == 1: return            // the reporter will see our event
        n = dropped.exchange(0, seq_cst)
        if n > 0: report(n)
        busy.store(0, seq_cst)
// report of 165 ns: 1.0x on 1 thread, 4.5-8x on 4, 6x on 12; no event lost in 1.9 million
// fewer, larger reports; one unlucky thread may report for a long time
```

## haproxy-122 — Trylock, and skip or defer when someone else holds the lock

### Generic form
Before:
```text
process(items):
  for x in items:
    while state(x) == BUSY: yield()     # may wait for a sleeping thread
    finish(x)
```
After:
```text
process(items):                       # returns true if all were done
  all_done = true
  for x in items:
    tries = 0
    while state(x) == BUSY and tries < 4:
      yield(); tries += 1
    if state(x) == BUSY:
      put_back(x); all_done = false   # next heartbeat tries again
    else: finish(x)
  return all_done
```

## haproxy-123 — Bound the work done per lock acquisition

### Generic form
Before:
```text
function drain():
    lock(mutex)
    while len(queue) > 0: process(queue.pop_front())     // others wait until all is done
    unlock(mutex)
```
After:
```text
function drain():
    more = true
    while more:
        lock(mutex)
        n = min(100, len(queue))
        for i in 0..n: process(queue.pop_front())
        more = len(queue) > 0
        unlock(mutex)
        if more: yield_thread()              // an unfair lock may otherwise come straight back here
// 100,000 items: the longest wait of another thread falls from 900 us to 9 us
// the drain itself takes 1.4 times as long (1.0 to 1.4 ms). Not when the whole queue must be handled at once
// if process() needs no lock, take the items out in one step and work on them outside
```

## haproxy-124 — Back off when spinning: pause, wait for release, grow the delay, randomise

### Generic form
Before:
```text
while exchange_acquire(flag, true): pass     // every try steals the line
```
After:
```text
delay = 4
while exchange_acquire(flag, true):
    while load(flag):                // plain read, line stays shared
        repeat delay times: cpu_pause()
        if delay > 512: yield_thread()
        delay = min(delay * 2, 1024)
```

## haproxy-126 — Lock-free intrusive lists via XCHG busy markers

### Generic form
Before:
```text
function remove(l, e):
    lock(l.mutex)                        // one lock for the whole list
    e.prev.next = e.next
    e.next.prev = e.prev
    unlock(l.mutex)
```
After:
```text
function append_entry(head, e):          // a ring with a head; BUSY: this link is being changed
    p = take_link(head, "prev")
    n = take_link(p, "next")             // p.next, which is head
    e.next = head
    e.prev = p
    store(p.next, e)
    store(head.prev, e)
function try_remove(e):                  // false: a neighbour is being changed; try again later
    n = swap(e.next, BUSY)
    if n == BUSY:
        return false
    p = swap(e.prev, BUSY)
    if p == BUSY:
        store(e.next, n)                 // give back what was taken: no deadlock
        return false
    if not cas(p.next, e, BUSY):
        store(e.prev, p)
        store(e.next, n)
        return false
    if not cas(n.prev, e, BUSY):
        store(p.next, e)
        store(e.prev, p)
        store(e.next, n)
        return false
    store(n.prev, p)
    store(p.next, n)
    return true                          // e.next and e.prev stay BUSY: it is in no list
function take_link(x, side):
    repeat:
        v = swap(x[side], BUSY)
        if v != BUSY:
            return v
        cpu_relax()
// simulated, 6,000 random schedules of 3 threads: no entry lost, both directions agree, 2.9
// failed tries for each removal under this extreme load
```

## haproxy-127 — Protect CAS against ABA with a version counter in spare bits

### Generic form
Before:
```text
function pop_free(list):                     // list.head: index of a free slot, -1 if none
    loop:
        h = load_acquire(list.head)
        if h < 0:
            return -1
        next = list.next[h]
        if compare_exchange(list.head, h, next):         // h may have left and come back:
            return h                                     // then next is wrong
```
After:
```text
function pop_free(list):                     // list.head: count * 65536 + index + 1, in 64 bits
    loop:
        h = load_acquire(list.head)
        i = (h % 65536) - 1
        if i < 0:
            return -1
        next = list.next[i]
        count = floor(h / 65536) + 1
        if compare_exchange(list.head, h, (count * 65536) + next + 1):
            return i
function push_free(list, i):                 // both sides change the count
    loop:
        h = load_acquire(list.head)
        list.next[i] = (h % 65536) - 1
        count = floor(h / 65536) + 1
        if compare_exchange(list.head, h, (count * 65536) + i + 1):
            return
// same speed; without the count, 144 of 3,000 random schedules of 3 threads gave out a slot twice
// a count of 48 bits lasts for days, a count of 8 bits can wrap while a thread sleeps
```

## haproxy-128 — Replace an object lock with per-thread "running" bits

### Generic form
Before:
```text
function use(obj):                           // often, from the few threads that own obj
    lock(obj.mutex)
    work(obj)
    unlock(obj.mutex)
function change(obj):                        // rare
    lock(obj.mutex)
    rebuild(obj)
    unlock(obj.mutex)
```
After:
```text
function use(obj, me):                       // obj.running: one bit per thread, plus CLOSED
    loop:
        old = atomic_or(obj.running, 1 << me)
        if (old & CLOSED) == 0:
            break
        atomic_and(obj.running, ALL_BITS - (1 << me))    // somebody is changing it: step back
        while (load(obj.running) & CLOSED) != 0:
            cpu_pause()
    work(obj)                                // may run in several threads at the same time
    atomic_and(obj.running, ALL_BITS - (1 << me))
function change(obj):
    while (atomic_or(obj.running, CLOSED) & CLOSED) != 0:
        cpu_pause()                          // another change is going on
    while load_acquire(obj.running) != CLOSED:
        cpu_pause()                          // wait for the threads inside
    rebuild(obj)
    atomic_and(obj.running, ALL_BITS - CLOSED)
// 4 threads: 5x when work costs 200 ns, 1.6-2x for empty work; one thread: no gain
// only if work is safe in several threads at once; the bits limit the number of threads
```

## haproxy-129 — Hand off work between threads through rings of small, contiguous entries

### Generic form
Before:
```text
function send(q, data):
    m = copy_to_new_object(data)
    lock(q.mutex)
    append(q.list, m)
    unlock(q.mutex)
```
After:
```text
function send(q, data):                  // q.words: N words, all 0; q.head, q.tail count for ever
    need = 1 + len(data)
    if need > N / 4:
        return false
    repeat:
        t = load(q.tail)
        left = N - t % N
        skip = 0
        if left < need:
            skip = left                  // a record is never cut in two by the end
        if t + skip + need - load(q.head) > N:
            return false                 // full: the caller decides
        if cas(q.tail, t, t + skip + need):
            break
    if skip > 0:
        store(q.words[t % N], -skip)     // tells the reader to go on at the start
    p = (t + skip) % N
    for i in 0..len(data):
        q.words[p + 1 + i] = data[i]
    store(q.words[p], need)              // last, with release: now the record is there
    return true
function receive(q, f):                  // one reader
    h = q.head
    n = load(q.words[h % N])
    if n == 0:
        return false                     // empty, or a sender is still copying
    if n > 0:
        f(q.words[h % N + 1 .. h % N + n])
    for i in 0..abs(n):
        q.words[h % N + i] = 0           // before the place is given back
    store(q.head, h + abs(n))
    return true
// timed, records of up to 40 bytes to one reader: 18-23 instead of 91-110 ns with one sender, 84
// instead of 280 with 4, 115-130 instead of 320-340 with 12
// keep q.head and q.tail on cache lines of their own; a sender that stops halfway holds up the rest
```

## haproxy-130 — Pick the cheapest lock primitive that fits, and keep waiting in user space

### Generic form
Before:
```text
function add(c, n):
    system_lock(c.handle)                // an object of the system: it enters the kernel each time
    c.sum += n
    system_unlock(c.handle)
```
After:
```text
function add(c, n):                      // c.state: 0 free, 1 taken, 2 taken and somebody sleeps
    if not cas(c.state, 0, 1):
        while swap(c.state, 2) != 0:
            sleep_if_equal(c, 2)         // futex: only a thread that has to wait enters the kernel
    c.sum += n
    if swap(c.state, 0) == 2:
        wake_one(c)
// timed against a mutex object of Windows: 3 instead of 480 ns without contention, 0.1 instead of
// 3 to 4 us with 4 to 96 threads
```

## haproxy-131 — Give each thread its own scratch state for non-reentrant library calls

### Generic form
Before:
```text
function describe(x):
    lock(mutex)
    format_into(shared_buffer, x)            // one buffer for all threads
    text = copy(shared_buffer)
    unlock(mutex)
    return text
```
After:
```text
// buffer: one per thread
function describe(x):
    format_into(buffer, x)                   // starts at the beginning of the buffer
    return copy(buffer)
// 4.6-9x with 4 threads, 13-15x with 12, 1.0x with one
// not when describe() can run again inside format_into(), or when a task may move to another thread halfway
```

## haproxy-132 — Use per-thread PRNG streams where statistical randomness is enough

### Generic form
Before:
```text
state = 88172645                             // shared by all threads
function next_random(thread):
    lock(mutex)
    state = advance(state)
    v = state
    unlock(mutex)
    return v
```
After:
```text
function start_thread(thread, index):
    thread.state = seed_for(index)           // different for every thread, never 0
function next_random(thread):
    thread.state = advance(thread.state)     // no lock, no shared cache line
    return thread.state
// 29-30x per number with 8 threads, 1.6x with one; compare and swap on a shared state only 1.0-1.5x
// for load balancing and sampling only, never for keys or tokens
```

## haproxy-133 — Read a thread-local or coarsened copy of a hot global

### Generic form
Before:
```text
function now():                              // clock that never goes back, shared by all threads
    t = read_clock()
    return max(t, global_now.fetch_max(t, acq_rel))
```
After:
```text
thread_local left = 0, cached = 0
function now():
    if left == 0:
        t = read_clock()
        cached = max(t, global_now.fetch_max(t, acq_rel))
        left = 64
    left -= 1
    return cached
// clock reading left out: 3.3x on 1 thread, 24x on 4, 26x on 12
// up to 63 calls old, however long those take: refresh at the top of the event loop instead if there is one
```

## haproxy-134 — Allow lossy updates for estimates

### Generic form
Before:
```text
old = avg.load(relaxed)
while not avg.compare_exchange_weak(old, old - (old >> 6) + sample, relaxed):
    pass                                     // a failed exchange reloads old
```
After:
```text
old = avg.load(relaxed)
avg.compare_exchange(old, old - (old >> 6) + sample, relaxed)
// a failure is ignored: another thread has just fed the average
// 0.9-1.1x on 1 thread, 1.2x on 4, 1.5x on 12
// samples get lost under contention; never for counts that must be exact
```

## haproxy-135 — Don't maintain shared counters or references nobody needs

### Generic form
Before:
```text
function set_variable(usage, limit, size):
    old = atomic_add(usage, size)            // counted although nobody asks
    if limit.value != 0 and old + size > limit.value:
        atomic_add(usage, -size)
        return false
    return true
```
After:
```text
function set_variable(usage, limit, size):
    if limit.value == 0:                     // the usual configuration
        return true
    old = atomic_add(usage, size)
    if old + size > limit.value:
        atomic_add(usage, -size)
        return false
    return true
// 13-14x with 8 threads and no limit, 2x with one
// a limit set at run time needs a recount first; free the same way: only when a limit is set
```

## haproxy-136 — Bind work and resources to an owner thread instead of sharing them

### Generic form
Before:
```text
function schedule(shared, task):         // whoever is free runs it
    lock(shared)
    append(shared.ready, task)
    unlock(shared)
    wake_any(shared)
```
After:
```text
function schedule(shared, task):         // task.owner: chosen when the task was made, in turn
    w = shared.workers[task.owner]
    if w == current_worker():
        append(w.ready, task)            // its own list, no lock
    else:
        w.inbox.push(task)
        wake(w)
// timed for lists that 8 threads fill: 84 to 124x faster than one list with a lock
// an owner can get too much: compare the loads now and then and give tasks away
```

## haproxy-137 — Handle rare global synchronisation with a quiescent-state rendezvous, briefly

### Generic form
Before:
```text
function change_all(g, change):
    lock(g.big_lock)                     // that every thread takes for every small step
    change()
    unlock(g.big_lock)
```
After:
```text
function sleep_and_wait(g, me):          // around the wait for events, and other calls that take long
    store(g.harmless[me], true)
    wait_for_events(me)
    leave_harmless(g, me)
function leave_harmless(g, me):
    repeat:
        store(g.harmless[me], false)
        if load(g.isolated) == NOBODY:   // full ordering between this store and this load
            return
        store(g.harmless[me], true)
        while load(g.isolated) != NOBODY:
            cpu_relax()
function check_point(g, me):             // once per turn of the main loop
    if load(g.isolated) != NOBODY:
        store(g.harmless[me], true)
        leave_harmless(g, me)
function change_all(g, me, change):      // me holds no reference to shared data here
    store(g.harmless[me], true)
    while not cas(g.isolated, NOBODY, me):
        cpu_relax()
    for t in 0..g.threads:
        while not load(g.harmless[t]):
            cpu_relax()
    change()                             // keep it short
    store(g.isolated, NOBODY)
    leave_harmless(g, me)
// simulated, 4,000 random schedules of 3 threads: always alone during a change, no deadlock; a
// turn of the main loop costs one load instead of a lock for each step
```

## haproxy-138 — Partition threads into groups that match the cache topology, and shard per group

### Generic form
Before:
```text
function push(server, job):
    server.queue.push(job)               // one lock for 64 threads on 8 groups of cores
function pop(server, t):
    return server.queue.pop()
```
After:
```text
function push(server, t, job):           // groups: threads that share a cache
    server.groups[t.group].queue.push(job)
function pop(server, t):
    t.turn += 1
    n = length(server.groups)
    if t.turn % 64 == 0:                 // now and then another group first, or one could wait forever
        j = server.groups[floor(t.turn / 64) % n].queue.pop()
        if j != none:
            return j
    for i in 0..n:                       // the own group, then the others
        j = server.groups[(t.group + i) % n].queue.pop()
        if j != none:
            return j
    return none
// simulated with equal load: 5 instead of 88 of 100 jobs change the group
// ask the system which cores share a cache; wrong groups cost as much and bring nothing
```

## haproxy-140 — Expose memory-level parallelism: preload, prefetch both candidates, separate load and store passes

### Generic form
Before:
```text
function lookup_all(table, keys, out):
    for i in 0..len(keys):
        e = table.heads[slot_of(keys[i])]    // a cache miss, then the next one behind it
        while e != none and e.key != keys[i]:
            e = e.next
        out[i] = e
```
After:
```text
function lookup_all(table, keys, out):       // out has room for len(keys)
    for base in 0..len(keys) step 16:
        n = min(16, len(keys) - base)
        for j in 0..n:
            prefetch(table.heads, slot_of(keys[base + j]))
        for j in 0..n:
            e = table.heads[slot_of(keys[base + j])]
            out[base + j] = e
            prefetch(e, 0)                   // up to 16 misses are under way together
        for j in 0..n:
            e = out[base + j]
            while e != none and e.key != keys[base + j]:
                e = e.next
            out[base + j] = e
// 3.6x for 8M entries when hashing a key takes 15 ns; for 1M and a cheap hash 0.6-1.7x: measure
// 0.6-1.0x for 4,096 entries in the cache with a cheap hash: the processor overlaps those by itself
```

## haproxy-142 — Place memory with NUMA first-touch from pinned threads

### Generic form
Before:
```text
fn create_group(node, count):
  group = allocate(count)
  initialise(group)              // pages land on the caller's node
  group.bind_workers_to(node)
  return group
```
After:
```text
fn create_group(node, count):
  previous = current_affinity()
  bind_this_thread(node)         // first, so that new pages land on node
  group = allocate(count)
  initialise(group)
  bind_this_thread(previous)
  group.bind_workers_to(node)
  return group
```

## haproxy-143 — Attempt the I/O first; register for readiness only after it would block

### Generic form
Before:
```text
function start_send(poller, c, data):
    append_bytes(c.out, data)
    poller_set(poller, c.fd, WRITE)      // then wait for a turn, only to hear "yes"
function on_writable(poller, c):
    n = try_send(c.fd, c.out)
    if n != WOULD_BLOCK:
        drop_front(c.out, n)
    if len(c.out) == 0:
        poller_set(poller, c.fd, NOTHING)
```
After:
```text
function start_send(poller, c, data):    // c.armed starts as false
    append_bytes(c.out, data)
    if not c.armed:                      // armed: older bytes wait already, keep the order
        push_out(poller, c)
function push_out(poller, c):            // also the handler for "writable"
    while len(c.out) > 0:
        n = try_send(c.fd, c.out)
        if n == WOULD_BLOCK:
            if not c.armed:
                poller_set(poller, c.fd, WRITE)
                c.armed = true
            return
        drop_front(c.out, n)
    if c.armed:
        poller_set(poller, c.fd, NOTHING)
        c.armed = false
// counted: 4x fewer system calls for small messages, 1.6x when the peer is often full
// no gain where the first try nearly always fails, as right after a connect
```

## haproxy-144 — Keep readiness subscriptions stable: defer, coalesce and cancel interest changes

### Generic form
Before:
```text
function want(poller, c, bits):
    poller_set(poller, c.fd, bits)       // a system call for each change of mind
```
After:
```text
function want(poller, c, bits):          // c.want and c.have start at 0, c.queued at false
    c.want = bits
    if c.want != c.have and not c.queued:
        c.queued = true
        append(poller.changed, c)
function before_wait(poller):            // right before the loop waits
    for c in poller.changed:
        c.queued = false
        if c.want != c.have:             // opposite changes have cancelled out
            poller_set(poller, c.fd, c.want)
            c.have = c.want
    clear(poller.changed)                // closing c.fd must take c out of this list
// counted, a few random changes per turn: 2x fewer system calls
// adds up to one turn of delay: do not go to sleep before the flush
```

## haproxy-145 — Treat a short read as "drained" and stop before the call that would fail

### Generic form
Before:
```text
function on_readable(c):
    loop:
        b = try_read(c.fd, SIZE)
        if b == WOULD_BLOCK:
            return                       // one call per wake-up only to hear this
        take(c, b)
        if len(b) == 0:
            return
```
After:
```text
function on_readable(c):                 // level-triggered poller, plain stream socket
    loop:
        b = try_read(c.fd, SIZE)
        if b == WOULD_BLOCK:
            return
        take(c, b)
        if len(b) < SIZE:
            return                       // short: drained (or ended); more data brings an event
// counted: 1.4x fewer read calls; knowing the exact size (ev.pending) saves another 10%
// not with edge triggering, and not for TLS, where a short read only ends a record
```

## haproxy-146 — Use protocol state to skip I/O attempts and wakeups that cannot succeed

### Generic form
Before:
```text
function on_wakeup(c):
    b = try_read(c.fd)                   // fails while nothing can be there
    if b != WOULD_BLOCK:
        take(c, b)
    n = try_send(c.fd, c.out)
    if n != WOULD_BLOCK:
        drop_front(c.out, n)
```
After:
```text
function on_wakeup(c):                   // c.waiting: requests sent and not answered yet
    if c.connecting:
        return                           // the poller reports the end of the connect
    if c.waiting > 0 or c.watch_close:   // nobody answers before he was asked
        b = try_read(c.fd)
        if b != WOULD_BLOCK:
            take(c, b)
    if len(c.out) > 0 and not c.send_blocked:    // on_writable clears send_blocked
        n = try_send(c.fd, c.out)
        if n == WOULD_BLOCK:
            c.send_blocked = true
        else:
            drop_front(c.out, n)
// counted for a mostly idle request/reply connection: 4.2x fewer system calls
// a wrong prediction is a stuck connection: when in doubt, try
```

## haproxy-147 — Use what the kernel already told you instead of asking again

### Generic form
Before:
```text
function on_incoming(listener):
    fd = accept(listener)
    set_nonblocking(fd)
    set_close_on_exec(fd)
    peer = get_peer_address(fd)          // 4 system calls per connection
    open_conn(fd, peer)
function on_event(c, bits):
    b = try_read(c.fd)
    while b != WOULD_BLOCK and len(b) > 0:
        take(c, b)
        b = try_read(c.fd)
    if b != WOULD_BLOCK:
        close_conn(c)
```
After:
```text
function on_incoming(listener):          // one call that takes the flags and gives the address
    fd, peer = accept_with(listener, NONBLOCKING | CLOSE_ON_EXEC)
    open_conn(fd, peer)
function on_event(c, bits):
    loop:
        b = try_read(c.fd, SIZE)
        if b == WOULD_BLOCK:
            return
        if len(b) > 0:
            take(c, b)
        if len(b) == 0 or (len(b) < SIZE and (bits & PEER_CLOSED) != 0):
            close_conn(c)                // the event said so: no read that returns 0
            return
// counted: 6 calls -> 2 for a connection with one short message that the peer closes
// the flags and the hang-up bit are not there on every platform: keep the long way
```

## haproxy-149 — Forward bulk payloads without copying them through intermediate buffers

### Generic form
Before:
```text
fn relay(source, sink) {
  buffer = new_array(4096)
  loop {
    n = source.read(buffer)
    if n == 0 {
      return
    }
    sink.write(buffer, n)            // every byte copied in and out
  }
}
```
After:
```text
fn relay(source, sink) {
  buffer = new_array(4096)
  n = source.read(buffer)            // one cheap try for short streams
  if n > 0 {
    sink.write(buffer, n)
  }
  if n == 0 || kernel_relay(source, sink) {   // false: not supported for this pair
    return
  }
  relay_by_copy(source, sink)        // the loop above
}
```

## haproxy-150 — Size each read to what the next layer will consume in one step

### Generic form
Before:
```text
function read_some(c):
    n = read(c.fd, c.buffer, c.used, SIZE - c.used)      // as much as fits: 1 record and a half
    c.used += n
function consume(c):
    while c.used >= RECORD:
        handle(c.buffer, RECORD)
        move_down(c.buffer, RECORD, c.used - RECORD)     // copies the rest to the front
        c.used -= RECORD
```
After:
```text
function read_some(c):
    n = read(c.fd, c.buffer, c.used, RECORD - c.used)    // what is missing for one step
    c.used += n
function consume(c):
    if c.used == RECORD:
        handle(c.buffer, RECORD)         // the whole buffer can also be handed on as it is
        c.used = 0
// counted, records of 16 KB in a buffer of 24 KB: 0 bytes moved instead of 8.0 KB per record,
// with 1.0x as many reads
```

## haproxy-152 — One event-notification instance per thread

### Generic form
Before:
```text
function start(threads, sockets):
    p = make_poller()
    for s in sockets:
        p.add(s)
    for t in threads:
        t.poller = p                     // an event wakes them all; all but one look in vain
```
After:
```text
function start(threads, sockets):
    for t in threads:
        t.poller = make_poller()
    for i in 0..length(sockets):
        t = threads[i % length(threads)]
        sockets[i].owner = t
        t.poller.add(sockets[i])
function move(s, to):                    // called by the owner, between two events of s
    s.owner.poller.remove(s)
    s.owner = to
    to.poller.add(s)                     // reports at once if data is waiting
// simulated for 4 threads and 1,000 events: 1,000 instead of 4,000 wake-ups
```

## haproxy-154 — Pre-grow kernel-side tables at startup

### Generic form
Before:
```text
fn main() {
    start_threads()
    open_many_files()            // 64 -> 128 -> 256 ...: each step waits
}
```
After:
```text
fn main() {
    let want = min(4096, open_file_limit())
    let fd = open("/dev/null")
    duplicate_to(fd, want - 1)   // forces the table to `want` entries
    close(want - 1)              // the table keeps its size
    close(fd)
    start_threads()
    open_many_files()
}
```

## haproxy-157 — Tell the transport more data follows so writes coalesce into full segments

### Generic form
Before:
```text
function send_chunks(c, chunks):
    for b in chunks:
        send(c, b, 0)                    // a small packet at the end of each
```
After:
```text
function send_chunks(c, chunks):
    for i in 0..len(chunks):
        flags = 0
        if i + 1 < len(chunks):
            flags = MORE                 // hold back what does not fill a packet
        send(c, chunks[i], flags)        // the last one pushes everything out
// simulated, 10 chunks of 200-3,000 bytes: 1.4x fewer packets and no extra calls
// only if the next chunk is ready now; every layer in between has to pass the flag on
```

## haproxy-158 — Send optimistically instead of waiting for the peer, and piggyback setup on real traffic

### Generic form
Before:
```text
function connect(peer, requests):
    peer.send(["preface", "settings"])
    peer.receive()                       // a round trip, only to learn the limits of the peer
    peer.send(requests)
    return peer.receive()
```
After:
```text
function connect(peer, requests):        // the protocol gives defaults that hold until the settings arrive
    first = []
    for r in requests:
        if not r.needs_settings and length(first) < DEFAULT_STREAMS:
            append(first, r)
    peer.send(["preface", "settings"])
    peer.send(first)                     // in the same flight
    answers = peer.receive()
    rest = []
    for r in requests:
        if not (r in first):
            append(rest, r)
    if length(rest) > 0:
        peer.send(rest)
        append_all(answers, peer.receive())
    return answers
DEFAULT_STREAMS = 100
// counted: 1 instead of 2 round trips until the first answer
```

## haproxy-160 — Keep about one bandwidth-delay product in flight on the send side

### Generic form
Before:
```text
function fill_socket(c):
    while has_data(c):
        if not send(c, first_block(c)):  // until the system takes no more: megabytes, and an
            return                       // urgent answer has to wait behind all of them
        drop_first(c)
```
After:
```text
function fill_socket(c):                 // called again when an acknowledgement comes
    limit = c.window + c.window / 4      // what the path can hold, and a little for the next step
    while has_data(c) and c.unacked < limit:
        b = first_block(c)               // the most urgent one of this moment
        if not send(c, b):
            return                       // it stays in the queue
        drop_first(c)
        c.unacked += len(b)
// simulated, 10 KB per ms, a round trip of 10 ms: an urgent block leaves after at most 3 instead of
// 400 ms, with 100.0% of the throughput
// too small a reserve leaves gaps when this thread is late
```

## haproxy-162 — Piggyback and coalesce acknowledgements and control frames

### Generic form
Before:
```text
function on_consumed(s, n):
    send_frame(s, {credit: n})           // a small packet for each read
```
After:
```text
function on_consumed(s, n):              // s.owed starts at 0
    s.owed += n
    if s.owed >= floor(s.window / 2):    // the peer would have to stop soon
        send_frame(s, {credit: s.owed})
        s.owed = 0
function send_data(s, data):
    send_frame(s, {data: data, credit: s.owed})      // rides along for free
    s.owed = 0
// counted: 20x fewer credit frames
// a window that is too small for the line stalls the sender while the credit is on its way
```

## haproxy-163 — Parse streamed protocols incrementally, with a fast path for complete input

### Generic form
Before:
```text
function on_read(c, b):
    append_bytes(c.buf, b)
    for i in 0..len(c.buf) - 3:          // from the start again, after each packet
        if is_blank_line(c.buf, i):
            handle_head(c, i + 4)
            return
```
After:
```text
function on_read(c, b):                  // c.at starts at 0, also for the next message
    append_bytes(c.buf, b)
    for i in c.at..len(c.buf) - 3:
        if is_blank_line(c.buf, i):      // the 4 bytes CR LF CR LF
            c.at = 0
            handle_head(c, i + 4)
            return
    c.at = max(len(c.buf) - 3, 0)        // the first 3 of these bytes may be there already
// a header of 7 KB in pieces of 64 bytes: 19-34x; in 1 KB pieces: 1.7-2.4x
// if it all comes in one read there is nothing to resume and no gain
```

## haproxy-164 — Adapt TLS record size to the traffic pattern

### Generic form
Before:
```text
function next_record_size(c, now):
    return 16384                         // the reader can use none of it before all has come
```
After:
```text
function next_record_size(c, now):       // c.sent starts at 0, c.last at now
    if now - c.last > 1000:
        c.sent = 0                       // after a pause the network starts slowly again
    c.last = now
    if c.sent < 65536:
        n = 1300                         // fits into one packet
    else:
        n = 16384
    c.sent += n
    return n
// the first 64 KB can be used packet by packet; no gain for bulk transfer
// small records cost about 2% more bytes and more calls: only at the start
```

## haproxy-165 — Make on-the-fly compression cheap: light codecs, measured knobs, batched flushes, shared history

### Generic form
Before:
```text
function on_data(c, data):
    write(c.out, compress_and_flush(c.z, data))     // each small write ends a block
```
After:
```text
function on_data(c, data):
    append(c.wait, data)
    c.bytes += len(data)
    if c.bytes >= 16384 or c.live:       // c.live: each event must arrive at once
        flush_out(c)
function on_input_empty(c):              // nothing more has come for now
    flush_out(c)
function flush_out(c):
    if c.bytes == 0:
        return
    write(c.out, compress_and_flush(c.z, join(c.wait)))    // keeps its window between the calls
    c.wait = []
    c.bytes = 0
// timed, 2,000 writes of 60 to 140 bytes that come 50 at a time: 40 instead of 2000 flushes, 2.5
// instead of 56 ms, 60 instead of 86 KB
```

## haproxy-166 — Exploit the protocol's header compression fully, with a fast path for small values

### Generic form
Before:
```text
function write_int(out, v, bits, first): // the general form, one call per header field
    top = (1 << bits) - 1                // first: the bits of the first byte above these
    if v < top:
        append(out, first | v)
        return
    append(out, first | top)
    v -= top
    while v >= 128:
        append(out, (v & 127) | 128)
        v = v >>> 7
    append(out, v)
function write_text(out, s):
    write_int(out, len(s), 7, 0)
    append_bytes(out, s)
```
After:
```text
function write_text(out, s):
    if len(s) < 127:                     // nearly all names and values
        append(out, len(s))
        append_bytes(out, s)
        return
    write_long_text(out, s)
function write_long_text(out, s):        // not inlined
    v = len(s) - 127
    append(out, 127)
    while v >= 128:
        append(out, (v & 127) | 128)
        v = v >>> 7
    append(out, v)
    append_bytes(out, s)
// texts of 1-100 bytes: 1.3-2.0x; of 200 and more: 1.1x
```

## haproxy-167 — Give each flow its own socket, owned by the thread that handles it

### Generic form
Before:
```text
function on_datagram(shared, data, from):        // one socket: any thread gets any packet
    c = shared.find(data.id)             // under a lock
    c.thread.queue.push(data)            // to the thread that owns the connection
```
After:
```text
function on_new_connection(me, data, from):
    c = make_connection(data.id, from)
    c.socket = open_udp(me.address)      // the same local address, reuse allowed
    if c.socket == none:                 // out of descriptors: share as before
        c.socket = me.shared
    else:
        c.socket.connect(from)           // the system sorts by sender from now on
        me.poller.add(c.socket, c)       // wakes only this thread
    return c
// simulated with 8 threads: 7 of 8 packets changed the thread before, none now
// one descriptor for each connection; packets of a client whose address changes still reach the shared socket
```

## haproxy-168 — Close connections in one step when half-close or lingering buys nothing

### Generic form
Before:
```text
function finish(c):                      // the answer is complete and says "close"
    c.shut_down_write()                  // sends the end
    c.wait_for_end_of_other_side()       // one more wake-up
    c.close()
```
After:
```text
function finish(c):
    if c.unread == 0 and c.request_complete:
        c.close()                        // sends the last bytes and the end by itself
        return
    c.shut_down_write()                  // closing with unread data would send a reset and kill the answer
    c.wait_for_end_of_other_side()
    c.close()
function finish_check(c):                // a health check: nobody waits for anything
    c.set_linger(true, 0)
    c.close()                            // reset: no state is left behind for a minute
// counted: 1 instead of 2 calls and no further wake-up
```

## haproxy-169 — Shape load with protocol signals: spread mass closes, advertise less concurrency under pressure

### Generic form
Before:
```text
function shut_down(conns):
    for c in conns:
        close_connection(c)              // 10,000 clients come back in the same moment
```
After:
```text
function shut_down(conns, now):
    for c in conns:
        c.close_at = now + random_real() * SPREAD
function when_idle(c, now):              // also from a timer at c.close_at; it starts at INFINITY
    if now >= c.close_at and c.requests == 0:
        send_goodbye(c)                  // "no new requests here", and then it closes
        close_connection(c)
// simulated, 10,000 clients over 60 s: at most 201 reconnect in one second instead of 10,000
// SPREAD has to fit into the time that is left for the shutdown
```

## haproxy-170 — Pace with a sleeping timer and burst credit instead of busy re-wakeups

### Generic form
Before:
```text
function pace(p):
    for x in p.queue:
        while now_us() < p.next:
            cpu_pause()                  // a busy core between two packets
        send(p, x)
        p.next = now_us() + (len(x) * 1000000 / RATE)
```
After:
```text
function on_timer(p, now):               // p.credit starts at 0; RATE in bytes per second
    burst = (RATE * (TICK_US + p.late) / 1000000) + PACKET   // what one wait may cost
    p.credit = min(p.credit + ((now - p.last) * RATE / 1000000), burst)
    p.last = now
    while len(p.queue) > 0 and p.credit > 0:
        x = pop_front(p.queue)
        send(p, x)
        p.credit -= len(x)               // may go below 0: the next wait is longer then
    if len(p.queue) > 0:
        set_timer(p, max(TICK_US, ceil(-p.credit * 1000000 / RATE)))
// simulated, 10 MB/s: the same speed with 232 timers instead of a busy core
// sends up to 10 packets in a burst: not for a receiver with a tiny queue
```

## haproxy-171 — Prune protocol bookkeeping as soon as the peer proves it is obsolete

### Generic form
Before:
```text
function received(n): seen.set(n, true)      // one entry per number, for ever
function is_known(n): return seen.has(n)
```
After:
```text
// ranges: sorted, separate, [from, to); numbers arrive almost in order, so the search starts at the end
function received(n):
    i = len(ranges)
    while i > 0 and ranges[i - 1][0] > n: i -= 1
    if i > 0 and n < ranges[i - 1][1]: return            // known already
    left = i > 0 and ranges[i - 1][1] == n
    right = i < len(ranges) and ranges[i][0] == n + 1
    if left and right:
        ranges[i - 1][1] = ranges[i][1]
        ranges.remove(i)
    else if left: ranges[i - 1][1] = n + 1
    else if right: ranges[i][0] = n
    else: ranges.insert(i, [n, n + 1])
function is_known(n):
    for x in ranges:
        if n >= x[0] and n < x[1]: return true
    return false
// 5x for 20,000 numbers that arrive a few places out of order, and one range is left instead of 20,000 entries
// limit the number of ranges: a hostile peer can send every second number
```

## haproxy-172 — Make handshakes cheaper: the client's fastest cipher, one-shot crypto calls

### Generic form
Before:
```text
function choose(client, server):         // ciphers: names, best first; known: the same as a set
    for c in server.ciphers:             // AES first
        if has(client.known, c):
            return c
    return none
```
After:
```text
function choose(client, server):
    if length(client.ciphers) > 0 and client.ciphers[0] == "chacha" and has(server.known, "chacha"):
        return "chacha"                  // clients without hardware for AES put it first
    for c in server.ciphers:
        if has(client.known, c):
            return c
    return none
// counted: only clients that ask for it get the cipher that is fast without hardware, all others AES as before
```

## haproxy-174 — Build low-overhead profiling into the product, switchable at runtime

### Generic form
Before:
```text
function run_task(p, task):
    start = clock()
    task.run()
    waited = clock() - start
    p.time[task.kind] += waited
    p.calls[task.kind] += 1
```
After:
```text
CPU = 1                                  // bits of p.what: which counters are wanted now
CALLS = 2
function run_task(p, task):
    if p.what == 0:                      // one test for everything
        task.run()
        return
    start = 0
    if (p.what & CPU) != 0:
        start = clock()
    task.run()
    if (p.what & CPU) != 0:
        p.time[task.kind] += clock() - start
    if (p.what & CALLS) != 0:
        p.calls[task.kind] += 1
// timed: a set of bits costs as little as one flag (0.96 to 1.01x); two readings of the clock took ~40 ns,
// 12x the time of a 5 ns task, 1.6x of a 60 ns one, 1.04x of a 1 us one
```

## haproxy-175 — Make disabled instrumentation cost nothing, including its arguments

### Generic form
Before:
```text
trace(message):                          // the test is inside the callee
    if not enabled: return
    ...
trace(format("x={} s={}", x, s))         // built even when tracing is off
```
After:
```text
if enabled:                              // test at the call site (macro)
    trace(format("x={} s={}", x, s))
// arguments with side effects now run only when tracing is on
```
