# Before/after examples for xxhash cards (25 cards)

Each `## <card id>` section holds one or more examples. A "Generic form" example is language-neutral pseudocode of the technique; the others are real changes, cut down to the lines that show the technique and distilled from the cited commits, not verbatim. Fetch one card's examples with:
awk '/^## xxhash-NNN /{p=1;print;next} /^## /{p=0} p' xxhash.md

## xxhash-001 — Find duplicates by filtering first and storing only the suspects

### Generic form
Before:
```text
all = []
for item in generate():
    all.append(item)                   # full storage for every item
sort(all)
return count of i in 1..size(all) where all[i] == all[i-1]
```
After:
```text
seen, seenTwice = bitset(SLOTS), bitset(SLOTS)
for item in generate():
    s = slotOf(item)
    if seen[s]: seenTwice[s] = 1
    seen[s] = 1
suspects = [item for item in generate() if seenTwice[slotOf(item)]]
sort(suspects)
return count of i in 1..size(suspects) where suspects[i] == suspects[i-1]
```

## xxhash-004 — Let callers supply expanded key material and skip per-call derivation

### Generic form
Before:
```text
function hashSeeded(data, len, seed):
    if len <= SHORT:
        return shortHash(data, len, seed)
    table = expand(seed)               # rebuilt on every call
    return longHash(data, len, table)
```
After:
```text
table = expand(seed)                   # once, owned by the caller

function hashPrepared(data, len, table, seed):
    if len <= SHORT:
        return shortHash(data, len, seed)
    return longHash(data, len, table)
```

## xxhash-005 — Read short inputs with two overlapping loads instead of a byte loop

### Generic form
Before:
```text
# pack 0..8 bytes into one word
word = 0
for i in 0..len:
    word = word or (data[i] << (8 * i))
return word
```
After:
```text
if len >= 4:                              # 4..8
    head = load32(data)
    tail = load32(data + len - 4)
    return head or (tail << (8 * (len - 4)))
if len > 0:                               # 1..3: first, middle, last
    middle = len >> 1
    return data[0] or (data[middle] << (8 * middle))
                   or (data[len - 1] << (8 * (len - 1)))
return 0
```

## xxhash-006 — Cover a range of lengths by nesting thresholds and reading from both ends

### Generic form
Before:
```text
# 17 <= len <= 128
pairs = (len - 1) / 32
for i in pairs down to 0:
    acc += mix16(data + 16*i, key[2*i])
    acc += mix16(data + len - 16*(i+1), key[2*i + 1])
```
After:
```text
if len > 32:
    if len > 64:
        if len > 96:
            acc += mix16(data + 48, key[6]) + mix16(data + len - 64, key[7])
        acc += mix16(data + 32, key[4]) + mix16(data + len - 48, key[5])
    acc += mix16(data + 16, key[2]) + mix16(data + len - 32, key[3])
acc += mix16(data, key[0]) + mix16(data + len - 16, key[1])
```

## xxhash-007 — Finish the tail with small loops, not a fully unrolled jump table

### Generic form
Before:
```text
switch len mod 16:
    case 15: step4(); step4(); step4(); step1(); step1(); step1(); done
    case 14: step4(); step4(); step4(); step1(); step1(); done
    ...
    case 5:  step4(); step1(); done
    case 4:  step4(); done
    ...
    case 0:  done
```
After:
```text
rest = len mod 16
while rest >= 4:
    step4()
    rest -= 4
while rest > 0:
    step1()
    rest -= 1
```

## xxhash-009 — Count full blocks from length minus one so the last block is never empty

### Generic form
Before:
```text
blocks = len / B
for i in 0..blocks:
    absorb(block i)
    betweenBlocks()
if len mod B > 0:
    absorb(last len mod B bytes)
```
After:
```text
# len > 0
blocks = (len - 1) / B
for i in 0..blocks:
    absorb(block i)
    betweenBlocks()
absorb(last len - blocks*B bytes)        # always 1..B bytes
# when len is a multiple of B the trailing
# betweenBlocks() is dropped by design
```

## xxhash-014 — Load large constants from memory when building them stalls the integer pipes

### Generic form
Before:
```text
for i in 0..12:                       # table contents visible to the compiler,
    a = DEFAULT_KEY[2*i]     + seed   # so each value becomes a chain of moves
    b = DEFAULT_KEY[2*i + 1] - seed
    store(out + 16*i, a, b)
```
After:
```text
table = optimizationBarrier(addressOf(DEFAULT_KEY))
for i in 0..12:
    a = table[2*i]     + seed         # real loads
    b = table[2*i + 1] - seed
    store(out + 16*i, a, b)
```

