# Before/after examples for rocksdb cards (150 cards)

Each `## <card id>` section holds one or more examples. A "Generic form" example is language-neutral pseudocode of the technique; the others are real changes, cut down to the lines that show the technique and distilled from the cited commits, not verbatim. Fetch one card's examples with:
awk '/^## rocksdb-NNN /{p=1;print;next} /^## /{p=0} p' rocksdb.md

## rocksdb-001 — Exploit sorted order: binary search, and carry the position forward between levels

### Generic form
Before:
```text
function f(levels, x):               // first entry >= x in each of several sorted arrays
    out = []
    for a in levels:
        i = 0
        while i < length(a) and a[i] < x: i += 1       // linear scan
        out.append(i)
    return out
```
After:
```text
function build(levels):                // for every entry: its position in the next level
    return [[lower_bound(below, y) for y in a] for (a, below) in zip(levels, levels[1:])]
function f(levels, down, x):
    out = [];  lo = 0;  hi = length(levels[0])
    for l in 0..length(levels):
        p = lower_bound(levels[l], x, lo, hi)          // binary search inside the bounds
        out.append(p)
        if l + 1 < length(levels):         // the neighbours of p bound the next search
            lo = down[l][p-1] if p > 0 else 0
            hi = down[l][p] if p < length(levels[l]) else length(levels[l+1])
    return out
// binary search: 4x over the scan at 64 entries, 20x at 1000, no gain at 8
// carried bounds: a further 1.65x over 6 levels of 10 to 1M entries; rebuild down[] with the levels
```

## rocksdb-002 — Start the next search where the last one ended (fingers, hints, cursors)

### Generic form
Before:
```text
function f(a, x):                    // last index with a[i] <= x; a[0] <= x
    return upper_bound(a, x) - 1           // starts from scratch every time
```
After:
```text
function f(a, c, x):                   // c.at: previous result, 0 at first
    n = length(a);  step = 1
    if a[c.at] <= x:                       // gallop up from the last position
        lo = c.at;  hi = lo + 1
        while hi < n and a[hi] <= x: lo = hi;  hi += step;  step *= 2
        hi = min(hi, n)
    else:                                  // gallop down
        hi = c.at;  lo = hi - 1
        while a[lo] > x: hi = lo;  lo = max(0, lo - step);  step *= 2
    c.at = upper_bound(a, x, lo, hi) - 1
    return c.at
// 4x at 64 entries and 13x at 100k when x moves up slowly
// 0.22-0.25x with random x: use it only where successive keys are near each other
```

## rocksdb-003 — Give the common operation its own direct path instead of reusing generic machinery

### Generic form
Before:
```text
function get(runs, key):                     // runs[0] is the newest; each one is sorted
    it = merging_iterator(runs)              // a search in every run, then a heap
    it.seek(key)
    if it.valid() and it.key() == key: return it.value()
    return null
```
After:
```text
function get(runs, key):
    for run in runs:                         // newest first
        i = first_at_least(run, key)
        if i < len(run) and run[i].key == key: return run[i].value       // older runs do not matter
    return null
// 3.5x for 2 runs, 4.4x for 8 (runs of 4,400 entries, a quarter of the keys in each)
// a deletion marker must end the search too, and return "absent"
```

## rocksdb-004 — Append to a contiguous array and sort once instead of maintaining an ordered tree

### Generic form
Before:
```text
s = ordered_tree()
for x in input: s.insert(x)       // O(log n) scattered nodes per element
return s in order
```
After:
```text
v = []
for x in input: v.append(x)
sort(v); remove adjacent duplicates
return v
```

## rocksdb-005 — Pick the container for the access pattern you actually have

### Generic form
Before:
```text
function delay(queue, x):            // min-heap; x never decreases from one call to the next
    heap_push(queue, x)
    if len(queue) > DEPTH: return heap_pop(queue)
    return none
```
After:
```text
function delay(queue, x):            // a FIFO already is in order
    assert(len(queue) == 0 or x >= queue[len(queue) - 1])
    push_back(queue, x)
    if len(queue) > DEPTH: return pop_front(queue)
    return none
// 4.9-5.3x with 16 waiting, 3.7-3.8x with 4,096
// one item out of order silently breaks the result, so keep the assertion
```

## rocksdb-006 — Merge many sorted streams with a purpose-built heap: lazy build, replace-top, cached child comparison, one K-way pass

### Generic form
Before:
```text
while any stream has data:
    best = none
    for s in 0..k:                 // k compares per output
        if head(s) < head(best): best = s
    emit head(best); advance(best)
```
After:
```text
h = min_heap of (head(s), s) for each stream
while h.top is not END:
    (key, s) = h.top; emit key
    h.top = (next(s), s)          // replace in place, no pop + push
    sift_down(h)                  // stops at once if s still holds the minimum
```

## rocksdb-007 — Skip comparisons the search, or the data's metadata, already settled

### Generic form
Before:
```text
function seek(list, key):            // skip list; list.head has a next pointer for every level
    p = list.head; l = list.levels - 1
    while l >= 0:
        n = p.next[l]
        if n != none and compare(n.key, key) < 0: p = n
        else: l -= 1
    return p.next[0]
```
After:
```text
function seek(list, key):
    p = list.head; l = list.levels - 1; rejected = none
    while l >= 0:
        n = p.next[l]
        if n == rejected: l -= 1     // none, or a node already known to be at or after key
        else if compare(n.key, key) < 0: p = n
        else:
            rejected = n
            l -= 1
    return p.next[0]
// 1.1x with 10,000 string keys, no gain with 32
// after a rejection none cannot appear again on a lower level, so one test covers both cases
```

## rocksdb-008 — Push query bounds down and check them per container, not per item

### Generic form
Before:
```text
function count_between(blocks, low, high):   // low <= item < high; items in no order
    n = 0
    for b in blocks:
        for x in b.items:
            if x >= low and x < high: n += 1
    return n
```
After:
```text
function count_between(blocks, low, high):   // b.min and b.max are exact, or wider than the content
    n = 0
    for b in blocks:
        if b.max < low or b.min >= high: continue        // not even read
        if b.min >= low and b.max < high: n += len(b.items)
        else:
            for x in b.items:
                if x >= low and x < high: n += 1
    return n
// 80-93x when 1% of 200 blocks qualify; 2.7-5.9x for a sorted scan that tests its end per block, not per item
// useless when each block spans the whole range. Widen min and max on every insert
```

## rocksdb-010 — Check only the candidates, not the whole universe

### Generic form
Before:
```text
function garbage(files, live_files, candidates):
    live = set()
    for f in live_files: live.add(f)           // all of them, to judge a few
    out = []
    for c in candidates:
        if not live.has(c): out.append(c)
    return out
```
After:
```text
function garbage(ref_count, candidates):       // index kept up to date as files gain and lose users
    out = []
    for c in candidates:
        if not ref_count.has(c): out.append(c)
    return out
// 50 candidates: 3.5x with 100 live files, over 1,000x with 100,000
// a file that never becomes a candidate leaks: keep an occasional full sweep
```

## rocksdb-012 — Approximate when exactness isn't needed, using the structure's own shape

### Generic form
Before:
```text
function bytes_between(blocks, from, to):    // from, to: {block, item}
    n = 0
    for b in from.block..=to.block:
        for i in 0..len(blocks[b].items):
            if is_between(b, i, from, to): n += blocks[b].items[i].size
    return n
```
After:
```text
function bytes_between(blocks, from, to):    // an estimate; from.block < to.block
    n = floor(blocks[from.block].size / 2)   // the two ends: half a block each
    for b in from.block + 1..to.block: n += blocks[b].size
    return n + floor(blocks[to.block].size / 2)
// 800 of 1,000 blocks of 50 to 150 items: 8 us before, about 60 ns after, 0.005% off
// off by up to one block: for a range inside one or two blocks count exactly. Not for quotas
```

## rocksdb-013 — Choose the in-memory index by workload: hash buckets that adapt, or hash with a lazily sorted view

### Generic form
Before:
```text
function put(key, value): tree.set(key, value)           // a sorted tree: a dependent miss per level
function get(key): return tree.get(key)
function scan(): return tree.entries()                   // in order
```
After:
```text
function put(key, value):
    if not table.has(key): sorted = null     // only a new key changes the order
    table.set(key, value)                    // a hash table
function get(key): return table.get(key)
function scan():
    if sorted == null:
        sorted = keys_of(table)
        sort(sorted)
    out = []
    for k in sorted: out.append([k, table.get(k)])
    return out
// 3.0x for 100,000 inserts and as many reads, also with one ordered scan
// 1.0x with 20 scans between the inserts, each sorting everything: keep the tree when scans are common
```

## rocksdb-014 — Interpolation search, chosen per block from statistics gathered at write time

### Generic form
Before:
```text
lo, hi = 0, n
while lo < hi:
    mid = (lo + hi) / 2
    if a[mid] < x: lo = mid + 1 else: hi = mid
return lo
```
After:
```text
while hi - lo > 8 and guesses are at least halving the range:
    if x <= a[lo]: return lo
    if x > a[hi-1]: return hi
    mid = lo + (x - a[lo]) * (hi-1-lo) / (a[hi-1] - a[lo])
    if a[mid] < x: lo = mid + 1 else: hi = mid
finish with binary search on [lo, hi)
// fewer probes, more work per probe: pays only if a probe is expensive
```

## rocksdb-015 — Cuckoo hashing with cache-local neighborhoods for fixed lookup tables

### Generic form
Before:
```text
function find(head, mask, key):      // chained table
    e = head[hash64(key) & mask]
    while e is not none:
        if e.key == key: return e.value
        e = e.next
    return none
```
After:
```text
function find(T, key):                 // T: 2^k buckets of 4 (key, value), one cache line each; key 0 = empty
    h = hash64(key);  m = length(T) - 1
    for (k, v) in T[h & m] + T[(h >> 32) & m]:     // second line only if the first misses
        if k == key: return v
    return none
function insert(T, key, value):        // build once; true if placed
    m = length(T) - 1
    for tries in 0..500:
        h = hash64(key);  pair = [T[h & m], T[(h >> 32) & m]]
        for b in pair:
            for s in 0..4:
                if b[s][0] == 0: b[s] = (key, value);  return true
        b = pair[random_below(2)];  s = random_below(4)
        (key, value), b[s] = b[s], (key, value)    // evict and re-place that one
    return false    // rebuild larger. 1.6-2.3x on misses; on hits 0.5-1.0x, and linear probing beat it by 1.5-4.5x
```

## rocksdb-016 — Apply cancelling operations as they arrive when replaying a log

### Generic form
Before:
```text
function replay(log):                // {add, id}; an id is added at most once, deleted only after
    added = []; deleted = set()
    for r in log:
        if r.add: added.append(r.id)
        else: deleted.add(r.id)
    out = []
    for id in added:
        if not deleted.has(id): out.append(id)
    return sorted(out)
```
After:
```text
function replay(log):
    live = set()                     // never larger than the real live set
    for r in log:
        if r.add: live.add(r.id)
        else: live.remove(r.id)
    return sorted(live.list())
// 1.3x when 90% of the adds are later deleted, and memory follows the live set
// loses when nothing is deleted: 0.05-0.07x, since every add now costs a hash insert
```

## rocksdb-017 — Let the merge policy match the workload: leveled, tiered or FIFO

### Generic form
Before:
```text
function add_run(db, run):               // a sorted run that comes from memory
    if len(db.runs) == 0:
        db.runs = [run]
    else:
        db.runs = [merge_runs(run, db.runs[0])]      // reads look at one run; writes pay for all
```
After:
```text
function add_run(db, run):               // db.runs: newest first
    push_front(db.runs, run)
    loop:
        n = 1
        total = 0
        if len(db.runs) > 0:
            total = len(db.runs[0])
        while n < len(db.runs) and len(db.runs[n]) <= total * 2:
            total += len(db.runs[n])     // about as large as all the newer ones together
            n += 1
        if n < WIDTH:
            return
        merged = db.runs[0]
        for i in 1..n:
            merged = merge_runs(merged, db.runs[i])      // the newer one wins
        drop_front(db.runs, n)
        push_front(db.runs, merged)
// simulated, 400 runs of 100 entries: 22x fewer entries written, but up to 7 runs to search
// for few writes and many reads or a full disk, merge into one; data with an end date: only drop
```

## rocksdb-018 — Move or copy data by metadata instead of rewriting it

### Generic form
Before:
```text
function merge_down(file, level):            // level: files in key order without overlap
    out = []
    for e in file.entries:
        append(out, e)                       // decode, encode, compress, write
    insert_sorted(level, {first: file.first, last: file.last, entries: out})
```
After:
```text
function merge_down(file, level):
    // the caller found no file of the level that overlaps first..=last
    insert_sorted(level, file)               // only the manifest changes
// cost no longer depends on the size: 8.6 us per 20,000 plain entries saved, plus all I/O
// the file keeps its compression, size and dead entries: rewrite it when those are bad
```

## rocksdb-019 — Drop obsolete versions and deletion markers as early as it is safe

### Generic form
Before:
```text
function flush(entries):                     // {key, sequence, value}, by key, newest first
    out = []
    for e in entries:
        append(out, e)                       // old versions are dropped by some later merge
    return out
```
After:
```text
function flush(entries, oldest_snapshot):    // oldest_snapshot: a sequence, or NO_SNAPSHOT (above all)
    out = []
    previous = none                          // the last entry with this key
    for e in entries:
        covered = previous != none and previous.key == e.key and previous.sequence <= oldest_snapshot
        if not covered:                      // some reader could still need it
            append(out, e)
        previous = e
    return out
// 3.5x for flush and one merge of 20,000 writes to 2,000 keys, and a tenth of the bytes written
// a deletion marker may only go when no older file can contain the key
```

## rocksdb-020 — Pick what to merge by cost-benefit: least overlap, most garbage

### Generic form
Before:
```text
function pick(l):                        // l.next starts at 0
    f = l.files[l.next % len(l.files)]
    l.next += 1
    return f
```
After:
```text
function pick(l, below):                 // below: the files of the next level
    best = none
    low = INFINITY
    for f in l.files:
        cost = 0
        for g in below:                  // sorted lists: walk both at once instead
            if g.first <= f.last and g.last >= f.first:
                cost += g.size           // has to be rewritten
        cost = cost / (f.size + f.dead_bytes)    // per byte that goes down or gets free
        if cost < low:
            low = cost
            best = f
    return best
// simulated with even and with skewed writes: 1.9x fewer bytes rewritten per byte that moves down
// some ranges may never be picked: now and then take the oldest file
```

