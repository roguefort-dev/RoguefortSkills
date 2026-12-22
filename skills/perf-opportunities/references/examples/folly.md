# Before/after examples for folly cards (70 cards)

Each `## <card id>` section holds one or more examples. A "Generic form" example is language-neutral pseudocode of the technique; the others are real changes, cut down to the lines that show the technique and distilled from the cited commits, not verbatim. Fetch one card's examples with:
awk '/^## folly-NNN /{p=1;print;next} /^## /{p=0} p' folly.md

## folly-001 — Count displaced keys per bucket instead of leaving tombstones

### Generic form
Before:
```text
erase(key):
    slot = find(key)
    state[slot] = TOMBSTONE          # still blocks early exit
find(key):
    while state[slot] != EMPTY:      # walks over tombstones
        if state[slot] == FULL and keys[slot] == key: return slot
        slot = next(slot)
    return NOT_FOUND
```
After:
```text
erase(key):
    for group in probePath(home(key), before = groupOf(key)):
        if overflow[group] != SATURATED: overflow[group] -= 1
    state[slotOf(key)] = EMPTY
find(key):
    for group in probeSequence(home(key)):   # visits each group once
        if key in group: return its slot
        if overflow[group] == 0: return NOT_FOUND
    return NOT_FOUND                         # all counts non-zero
```

## folly-002 — Skip the duplicate check when the caller already knows the key is new

### Generic form
Before:
```text
for item in source:
    if find(target, item.key) == NOT_FOUND:   # always true here
        place(target, item)
```
After:
```text
for item in source:                           # source keys are unique
    debugAssert(find(target, item.key) == NOT_FOUND)
    place(target, item)
```

## folly-003 — Remember the lowest and highest non-empty shard

### Generic form
Before:
```text
begin():
    for s in 0..SHARDS:
        shard = getOrCreate(s)            # allocates empty shards
        if shard.size > 0: return first(shard)
    return END
```
After:
```text
begin():
    for s in lowest..=highest:            # empty range when unused
        shard = shards[s]
        if shard != null and shard.size > 0: return first(shard)
    return END
insert(): lowest = min(lowest, s); highest = max(highest, s)
```

## folly-004 — Move a hole through the heap instead of swapping

### Generic form
Before:
```text
i = 0
while child(i) < n:
    c = smallerChild(i)
    if heap[i] <= heap[c]: break
    swap(heap[i], heap[c])
    i = c
```
After:
```text
x = heap[0]; i = 0
while child(i) < n:
    c = smallerChild(i)
    if x <= heap[c]: break
    heap[i] = heap[c]              # one move per level
    i = c
heap[i] = x
# for n >= 1
```

## folly-006 — Merge sorted runs into the consumer instead of a temporary array

### Generic form
Before:
```text
all = concatenate(runs)
sort(all)
for x in all: accumulate(x)
```
After:
```text
if runCount == 2:
    for x in twoWayMerge(runs[0], runs[1]): accumulate(x)
else:
    heap = first element of each non-empty run
    while heap not empty:
        (x, run) = heap.top
        accumulate(x)
        replaceTopWithNext(heap, run)
# elements with equal keys may arrive in another order
```

## folly-007 — Repair nearly sorted output while writing it

### Generic form
Before:
```text
for x in produced: out.push(x)
sort(out)
```
After:
```text
for x in produced:
    i = out.length
    out.push(x)
    while i > 0 and out[i - 1] > x:
        out[i] = out[i - 1]
        i = i - 1
    out[i] = x
```

## folly-008 — Use a digest that is precise in the tails and coarse in the middle

### Generic form
Before:
```text
bucket = clamp(floor((x - LOW) / WIDTH), 0, BUCKETS)
hist[bucket] += 1                        # needs LOW, WIDTH and many buckets
p999 = walk(hist, 0.999)
```
After:
```text
for c in mergedInOrder(centroids, newValues):
    if weightSoFar + c.weight <= limitWeight(k):
        current = combine(current, c)
    else:
        emit(current); current = c; k = k + 1
    weightSoFar += c.weight
p999 = interpolate(centroids, 0.999)     # approximate, tight in the tails
```