## xxhash-015 — Position a partial product with the constant instead of a shift

### Generic form
Before:
```text
# x * c modulo 2^64, x is 64 bits, c is 32 bits
high = widenMultiply(high32(x), c) << 32
return high + widenMultiply(low32(x), c)
```
After:
```text
# half-width lanes of x are {low32(x), high32(x)}
high = multiplyLanes32(x, {0, c})        # low lane is cleared, high lane is in place
return high + widenMultiply(low32(x), c)
```

## xxhash-016 — Build the core step from an operation every target does quickly

### Generic form
Before:
```text
# strong step, but emulated on vector units and 32-bit CPUs
for k in 0..LANES:
    lane[k] = (lane[k] xor input[k]) * PRIME64
```
After:
```text
# different result by design: this is a new format
for k in 0..LANES:
    keyed = input[k] xor key[k]
    lane[k]       += low32(keyed) * high32(keyed)    # 32x32 -> 64
    lane[k xor 1] += input[k]                        # survives a zero product
```

## xxhash-017 — Pick shift distances that avoid crossing registers on narrow CPUs

### Generic form
Before:
```text
# x = x xor (x >> 13), on a 32-bit CPU
low  = low xor ((low >> 13) or (high << 19))
high = high xor (high >> 13)
```
After:
```text
# x = x xor (x >> 47), on a 32-bit CPU
# different constant, so a different result by design
low = low xor (high >> 15)
```

## xxhash-018 — Express narrow operands so the fused narrow multiply-add is used

### Generic form
Before:
```text
low  = x and 0xFFFFFFFF            # explicit mask
high = x >> 32
acc  = (acc + input) + low * high  # full-width multiply-add
```
After:
```text
partial = widenMultiplyAdd32(          # narrow inputs, 64-bit result
              toUint32(x), toUint32(x >> 32), input)
acc = acc + partial                # the long chain only sees one add
```

## xxhash-019 — Order the partial products so a wide multiply needs no carry tests

### Generic form
Before:
```text
mid        = lowHigh + highLow              # may wrap
carryMid   = 1 if mid < lowHigh else 0
low        = lowLow + (mid << 32)           # may wrap
carryLow   = 1 if low < lowLow else 0
high       = highHigh + (mid >> 32) + (carryMid << 32) + carryLow
return low, high
```
After:
```text
# all four products are 32x32 -> 64 bits; no sum below can overflow
cross = (lowLow >> 32) + low32(highLow) + lowHigh
high  = (highLow >> 32) + (cross >> 32) + highHigh
low   = (cross << 32) or low32(lowLow)
return low, high
```

## xxhash-020 — Fold a masked add into the multiplier constant

### Generic form
Before:
```text
sum += (x and 0xFFFFFFFF00000000) + low32(x) * C
```
After:
```text
sum += x + low32(x) * (C - 1)
```

## xxhash-024 — Set unrolling explicitly for the hot loop, per compiler

### Generic form
Before:
```text
compile kernel with the project-wide optimization level

for i in 0..stripes:
    absorb(acc, stripe(i))
```
After:
```text
if compiler is A and not optimizing for size and not on ARM:
    hint: unroll the next loop
if compiler is B and target is AVX2:
    optimization level for this file = 2      # level 3 over-unrolls

for i in 0..stripes:
    absorb(acc, stripe(i))
```

## xxhash-025 — Derive every address from one counter and bound it by the raw length

### Generic form
Before:
```text
rounds = len / 32
for i in 0..rounds:
    acc = mix(acc, load(data), load(keys))
    data += 32                         # two more loop-carried values
    keys += 32
```
After:
```text
for end = 32; end <= len; end += 32:
    acc = mix(acc, load(data + end - 32), load(keys + end - 32))
```

## xxhash-027 — Declare functions without side effects so repeated calls can be merged

### Generic form
Before:
```text
declare hash(data, len)

for item in items:
    if item.tag == hash(key, keyLen):    # called for every item
        found(item)
```
After:
```text
declare hash(data, len) as pure: reads memory, writes nothing

# the compiler may now evaluate it once, provided the loop
# body visibly leaves the key unchanged
for item in items:
    if item.tag == hash(key, keyLen):
        found(item)
```

## xxhash-029 — Sort plain keys with a sort that inlines the comparison

