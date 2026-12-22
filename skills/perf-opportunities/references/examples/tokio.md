# Before/after examples for tokio cards (7 cards)

Each `## <card id>` section holds one or more examples. A "Generic form" example is language-neutral pseudocode of the technique; the others are real changes, cut down to the lines that show the technique and distilled from the cited commits, not verbatim. Fetch one card's examples with:
awk '/^## tokio-NNN /{p=1;print;next} /^## /{p=0} p' tokio.md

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