## folly-010 — Choose the set test by the size of set and text

### Generic form
Before:
```text
table = 256 zero bytes                     # cleared on every call
for c in needles: table[c] = 1
for i in 0..n:
    if table[s[i]]: return i
return NOT_FOUND
```
After:
```text
count = 0                                  # sparse[], dense[] not cleared
for c in needles:
    if not has(c): sparse[c] = count; dense[count] = c; count += 1
for i in 0..n:
    if has(s[i]): return i
return NOT_FOUND
has(c): return sparse[c] < count and dense[sparse[c]] == c
# use vector set matching instead when there are at most 16 needles
```

## folly-012 — Generate random numbers by hashing a counter

### Generic form
Before:
```text
state = 2.5 KB table                     # seeded and updated in memory
next(): return tableGenerator(state)
```
After:
```text
next():
    counter = counter + 1
    return mix(counter ^ key)            # strong 64-bit mixer
# a different sequence, equally suited where the mixer is good
```

## folly-014 — Do not maintain state that is about to be destroyed

### Generic form
Before:
```text
destroy(q):
    flushCachedLength(q)               # stores into a dying object
    freeChain(q.head)
assign(slot, value):
    release(slot.old); slot.old = value
```
After:
```text
destroy(q):
    detachExternalCache(q)             # only what others can see
    freeChain(q.head)
initialise(slot, value):               # slot is known to be empty
    constructInPlace(slot, value)
```

## folly-015 — Do not read data in the constructor

### Generic form
Before:
```text
open(list):
    r.word = load(list.bits)             # likely miss
    r.last = load(list.end)              # another
    return r
```
After:
```text
open(list):
    r.position = BEFORE_START            # no memory access
    return r
next(r):   if r.position == BEFORE_START: loadFirst(r) ...
skip(r, n): go straight to the target block and load it
```

## folly-017 — Return an input unchanged when a merge has nothing to add

### Generic form
Before:
```text
merge(a, b):
    m = allocateMerged()
    m.listenTo(a); m.listenTo(b)
    return m
```
After:
```text
merge(a, b):
    if isEmpty(a) or a == b: return b
    if isEmpty(b): return a
    m = allocateMerged()
    m.listenTo(a); m.listenTo(b)
    return m
```

## folly-018 — Do per-item system set-up at first use

### Generic form
Before:
```text
createPool():
    region = reserve(COUNT * SIZE)
    for i in 0..COUNT: protectGuardPage(region, i)
```
After:
```text
createPool():
    region = reserve(COUNT * SIZE)
take(i):
    if not guarded[i]: protectGuardPage(region, i); guarded[i] = true
    return stackAt(region, i)
```

## folly-019 — Honour exact reserve requests only when they are far from the current size

### Generic form
Before:
```text
reserve(want):
    if want > capacity:
        reallocate(want)                 # quadratic in append loops
```
After:
```text
reserve(want):
    if want > capacity:
        reallocate(max(want, capacity + capacity / 2))
# capacity may be larger than requested; contents are the same
```

## folly-021 — Sweep dead entries only when a fixed fraction may be dead

### Generic form
Before:
```text
onExpire():
    remove from list every entry that is dead     # O(n) each time
```
After:
```text
onExpire():
    expired = expired + 1
    if expired < list.length / 4: return
    remove from list every entry that is dead
    expired = 0
# readers must skip dead entries that are still listed
```

## folly-022 — Buffer samples per thread or core and digest them in batches

### Generic form
Before:
```text
add(x):
    lock(global)
    summary = merge(summary, [x])
    unlock(global)
```
After:
```text
add(x):
    b = buffers[currentCore()]
    lock(b)                              # rarely contended
    b.values[b.count] = x; b.count += 1
    if b.count == CAP:
        b.digest = merge(b.digest, sorted(b.values)); b.count = 0
    unlock(b)
read(): merge all b.digest and pending values
# an approximate summary can differ slightly with batch borders
```

## folly-023 — Hold samples for the common divisor of all bucket widths