## rocksdb-021 — Bound the size and fanout of each unit of background work

### Generic form
Before:
```text
function next_job(level, below):
    return {inputs: level.files, others: below.files}    // hours of work, and no end in sight
```
After:
```text
function next_job(level, below, far):    // files are in order of their keys and do not overlap
    job = {inputs: [], others: [], size: 0}
    for f in level.files:
        others = overlapping(below, f)
        size = f.size
        for o in others:
            if not contains(job.others, o):
                size += o.size
        if len(job.inputs) > 0 and job.size + size > MAX_JOB:
            break
        append(job.inputs, f)
        for o in others:
            if not contains(job.others, o):
                append(job.others, o)
        job.size += size
    return job                           // the outputs are cut where they overlap too much of far
// counted: the largest job reads 100 instead of 770 units, every overlapping file is included, and
// at least one file always gets done
// many small jobs rewrite the files at their edges more than once
```

## rocksdb-022 — Size levels from the actual data so ratios stay regular

### Generic form
Before:
```text
function targets(sizes):                 // sizes[0]: the first level that is sorted
    t = []
    for i in 0..len(sizes):
        append(t, BASE * pow(10, i))     // fits only if the last level happens to be full
    return t
```
After:
```text
function targets(sizes):
    n = len(sizes)
    t = filled(n, 0)
    t[n - 1] = max(sizes[n - 1], BASE)   // what is really there
    i = n - 2
    while i >= 0 and t[i + 1] / 10 >= BASE / 10:
        t[i] = t[i + 1] / 10             // a level with target 0 is not used yet
        i -= 1
    return t
// counted, 30-300 GB in 4 levels: the upper levels hold 11% of the last one; before, up to 95%
// when much is deleted the targets shrink, and the levels have to settle again
```

## rocksdb-023 — Apply smooth backpressure from background debt, and don't create thrash

### Generic form
Before:
```text
function before_write(db, size):
    while db.debt >= HARD:               // nothing, and then a full stop
        wait_for_merge(db)
```
After:
```text
function before_write(db, size):         // db.debt: bytes that still have to be merged
    if db.debt > SOFT:
        x = min((db.debt - SOFT) / (HARD - SOFT), 1)
        rate = db.merge_rate * (1.5 - x) // from 1.5 of what the merges manage down to half
        sleep(size / rate)
    while db.debt >= HARD:               // the last resort
        wait_for_merge(db)
// simulated: the longest wait of a write 1.5 s -> 5 ms, for 2% less throughput
// SOFT too low wastes throughput; one shared budget is needed when several threads write
```

## rocksdb-024 — Make range deletions first-class: fragment once, cache, and skip covered keys with one seek

### Generic form
Before:
```text
function newest_delete(deletes, key):        // {first, last, sequence}, ranges may overlap
    m = 0
    for d in deletes:
        if d.first <= key and key < d.last:
            m = max(m, d.sequence)
    return m                                 // 0: not covered
```
After:
```text
function make_fragments(deletes):            // once; again after a new range delete
    edges = []
    for d in deletes:
        extend(edges, [d.first, d.last])
    edges = sorted_unique(edges)
    fragments = []
    for x in edges:
        append(fragments, {start: x, sequence: newest_delete_scan(deletes, x)})
    return fragments                         // each valid up to the next start
function newest_delete(fragments, key):
    i = starts_up_to(fragments, key)         // binary search: number of starts <= key
    if i == 0:
        return 0
    return fragments[i - 1].sequence
// 63-88x per key with 1,000 ranges, 1.3-1.5x with 8; the build is not included
```

## rocksdb-025 — Cut output segments at boundaries that keep future merges cheap

### Generic form
Before:
```text
function cut_output(entries, below):     // below: sorted first keys of the next level's files
    files = []
    file = []
    size = 0
    for e in entries:
        if size >= TARGET:
            append(files, file)
            file = []
            size = 0
        append(file, e)
        size += e.size
    if len(file) > 0:
        append(files, file)
    return files
```
After:
```text
function cut_output(entries, below):
    files = []
    file = []
    size = 0
    n = 0
    for e in entries:
        crossed = false
        while n < len(below) and below[n] <= e.key:
            n += 1
            crossed = true               // e belongs to another file of the next level
        if len(file) > 0 and (size >= TARGET * 1.5 or (crossed and size >= TARGET * 0.5)):
            append(files, file)
            file = []
            size = 0
        append(file, e)
        size += e.size
    if len(file) > 0:
        append(files, file)
    return files
// simulated: a later merge has to rewrite 1.6x fewer files of the next level
// the sizes vary between 0.5 and 1.5 of the target
```

## rocksdb-026 — Merge small fresh segments among themselves before merging into a big level

### Generic form
Before:
```text
function pick(l0, base):                 // l0: newest first; base: bytes in the level below
    if len(l0) >= 4:
        return {files: len(l0), into: 1} // rewrites the whole base for a few small files
    return none
```
After:
```text
function pick(l0, base):
    if len(l0) < 4:
        return none
    n = 0
    total = 0
    for f in l0:
        if n > 0 and total + f.size > MAX_INTRA:
            break
        total += f.size
        n += 1
    if n >= 4 and total * 4 < base:
        return {files: n, into: 0}       // the newest n become one file, and it stays up here
    return {files: len(l0), into: 1}
// simulated, base 100x as large as one file: 2.8x fewer bytes written
// only neighbours in age may be merged; bound the size, or the same bytes go round and round
```

## rocksdb-027 — Reclaim space incrementally instead of with occasional full rewrites

### Generic form
Before:
```text
function reclaim(t):
    if t.size > 1.25 * t.live:
        rewrite_all(t)                   // needs the space twice, and hours of I/O at one go
```
After:
```text
function reclaim(t):                     // called often; one bounded step each time
    if t.size <= 1.25 * t.live:
        return false
    best = none
    for f in t.files:
        if best == none or f.dead * best.size > best.dead * f.size:
            best = f                     // the largest share of dead data
    rewrite(t, best)                     // costs only its live part
    return true
// simulated, 20,000 updates, 80% live data: 11,317 instead of 61,790 blocks rewritten, at most 53
// instead of 14,080 at one go
```

## rocksdb-028 — Skip merges and searches whose result changes nothing

### Generic form
Before:
```text
function compact(level, below):
    job = pick(level, below)
    merge_and_write(job)
```
After:
```text
function compact(level, below):
    job = pick(level, below)
    if len(job.inputs) == 0:
        return
    if len(job.inputs) == 1 and len(job.others) == 0 and not needs_rewrite(job.inputs[0]):
        move_down(job.inputs[0], level, below)    // only the list of files changes
        return
    merge_and_write(job)
// simulated, nine of ten files are new keys at the end: 1,499 instead of 5,859 units written
// needs_rewrite: another compression for the lower level, or deletions that can be dropped there; a
// file that is moved again and again never gets cleaned
```

## rocksdb-029 — Scale background effort to measured pressure, and de-synchronize periodic work

### Generic form
Before:
```text
function merge_threads(t):
    return 1                             // or always 8
```
After:
```text
function merge_threads(t):
    if t.pending < 64 * MB:              // small tables always look full in relation
        return 1
    level = t.pending / max(t.size, 1)
    n = 1 + floor(level * 16)            // a backlog of a quarter of the data gives 5
    if n < t.threads and n > t.threads - 2:
        n = t.threads                    // do not go up and down all the time
    t.threads = min(n, t.max_threads)
    return t.threads
function first_run(instance, period):
    return hash(instance.id) % period    // the same after a restart, different for each instance
// simulated, a backlog that swings around a quarter of the data: 0 changes of the thread count
// instead of 255 without the margin; 1,000 instances: at most 19 start in the same of 60 minutes
```

## rocksdb-030 — Reorganize data based on observed read cost, and retire the heuristic when it stops paying

### Generic form
Before:
```text
function lookup(files, key):             // newest first
    for f in files:
        if f.first <= key and key <= f.last:
            r = search_file(f, key)      // a read for nothing, again and again
            if r != none:
                return r
    return none
```
After:
```text
function lookup(files, key, marked):     // f.budget starts at max(floor(f.size / 16384), 1)
    first = none
    n = 0
    for f in files:
        if f.first <= key and key <= f.last:
            n += 1
            if n == 1:
                first = f
            if n == 2:                   // the first search was in vain
                first.budget -= 1
                if first.budget == 0:
                    append(marked, first)        // merging it is cheaper than going on like this
            r = search_file(f, key)
            if r != none:
                return r
    return none
// simulated, data that is read a lot and never written again: 5.3x fewer searches
// membership filters remove most of these searches: then it only costs, so measure and drop it
```

## rocksdb-032 — Split a large merge into balanced parallel ranges using sampled key anchors

### Generic form
Before:
```text
function split_job(files, workers):      // boundaries: where files happen to begin
    cuts = []
    for i in 1..min(workers, len(files)):
        append(cuts, files[floor(i * len(files) / workers)].first)
    sort(cuts)
    return cuts
```
After:
```text
function split_job(files, workers):      // f.anchors: {key, size}, a hundred per file, from its index
    all = []
    total = 0
    for f in files:
        for a in f.anchors:
            append(all, a)
            total += a.size
    sort_by(all, "key")
    cuts = []
    sum = 0
    for a in all:
        if len(cuts) < workers - 1 and sum >= total * (len(cuts) + 1) / workers:
            if len(cuts) == 0 or a.key > cuts[len(cuts) - 1]:
                append(cuts, a.key)      // the worker before it stops short of this key
        sum += a.size
    return cuts
// simulated, 8 workers and files that overlap: the largest part 3.2x -> 1.0x of the average
// each part makes its own output files: no more parts than there is data for
```

## rocksdb-033 — Link a large pre-indexed batch in as its own immutable segment instead of re-inserting it

### Generic form
Before:
```text
function commit(db, batch):              // batch: sorted, with an index of its own
    for e in entries_of(batch):
        put(db.table, e.key, e.value)    // all other writers wait for a million inserts
```
After:
```text
function commit(db, batch):              // db.sealed: read-only tables, newest first
    if len(batch) < LARGE:
        for e in entries_of(batch):
            put(db.table, e.key, e.value)
        return
    push_front(db.sealed, db.table)      // older than the batch: it has to lie below it
    push_front(db.sealed, batch)         // as it is
    db.table = new_map()
function lookup(db, key):
    if has(db.table, key):
        return get(db.table, key)
    for t in db.sealed:
        if has(t, key):
            return get(t, key)
    return none
// one step instead of an insert per key; the merge happens in the background
// each sealed table makes reads slower until it is flushed: only for large batches
```

## rocksdb-034 — Separate large values from the sorted structure at write time

### Generic form
Before:
```text
function put_value(db, key, value):
    put(db.table, key, value)            // every later merge copies the value again
function get_value(db, key):
    return get(db.table, key)
```
After:
```text
function put_value(db, key, value):      // db.blob_end starts at 0
    if len(value) < LARGE:               // a few hundred bytes or more pay off
        put(db.table, key, {inline: value})
        return
    at = db.blob_end
    write_file(db.blobs, value)          // once, and before the table refers to it
    db.blob_end += len(value)
    put(db.table, key, {inline: none, at: at, size: len(value)})
function get_value(db, key):
    e = get(db.table, key)
    if e == none:
        return none
    if e.inline != none:
        return e.inline
    return read_file_at(db.blobs, e.at, e.size)
// simulated, values of 4 KB and 20 merges: 6x fewer bytes written
// a range scan reads once more for each value; the blob files need a clean-up of their own
```

## rocksdb-035 — Reserve the minimum while a background job waits, and re-pick when it runs

### Generic form
Before:
```text
function queue_merge(t, level):
    job = {level: level, files: pick_files(t, level)}
    for f in job.files:
        f.reserved = true                // for as long as the job waits
    append(t.jobs, job)
function run_next(t):
    job = pop_front(t.jobs)
    merge(t, job.files)
```
After:
```text
function queue_merge(t, level):
    append(t.jobs, {level: level})       // only that this level has a job
function run_next(t):
    job = pop_front(t.jobs)
    if job == none:
        return
    files = pick_files(t, job.level)     // by the state of now; leaves out reserved ones
    if len(files) == 0:
        return                           // somebody else has done it
    for f in files:
        f.reserved = true
    merge(t, files)                      // removes them from t
// simulated, six jobs in the queue all the time: 0 instead of up to 42 files are locked while jobs
// wait
```

## rocksdb-036 — Put a membership filter in front of every expensive lookup that usually misses

### Generic form
Before:
```text
function lookup(runs, key):                  // newest run first
    for r in runs:
        v = search(r, key)                   // binary search or a block read, usually in vain
        if v != none:
            return v
    return none
```
After:
```text
function bits_of(h):                         // 5 bits in one word of 64: one memory access
    m = 0
    for i in 0..5:
        m = m | bit((h >> (6 * i)) & 63)
    return m
function add_to_filter(filter, key):         // len(filter): 1 word per 6 to 7 keys, zeroed
    h = hash(key)
    w = word_index(h, len(filter))           // from other bits of the hash
    filter[w] = filter[w] | bits_of(h)
function lookup(runs, key):
    h = hash(key)
    m = bits_of(h)
    for r in runs:
        if (r.filter[word_index(h, len(r.filter))] & m) == m:        // no: surely not here
            v = search(r, key)
            if v != none:
                return v
    return none
// 18-20x for absent keys and 6 runs of 50,000 in memory; more when a miss costs a disk read
// keys that exist in the first run searched only pay for the filter
```

## rocksdb-037 — Skip filters, and filter checks, where they cannot pay off

### Generic form
Before:
```text
function lookup(runs, key):                  // every run has a filter
    for r in runs:
        if may_contain(r.filter, key):
            v = search(r, key)
            if v != none:
                return v
    return none
```
After:
```text
function lookup(runs, key):                  // the last, largest run is built without a filter
    for i in 0..len(runs):
        if i == len(runs) - 1 or may_contain(runs[i].filter, key):
            v = search(runs[i], key)
            if v != none:
                return v
    return none
// saves the filter that holds about 90% of all keys when each run is ten times the previous one
// time 1.04-1.08x for keys that exist; keys that do not exist now always search the last run
```

