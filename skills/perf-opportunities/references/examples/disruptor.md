# Before/after examples for disruptor cards (6 cards)

Each `## <card id>` section holds one or more examples. A "Generic form" example is language-neutral pseudocode of the technique; the others are real changes, cut down to the lines that show the technique and distilled from the cited commits, not verbatim. Fetch one card's examples with:
awk '/^## disruptor-NNN /{p=1;print;next} /^## /{p=0} p' disruptor.md

## disruptor-001 — Track only the readers that nobody else waits for

### Generic form
Before:
```text
function add_stage(ring, stage, inputs):
    stage.inputs = inputs
    ring.watched.push(stage)             // the sender scans every stage
```
After:
```text
// inputs are the stages that stage waits for; an empty list means it reads the source
function add_stage(ring, stage, inputs):
    stage.inputs = inputs
    ring.watched.push(stage)
    for each input in inputs:
        remove_from(ring.watched, input) // stage is never ahead of input
```

## disruptor-016 — Time each candidate in its own loop, better in its own process

### Generic form
Before:
```text
function compare(a, b, runs):
    ta = []
    tb = []
    for i in 0..runs:
        ta.push(time_of(a))              // one after the other through the same code
        tb.push(time_of(b))
    return [ta, tb]
```
After:
```text
// new_process runs the function in a fresh runtime and returns its result
function compare(a, b, runs):
    return [new_process(repeat, a, runs), new_process(repeat, b, runs)]
function repeat(candidate, runs):
    times = []
    for i in 0..runs:
        times.push(time_of(candidate))
    return times
```

## disruptor-037 — Wait on the stage in front of you, not also on the source

### Generic form
Before:
```text
function wait_for(stage, target):
    while stage.source.load_acquire() < target:      // busy line, no new information
        pause()
    while min_of(stage.inputs) < target:
        pause()
    return min_of(stage.inputs)
```
After:
```text
// inputs = the stages directly before this one, or just the source for a first stage
function wait_for(stage, target):
    ready = min_of(stage.inputs)                     // never ahead of the source
    while ready < target:
        pause()
        ready = min_of(stage.inputs)
    return ready
```

## disruptor-038 — Let all processing stages read the same ring

### Generic form
Before:
```text
function first_stage(q, second_queue):
    item = q.take()
    item.a = decode(item)
    second_queue.put(item)               // hand over again between stages
function second_stage(second_queue):
    item = second_queue.take()
    use(item.a)
```
After:
```text
// stage.inputs = positions of the stages before it; every position starts at -1
function run_stage(stage, slots, mask, work):
    first = stage.done.load() + 1        // written by this stage only
    ready = min_of(stage.inputs)         // acquire loads
    if first <= ready:
        for n in first..=ready:
            work(slots[n & mask])
        stage.done.store_release(ready)
// decode depends on the source, check too, store on both:
// decode.inputs = [source]; check.inputs = [source]; store.inputs = [decode.done, check.done]
```

## disruptor-048 — Commit whole batches and repeat from the start after a passing failure

### Generic form
Before:
```text
function store_items(db, items):
    for i in 0..items.length:
        db.begin()
        while not db.insert(items[i]):
            db.rollback()
            db.begin()
        db.commit()                      // one durable commit per item
```
After:
```text
// insert returns false for a failure that may pass; rollback undoes the whole batch
function store_items(db, items):
    i = 0
    db.begin()
    while i < items.length:
        if db.insert(items[i]):
            i += 1
        else:
            db.rollback()
            db.begin()
            i = 0                        // the source still holds the items
    db.commit()
```

## disruptor-051 — Count the requests a stall kept you from sending

### Generic form
Before:
```text
function record(h, latency, interval):
    h.add(latency)                       // a long stall counts once
```
After:
```text
// latency and interval in the same unit, interval >= 1
function record(h, latency, interval):
    h.add(latency)
    missed = latency - interval
    while missed >= interval:
        h.add(missed)                    // a request planned during the stall
        missed -= interval
```