### Generic form
Before:
```text
add(now, v):
    if now != cachedTime:                # nearly always with a fine clock
        flush(); cachedTime = now
    sum += v; count += 1
```
After:
```text
cell = gcd(bucketWidth of every level)
add(now, v):
    if now < cachedTime or now >= cachedTime + cell:
        flush(); cachedTime = floor(now / cell) * cell
    sum += v; count += 1
```

## folly-025 — Return queue capacity in batches

### Generic form
Before:
```text
enqueue(x): if fetchAdd(size, 1) >= CAP: fetchSub(size, 1); return false
            q.push(x); return true
dequeue():  x = q.pop(); fetchSub(size, 1); return x
```
After:
```text
enqueue(x): if fetchAdd(debit, 1) >= CAP + THRESHOLD:
                fetchSub(debit, 1)
                if not takeTransferredCredit(): return false
                return enqueue(x)
            q.push(x); return true
dequeue():  x = q.pop()
            if fetchAdd(credit, 1) + 1 >= THRESHOLD: moveCreditToTransfer()
            return x
# accepts up to THRESHOLD more elements than CAP
```

## folly-028 — Skip the restore step between tasks with the same context

### Generic form
Before:
```text
for t in tasks:
    saved = setContext(t.context)
    run(t)
    setContext(saved)
```
After:
```text
saved = currentContext()
for t in tasks:
    if t.context != currentContext(): setContext(t.context)
    run(t)
setContext(saved)
```

## folly-034 — Refresh the CPU number only once in a while

### Generic form
Before:
```text
stripe = stripeOfCpu[queryCpu()]
```
After:
```text
if tls.uses == 0:
    tls.cpu = queryCpu()
    tls.uses = 32
tls.uses = tls.uses - 1
stripe = stripeOfCpu[tls.cpu]          # may be slightly old
```

## folly-037 — Cache a yes/no fact in one three-valued byte

### Generic form
Before:
```text
hasFeature():
    static value = detect()              # guard variable + value
    return value
```
After:
```text
state = 0                                # 0 unknown, 1 yes, -1 no
hasFeature():
    s = loadRelaxed(state)
    if s > 0: return true
    if s < 0: return false
    return detectAndStore()              # outlined
```

## folly-038 — Remember the result of an expensive but stable comparison

### Generic form
Before:
```text
local(manager, T):
    if typeName(T) == manager.localTypeName: return fast(manager)
    return slow(manager)
```
After:
```text
local(manager, T):
    c = threadCache[T]
    if c.owner != addressOf(manager) or c.id != manager.creationId:
        c.owner = addressOf(manager); c.id = manager.creationId
        c.match = (typeName(T) == manager.localTypeName)
    if c.match: return fast(manager)
    return slow(manager)
```

## folly-039 — Keep expensive lookups in a cache that outlives the call

### Generic form
Before:
```text
describeStack(addresses):
    files = new FileCache                  # opened and mapped each time
    return [symbolise(a, files) for a in addresses]
```
After:
```text
sharedFiles = FileCache                    # process lifetime
sharedSymbols = boundedCache
describeStack(addresses):
    return [sharedSymbols.getOrCompute(a, symbolise(a, sharedFiles))
            for a in addresses]
```

## folly-040 — Convert several decimal digits per step with small tables

### Generic form
Before:
```text
parse4(s):
    v = 0
    for i in 0..4:
        if s[i] is not a digit: fail
        v = v * 10 + (s[i] - '0')
    return v
```
After:
```text
parse4(s):
    v = T1000[s[0]] + T100[s[1]] + T10[s[2]] + T1[s[3]]
    # each table holds digit * place, or OUT_OF_RANGE = 10000
    if v >= 10000: fail
    return v
```

## folly-042 — Compare directly when a container holds at most one element

### Generic form
Before:
```text
find(key):
    if size == 0: return NOT_FOUND
    h = hash(key)
    return probe(h, key)
```
After:
```text
find(key):
    if size <= 1:
        if size == 1 and onlyItem.key == key: return onlyItem
        return NOT_FOUND
    h = hash(key)
    return probe(h, key)
```