## rocksdb-038 — Confine all probes for a key to one cache line

### Generic form
Before:
```text
for i in 0..k:
    p = any position in the whole filter      // up to k cache misses
    if bit p is clear: return absent
return maybe
```
After:
```text
h = hash64(key)
block = high_half(h * block_count)            // one 512-bit cache line
r = wrapping32(low32(h) * ODD)
ok = true
for i in 0..k:
    p = r >> 23                               // 9 bits: position in the line
    ok = ok and bit p of block is set         // no early exit
    r = wrapping32(r * ODD)
return ok ? maybe : absent
// quicker for present keys; for absent keys an early-exit probe can win
```

## rocksdb-040 — Derive all probes from one good hash, and keep persisted hashes separate from in-memory ones

### Generic form
Before:
```text
for i in 0..k:
    p = hash(key, seed_i) reduced to the bit count     // k full hashes
    if bit p is clear: return absent
return maybe
```
After:
```text
h = hash64(key)                    // once
step = rotate(h, 32) | 1
for i in 0..k:
    p = high_half(h * bit_count)   // multiply instead of modulo
    if bit p is clear: return absent
    h = wrapping(h + step)
return maybe
```

## rocksdb-041 — Choose filter granularity: one filter per file, partitioned with a pinned top level when large

### Generic form
Before:
```text
function lookup(f, key):
    i = find_block(f.index, key)         // the index has to be in memory first
    if not maybe_in(f.block_filters[i], key):
        return none
    return search_block(read_block(f, i), key)
```
After:
```text
function lookup(f, key):                 // one filter for the whole file
    if not maybe_in(f.filter, key):
        return none                      // the index is not even looked at
    i = find_block(f.index, key)
    return search_block(read_block(f, i), key)
// counted, 1 of 10 lookups finds its key: 9.4x fewer searches in an index
// a filter of many MB is cut into parts by key range, with a small list of the parts in memory
```

## rocksdb-042 — Filter on key prefixes so range scans can skip too

### Generic form
Before:
```text
function scan(files, prefix):                // all keys that start with prefix
    out = []
    for f in files:
        i = first_at_least(f, prefix)        // a search in every file, mostly in vain
        while i < len(f.keys) and starts_with(f.keys[i], prefix):
            out.append(f.keys[i])
            i += 1
    return out
```
After:
```text
// f.filter: a Bloom filter over prefix_of(key), built with the file; 8 bits per key here
function scan(files, prefix):                // prefix has exactly the length that prefix_of() cuts
    out = []
    for f in files:
        if not may_contain(f.filter, prefix): continue   // "no" is always right
        i = first_at_least(f, prefix)
        while i < len(f.keys) and starts_with(f.keys[i], prefix):
            out.append(f.keys[i])
            i += 1
    return out
// 5.8-6.8x when one file of 50 holds the prefix, all in memory; far more when a search reads a disk
// no use for shorter prefixes, for ranges across prefixes, or when every file holds every prefix
```

## rocksdb-043 — Use near-optimal static filters (Ribbon) where filters live long, and Bloom where they are short-lived

### Generic form
Before:
```text
function make_filter(hashes):            // Bloom: about 1.44 x log2(1 / error) bits per key
    m = max(ceil(len(hashes) * 11.5), 64)
    bits = filled(m, 0)
    for h in hashes:
        for i in 0..8:
            bits[probe(h, i, m)] = 1     // 0.4% false positives
    return bits
function maybe_in(bits, h):
    for i in 0..8:
        if bits[probe(h, i, len(bits))] == 0:
            return false
    return true
```
After:
```text
function make_filter(hashes):            // none: try again with another seed for the hash
    m = floor(len(hashes) * 1.15) + 64   // slots; each one holds 8 bits in the end
    row = filled(m, 0)                   // 32 bits: which of the slots from here on belong
    val = filled(m, 0)
    for h in hashes:
        at = start_of(h, m - 31)         // in 0..m - 31
        c = coeff_of(h) | 1              // 32 random bits; the lowest one is set
        v = check_of(h)                  // 8 random bits
        while c != 0 and row[at] != 0:
            c = c ^ row[at]
            v = v ^ val[at]
            if c != 0:
                n = trailing_zeros(c)
                c = c >>> n
                at += n
        if c != 0:
            row[at] = c
            val[at] = v
        else if v != 0:
            return none                  // a contradiction
    slots = filled(m, 0)
    i = m - 1
    while i >= 0:
        slots[i] = val[i] ^ xor_of(slots, i, row[i] & ~1)
        i -= 1
    return slots
function xor_of(slots, at, c):
    x = 0
    while c != 0:
        n = trailing_zeros(c)
        x = x ^ slots[at + n]
        c = c & (c - 1)
    return x
function maybe_in(slots, h):
    return xor_of(slots, start_of(h, len(slots) - 31), coeff_of(h) | 1) == check_of(h)
// 9.3 bits per key instead of 11.5 for the same 0.4% false positives
// 3-12x slower to build and 2.1-2.5x slower to ask than Bloom: only for sets that live long
// more than about 10,000 keys: split them, or almost every seed ends in a contradiction
```

## rocksdb-044 — Treat filter readability across versions as a performance requirement

### Generic form
Before:
```text
function may_contain(file, key):
    f = file.filter
    if f.name != "bloom 7":              // a newer or older program has written another name
        return true                      // correct, and slow: every question reads the data
    return f.test(key)
```
After:
```text
READERS = {bloom6: read_bloom6, bloom7: read_bloom7}     // all formats that are still around
function may_contain(file, key, stats):
    r = READERS[file.filter.name]
    if r == none:
        stats.unusable_filters += 1      // raise an alarm: nothing else shows it
        return true
    return r(file.filter, key)
function test_old_files():               // for each version from which one can upgrade
    for version in OLD_VERSIONS:
        stats = {unusable_filters: 0}
        may_contain(open_sample(version), "missing key", stats)
        if stats.unusable_filters > 0:
            fail("filters of version " + version + " are not used")
// reported by RocksDB: 5,249 instead of 29,085 questions a second while the filters were ignored
```

## rocksdb-045 — Construct rarely used state on first use, not up front

### Generic form
Before:
```text
function read(key, sources):
    merge = {operands: new_list(), index: new_map()}         // built for every request
    for s in sources:
        e = lookup(s, key)
        if e != none and e.kind == "value":
            return combine(merge.operands, e.value)
        if e != none:
            append(merge.operands, e.value)
    return combine(merge.operands, none)
```
After:
```text
function read(key, sources):
    merge = none
    for s in sources:
        e = lookup(s, key)
        if e != none and e.kind == "value":
            if merge == none:
                return e.value               // the usual end: nothing was ever built
            return combine(merge.operands, e.value)
        if e != none:
            if merge == none:
                merge = {operands: new_list(), index: new_map()}
            append(merge.operands, e.value)
    if merge == none:
        return none
    return combine(merge.operands, none)
// 41-44x when 1 request in 100 needs the state; 0.8x when all do (extra box and test)
```

## rocksdb-046 — Defer loading data until it is used, and fetch only the part asked for

### Generic form
Before:
```text
function open_merge(files):
    heap = []
    for f in files:
        b = load_block(f, 0)                 // read and decoded, only to learn the first key
        heap_push(heap, {key: b[0].key, block: b, pos: 0})
    return heap
```
After:
```text
function open_merge(files):                  // f.first_key comes from the index
    heap = []
    for f in files:
        heap_push(heap, {key: f.first_key, file: f, block: none, pos: 0})
    return heap
function value_of(entry):                    // called only for the entry at the top
    if entry.block == none:
        entry.block = load_block(entry.file, 0)
    return entry.block[entry.pos].value
// 50x for the first 10 keys of 16 files with separate ranges, 4,096 entries per block
// nothing when every block is read in the end; the entry must keep its file open
```

## rocksdb-047 — Skip work whose result has no consumer

### Generic form
Before:
```text
function commit(db, group):
    all = merge_batches(group)           // for the log
    if db.has_log:
        db.log.write(all)
    for b in group:
        insert(db.table, b)
```
After:
```text
function commit(db, group):
    if db.has_log:
        db.log.write(merge_batches(group))       // built only if somebody reads it
    for b in group:
        insert(db.table, b)
function on_close(db):
    db.pool.remove_jobs_of(db)           // nobody wants their result; wait only for those that run
// counted for 1,000 groups without a log: 0 instead of 1,000 merged batches
```

## rocksdb-050 — Don't create empty or no-op artifacts

### Generic form
Before:
```text
function flush(db):
    seal_buffer(db)                      // a new log file and a new, empty table, each second
    write_table(db, db.sealed)
```
After:
```text
function flush(db):
    if db.buffer.count == 0:             // deletions count as content
        return
    seal_buffer(db)
    write_table(db, db.sealed)
// counted, a write in every tenth second: 202 instead of 2,000 files
// whoever waits for this flush has to be told all the same that it is done
```

## rocksdb-051 — Update long-lived derived state by diff, not by full rebuild

### Generic form
Before:
```text
function on_new_version(readers, files):
    readers.clear()
    for f in files: readers.set(f, open_reader(f))      // also those that did not change
```
After:
```text
function on_new_version(readers, files):
    keep = set_of(files)
    for f in keys_of(readers):
        if not keep.has(f): readers.delete(f)
    for f in files:
        if not readers.has(f): readers.set(f, open_reader(f))
// opening costs about 40 ns here: 2.0-2.1x for 16 files, 3.3x for 1,000 with 2 changed
// grows with the cost of opening; a file changed under the same name must get a new key
```

## rocksdb-053 — Recompute derived state once per batch of mutations

### Generic form
Before:
```text
function apply(s, changes):
    for (i, v) in changes:
        s.items[i] = v
        s.total = compute(s.items)           // 1,024 items
```
After:
```text
function apply(s, changes):
    for (i, v) in changes: s.items[i] = v
    s.total = compute(s.items)
// 38-73x with 64 changes per call; nothing to gain with one
// nobody may read s.total between the changes
```

## rocksdb-054 — Pack the fields the hot path reads together, and move the rest away

### Generic form
Before:
```text
struct State:
    mode; header; hold                # hot: hold
    name[64]; bits                    # hot: bits
    stats[32]; table; window          # hot: table, window
```
After:
```text
struct State, aligned to 64:
    hold; bits; table; window         # one cache line
    mode; header
    stats[32]; name[64]
```

## rocksdb-055 — Shrink hot objects: remove padding, drop derivable fields, share instead of copy

### Generic form
Before:
```text
struct Point:
    inv_mass_a, inv_mass_b       // equal for all points of a contact
    lever_a, lever_b             // lever_a unused if a is fixed
    impulse
struct Contact: points[4]
```
After:
```text
struct Point<kind>:
    if kind.a_moves: lever_a
    if kind.b_moves: lever_b
    impulse
struct Contact<kind>:
    inv_mass_a, inv_mass_b       // once
    point_count
    points[point_count]          // variable length, packed
```

## rocksdb-058 — Separate what you search from what you return (struct of arrays)

### Generic form
Before:
```text
entries = array of {key, payload}
for i in 0..n:
    if entries[i].key matches: use(entries[i].payload)   // payload bytes loaded too
```
After:
```text
keys = array of key;  payloads = separate region
for i in 0..n:
    if keys[i] matches: use(payloads[i])                 // only key bytes scanned
```

## rocksdb-059 — Prefix-compress sorted keys, with restart points only where you need to seek

### Generic form
Before:
```text
function lower_bound(keys, target):          // full keys
    lo = 0
    hi = len(keys)
    while lo < hi:
        mid = floor((lo + hi) / 2)
        if less(keys[mid], target):
            lo = mid + 1
        else:
            hi = mid
    return lo
```
After:
```text
function lower_bound(entries, target):       // {shared, rest} against the previous key; full key every K
    lo = 0
    hi = ceil(len(entries) / K)
    while lo < hi:                           // binary search over the full keys only
        mid = floor((lo + hi) / 2)
        if less(entries[mid * K].rest, target):
            lo = mid + 1
        else:
            hi = mid
    i = max(lo - 1, 0) * K
    key = []
    while i < len(entries):                  // then rebuild key after key
        truncate(key, entries[i].shared)
        extend(key, entries[i].rest)
        if not less(key, target):
            return i
        i += 1
    return i
// 5.8x smaller for 512 path-like keys with K = 16, so more keys fit in a cache or a disk block
// data already in cache got slower: 0.55x per seek, 0.12x for a full scan
```

## rocksdb-060 — Index with the shortest key that separates two blocks, and nothing more

### Generic form
Before:
```text
// one index entry per block: a copy of the first key of the next block, about 59 bytes
for i in 0..blocks - 1: index.append(block[i + 1].first_key)
```
After:
```text
function separator(last, first):             // last < first; result s with last < s <= first
    i = 0
    while i < len(last) and last[i] == first[i]: i += 1
    return first[0..i + 1]                   // up to and including the first difference
for i in 0..blocks - 1: index.append(separator(block[i].last_key, block[i + 1].first_key))
// 125 blocks with random keys: 520 bytes instead of 7,316, and searches 1.43x as fast
// keys with long common prefixes gain little; separators are not keys, so never return them to a caller
```

## rocksdb-061 — Don't store what the reader can predict

### Generic form
Before:
```text
function write_index(blocks):                // {offset, size}, stored one after the other
    out = []
    for b in blocks:
        append_varint(out, b.offset)         // equals the end of the block before
        append_varint(out, b.size)
    return out
```
After:
```text
function write_index(blocks):
    out = []
    for i in 0..len(blocks):
        if i % 16 == 0:                      // restart point: a reader can begin here
            append_varint(out, blocks[i].offset)
        append_varint(out, blocks[i].size)
    return out
function read_index(b, n):                   // blocks must follow each other without a gap
    out = []
    p = 0
    at = 0
    for i in 0..n:
        if i % 16 == 0:
            at, p = read_varint(b, p)        // returns the value and the next position
        size, p = read_varint(b, p)
        append(out, {offset: at, size: size})
        at += size
    return out
// counted for blocks of 4 KB: 7 -> 2.4 bytes per block
// looking up one entry decodes up to 16; a damaged entry spoils the rest of its group
```