### Generic form
Before:
```text
function compare(pointerA, pointerB):
    return sign(load(pointerA) - load(pointerB))

genericSort(items, count, itemSize, compare)    # indirect call each time
```
After:
```text
typedSort<uint64>(items, count)                 # "a < b" compiled in place
```

## xxhash-030 — Run a few lanes on scalar units next to the vector lanes

### Generic form
Before:
```text
for block in blocks:
    for k in 0..8 step 2:
        lanes[k..k+2] = vectorStep(lanes[k..k+2], block[k..k+2])
```
After:
```text
for block in blocks:
    for k in 6..8:                       # idle integer pipes
        lanes[k] = scalarStep(lanes[k], block[k])
    for k in 0..6 step 2:                # busy vector pipes
        lanes[k..k+2] = vectorStep(lanes[k..k+2], block[k..k+2])
```

## xxhash-031 — Choose the equivalent instruction that runs on an idle port

### Generic form
Before:
```text
for each vector v of 64-bit elements:
    # shuffle port, already the bottleneck
    high = shuffle32(v, [1, 1, 3, 3])
    acc += multiplyLowHalves(v, high)
```
After:
```text
for each vector v of 64-bit elements:
    # shift port, mostly idle; the multiply reads only the low 32 bits
    high = shiftRight64(v, 32)
    acc += multiplyLowHalves(v, high)
```

## xxhash-032 — Merge chained bitwise operations into one three-input operation

### Generic form
Before:
```text
shifted = acc >> 47
mixed   = acc xor shifted
keyed   = mixed xor key
```
After:
```text
shifted = acc >> 47
keyed   = logic3(acc, shifted, key, table = "a xor b xor c")
```

## xxhash-033 — Process two vectors together so one shuffle prepares both

### Generic form
Before:
```text
for i in 0..vectorCount:
    low  = narrowLow32(v[i])             # half-filled registers
    high = narrowHigh32(v[i])
    acc[i] += wideMultiply(low, high)
```
After:
```text
paired = vectorCount - vectorCount mod 2
for i in 0..paired step 2:
    low, high = deinterleave32(v[i], v[i+1])   # full registers
    acc[i]   += wideMultiplyFirstHalf(low, high)
    acc[i+1] += wideMultiplySecondHalf(low, high)
for i in paired..vectorCount:
    acc[i] += wideMultiply(narrowLow32(v[i]), narrowHigh32(v[i]))
```

## xxhash-035 — Drop the build-only half of a structure once it is finished

### Generic form
Before:
```text
# each 64-byte record: 32 bytes for building, 32 bytes for queries
build(records)
candidates = allocate(...)             # build data is still resident
for q in queries:
    probe(records[64 * lineOf(q) + 32 ...])
```
After:
```text
build(records)
for i in 0..lineCount:                 # moves towards the front, safe in place
    copy(records + 32*i, from records + 64*i + 32, 32)
records = shrink(records, 32 * lineCount)
candidates = allocate(...)
for q in queries:
    probe(records[32 * lineOf(q) ...])
```

## xxhash-037 — Give each thread a slice of the key space instead of sharing a structure

### Generic form
Before:
```text
shared = lockedSet()
parallel for w in 0..WORKERS:
    for item in slice(input, w):
        lock(shared)
        if shared.contains(item): duplicates += 1
        else: shared.add(item)
        unlock(shared)
```
After:
```text
# WORKERS is a power of two
parallel for w in 0..WORKERS:
    own = plainSet()                   # private, 1/WORKERS of the size
    for item in input:                 # every worker scans everything
        if (hash(item) and (WORKERS - 1)) != w: continue
        if own.contains(item): count[w] += 1
        else: own.add(item)
duplicates = sum(count)
```

## xxhash-040 — Test alignment once per call and run a loop specialized for the answer

### Generic form
Before:
```text
for i in 0..n:
    word = loadUnaligned(p + 4*i)        # several byte loads each time
    acc = mix(acc, word)
```
After:
```text
always inlined
function body(p, n, isAligned):
    for i in 0..n:
        word = loadAligned(p + 4*i) if isAligned else loadUnaligned(p + 4*i)
        acc = mix(acc, word)
    return acc

if CHECK_ALIGNMENT and address(p) mod 4 == 0:
    return body(p, n, true)
return body(p, n, false)
```

## xxhash-045 — Write to benchmark buffers before measuring reads

### Generic form
Before:
```text
buffer = allocateZeroed(size)
time { result = scan(buffer, size) }
```
After:
```text
buffer = allocate(size)
fillWithPattern(buffer, size)          # each page gets its own physical memory
time { result = scan(buffer, size) }
```