## folly-043 — Let the find-first-set result double as the emptiness test

### Generic form
Before:
```text
bits = rawMask & 0x3FFF          # 14 real slots
if bits != 0:
    slot = trailingZeros(bits)
    use(slot)
```
After:
```text
slot = trailingZerosOrWidth(rawMask)   # 32 when rawMask is 0
if slot < 14:
    use(slot)
```

## folly-044 — Choose branching or branch-free search by predictability and cache state

### Generic form
Before:
```text
base = 0; len = n
while len > 1:
    half = len / 2
    if keys[base + half - 1] < key:           # speculates the next load
        base = base + half
    len = len - half
return base + (1 if n > 0 and keys[base] < key else 0)
```
After:
```text
base = 0; len = n
while len > 1:
    half = len / 2
    base = base + select(keys[base + half - 1] < key, half, 0)
    len = len - half
return base + (1 if n > 0 and keys[base] < key else 0)
```

## folly-045 — Merge several validity checks into one compare

### Generic form
Before:
```text
get(id):
    if not registryReady(): initRegistry()
    e = tls.entry
    if e == null: e = createEntry()
    if id >= e.capacity: grow(e, id)
    return e.elements[id]
```
After:
```text
get(id):
    if id < tls.capacity:              # 0 until everything is set up
        return tls.elements[id]
    return getSlow(id)                 # does all of the checks above
```

## folly-047 — Check and copy short strings in one pass into stack space

### Generic form
Before:
```text
write(s, n): generalEscape(out, s, n)
```
After:
```text
write(s, n):
    if n <= 32:
        bad = 0
        for i in 0..n:
            tmp[i] = s[i]
            bad |= SPECIAL[s[i]]
        if bad == 0:
            out.append(tmp, n); return
    generalEscape(out, s, n)
```

## folly-048 — Try a simple strict parser first and fall back to the general one

### Generic form
Before:
```text
parse(text): return resolveNumericHost(text)      # general library call
```
After:
```text
parse(text):
    (ok, address) = strictLiteral(text)
    if ok: return address
    return resolveNumericHost(text)               # scopes, errors
```

## folly-051 — Encode states as single bits to test for groups of states

### Generic form
Before:
```text
hasResult():
    switch state:                          # 0, 1, 2, 3
        case ONLY_RESULT: return true
        case DONE: return true
        default: return false
```
After:
```text
# START = 1, ONLY_RESULT = 2, ONLY_CALLBACK = 4, DONE = 8
hasResult():
    return (state & (ONLY_RESULT | DONE)) != 0
```

## folly-054 — Walk the old table in address order when growing

### Generic form
Before:
```text
for i from oldCount - 1 down to 0:
    for item in old[i]:
        prefetch(new[hash(item) & newMask])
        delayQueue.push(item)            # software pipeline
        placeOldestReady(delayQueue)
drain(delayQueue)
```
After:
```text
for i in 0..oldCount:
    for item in old[i]:
        b = hash(item) & newMask         # i or i + oldCount
        place(new[b], item)              # known empty: store only
```

## folly-055 — Prefetch the line that most hits will use, not the middle one

### Generic form
Before:
```text
prefetch(address of chunk.slot[8])       # middle of the chunk
hits = matchTags(chunk.header, tag)
```
After:
```text
prefetch(chunk + CACHE_LINE)             # slots fill from the front
hits = matchTags(chunk.header, tag)
```

## folly-058 — Walk several linked lists at the same time

### Generic form
Before:
```text
for s in 0..SHARDS:
    node = head[s]
    while node != null:
        process(s, node); node = node.next
```
After:
```text
cur = copy of head; live = SHARDS
while live > 0:
    live = 0
    for s in 0..SHARDS:
        node = cur[s]
        if node != null:
            process(s, node); cur[s] = node.next; live += 1
# order across shards differs, order within a shard is kept
```

## folly-060 — Compare short keys with two overlapping loads