## rocksdb-062 — Erase metadata no reader can tell apart, then exploit the constant

### Generic form
Before:
```text
function write_last_level(out, e):
    put(out, e.key + pack(e.sequence, e.type))   // 8 bytes that hardly compress
    put(out, e.value)
```
After:
```text
function write_last_level(out, e, oldest_snapshot):
    s = e.sequence
    if s <= oldest_snapshot and e.type == VALUE:
        s = 0                            // every reader sees it, there is nothing older below
    put(out, e.key + pack(s, e.type))
    put(out, e.value)
// measured with deflate, short values: the blocks are 47% smaller
// keep the largest original number in the file's header if somebody asks for it
```

## rocksdb-063 — Compress only where the gain beats the CPU, and learn when it doesn't

### Generic form
Before:
```text
function store_block(s, data):
    c = compress(data)                       // always, also for pictures and encrypted data
    append(s.out, {packed: true, data: c})
```
After:
```text
function store_block(s, data):               // s.poor and s.skip start at 0
    if s.skip > 0:
        s.skip -= 1
        append(s.out, {packed: false, data: data})
        return
    c = compress(data)
    if len(c) * 8 <= len(data) * 7:          // saves at least 1/8, or a reader pays for nothing
        s.poor = 0
        append(s.out, {packed: true, data: c})
        return
    s.poor = min(s.poor + 1, 5)
    if s.poor >= 3:
        s.skip = 1 << s.poor                 // 8, 16, then 32 blocks, and one new try
    append(s.out, {packed: false, data: data})
// counted, 600 blocks, 2/3 of them random bytes: 192 calls of compress instead of 600, 46% less stored
// a stream that turns compressible is noticed up to 32 blocks late
```

## rocksdb-064 — Treat the codec, its speed level and its API as tunable costs

### Generic form
Before:
```text
function pack_block(block):
    return compress(block, "deflate", 6)    // one codec for all, into a buffer that grows
```
After:
```text
function pack_block(block, s, scratch):    // s: {codec, level, share}, chosen for this table's use
    room = floor(length(block) * s.share)    // for example 0.9: a smaller gain is not worth it
    n = compress_into(scratch, room, block, s.codec, s.level)    // stops when the room is used up
    if n == none:
        return {codec: "none", data: block}
    return {codec: s.codec, data: copy_of(scratch[0..n])}    // the reader must see the codec
// timed, 64 KB of text: zstd 1 took 215 us, zstd 3 380, deflate 1 410, deflate 6 1,010, zstd 19 13,500
// at 33, 32, 35, 33 and 30% of the size
// so the choice of codec and level mattered most here; stopping early was not timed
```

## rocksdb-065 — Prime small-block compression with a dictionary sampled from the data

### Generic form
Before:
```text
function pack_file(blocks):
    out = []
    for b in blocks:                     // 1 KB each, and each starts without any history
        append(out, compress(b))
    return out
```
After:
```text
function pack_file(blocks):
    d = []
    for i in 0..len(blocks) step max(1, floor(len(blocks) / 16)):
        extend(d, blocks[i][0..1024])
    d = d[max(0, len(d) - 32768)..len(d)]        // as much as the compressor can look back
    out = {dictionary: d, blocks: []}            // the reader needs it: it is stored once in the file
    for b in blocks:
        append(out.blocks, compress_with(b, d))
    return out
// measured with zlib, 400 blocks of 1 KB of text from 300 words: 39% smaller, the dictionary
// included. With only a few blocks in a file the dictionary costs more than it saves
```

## rocksdb-066 — Write down the sizes a reader would otherwise have to guess

### Generic form
Before:
```text
function unpack(src):
    size = len(src) * 4                      // a guess
    loop:
        out = array(size)
        n = decompress_into(src, out)        // -1 if out is too small
        if n >= 0:
            return view(out, 0, n)
        size *= 2                            // and all the work again
```
After:
```text
function pack(data):
    out = []
    append_varint(out, len(data))            // the writer knows it
    append_bytes(out, compress(data))
    return out
function unpack(src, limit):
    size, p = read_varint(src, 0)
    if size > limit:
        return none                          // from outside: never allocate unchecked
    out = array(size)
    if decompress_into(src[p..len(src)], out) != size:
        return none                          // damaged
    return out
// one pass and one buffer instead of one more of both for each wrong guess
// costs 1 to 5 bytes per block; adding the size later changes the format
```

## rocksdb-067 — Partition large metadata behind a small top level

### Generic form
Before:
```text
function find(f, key):
    index = read_cached(f.index)         // several MB, all or nothing
    return read_cached(index[lower_bound(index, key)].block)
```
After:
```text
function find(f, key):                   // f.top: last key and place of each part; stays in memory
    i = lower_bound(f.top, key)          // the first entry with last >= key
    if i == len(f.top):
        return none                      // behind the last key of the file
    part = read_cached(f.top[i].place)   // 4 KB of the index
    return read_cached(part[lower_bound(part, key)].block)
// simulated, an index of 640 KB in a cache of 512 KB (with 1 MB the whole index stays in and
// wins, 0.8x): 115.5x fewer bytes read
// a cold lookup reads one block more: not for files with a small index
```

## rocksdb-068 — Add a tiny hash directory to sorted blocks for point lookups

### Generic form
Before:
```text
function find(block, key):           // keys sorted, no duplicates
    lo = 0; hi = len(block.keys)
    while lo < hi:
        mid = (lo + hi) >> 1
        if block.keys[mid] < key: lo = mid + 1
        else: hi = mid
    if lo < len(block.keys) and block.keys[lo] == key: return lo
    return -1
```
After:
```text
function build(keys, size):          // at most 253 keys; size is a power of two
    dir = array(size, 255)           // 255: empty
    for i in 0..len(keys):
        h = hash(keys[i]) & (size - 1)
        if dir[h] == 255: dir[h] = i
        else: dir[h] = 254           // 254: several keys, use binary search
    return dir
function find(block, key):
    i = block.dir[hash(key) & (len(block.dir) - 1)]
    if i == 255: return -1
    if i == 254: return binary_search(block, key)       // the version above
    if block.keys[i] == key: return i
    return -1
// 1.3-1.5x for hits, 2.4-3.3x for misses, about one byte per slot
// range scans still use the sorted keys
```

## rocksdb-069 — Store a per-block summary in the index so data can be read later, or never

### Generic form
Before:
```text
function first_at_or_after(files, key):      // files: sorted lists of blocks
    best = none
    for f in files:
        i = find_block(f.index, key)         // first block whose last key is >= key
        if i < len(f.index):
            b = load_block(f, i)             // one read per file, for a single result
            k = search(b, key)
            if best == none or k < best:
                best = k
    return best
```
After:
```text
function first_at_or_after(files, key):      // index entries hold the first key as well
    best = none
    late = []
    for f in files:
        i = find_block(f.index, key)
        if i < len(f.index):
            if f.index[i].first >= key:      // the block's first key is the answer of this file
                if best == none or f.index[i].first < best:
                    best = f.index[i].first
            else:
                append(late, {file: f, block: i})
    for x in late:                           // key lies inside these blocks: they must be read
        k = search(load_block(x.file, x.block), key)
        if best == none or k < best:
            best = k
    return best
// counted, up to 5 files of random keys: 430 block reads instead of 601; most for short ranges
// long keys make the index bigger: a shortened key below the first one is enough for the test
```

## rocksdb-071 — Encode a sorted key set as a succinct trie

### Generic form
Before:
```text
function find_key(index, key):           // sorted keys, 24 bytes each
    a, b = 0, length(index.keys)
    while a < b:
        m = (a + b) >> 1
        if index.keys[m] < key:
            a = m + 1
        else:
            b = m
    if a < length(index.keys) and index.keys[a] == key:
        return a
    return -1
```
After:
```text
function find_key(t, key):               // a tree of characters, written level by level:
    p = 0                                // t.label: the character of each branch, 0 ends a key
    for d in 0..=length(key):            // t.more: one bit, does the branch go on
        c = character(key, d)            // t.first: one bit, is it the first branch of its node
        while t.label[p] != c:           // 0 behind the end of the key
            p += 1
            if p == length(t.label) or bit(t.first, p):
                return -1
        if not bit(t.more, p):
            return t.value[p - ones_before(t.more, p)]
        p = place_of_one(t.first, ones_before(t.more, p) + 1)    // the node that it leads to
    return -1
// counted: 4 instead of 24 to 25 bytes for each key, with paths that share their beginnings
// timed: look-ups are 2 to 6x slower than the search in the sorted keys while both are in memory
// so only where the smaller index stays in memory and the other one would not; the tree cannot change
```

## rocksdb-072 — Use a separate, flat format for data that lives entirely in memory

### Generic form
Before:
```text
function get_record(table, key):         // made for disks: blocks, keys without their common part
    b = last_block_not_after(table.index, key)
    if b == none:
        return none
    previous = ""
    for e in entries_of(b):              // unpacks every key on the way
        k = previous[0..e.shared] + e.rest
        if k == key:
            return e.value
        previous = k
    return none
```
After:
```text
function get_record(table, key):         // table.data: whole records one after the other, in memory
    i = hash_of(key) & table.mask
    while table.slot[i] != 0:            // 32-bit place in the data, 0 is free; at most half are used
        r = record_at(table.data, table.slot[i])
        if r.key == key:
            return r.value               // points into the data, nothing is copied
        i = (i + 1) & table.mask
    return none
// timed: single reads 7x faster with 2,000 records, 16x with 300,000; reading all in order 4 to 5x
// counted: 55 to 61 instead of 35 bytes for each record, so only for tables that stay in memory
// ranges need sorted records or a second index
```

## rocksdb-073 — Keep the common small case on the stack or inline

### Generic form
Before:
```text
on each call:
    buffer = heap_allocate(n)
    use(buffer);  free(buffer)
```
After:
```text
on each call:
    local small[INLINE]
    buffer = small if n <= INLINE else heap_allocate(n)
    use(buffer)
    if buffer is not small: free(buffer)
```

## rocksdb-076 — Size arena blocks to the real workload: inline first block, capped blocks, per-core shards

### Generic form
Before:
```text
function make_arena():
    return {blocks: [allocate(1 << 20)], at: 0, end: 1 << 20}        // for 100 bytes, often
function take(a, n):
    if a.at + n > a.end:
        append(a.blocks, allocate(max(n, 1 << 20)))
        a.at = 0
        a.end = max(n, 1 << 20)
    p = {block: a.blocks[len(a.blocks) - 1], at: a.at}
    a.at += n
    return p
```
After:
```text
function make_arena():                       // the first 2 KB are part of the arena object
    return {blocks: [array(2048)], at: 0, end: 2048, next: 4096}
function take(a, n):                         // blocks never move
    if a.at + n > a.end:
        if n > floor(a.next / 4):            // big: a block of its own, before the current one
            last = pop(a.blocks)
            b = allocate(n)
            append(a.blocks, b)
            append(a.blocks, last)           // stays the one that small requests are cut from
            return {block: b, at: 0}
        append(a.blocks, allocate(a.next))
        a.at = 0
        a.end = a.next
        a.next = min(a.next * 2, 1 << 20)
    p = {block: a.blocks[len(a.blocks) - 1], at: a.at}
    a.at += n
    return p
// an arena that needs 100 bytes: 6-7 us -> 4 ns; for 20 KB: 11 us -> 0.3 us
// the arena object itself is 2 KB now: do not copy or move it
```

## rocksdb-078 — Hand out pinned views of cached data instead of copies

### Generic form
Before:
```text
for each unit in packet:
  buf = allocate(unit.size + padding)
  copy_block(buf, unit.data, unit.size)
  emit(buf)
```
After:
```text
for each unit in packet:
  if unit needs no rewriting:
    emit(reference(packet.buffer), offset = unit.offset, size = unit.size)
  else:
    buf = allocate(...); rewrite into buf; emit(buf)
```

## rocksdb-079 — Let many views share one owner, and move cleanups instead of objects

### Generic form
Before:
```text
function get_many(block, keys):
    out = []
    for k in keys:
        add_ref(block)                       // one atomic per result, one more on release
        append(out, {pos: find(block, k), owner: block})
    return out
```
After:
```text
function get_many(block, keys):
    add_ref(block)                           // one for all of them
    owner = {block: block, users: len(keys)} // plain counter while one thread holds the results
    out = []
    for k in keys:
        append(out, {pos: find(block, k), owner: owner})
    return out
function release(result):
    result.owner.users -= 1
    if result.owner.users == 0:
        drop_ref(result.owner.block)
// 3-3.6x for 32 results of one block, 1.9x for one; call it with at least one key
// one result that is kept keeps the whole block
```

## rocksdb-080 — Produce data directly in its final place, and work on encoded bytes in place

### Generic form
Before:
```text
function load_block(file, handle):
    raw = read(file, handle.offset, handle.size)     // staging buffer
    if handle.compressed:
        return decompress(raw)
    return copy(raw)                         // the transform is the identity: a wasted copy
```
After:
```text
function load_block(file, handle):
    if not handle.compressed:
        block = buffer(handle.size)          // the buffer that the cache will own
        read_into(file, handle.offset, block)
        return block
    raw = read(file, handle.offset, handle.size)
    return decompress(raw)                   // straight into a buffer of the final size
// 1.5x for blocks of 4 KB and 64 KB that are already in memory
```

## rocksdb-081 — Embed owned helpers by value and borrow shared ones by plain pointer

### Generic form
Before:
```text
function new_txn(options):
    return {batch: allocate(new_batch()), options: add_ref(options)}
    // two heap blocks, and an atomic count on something that outlives every transaction
```
After:
```text
function new_txn(options):
    return {batch: new_batch(), options: options}
    // the batch is a member by value; options is a plain pointer
// 2x for create, use and free; walking 200,000 of them 4x (native build 1.4x)
// options must outlive the transaction, and a large member makes the parent costly to move
```

## rocksdb-082 — Remove hidden copies: move, borrow, and point to static data