### Generic form
Before:
```text
equal(a, b, len):
    for i in 0..len:
        if a[i] != b[i]: return false
    return true
```
After:
```text
equal(a, b, len):
    if len >= 8 and len <= 16:
        d1 = load8(a) ^ load8(b)
        d2 = load8(a + len - 8) ^ load8(b + len - 8)
        return (d1 | d2) == 0
    if len >= 4 and len < 8:
        d1 = load4(a) ^ load4(b)
        d2 = load4(a + len - 4) ^ load4(b + len - 4)
        return (d1 | d2) == 0
    return generalCompare(a, b, len)
```

## folly-061 — Derive bucket and tag from different, uncorrelated bits of one hash

### Generic form
Before:
```text
h = weakHash(key)
bucket = h & mask
tag = (h & 127) | 128            # same low bits as the bucket
```
After:
```text
h = weakHash(key)
bucket = h & mask
tag = ((h >> 24) & 127) | 128    # bits the bucket does not use
# the layout differs, lookups return the same answers
```

## folly-066 — Stay in the internal form between steps

### Generic form
Before:
```text
publicStep(x): return toExternal(step(toInternal(x)))
r = publicStep(publicStep(x))            # converts four times
```
After:
```text
s = toInternal(x)
s = step(s)
s = step(s)
r = toExternal(s)                        # converts twice
```

## folly-068 — Turn random bits into a double by scaling

### Generic form
Before:
```text
u = uniformRealAdaptor(generator)         # logarithm at run time
```
After:
```text
u = toDouble(next64(generator) >> 11) * 2^-53
# different draws, same uniform range [0, 1)
```

## folly-077 — Split text by turning each vector compare into a bitmask

### Generic form
Before:
```text
start = 0
for i in 0..n:
    if s[i] == delim: out.push(s[start..i]); start = i + 1
out.push(s[start..n])
```
After:
```text
start = 0; i = 0
while i + 16 <= n:
    bits = equalMask(load16(s + i), delim)
    out.reserveMore(countBits(bits))
    while bits != 0:
        p = i + trailingZeros(bits)
        out.push(s[start..p]); start = p + 1
        bits = bits & (bits - 1)
    i += 16
finish the tail byte by byte as before, then push s[start..n]
```

## folly-080 — Keep values in a dense array and hash only small indices to them

### Generic form
Before:
```text
slots = array of (used, key, value)       # empty slots cost full size
for s in 0..slotCount:
    if slots[s].used: visit(slots[s])
```
After:
```text
items = dense array of (key, value)
slots = array of uint32 index or EMPTY
for i in 0..itemCount:
    visit(items[i])                       # visiting order may differ
erase(i): move last item into i, then fix its slot index
```

## folly-082 — Copy the whole fixed block instead of each live element

### Generic form
Before:
```text
copy(dst, src):
    dst.size = src.size
    for i in 0..src.size:              # variable trip count
        dst.inline[i] = src.inline[i]
```
After:
```text
copy(dst, src):
    dst.size = src.size
    copyBytes(dst.inline, src.inline, INLINE_BYTES)   # constant
# bytes past size are unspecified and never read
```

## folly-085 — Use blocks of slots with a free list for stable addresses

### Generic form
Before:
```text
items = list of pointer
add(x): p = allocate(x); items.push(p); return p
for p in items: visit(read(p))              # a miss per element
```
After:
```text
add(x):
    slot = popFree() or nextSlotInLastBlock()
    store(slot, x); return address(slot)
for block in blocks:
    for slot in liveSlots(block): visit(slot)
# visiting order may differ
```

## folly-088 — Embed a lock in two spare bits of an existing word

### Generic form
Before:
```text
struct Node: mutex (40 bytes); flags; payload
```
After:
```text
struct Node: byte = [6 bits flags][waiters][held]; payload
lock(node):
    old = fetchOr(node.byte, HELD)
    if (old & HELD) == 0: return
    slowLock(node)          # sets waiters, sleeps in a shared table
```

## folly-091 — Store short strings inside the string object

### Generic form
Before:
```text
struct String: data; length; capacity       # always on the heap
```
After:
```text
struct String (24 bytes), one of:
    small: bytes[23]; last = 23 - length    # 0 ends a full string
    large: data; length; capacity with tag bits
length(s): return 23 - s.last if isSmall(s) else s.length
```