### Generic form
Before:
```text
function status_text(code):
    return copy_of(TEXTS[code])          // a new string for each call
TEXTS = ["ok", "not found", "the value is too large"]
function total(list):
    own = copy_of(list)                  // passed by value
    return sum(own)
function next_event(q):
    e = copy_of(q.list[q.at])            // 128 bytes, two fields are used
    q.at += 1
    return e.time + e.kind
```
After:
```text
TEXTS = ["ok", "not found", "the value is too large"]
function status_text(code):
    return TEXTS[code]                   // points to fixed text
function total(list):                    // borrowed: only read, only during the call
    return sum(list)
function next_event(q):
    e = q.list[q.at]                     // look at it in its place, then pass over it
    q.at += 1
    return e.time + e.kind
// timed: fixed text 21 to 32x faster; a list 13 to 17x with 4 numbers, 4 to 7x with 100, 2.4 to 39x with
// 10,000; records of 128 bytes 2.0 to 2.8x. The place must not be filled again while it is in use
```

## rocksdb-084 — Request exactly what the allocator will hand you

### Generic form
Before:
```text
function push(v, x):
    if v.count == v.capacity:
        n = floor(v.capacity * 3 / 2) + 1    // 37 elements of 8 bytes: gets 320, uses 296
        v.data = resize(v.data, n * 8)
        v.capacity = n
    v.data[v.count] = x
    v.count += 1
```
After:
```text
function push(v, x):
    if v.count == v.capacity:
        size = good_size((floor(v.capacity * 3 / 2) + 1) * 8)        // rounded up to its class
        v.data = resize(v.data, size)
        v.capacity = floor(size / 8)         // use what we get anyway
    v.data[v.count] = x
    v.count += 1
// simulated for 10,000 elements: 17 resizes instead of 22, and no space that nobody uses
// good_size must ask the allocator in use; a wrong table writes past the end
```

## rocksdb-086 — Reserve address space up front and let the OS commit pages lazily

### Generic form
Before:
```text
base = map_memory(MAX_SIZE, READ_WRITE)   // whole range is charged
function allocate(size):
  at = top.fetch_add(size)
  return base + at
```
After:
```text
base = map_memory(MAX_SIZE, NO_ACCESS)    // address space only
CHUNK = 64 MiB
function allocate(size):
  at = top.fetch_add(size, relaxed)
  if at + size > MAX_SIZE: fail("arena is full")
  if at + size > committed.load(acquire):
    lock(mutex)
    if at + size > committed:              // recheck
      end = align_up(at + size, CHUNK)     // MAX_SIZE is a multiple
      make_writable(base + committed, end - committed)
      committed.store(end, release)
    unlock(mutex)
  return base + at
```

## rocksdb-087 — Don't free memory the OS is about to reclaim

### Generic form
Before:
```text
main():
  context = build_everything()
  write_output(context)
  destroy(context)                     // walks millions of objects
  return 0
```
After:
```text
main():
  context = build_everything()
  write_output(context)
  remove_temporary_files()
  flush(stdout); flush(stderr)
  exit_immediately(0)                  // no destructors, no free
```

## rocksdb-088 — Compute derived values when their inputs change, not on every read

### Generic form
Before:
```text
on write(v):
    input = v
on read(i):
    rebuild(table, input)          // O(n) on every read
    return table[i]
```
After:
```text
on write(v):
    input = v
    rebuild(table, input)          // pay at change time
on read(i):
    return table[i]                // plain load
// wins only when reads far outnumber writes
```

## rocksdb-089 — Build expensive derived structures once per immutable object

### Generic form
Before:
```text
function covering(ranges, key):              // newest deletion that covers the key, 0 if none
    parts = split_at_all_ends(ranges)        // sort, then non-overlapping parts: again for each read
    p = last_part_starting_at_or_before(parts, key)
    if p == null or key >= p.end: return 0
    return p.newest
```
After:
```text
function seal(table):                        // once, when the table becomes immutable
    table.parts = split_at_all_ends(table.ranges)
function covering(table, key):
    p = last_part_starting_at_or_before(table.parts, key)
    if p == null or key >= p.end: return 0
    return p.newest
// 200 reads: 71x for 4 ranges, 186x for 1,000
// for 4 ranges a plain scan is faster still (88-119x), for 1,000 it is 3-4x slower than the parts
// a table that still changes must rebuild the parts, so do this for sealed tables only
```

## rocksdb-090 — Cache the ready-to-use form, not just the raw bytes

### Generic form
Before:
```text
function find(block_id, key):
    raw = cache.get(block_id)                // the bytes of the block
    if raw == null:
        raw = load(block_id)
        cache.set(block_id, raw)
    return search(parse(raw), key)           // parsed again on each hit
```
After:
```text
function find(block_id, key):
    e = cache.get(block_id)
    if e == null:
        e = parse(load(block_id))            // holds its own data, no pointers to other entries
        cache.set(block_id, e)
        cache.charge(size_in_memory(e))      // larger than the raw bytes
    return search(e, key)
// 42x for one search per hit in blocks of 64 entries, where parsing allocates each key
// searching the raw bytes from the start without parsing already gives 28x, with no extra memory
```

## rocksdb-093 — Replace the LRU list with CLOCK and pack each slot's state into one atomic word

### Generic form
Before:
```text
on hit(e):
    unlink(e); push_front(list, e)       // four pointer writes per hit
on evict():
    return pop_back(list)
```
After:
```text
on hit(e):
    e.referenced = 1                     // no list, no lock
on evict():
    while slot[hand].referenced:
        slot[hand].referenced = 0
        hand = (hand + 1) mod capacity
    victim = slot[hand]; hand = (hand + 1) mod capacity
    return victim
```

## rocksdb-094 — Use a preallocated open-addressing table with bounded probing

### Generic form
Before:
```text
function insert(key, value):                 // key is new
    node = allocate({key: key, value: value, next: heads[hash(key) & MASK]})
    heads[hash(key) & MASK] = node
function find(key):
    n = heads[hash(key) & MASK]
    while n != null:
        if n.key == key: return n.value
        n = n.next
    return null
```
After:
```text
// slots: MASK + 1 entries, a power of two, at least a quarter always empty; an empty one is null
function next_slot(i, tried, h):
    if tried <= 3: return (i + 1) & MASK     // neighbours share a cache line
    return (i + (((h >> 8) | 1) * STRIDE)) & MASK   // STRIDE odd, near 0.618 * table size: leave the crowd
function insert(key, value):
    i = hash(key) & MASK
    t = 0
    while slots[i] != null: t += 1; i = next_slot(i, t, hash(key))
    slots[i] = {key: key, value: value}      // stored in the array itself
function find(key):
    i = hash(key) & MASK
    t = 0
    while slots[i] != null:
        if slots[i].key == key: return slots[i].value
        t += 1
        i = next_slot(i, t, hash(key))
    return null
// building 14x for 1,000 and 4x for 300,000 entries; lookups only 0.6-0.87x of short chains at load 0.5
// deleting needs a marker, not null, or later entries get lost
```

## rocksdb-095 — Make the cache scan-resistant and give metadata priority

### Generic form
Before:
```text
function get(c, key):                        // one list in recency order, 256 entries
    e = c.lookup(key)
    if e is present: c.lru.move_to_front(e)
    else:
        if c.count == 256: c.evict(c.lru.back())
        e = c.insert(key, fetch(key))
        c.lru.push_front(e)
    return e.value
```
After:
```text
function get(c, key):                        // protected holds at most 200, both lists 256 together
    e = c.lookup(key)
    if e is present:
        c.protected.move_to_front(e)         // promoted at the second use, from either list
        if len(c.protected) > 200: c.probation.push_front(c.protected.pop_back())
    else:
        if c.count == 256: c.evict(c.probation.back())
        e = c.insert(key, fetch(key))
        c.probation.push_front(e)
    return e.value
// 180 hot keys with a scan of 400 other keys after every 800 reads: misses 11,549 -> 8,194, 1.4x
// a tie (0.97x) without scans; hot data that does not fit in the protected part loses its protection
```

## rocksdb-096 — Admit to expensive tiers only on the second touch

### Generic form
Before:
```text
function read(key):
    if tier.has(key): return unpack(tier.get(key))
    v = load(key)
    tier.set(key, pack(v))                   // expensive, and most keys are never seen again
    return v
```
After:
```text
function read(key):
    if tier.has(key): return unpack(tier.get(key))
    v = load(key)
    if seen.has(key): tier.set(key, pack(v)) // second time: worth it
    else: seen.set(key, true)                // a bounded set of keys only
    return v
// 6.5x when 80% of the reads are one-time keys and pack costs 6 times a load, 1.1x when pack is cheap
// 0.9x when all keys come back: each pays one more miss
```

## rocksdb-097 — Keep bulk and background reads out of the shared cache

### Generic form
Before:
```text
function read(block, purpose):
    if cache.has(block): return cache.get(block)
    data = load(block)
    cache.set(block, data)                   // a bulk pass pushes out what foreground readers need
    return data
```
After:
```text
function read(block, purpose):
    if cache.has(block): return cache.get(block)
    data = load(block)
    if purpose != "bulk": cache.set(block, data)
    return data
// 2.0x with 25% bulk reads next to 60 hot blocks in a cache of 64
// 0.55x when foreground readers ask for the bulk data right afterwards: let such data in
```

## rocksdb-098 — Warm the cache with data you just wrote

### Generic form
Before:
```text
function flush(store, records):
    for block in cut_into_blocks(records):
        write_block(store.file, block)   // and the first reader fetches it from there again
```
After:
```text
function flush(store, records):
    for block in cut_into_blocks(records):
        id = write_block(store.file, block)
        insert(store.cache, id, block, LOW)    // must not push out what is known to be used
// simulated, 3,000 reads that prefer new blocks: 997 instead of 1090 from the disk
// not for blocks that a rewrite of old data produces, nor for bulk loads: they push out what is in
// use
```

## rocksdb-099 — Put metadata and write buffers under the same memory budget as cached data

### Generic form
Before:
```text
function open_store(size):
    return {blocks: new_cache(size), indexes: {}, write_buffers: []}    // two of them unlimited
function add_index(s, file, index):
    s.indexes[file] = index
```
After:
```text
function open_store(shared):             // shared: one cache for all stores of the process
    return {cache: shared, write_buffers: []}
function add_index(s, file, index):
    insert(s.cache, file, index, size_of(index), HIGH)
function grow_write_buffer(s, b, n):
    if not reserve(s.cache, n):          // an entry without data: pushes out blocks instead
        flush_oldest_buffer(s)           // the reservation of that buffer is given back
        reserve_always(s.cache, n)
    b.size += n
// simulated: never more than 105 of 100 units in use, where the indexes alone would have grown to
// 2,832
// an index that is evicted costs a read before each block: give it a high priority or pin it
```

## rocksdb-101 — Pin what is expensive to rebuild instead of letting it compete

### Generic form
Before:
```text
function insert(c, key, value):
    add_entry(c, key, value)
    while c.size > c.limit:
        delete_entry(c, c.tail)          // perhaps the dictionary that all the blocks need
```
After:
```text
function insert(c, key, value, owner):
    if value.needed_by_all and value.size <= owner.pin_left:
        owner.pinned[key] = value        // lives as long as the owner, outside of the order
        owner.pin_left -= value.size
        return
    add_entry(c, key, value)
    while c.size > c.limit:
        delete_entry(c, c.tail)
// simulated, with a scan now and then: 3 instead of 1,186 times that something needed by all blocks
// of a file is built again
// pinned memory is lost for the rest: give it a budget, and let go of it with its file
```

## rocksdb-102 — Keep only evictable entries on the eviction list, and work outside the lock

### Generic form
Before:
```text
function evict_one():
    for i in 0..len(lru):                    // oldest first; holds entries in use as well
        if lru[i].users == 0:
            e = lru[i]
            lru.splice(i, 1)
            return e
    return null
function acquire_entry(e): e.users += 1
function release_entry(e): e.users -= 1
```
After:
```text
function acquire_entry(e):
    if e.users == 0: unlink(lru, e)          // in use: not on the list
    e.users += 1
function release_entry(e):
    e.users -= 1
    if e.users == 0: lru.append(e)           // newest end
function evict_one():
    if len(lru) == 0: return null            // everything is in use: grow, fail or wait
    return lru.pop_front()
// 21-33x per eviction when 99% are in use, nothing to gain up to 50%
// the order now is the order of release. An entry removed while in use is freed by its last user
```

## rocksdb-104 — Skip the cache layer for objects that are always resident

### Generic form
Before:
```text
function read_from(file, key):
    r = table_cache_get(file.number)         // hash, lock, reference count
    v = r.get(key)
    table_cache_release(r)
    return v
```
After:
```text
function open_db(files, keep_all_open):
    for f in files:
        f.reader = none
        if keep_all_open:
            f.reader = open_reader(f.number) // stays open as long as the file object lives
function read_from(file, key):
    if file.reader != none:
        return file.reader.get(key)
    r = table_cache_get(file.number)
    v = r.get(key)
    table_cache_release(r)
    return v
// 26-29x for reaching the reader (20 ns -> 0.7 ns, one thread), more when threads share the lock
// descriptors and memory now grow with the number of files
```

## rocksdb-105 — Remember misses and recent results, not only hits

### Generic form
Before:
```text
for each packet:
    value = find_option(ctx, "metadata")   # walks every option table, finds nothing
    if value: apply(value)
```
After:
```text
for each packet:
    if not ctx.option_absent:
        result = find_option(ctx, "metadata")
        if result.found: apply(result.value)
        ctx.option_absent = (result is NOT_FOUND)
```

## rocksdb-106 — Load each missing entry once, even under concurrent misses

### Generic form
Before:
```text
function get_block(cache, key):
    v = cache_get(cache, key)
    if v == none:
        v = load(key)                        // 8 threads miss together: 8 loads
        cache_put(cache, key, v)
    return v
```
After:
```text
function get_block(cache, key):              // cache.loading: some 16-256 mutexes
    v = cache_get(cache, key)
    if v != none:
        return v                             // a hit takes no extra lock
    m = cache.loading[hash(key) & (len(cache.loading) - 1)]
    lock(m)
    v = cache_get(cache, key)                // somebody may have loaded it while we waited
    if v == none:
        v = load(key)                        // on an exception, unlock before passing it on
        cache_put(cache, key, v)
    unlock(m)
    return v
// 8 threads, 20 keys: 20 loads instead of 150
// the elapsed time stayed the same (0.99x), as each thread had a core and only waited
// the gain is the load itself: less disk, network and processor time for others
```

## rocksdb-107 — Cache final results, and normalize keys so equivalent requests share an entry

### Generic form
Before:
```text
key = (flags, items)              // items in arrival order
s = cache.get_or_build(key)
```
After:
```text
if not any_item_reads_flags(items):
  flags = 0                       // cannot matter, so drop it
if order_is_irrelevant:
  sort(items)
key = (flags, items)
s = cache.get_or_build(key)
```

## rocksdb-108 — Add a compressed in-memory tier between RAM and storage

### Generic form
Before:
```text
function get_block(c, id):
    b = c.plain[id]
    if b == none:
        b = unpack(disk_read(id))        // the packed form is thrown away
        put(c.plain, id, b)
    return b
```
After:
```text
function get_block(c, id):
    b = c.plain[id]
    if b == none:
        p = c.packed[id]                 // the bytes exactly as they are on the disk
        if p == none:
            p = disk_read(id)
            put(c.packed, id, p)         // each of the two has its own limit in bytes
        b = unpack(p)
        put(c.plain, id, b)
    return b
// timed, blocks of 16 KB that pack 6.5 times smaller, 16 us to unpack; simulated with these numbers
// and 100 us per disk read:
// half of the same memory for packed blocks 25 instead of 50 us per lookup, 16 instead of 43% from
// the disk
// no gain if the plain blocks fit into the memory, or if the data hardly shrinks
```

## rocksdb-109 — Erase entries whose backing object is gone

### Generic form
Before:
```text
function delete_file(store, file):
    remove_from_disk(file)               // its blocks stay in the cache until they are the oldest
```
After:
```text
function delete_file(store, file):       // no reader has the file open any more
    blocks = file.block_ids              // known from its index, so no search in the cache
    remove_from_disk(file)
    in_background(erase_blocks, store.cache, blocks)
function erase_blocks(cache, blocks):
    for id in blocks:                    // ids must never be given to another file later
        erase_if_unused(cache, id)       // one that is in use goes with its last reference
// simulated, files replaced often: 282 instead of 362 misses per 1,000 with the same cache
// with an LRU order old blocks leave soon by themselves; it matters more for orders that protect
// blocks which were used often
```

## rocksdb-110 — Use fixed-size keys that are themselves well-mixed hashes

### Generic form
Before:
```text
function cache_key(file, block):
    return hex(file.db) + "-" + pad(file.number) + "-" + str(block)      // 30 to 40 bytes
function find(file, block):
    k = cache_key(file, block)
    for e in buckets[hash(k) & MASK]:
        if e.key == k: return e.value
    return null
```
After:
```text
// file.id: unique for (db, number), made once per file; mix is a bijection on a word
function find(file, block):
    hi = mix(file.id xor (block * ODD))      // bijective as a pair: no two inputs give the same key
    lo = block xor mix(hi)
    for e in buckets[hi & MASK]:             // the key is its own hash
        if e.hi == hi and e.lo == lo: return e.value
    return null
// 18x when the text key is formatted for each lookup, 3.2x when it is ready (20,000 entries)
// the pair can be turned back into (file.id, block); a lossy hash instead could return a wrong block
```

## rocksdb-111 — Let the compiler see the concrete type: devirtualize and monomorphize hot calls

### Generic form
Before:
```text
interface BufferPool: take(); give(b)
pool: BufferPool                       # always RingPool
b = pool.take()                        # indirect call
```
After:
```text
pool: RingPool
b = pool.take()                        # direct, can be inlined
```

## rocksdb-116 — Decode once; compare in encoded form without materializing objects

### Generic form
Before:
```text
function lower_bound(records, target):       // encoded: 4 bytes id, big-endian, then the name
    lo, hi = 0, len(records)
    while lo < hi:
        m = (lo + hi) / 2
        if less(decode(records[m]), decode(target)): lo = m + 1      // builds objects per probe
        else: hi = m
    return lo
```
After:
```text
function lower_bound(records, target):
    id = read_be32(target)                   // parsed once
    name = target[4..]
    lo, hi = 0, len(records)
    while lo < hi:
        m = (lo + hi) / 2
        c = read_be32(records[m])            // read in place, no allocation
        if c < id or (c == id and compare_bytes(records[m], 4, name) < 0): lo = m + 1
        else: hi = m
    return lo
// 63-64x for 4,096 records whose names were copied into new strings by decode()
```

## rocksdb-117 — One lookup, no hidden copies: container and parameter hygiene

### Generic form
Before:
```text
function price(map, k):
    if map.has(k): return map.get(k)         // hashes and compares the key twice
    return 0
function squares(n):
    out = []
    for i in 0..n: out.append(i * i)         // grows, and copies itself, several times
    return out
```
After:
```text
function price(map, k):
    v = map.get(k)
    return if v == null then 0 else v
function squares(n):
    out = new_list_with_room_for(n)
    for i in 0..n: out.append(i * i)
    return out
// one lookup for two: 1.9x
// room reserved for 1,000 numbers: 1.1-1.2x
```

## rocksdb-118 — Remove unpredictable branches and needless control dependencies

### Generic form
Before:
```text
function f(xs, hist):                // bit 8 says whether to count the byte
    for x in xs:
        if (x & 0x100) != 0: hist[x & 0xFF] += 1
```
After:
```text
function f(xs, hist):
    for x in xs:
        hist[x & 0xFF] += (x >> 8) & 1         // always load, add 0 or 1, store
// 2-8x when the condition is unpredictable
// slower (0.5-0.7x) when it is almost always false; the store must be harmless
```

## rocksdb-120 — Use hardware checksum instructions, dispatched once, with independent streams

### Generic form
Before:
```text
for each byte b: crc = table[(crc xor b) & 0xFF] xor (crc >> 8)
```
After:
```text
# at startup: use this only if the CPU has the CRC instruction
while remaining >= 3 * S:                    # S = segment size
    a = crc; b = 0; c = 0
    for i in 0..S step 8:
        a = crc_instr(a, word(p + i))
        b = crc_instr(b, word(p + S + i))
        c = crc_instr(c, word(p + 2 * S + i))
    crc = shift_crc(a, 2 * S) xor shift_crc(b, S) xor c
    p += 3 * S; remaining -= 3 * S
finish the rest with one stream
```

## rocksdb-121 — Pick the fastest hash that meets the need; keep in-memory and persisted hashes separate

### Generic form
Before:
```text
function hash(data):                         // FNV-1a, 64-bit, one byte per step
    h = 0xcbf29ce484222325
    for b in data: h = ((h ^ b) * 0x100000001b3) mod 2^64
    return h
```
After:
```text
// mix(a, b): 64 x 64 -> 128-bit product, high half xor low half; K1..K3: odd random constants
function hash(data):                         // len(data) >= 16; shorter input is padded and mixed once
    h = len(data); i = 0
    while i + 16 <= len(data):
        h = mix(read64(data, i) ^ K1, read64(data, i + 8) ^ h)
        i += 16
    n = len(data)
    return mix(h ^ read64(data, n - 16) ^ K2, read64(data, n - 8) ^ K3)   // overlapping tail
// with two such lanes over FNV-1a: 3.8-4.5x at 32 bytes, 13-19x at 256, 18-21x at 4 KB; 0.7-0.9x at 8 bytes
// differs: other hash values, so change it only where no stored data depends on them; not collision-proof
```

## rocksdb-122 — Never compute a checksum twice: combine, hand off, or skip

### Generic form
Before:
```text
function file_checksum(blocks):
    c = 0
    for b in blocks: c = extend_crc(c, b.data)        // every byte is read a second time
    return c
```
After:
```text
function file_checksum(blocks):              // b.crc was computed when the block was written
    c = 0
    for b in blocks:
        c = shift_crc(c, len(b.data)) ^ b.crc         // a fixed operator per block length
    return c
// 370-390x for parts of 32,768 bytes, against reading the data again with the CPU's CRC instruction
// 0.25x for parts of 64 bytes: reading them again is cheaper than combining
```

## rocksdb-123 — Remove hidden atomic operations: borrow instead of sharing ownership, use the weakest memory order

### Generic form
Before:
```text
start(ref token):                      # borrowed parameter
    task.token = copy(token)           # count up
# the caller drops its own token later: count down
```
After:
```text
start(token by value):
    task.token = move(token)           # count unchanged
# the caller writes start(move(token)) for its last use
```

## rocksdb-124 — Fuse chatty per-step interface calls into one

### Generic form
Before:
```text
function total(it):
    s = 0
    while it.valid():                        // three calls through an interface per element
        s += it.key()
        it.advance()
    return s
```
After:
```text
function total(it):
    s = 0
    k = it.next()                            // one call: moves on and returns the key, or nothing
    while k != null:
        s += k
        k = it.next()
    return s
// 2.2-2.6x when the work per element is one addition
// the gain shrinks as the work per element grows
```

## rocksdb-125 — Skip resetting state that was never touched

### Generic form
Before:
```text
on reset():
    for i in 0..n: slot[i] = 0           // cost follows capacity
on first_write(i):
    slot[i] = v
```
After:
```text
on reset():
    for i in touched: slot[i] = 0        // cost follows use
    touched.count = 0
on first_write(i):
    slot[i] = v; touched.append(i)
// a plain clear is faster when a large share of slots is used
```

## rocksdb-126 — Use the primitive that does the least work

### Generic form
Before:
```text
function copy_name(dst, src, n):             // tests each byte for the terminator, pads with zeros
    i = 0
    while i < n and src[i] != 0:
        dst[i] = src[i]
        i += 1
    while i < n:
        dst[i] = 0
        i += 1
```
After:
```text
function copy_name(dst, src, n):             // the caller knows that n bytes are valid
    copy_block(dst, src, n)
// 1-1.2x for 8 bytes, 2.8-3.4x for 64, 23-37x for 1 KB
// only with a known length: a terminator inside the first n bytes is copied like any other byte
```

## rocksdb-127 — Make thread-local access a plain load

### Generic form
Before:
```text
# general model, or a key-value API
state = tls_get_address(module, offset)      # function call
state = get_thread_specific(key)             # function call
```
After:
```text
# build option:  tls-model = initial-exec
state = load(thread_register + CONST_OFFSET)
# where a slot is documented or reserved:
state = load(thread_register + slot * WORD)
if state == NULL: state = slow_init()        # outlined
```

## rocksdb-130 — Test many candidates per instruction instead of branching per candidate

### Generic form
Before:
```text
function may_contain(line, h):               // line: 16 words of 32 bits; M: 8 odd constants
    for m in M:
        v = (h * m) mod 2^32
        if ((line[v >> 28] >> ((v >> 23) & 31)) & 1) == 0: return false
    return true
```
After:
```text
function may_contain(line, h):
    v = (8 lanes of h) * M                   // low 32 bits of each product
    words = pick lanes of line by v >> 28    // two 8-lane permutes and a blend, no memory gather
    bits = 1 << ((v >> 23) & 31)             // per lane
    return (words and bits) == bits in every lane
// all probes hit: 3.2-7.3x; absent keys with 90% of the bits set: 2.1-5x
// absent keys with half of the bits set: 0.83x with 256-bit registers, 2x with 512-bit ones
// so a sparse filter that mostly answers "no" at the first probe can prefer the loop
```

## rocksdb-131 — Work a machine word at a time (SWAR, popcount, parity)

### Generic form
Before:
```text
count = 0
for i in 0..n:
    if in[i] >= 0x80: count += 1
```
After:
```text
count = 0; i = 0
while i + 8 <= n:
    w = load_word64(in, i)
    ones = (w >> 7) & 0x0101010101010101
    count += (ones * 0x0101010101010101 mod 2^64) >> 56
    i += 8
while i < n:
    count += in[i] >> 7
    i += 1
```

## rocksdb-132 — Batch independent lookups and group them by locality

### Generic form
Before:
```text
function get_many(blocks, keys):
    out = []
    for k in keys:
        b = open_block(blocks, k)            // checked and prepared again for every key
        out.append(b.get(k))
    return out
```
After:
```text
function get_many(blocks, keys):
    order = []
    for i in 0..len(keys): order.append([keys[i], i])
    order = sort(order)
    out = array(len(keys), null)
    current, b = -1, null
    for (k, i) in order:
        n = block_number(blocks, k)
        if n != current: b, current = open_block(blocks, k), n
        out[i] = b.get(k)                    // back in the order of the request
    return out
// 1.2x for 2,048 keys in 64 blocks, when opening a block costs about 64 loads; dearer blocks gain more
// 0.8x for 4,096 blocks: hardly two keys share one, and the sort is lost work
```

## rocksdb-133 — Software-pipeline batched probes: prefetch all, then probe

### Generic form
Before:
```text
for key in queries:
    sum += table.probe(key)                 // misses served one after another
```
After:
```text
for batch in queries, 16 at a time:
    for key in batch: prefetch(table.slot_address(key))
    for key in batch: sum += table.probe(key)
```

## rocksdb-134 — Prefetch addresses you know before you need them

### Generic form
Before:
```text
function f(T, keys, state):
    for key in keys:
        state = long_work(state, key)          // does not need T
        state = state xor T[slot(T, key)]      // the miss starts only here
    return state
```
After:
```text
function f(T, keys, state):
    for key in keys:
        i = slot(T, key)             // depends on the key alone
        prefetch(address_of(T, i))   // the miss now overlaps the work
        state = long_work(state, key)
        state = state xor T[i]
    return state
// 128 MB table, 43 ns of work: 1.6-1.8x in one build, only 1.04x in another
// nothing in cache; out-of-order CPUs already overlap short work, so measure
```

## rocksdb-135 — Bound each lookup to one cache line

### Generic form
Before:
```text
function insert(hash):
    a = hash mod TOTAL_BITS
    b = rehash(hash) mod TOTAL_BITS
    present = bits[a] and bits[b]      # two unrelated cache lines
    bits[a] = 1; bits[b] = 1
    return present
```
After:
```text
# bits is aligned to 64 bytes
function insert(hash):
    h = finalMix(hash)
    line = bits + LINE_BITS * ((h >> 16) mod LINE_COUNT)
    a = h mod LINE_BITS
    b = (h >> 8) mod LINE_BITS
    present = line[a] and line[b]      # one cache line
    line[a] = 1; line[b] = 1
    return present
# false positives differ; an inserted hash is always found in both
```