## folly-095 — Round allocations so hot groups stay inside cache lines

### Generic form
Before:
```text
table = allocate(groups * GROUP_BYTES)          # any 16-byte boundary
```
After:
```text
bytes = roundUpToAlignedClass(groups * GROUP_BYTES)
table = allocate(bytes)                         # groups start on a line
```

## folly-109 — Release caches and stack pages after a long idle wait

### Generic form
Before:
```text
wait(): sleepUntilWoken()
```
After:
```text
wait():
    if sleepUntilWokenOr(randomBetween(5.0 s, 7.5 s)): return
    flushThreadAllocatorCache()
    releaseUnusedStackPages()
    sleepUntilWoken()
```

## folly-111 — Pay for protection only on slots known to be occupied

### Generic form
Before:
```text
for slot in 0..SLOTS:
    node = protect(chunk.items[slot])       # costly for each slot
    if node != null: visit(node)
```
After:
```text
occupied = occupiedMask(chunk.tags)
for slot in setBits(occupied):
    node = protect(chunk.items[slot])
    if node != null: visit(node)            # tag may be stale
```

## folly-114 — Read many shared values relaxed, then fence once

### Generic form
Before:
```text
for i in 0..n:
    v = loadAcquire(slot[i])
    if v != null: set.add(v)
```
After:
```text
for i in 0..n:
    v = loadRelaxed(slot[i])
    if v != null: set.add(v)
acquireFence()
```

## folly-115 — Link a run privately and publish it with one atomic operation

### Generic form
Before:
```text
for x in items:
    push(dest(x), x)                     # one atomic per item
```
After:
```text
run = empty; target = none
for x in items:
    if dest(x) != target:
        if run not empty: pushAll(target, run)
        target = dest(x); run = empty
    append(run, x)
if run not empty: pushAll(target, run)   # one atomic per run
# order inside the shared list may differ
```

## folly-120 — Try the atomic update first and look only after failure

### Generic form
Before:
```text
lock():
    loop:
        while load(flag) != FREE: cpuPause()
        if compareAndSwap(flag, FREE, HELD): return
```
After:
```text
lock():
    while exchange(flag, HELD) != FREE:
        while load(flag) != FREE: cpuPause()
```

## folly-123 — Let every waiter spin on its own cache line

### Generic form
Before:
```text
lock():   while exchange(shared.flag, HELD) != FREE: wait
unlock(): shared.flag = FREE            # all waiters rush
```
After:
```text
lock():
    me = node on stack with me.ready = false, me.next = null
    prev = exchange(tail, me)
    if prev != null:
        storeRelease(prev.next, me)
        while not loadAcquire(me.ready): cpuPause()
unlock():
    if compareAndSwap(tail, me, null): return
    while loadAcquire(me.next) == null: cpuPause()
    storeRelease(me.next.ready, true)
```

## folly-124 — Send short critical sections to the thread that holds the lock

### Generic form
Before:
```text
lock(m)
counter = counter + x
result = counter
unlock(m)
```
After:
```text
result = lockCombine(m, function:
    counter = counter + x
    return counter)
# holder: run own section, then those published by waiters,
#         write each result to the waiter's node, then hand over
```

## folly-128 — Keep two copies so readers never wait for the writer

### Generic form
Before:
```text
read():
    loop:
        s = load(seq); if s is odd: continue      # writer active
        v = copy(data)
        if load(seq) == s: return v
```
After:
```text
read():
    loop:
        s = loadAcquire(seq)
        v = copyAtomically(slot[s & 1])
        acquireFence()
        if loadRelaxed(seq) == s: return v        # slot not reused
write(v):
    releaseFence()                                # keeps the copy after the last seq store
    copyAtomically v into slot[(seq + 1) & 1]
    storeRelease(seq, seq + 1)
```

## folly-130 — Assign queue slots by fetch-and-add tickets