## rocksdb-137 — Raise TLB reach with huge pages for large random-access structures

### Generic form
Before:
```text
table = map_anonymous(bytes, PREPOPULATE)
// one thread zeroes everything here while the others wait
parallel for key in keys: insert(table, key)
```
After:
```text
table = map_anonymous(bytes)           // lazily backed
advise_huge_pages(table, bytes)        // a hint; may be ignored
parallel for key in keys: insert(table, key)   // faults are spread
```

## rocksdb-138 — Submit every independent read before waiting on any of them

### Generic form
Before:
```text
for term in terms
    info = await read_term_info(term)
    await read_postings(info.postings_range)
    await read_positions(info.positions_range)
```
After:
```text
infos = await_all(terms.map(read_term_info))        // round one
requests = []
for info in infos
    append(requests, read_postings(info.postings_range))
    append(requests, read_positions(info.positions_range))
await_all(requests)                                 // round two
```

## rocksdb-139 — Suspend instead of block: keep many I/Os in flight per thread behind a synchronous-looking API

### Generic form
Before:
```text
function lookup_all(file, keys, use):
    for k in keys:
        block = file.read(block_of(k))   // the thread sleeps for each block
        use(k, search(block, k))
```
After:
```text
function lookup_all(file, keys, use):    // up to 32 look-ups under way
    next = 0
    open = 0
    while next < length(keys) or open > 0:
        while next < length(keys) and open < 32:
            k = keys[next]
            next += 1
            if file.is_cached(block_of(k)):
                use(k, search(file.cached(block_of(k)), k))  // no need to suspend
            else:
                file.start_read(block_of(k), k)
                open += 1
        if open > 0:
            c = file.wait_for_one()      // the look-up goes on where it stopped
            use(c.key, search(c.block, c.key))
            open -= 1
// timed for 2,048 scattered reads of 16 KB from the disk: 0.89 to 13x of one at a time
// (no gain in runs with a busy disk); results come in another order
```

## rocksdb-140 — Sort pending reads by offset and merge neighbours into fewer, larger I/Os

### Generic form
Before:
```text
for (offset, length) in wanted: read_at(offset, length)
```
After:
```text
sort wanted by offset
i = 0
while i < count:
    start = wanted[i].offset;  end = its end;  j = i + 1
    while j < count and wanted[j].offset <= end + GAP
                    and wanted[j].end - start <= MAX_READ:
        end = max(end, wanted[j].end);  j += 1
    buffer = read_at(start, end - start)
    for k in i..j: use buffer[wanted[k].offset - start ..][.. wanted[k].length]
    i = j
```

## rocksdb-141 — Detect sequential access and read ahead in growing windows

### Generic form
Before:
```text
while start < num_rows                      // start is 0 at first
    end = min(start + 128, num_rows)        // fixed step, many calls
    extend(hits, filter_rows(start, end))
    start = end
```
After:
```text
horizon = 128                               // set back to 128 after a jump of 128 or more
while start < num_rows                      // start is 0 at first
    end = min(start + horizon, num_rows)
    extend(hits, filter_rows(start, end))
    start = end
    horizon = min(horizon * 2, 100000)      // sequential so far: look further
```

## rocksdb-142 — Double-buffer sequential reads so I/O overlaps consumption

### Generic form
Before:
```text
function scan(f):
    at = 0
    loop:
        b = read_file_at(f, at, SIZE)    // the consumer waits, then the device does
        if len(b) > 0:
            handle(b)
        if len(b) < SIZE:
            return
        at += SIZE
```
After:
```text
function scan(f):                        // two buffers of SIZE bytes, used in turn
    at = 0
    next = start_read(f, at, SIZE)
    loop:
        b = finish_read(next)
        if len(b) == SIZE:               // short: the end of the file
            at += SIZE
            next = start_read(f, at, SIZE)   // runs while b is handled
        if len(b) > 0:
            handle(b)
        if len(b) < SIZE:
            return
// simulated, 100 us per read: 1.9x if the work takes as long as the read, 1.3-1.5x at 0.5x and 3x
// two buffers instead of one; no gain for data that is in the file cache
```

## rocksdb-143 — Never read past what the query can use: clip prefetch and skip blocks using bounds and cache state

### Generic form
Before:
```text
function read_ahead(t, i, upper):        // the scan is at block i and stops before key upper
    read_blocks(t, i, min(i + WINDOW, t.count))
```
After:
```text
function read_ahead(t, i, upper):        // t.first_key[b]: from the index, in memory
    end = min(i + WINDOW, t.count)
    while end > i and t.first_key[end - 1] >= upper:
        end -= 1                         // starts at or behind the end of the scan
    while i < end and has(t.cache, i):
        i += 1
    while end > i and has(t.cache, end - 1):
        end -= 1
    if i < end:
        read_blocks(t, i, end)           // one read; cached blocks in between come along
// counted, random ends and 40% in the cache: 2.7x fewer blocks read
// an error of one block at the end loses data: test the edges
```

## rocksdb-144 — Tell the kernel how you will access a file, through the mechanism that actually serves the reads

### Generic form
Before:
```text
file = open(path)
read all of file
```
After:
```text
file = open(path, sequential)              # where the flag exists
advise(file, whole file, sequential)       # elsewhere; errors are ignored
read all of file
```

## rocksdb-145 — Fetch a file's metadata region in one read, sized exactly

### Generic form
Before:
```text
function open_table(f, size):
    foot = parse_footer(read_file_at(f, size - FOOTER, FOOTER))
    index = read_file_at(f, foot.index_at, foot.index_size)
    filter = read_file_at(f, foot.filter_at, foot.filter_size)   // three trips in a row
    return {index: index, filter: filter}
```
After:
```text
function open_table(f, size, tail_size):     // tail_size: noted by whoever wrote the file
    if tail_size == 0:
        tail_size = min(size, GUESS)     // an old file without the note
    from = size - tail_size
    tail = read_file_at(f, from, tail_size)
    foot = parse_footer(view(tail, tail_size - FOOTER, tail_size))
    first = min(foot.index_at, foot.filter_at)
    if first < from:                     // guessed too small: one more trip
        tail = concat(read_file_at(f, first, from - first), tail)
        from = first
    a = foot.index_at - from
    b = foot.filter_at - from
    return {index: view(tail, a, a + foot.index_size), filter: view(tail, b, b + foot.filter_size)}
// 3 reads in a row -> 1; with 10 ms per trip: 30 ms -> 10 ms
```

## rocksdb-146 — Write back incrementally behind the writer instead of one giant sync at the end

### Generic form
Before:
```text
function append_block(w, data):
    write_file(w.f, data)
function finish(w):
    sync(w.f)                            // all of it at once: the device is busy for seconds
```
After:
```text
function append_block(w, data):          // w.at and w.started start at 0
    write_file(w.f, data)
    w.at += len(data)
    if w.at - w.started >= STEP + BEHIND:    // stay behind the block still being filled
        start_writeback(w.f, w.started, w.at - BEHIND - w.started)
        w.started = w.at - BEHIND
function finish(w):
    sync(w.f)                            // still needed: a started write is not yet durable
// simulated: 7% of the file is left for the last sync
// no gain in total time; it needs a system call that starts write-back without waiting
```

## rocksdb-147 — Throttle and deprioritize background I/O to protect foreground latency

### Generic form
Before:
```text
function copy_segment(from, to):
    for b in blocks(from):
        write(to, transform(b))          // as fast as it can: reads of users queue behind it
```
After:
```text
function copy_segment(from, to, l):
    for b in blocks(from):
        take_tokens(l, len(b))
        write(to, transform(b))
function take_tokens(l, n):              // l.rate: bytes per ms, l.last: time of the last refill
    while true:                          // under a mutex that is free during the sleep
        t = now()
        l.tokens = min(l.tokens + (t - l.last) * l.rate, l.burst)
        l.last = t
        if l.tokens >= min(n, l.burst):  // a block larger than the burst must pass, too
            l.tokens -= n                // may go below 0; then the next one waits longer
            return
        sleep((min(n, l.burst) - l.tokens) / l.rate)
// simulated, a disk with 100 MB/s, the upkeep held at 40: a read of 400 KB waits at most 13 instead
// of 92 ms
// raise the rate when the backlog grows, or the upkeep falls behind for good
```

## rocksdb-148 — Bypass the OS page cache when you cache yourself or read data only once

### Generic form
Before:
```text
function backup(source_map, length, path):
    out = open(path, WRITE | CREATE_NEW)
    write_all(out, source_map, length)
```
After:
```text
// length is a multiple of the block size and source_map is block-aligned
// the same bytes are written; only their stay in the page cache differs
function backup(source_map, length, path):
    out = open(path, WRITE | CREATE_NEW | UNCACHED)
    write_all(out, source_map, length)
```

## rocksdb-149 — Read straight into the final destination, or let the storage layer lend its buffer

### Generic form
Before:
```text
chunk = array of 4096 bytes
loop:
    n = read(file, chunk, 4096)
    if n == 0: break
    buf.append(chunk, n)           // second copy
```
After:
```text
loop:
    space, room = buf.reserve(4096)    // room >= 4096
    n = read(file, space, room)
    if n == 0: break
    buf.commit(n)
```

## rocksdb-150 — Preallocate and reuse file space so syncs don't update metadata

### Generic form
Before:
```text
function log_append(w, data):
    write_file_at(w.f, w.at, data)
    w.at += len(data)
    sync(w.f)                            // has to store the new size of the file too
function log_close(w):
    close(w.f)
```
After:
```text
function log_open(w, expected):          // expected: the usual size of a full log
    reserve_blocks(w.f, expected)
    w.at = 0
function log_append(w, data):            // each record holds its length, checksum and log number
    write_file_at(w.f, w.at, data)
    w.at += len(data)
    sync(w.f)
function log_close(w):
    set_file_size(w.f, w.at)             // give the unused tail back
    close(w.f)
// 1.0x on NTFS with an SSD: the sync took 2 ms with and without; measure your file system first
// a reused file holds old records: the log number in each record tells them apart
```

## rocksdb-154 — Prove a read is unnecessary from metadata, and skip it

### Generic form
Before:
```text
function same_content(a, b):
    return checksum_of(read_whole_file(a.path)) == checksum_of(read_whole_file(b.path))
```
After:
```text
function same_content(a, b):
    if a.size != b.size:
        return false
    if a.id != none and a.id == b.id:    // unique, and given when the file was written
        return true
    if a.checksum != none and b.checksum != none:
        return a.checksum == b.checksum
    return checksum_of(read_whole_file(a.path)) == checksum_of(read_whole_file(b.path))
// counted for pairs of files with some known facts: 2.4x fewer files read
// an id that is not unique makes two different files equal
```

## rocksdb-155 — Shape I/O to the device's physical units: no straddling reads, full-stripe writes

### Generic form
Before:
```text
function add_block(w, data):
    at = w.at
    append_bytes(w.out, data)            // may lie across two pages: two reads later
    w.at += len(data)
    return at
```
After:
```text
function add_block(w, data):
    room = PAGE - (w.at % PAGE)
    if len(data) > room and len(data) <= PAGE:
        append_bytes(w.out, array(room))     // zeros up to the next page
        w.at += room
    at = w.at
    append_bytes(w.out, data)
    w.at += len(data)
    return at                            // the index keeps it: readers never see the padding
// counted, 0-40 byte blocks on 64-byte pages: 1.24x fewer pages read, 18% more space
// no gain for blocks much smaller or larger than a page
```

## rocksdb-156 — Choose mmap or pread by concurrency and storage speed, by measuring

### Generic form
Before:
```text
let view = map_file(path)
let total = 0
for r in ranges {
    total += decode(view.slice(r.from, r.to))      // faults page by page
}
```
After:
```text
let file = open_file(path)
advise_will_need(file, ranges)                     // a hint only
let total = 0
let pending = start_reads(file, ranges, QUEUE_DEPTH)   // on I/O threads
for r in 0..len(ranges) {
    total += decode(pending.wait(r))               // full range in memory
}
```

## rocksdb-157 — Prepare the next file in the background so the switch is instant

### Generic form
Before:
```text
function next_file(s):                   // on the thread that writes
    return create_file(new_name(s))      // milliseconds, or more on remote storage
```
After:
```text
function next_file(s):                   // s.ready starts as none, s.order at 0
    lock(s.mutex)
    f = s.ready
    s.ready = none
    signal(s.wanted)
    unlock(s.mutex)
    if f == none:                        // the worker is late
        f = create_file(new_name(s))
    s.order += 1
    write_order(f, s.order)              // the names do not tell the order any more
    return f
function worker(s):
    lock(s.mutex)
    loop:
        while s.ready != none and not s.stopping:
            wait(s.wanted, s.mutex)
        if s.stopping:                   // set under the mutex, then signal wanted
            break
        unlock(s.mutex)
        f = create_file(new_name(s))
        lock(s.mutex)
        s.ready = f
    unlock(s.mutex)
    if s.ready != none:
        delete_file(s.ready)
// simulated: the file was ready in 71% of the cases, although the writer was in a hurry
// one unused file is left at the end: delete it, also after a crash
```

## rocksdb-158 — Hold the lock only to snapshot or publish state; do I/O and heavy work outside it

### Generic form
Before:
```text
lock(m)
v = expensive(input)
result = combine(result, v)
unlock(m)
```
After:
```text
v = expensive(input)                 // depends on no shared state
lock(m)
result = combine(result, v)
unlock(m)
```

## rocksdb-159 — Defer frees, destruction and logging until after unlock, or hand them to a background thread

### Generic form
Before:
```text
lock(m)
item = queue.pop()
wake(waiter)                    # it runs and blocks on m
destroy(item)
unlock(m)
```
After:
```text
lock(m)
item = queue.pop()
w = waiter
unlock(m)
wake(w)
destroy(item)
```

## rocksdb-160 — Group commit: one leader performs the serialized step for all waiting writers

### Generic form
Before:
```text
function commit(record):
    lock(mutex)
    write(record)
    sync()                                   // one slow sync per writer
    unlock(mutex)
```
After:
```text
// under the mutex: pending = [], added = 0, done = 0, busy = false; changed is a condition variable
function commit(record):
    lock(mutex)
    pending.append(record)
    added += 1
    my = added
    while done < my:
        if busy: wait(changed, mutex)        // releases the mutex while it sleeps
        else:
            busy = true                      // this thread leads
            [group, upto] = [take_all(pending), added]
            unlock(mutex)
            write_all(group)
            sync()                           // one for the whole group
            lock(mutex)
            [done, busy] = [upto, false]
            notify_all(changed)              // followers and the next leader
    unlock(mutex)
// 20 us per sync: 1.9-2.0x with 4 threads, 2.7x with 12, 1.0x with one; a slower sync gains more
// when write_all or sync fails, every member of the group must get the error
```

## rocksdb-161 — Shard contended state, and choose the shard without creating new contention

### Generic form
Before:
```text
lock(m);  table[key] += v;  unlock(m)
```
After:
```text
s = hash(key) >> (bits - SHARD_BITS)
lock(shard[s].m)                     // each shard on its own cache line
shard[s].table[key] += v
unlock(shard[s].m)
```

## rocksdb-162 — Give each independently written hot variable its own cache line

### Generic form
Before:
```text
counters = array of N integers           # several share one line
bump(i):
    counters[i] += 1                     # each i has one writer
```
After:
```text
LINE = 64                                # 128 where pairs are prefetched
struct Slot aligned to LINE:
    value: integer                       # rest of the line is padding
counters = array of N Slot
bump(i):
    counters[i].value += 1
```

## rocksdb-163 — Publish an immutable, refcounted snapshot of shared state, and cache it per thread

### Generic form
Before:
```text
function read():
    lock_shared(rw)
    s = current                              // adds a reference: shared counter
    unlock_shared(rw)
    return use(s)
```
After:
```text
thread_local mine = none, seen = 0           // version starts at 1
function read():
    v = version.load(acquire)
    if v != seen:
        lock_shared(rw); mine = current; unlock_shared(rw)   // adds a reference
        seen = v
    return use(mine)

function publish(s):                         // s is never modified afterwards
    lock(rw); swap(current, s); version.fetch_add(1, release); unlock(rw)
// 2.9x on 1 thread, 61-92x on 4, 210x on 12, when the state does not change
// an idle thread keeps its old snapshot alive until it reads again or ends
```

## rocksdb-164 — Lock-free readers through immutable nodes and release/acquire publication

### Generic form
Before:
```text
function find(key):
    lock(mutex)
    n = head
    while n != null and n.key != key: n = n.next
    unlock(mutex)
    return n
function add(node):
    lock(mutex)
    node.next = head
    head = node
    unlock(mutex)
```
After:
```text
// head is atomic; key, value and next of a node never change after add()
function find(key):                          // no lock, writes nothing
    n = head.load(acquire)
    while n != null and n.key != key: n = n.next
    return n
function add(node):
    lock(mutex)                              // writers still exclude each other
    node.next = head.load(relaxed)
    head.store(node, release)                // last: whoever sees the node sees it complete
    unlock(mutex)
// lists of 20: 9-11x with 4 readers, 4.0-4.6x with 12, 1.3x with one
// nodes may not be freed or used again while a reader can still hold them: free all together, or use epochs
```

## rocksdb-166 — Use the weakest atomic operation that is still correct

### Generic form
Before:
```text
store(found, true, ordering = sequentially_consistent)
if load(found, ordering = sequentially_consistent): ...
```
After:
```text
# "found" publishes no other data; threads are joined before exit
store(found, true, ordering = relaxed)
if load(found, ordering = relaxed): ...
```

## rocksdb-167 — Cut shared refcount traffic: borrow, share one owner, or replicate per core

### Generic form
Before:
```text
get(): return copy(sharedPtr)               # one hot counter
```
After:
```text
set(p):
    for c in 0..CORES:
        holder = newSharedPtr(owning a copy of p)
        slot[c] = aliasPointer(holder, p.object)
get(): return copy(slot[currentCore()])     # counter of this core
# each slot is an atomic shared pointer: set() may run at the same time
```

## rocksdb-168 — Try the cheap unsynchronized path first; take the lock only when the check fails

### Generic form
Before:
```text
function find_deleted(shared, key):
    lock(shared)                             // for a feature that is hardly ever in use
    r = lookup(shared.entries, key)
    unlock(shared)
    return r
```
After:
```text
function find_deleted(shared, key):
    if not atomic_load(shared.in_use):       // set before the first entry becomes visible
        return none
    lock(shared)
    r = lookup(shared.entries, key)
    unlock(shared)
    return r
function add_deleted(shared, key, value):
    lock(shared)
    atomic_store(shared.in_use, true)
    put(shared.entries, key, value)
    unlock(shared)
// 31-32x with 8 threads and the feature unused, 2.3-2.4x with one
// a reader that misses the flag must be allowed to act as if it had come before the writer
```

## rocksdb-169 — Let writers insert into a shared structure in parallel, or buffer privately and merge once

### Generic form
Before:
```text
parallel for w in 0..WORKERS:
    for item in slice(input, w):
        lock(shared)
        shared.append(build(item))
        unlock(shared)
```
After:
```text
parallel for w in 0..WORKERS:
    own[w] = empty list                  # private, no lock
    for item in slice(input, w):
        own[w].append(build(item))
# once per batch, not once per item
for w in 0..WORKERS:
    shared.append_all(own[w])
# same items; readers see them only after the merge
```

## rocksdb-170 — Pipeline the stages of a serialized write path

### Generic form
Before:
```text
function write_group(db, group):         // one leader does both stages
    lock(db.writer)
    append_log(db, group)
    apply(db, group)
    unlock(db.writer)
```
After:
```text
function write_group(db, group):
    lock(db.log_queue)                   // the next group writes its log while this one is applied
    append_log(db, group)
    lock(db.apply_queue)                 // taken before the first is given up: the order stays
    unlock(db.log_queue)
    apply(db, group)                     // readers see it only from here on
    unlock(db.apply_queue)
// timed as two stages in two threads: 1.8 to 1.9x faster with even stages of 2 us, 1.3 to 1.5x with 20 us and
// 256 KB each, 0.8 to 1.0x with uneven stages and no place between them; counted: the log of a group overlaps
// the work of the one before
```

## rocksdb-171 — Offer weaker ordering guarantees when the caller can accept them

### Generic form
Before:
```text
function write(db, batch):
    n = db.next_number(batch)
    db.log.write(batch)
    insert(db.table, batch, n)
    db.wait_until_visible(n - 1)         // everyone waits for the slowest one before
    db.set_visible(n)
```
After:
```text
function write(db, batch, options):
    n = db.next_number(batch)
    db.log.write(batch)
    if options.any_order:                // the caller has said that it can live with it
        insert(db.table, batch, n)       // visible at once
        return
    insert(db.table, batch, n)
    db.wait_until_visible(n - 1)
    db.set_visible(n)
// simulated for 100 writers, one of which takes 50 ms: the 99 others wait for 0 instead of 50 ms
// a reader can see a later write before an earlier one; a snapshot must wait for all that have begun
```

## rocksdb-172 — Accumulate shared updates privately and publish them in bulk

### Generic form
Before:
```text
for item in batch:
    process(item)
    atomic_add(shared, 1)
```
After:
```text
local = 0
for item in items:
    process(item)
    local += 1
    if local == 64:
        atomic_add(shared, local);  local = 0
if local > 0: atomic_add(shared, local)   // do not lose the tail
```

## rocksdb-173 — Match the waiting strategy to the expected wait: spin briefly, then block

### Generic form
Before:
```text
while not ready: sleep on the kernel object   // full sleep and wake every time
```
After:
```text
wait:
    for i in 0..SPINS:
        if load_acquire(ready): return
        cpu_pause()
    while not ready:
        store(waiting, true)         // sequentially consistent
        if ready and exchange(waiting, false): return
        kernel_wait()                // semaphore
post:
    store(ready, true)               // sequentially consistent
    if exchange(waiting, false): kernel_post()
```

## rocksdb-174 — Wake only the waiters who can proceed, and skip signalling when nothing changed

### Generic form
Before:
```text
finish(job):
  lock; job.done = true; condition.wakeAll(); unlock
push(job):
  lock; queue.add(job); condition.wakeAll(); unlock
```
After:
```text
finish(job):
  lock; job.done = true
  if job.waiters > 0: waiterCondition.wakeAll()
  unlock
push(job):
  lock; queue.add(job)
  if sleepingWorkers > 0: workerCondition.wakeOne()
  unlock
// sleepers check, register and wait under the same lock,
// and check again after each wake-up
```

## rocksdb-175 — Fan out wakeups as a tree instead of one leader waking everyone serially

### Generic form
Before:
```text
function release(workers):                   // the leader
    for w in workers:
        wake(w)                              // one after the other: the last waits for all calls
```
After:
```text
function release(workers):
    n = len(workers)
    stride = max(1, floor(sqrt(n)))
    if n < 20:
        stride = 1                           // a second hop does not pay
    for i in 0..n step stride:               // about sqrt(n) helpers
        workers[i].first = i + 1
        workers[i].last = min(i + stride, n)
        wake(workers[i])
function on_wake(workers, me):               // first thing that a worker does
    for i in workers[me].first..workers[me].last:
        workers[i].first = 0                 // woken by a helper: wakes nobody
        workers[i].last = 0
        wake(workers[i])
// last of 64 sleeping threads awake after 65-70 us instead of 153; 16 threads: 1.2-1.4x
// to add a second hop below 20 threads gains little; n and the workers must not change meanwhile
```

## rocksdb-177 — Have state changes enqueue themselves instead of polling every object under the lock

### Generic form
Before:
```text
function next_work(db):                      // called with db.mutex held
    for obj in db.objects:                   // thousands, nearly all idle
        if obj.has_work:
            obj.has_work = false
            return obj
    return none
```
After:
```text
function add_work(db, obj):                  // every change that creates work; db.mutex held
    if not obj.has_work:                     // never twice in the queue
        obj.has_work = true
        append(db.ready, obj)
function next_work(db):
    if len(db.ready) == 0:
        return none
    obj = pop_front(db.ready)
    obj.has_work = false                     // before working: new work queues it again
    return obj
// 420-590x when 3 of 10,000 objects have work (3 us -> 5 ns for all three)
// differs: oldest first instead of lowest index first
// remove an object from ready before you destroy it
```

## rocksdb-178 — Keep slow bulk work from blocking urgent work: separate pools, priorities and leases

### Generic form
Before:
```text
function submit(p, job):
    append(p.jobs, job)                  // a flush waits behind eight merges of a minute each
    signal(p.wake)
```
After:
```text
function submit(p, job):
    lock(p.mutex)
    if job.kind == "flush":
        append(p.flushes, job)
        signal(p.flush_wake)             // threads that never run merges
    else:
        append(p.merges, job)
        signal(p.merge_wake)
    unlock(p.mutex)
function flush_worker(p):
    lock(p.mutex)
    repeat:
        while len(p.flushes) == 0 and not p.closed:
            wait(p.flush_wake, p.mutex)
        if len(p.flushes) == 0:
            break
        job = pop_front(p.flushes)
        unlock(p.mutex)
        run_job(job)
        lock(p.mutex)
    unlock(p.mutex)
function merge_worker(p):
    lock(p.mutex)
    repeat:
        while len(p.merges) == 0 and not p.closed:
            wait(p.merge_wake, p.mutex)
        if len(p.merges) == 0:
            break
        job = pop_front(p.merges)
        unlock(p.mutex)
        if not job.cancelled:            // for example its table was deleted in the meantime
            run_job(job)
        lock(p.mutex)
    unlock(p.mutex)
// simulated, 800 random schedules: every job runs once and a flush never waits for a merge; behind
// 8 merges of a minute on 2 threads it would wait up to 4 minutes
// close(p) sets p.closed under the mutex and wakes all waiters of both signals
```

## rocksdb-180 — Pipeline CPU-heavy stages across threads with ordered output, but only when the work is big enough

### Generic form
Before:
```text
for j in 0..total:
  write(work(j))                          # one core
```
After:
```text
head = 0;  tail = 0
while head < total:
  if tail < total and tail - head < SLOTS:
    slot[tail mod SLOTS] = submit(work, tail)
    tail = tail + 1
  else:                                   # full, or no input left
    write(wait(slot[head mod SLOTS]))     # oldest first
    head = head + 1
```

## rocksdb-182 — Count the mechanism, not just the outcome

### Generic form
Before:
```text
function find(table, key):
    low, high = 0, length(table)
    while low < high:
        mid = (low + high) >> 1
        if compare(table[mid], key) < 0:
            low = mid + 1
        else:
            high = mid
    return low
```
After:
```text
COUNT = {comparisons: 0, finds: 0}       // one for each thread, no lock; added up when somebody asks
function find(table, key):
    low, high = 0, length(table)
    n = 0                                // in a register
    while low < high:
        mid = (low + high) >> 1
        n += 1
        if compare(table[mid], key) < 0:
            low = mid + 1
        else:
            high = mid
    COUNT.comparisons += n
    COUNT.finds += 1
    return low
// now a change can be judged by what it removes: counted, 10.0 comparisons for each search in 1,000 entries
// fewer steps are not always less time: measure that as well
```

## rocksdb-183 — Build workload-specific, low-noise benchmarks and add a workload whenever a new trade-off appears

### Generic form
Before:
```text
t = now()
parallel_for i in 0..10000 on n threads:
    operation()
report(now() - t)                  // total, with uneven start and end
```
After:
```text
stop = false
start n - 1 threads: while not atomic_load(stop): operation()
wait until all of them have done one operation
for sample in 0..samples:
    t = now()
    operation()
    record(now() - t)              // time of one operation under load
atomic_store(stop, true)
join threads
```

## rocksdb-187 — Keep counters per thread or per core and sum them on read

### Generic form
Before:
```text
add(n):  atomic_add(shared_count, n)     // cache line bounces between cores
```
After:
```text
slots: one counter per thread, each on its own cache line
add(n):
    s = slots[this_thread]
    store(s, load(s) + n)                // only this thread writes it
read():
    return sum of all slots              // approximate while writers run
```