### Generic form
Before:
```text
enqueue(x):
    lock(m)
    while count == CAP: wait(notFull)
    ring[tail] = x; tail = (tail + 1) mod CAP; count += 1
    unlock(m); signal(notEmpty)
```
After:
```text
enqueue(x):
    t = fetchAdd(pushTicket, 1)
    s = slot[t mod CAP]; turn = 2 * (t / CAP)
    waitUntil(s.turn == turn)            # empty for this round
    s.value = x
    storeRelease(s.turn, turn + 1); wakeWaiters(s)
# dequeue waits for turn + 1 and then stores turn + 2
```

## folly-131 — Drop erase and resize to get wait-free reads

### Generic form
Before:
```text
find(key):
    lockShared(m)
    v = map.find(key)
    unlockShared(m)
    return v
```
After:
```text
find(key):
    i = loadAcquire(bucket[hash(key) & mask])
    while i != NONE:
        if node[i].key == key: return node[i].value
        i = node[i].next               # never changes after publishing
    return NOT_FOUND
insert: fill a free node, then compareAndSwap(bucket, old, node index)
```

## folly-132 — Pick a shard from the current CPU and the cache layout

### Generic form
Before:
```text
s = hash(threadId()) mod STRIPES
fetchAdd(counter[s], 1)
```
After:
```text
# once: read the cache topology, build stripeOfCpu[]
s = stripeOfCpu[currentCpu()]
fetchAdd(counter[s], 1)
# the CPU may change in between, so updates stay atomic
```

## folly-134 — Count references in thread-local memory until teardown

### Generic form
Before:
```text
acquire(): fetchAdd(count, 1)
release(): if fetchSub(count, 1) == 1: destroy()
```
After:
```text
acquire(): if mode == LOCAL: tls.count += 1 else: fetchAdd(global, 1)
release(): if mode == LOCAL: tls.count -= 1
           else if fetchSub(global, 1) == 1: destroy()
shutdown():
    fetchAdd(global, BIAS)        # no early zero while counts are collected
    mode = GLOBAL; barrierOnAllThreads()
    for t in threads: fetchAdd(global, take(t.count))
    fetchSub(global, BIAS)
    release()                     # drop the owner's reference
```

## folly-135 — Reserve references in bulk inside the pointer word

### Generic form
Before:
```text
load():
    lock(m); p = ptr; fetchAdd(p.refs, 1); unlock(m)
    return p
```
After:
```text
load():
    (p, local) = atomicAdd(word, local += 1)      # one operation
    if local reaches the batch limit:
        fetchAdd(p.refs, BATCH)
        if not subtractIfSamePointer(word, p, BATCH): fetchSub(p.refs, BATCH)
    return p
# p.refs was raised in advance to cover the local count
```

## folly-138 — Protect the next node before letting go of the current one

### Generic form
Before:
```text
find(key):
    lockShared(bucket)
    n = bucket.head
    while n != null and n.key != key: n = n.next
    v = copyOf(n); unlockShared(bucket); return v
```
After:
```text
find(key):
    n = protect(slotA, bucket.head)      # publish, then recheck
    while n != null and n.key != key:
        n = protect(slotB, n.next)
        swap(slotA, slotB)
    v = copyOf(n); clear both slots; return v
# writers retire removed nodes instead of freeing them
```

## folly-140 — Wake one worker at a time during bursts of tiny tasks

### Generic form
Before:
```text
submit(task):
    queue.push(task)
    if idleWorkers > 0: wake(oneWorker)          # for each task
```
After:
```text
submit(task):
    queue.push(task)
    if idleWorkers > 0 and not wakingInProgress:
        wakingInProgress = true; wake(oneWorker)
worker after wake:
    wait up to INTERVAL; wakingInProgress = false
    if queue still has work and idleWorkers > 0: wake the next worker
    run tasks
# flags are updated atomically
```

## folly-141 — Start the batching timer at the first event

### Generic form
Before:
```text
loop:
    n = waitFor(count = BATCH, timeout = T)     # wakes when idle too
    process(n)
```
After:
```text
loop:
    waitFor(count = 1, timeout = NONE)
    waitFor(count = BATCH, timeout = T)         # counts the first
    process(all available)
# a group may be cut at another point; each event is handled once
```

## folly-146 — Run I/O threads on the memory node of their device

### Generic form
Before:
```text
for i in 0..ioThreads: startThread(ioLoop)
```
After:
```text
node = memoryNodeOf(networkDevice)
for i in 0..ioThreads: startThread(ioLoop, cpus = cpusOf(node))
```

## folly-150 — Cache the writable range instead of walking to it

### Generic form
Before:
```text
write(v):
    tail = queue.head.prev                       # several loads
    if tail.end - tail.pos < SIZE: addBuffer(queue)
    store(queue.head.prev.pos, v); queue.head.prev.pos += SIZE
    queue.length += SIZE
```
After:
```text
write(v):
    if window.end - window.pos < SIZE: refillWindow()
    p = window.pos                               # local copy
    store(p, v)
    window.pos = p + SIZE
# tail.pos and queue.length are updated when the window is flushed
```

## folly-151 — Read from chained buffers through a flat current-segment window

### Generic form
Before:
```text
read4():
    out = 4 bytes; got = 0
    while got < 4:
        n = min(4 - got, segment.length - offset)
        copy(out + got, segment.data + offset, n)
        got += n; offset += n; moveToNextIfAtEnd()
    return out
```
After:
```text
read4():
    if end - pos >= 4:
        v = load4(pos); pos += 4
        return v
    return read4AcrossSegments()       # the loop above
```

## folly-152 — Give decoders the size they need and stop when it is exceeded

### Generic form
Before:
```text
out = allocate(4 MiB)                        # also for 100 bytes
while more: decodeStreamStep(in, out)        # extra window copies
if declared and out.length != declared: fail
```
After:
```text
if declared:
    out = allocate(declared)
    decodeOnce(in, out)                      # fails if it overflows
else:
    out = allocate(estimate(in.length))
    while more: decodeStreamStep(in, out); growIfFull(out)
```

## folly-154 — Encode variable-length integers without a loop

### Generic form
Before:
```text
while v >= 128:
    out[n] = (v & 127) | 128; n += 1
    v = v >> 7
out[n] = v; n += 1
```
After:
```text
# v below 2^56, eight writable bytes at out
len = (bitWidth(v | 1) + 6) / 7
x = depositBits(v, 0x7F7F7F7F7F7F7F7F)      # 7 bits per byte
x = x | (0x8080808080808080 & ((1 << (8 * (len - 1))) - 1))
store8le(out + n, x)
n += len
# bytes past len are scratch
```

## folly-155 — Find the k-th set bit with bit deposit

### Generic form
Before:
```text
select(word, k):                     # k below countBits(word)
    for i in 0..k: word = word & (word - 1)
    return trailingZeros(word)
```
After:
```text
select(word, k):                     # k below countBits(word)
    return trailingZeros(depositBits(1 << k, word))
```

## folly-156 — Put the lengths of four integers in one control byte

### Generic form
Before:
```text
for k in 0..4:
    v = 0; shift = 0
    do: b = in[p]; p += 1; v |= (b & 127) << shift; shift += 7
    while b >= 128
    out[k] = v
```
After:
```text
c = in[p]; p += 1
block = load16(in + p)                     # needs readable padding
out[0..4] = shuffleBytes(block, SHUFFLE[c])
p += TOTAL_LENGTH[c]
# a different byte format holding the same four values
```

## folly-157 — Store sorted integers as fixed low bits and unary high bits

### Generic form
Before:
```text
sorted[i] as 32-bit integers                  # random access, large
```
After:
```text
encode: for i in 0..n:
            low[i] = value[i] & (2^L - 1)
            set bit ((value[i] >> L) + i) in high
get(i): return ((selectBit(high, i) - i) << L) | low[i]
# L is about log2(largest value / n)
```

## folly-159 — Remove shortcuts whose success rate has dropped

### Generic form
Before:
```text
grow(p, size):
    if tryExpandInPlace(p, size): return p     # succeeds < 0.5%
    return allocateCopyFree(p, size)
```
After:
```text
grow(p, size):
    return allocateCopyFree(p, size)
```
