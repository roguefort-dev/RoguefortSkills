# Before/after examples for blake3 cards (28 cards)

Each `## <card id>` section holds one or more examples. A "Generic form" example is language-neutral pseudocode of the technique; the others are real changes, cut down to the lines that show the technique and distilled from the cited commits, not verbatim. Fetch one card's examples with:
awk '/^## blake3-NNN /{p=1;print;next} /^## /{p=0} p' blake3.md

## blake3-001 — Fold a stream into a balanced tree with a stack driven by the bits of the count

### Generic form
Before:
```text
leaves = []
for item in stream:
    leaves.append(leaf(item))
# whole list is kept; left side is the largest power of two below the length
root = build_tree(leaves)
```
After:
```text
# precondition: the stream holds at least one item
stack = []
count = 0
for item in stream:
    value = leaf(item)
    count = count + 1
    pending = count
    while (pending & 1) == 0:          # an equal-sized left sibling is waiting
        value = merge(stack.pop(), value)
        pending = pending >> 1
    stack.push(value)
root = stack.pop()
while stack is not empty:
    root = merge(stack.pop(), root)
```

## blake3-002 — Consume the largest aligned power-of-two block the position allows

### Generic form
Before:
```text
for i in 0..units:
    add_subtree(hash_range(position, 1), 1)   # one unit per call
    position = position + 1
```
After:
```text
while units > 0:
    block = largest power of two <= units
    while (position & (block - 1)) != 0:   # must start at a multiple of itself
        block = block / 2
    add_subtree(hash_range(position, block), block)   # one wide batch
    position = position + block
    units = units - block
```

## blake3-003 — Pay for alignment once with growing steps instead of staying misaligned for ever

### Generic form
Before:
```text
# a block may start at a multiple of half its size
# from position 1 with 8 units: 2, 2, 2, 2  (position stays odd)
block = largest power of two <= units
while block > 1 and (position & (block / 2 - 1)) != 0:
    block = block / 2
process_as_two_halves(position, block)
```
After:
```text
# a block must start at a multiple of its full size
# from position 1 with 8 units: 1, 2, 4, 1  (blocks double)
block = largest power of two <= units
while (position & (block - 1)) != 0:
    block = block / 2
process_as_two_halves(position, block)    # block 1 is a single leaf
```

## blake3-004 — Choose a smaller independent unit so short inputs can fill the lanes

### Generic form
Before:
```text
UNIT = 2048                          # tuned for peak throughput only
lanes_used = min(LANES, ceil(length / UNIT))
```
After:
```text
# a different format: the results of the two are not compatible
UNIT = 1024                          # half the input fills the same lanes
lanes_used = min(LANES, ceil(length / UNIT))
```

## blake3-005 — Make each output block a function of its number so that seeking is free

### Generic form
Before:
```text
seek(target):
    restart generator
    position = 0
    while position + BLOCK <= target:    # generates and throws away
        next_block()
        position = position + BLOCK
    skip = target - position
```
After:
```text
seek(target):                            # target >= 0
    block_number = target / BLOCK        # whole-number division
    skip = target % BLOCK
read_block(k):
    return expand(state, k)              # depends on k only
```

## blake3-006 — Postpone only the merge that might turn out to be the last one

### Generic form
Before:
```text
held = none
on_item(bytes):
    if held is not none:
        add_and_merge(leaf(held))      # merges everything that is complete
    held = copy(bytes)                 # raw input kept back
finish():                              # at least two items were given
    value = leaf(held)
    while stack.length > 1:
        value = merge(stack.pop(), value, NORMAL)
    return merge(stack.pop(), value, FINAL)
```
After:
```text
on_item(bytes):                        # stack = [], count = 0 at the start
    while stack.length > number_of_set_bits(count):
        right = stack.pop()
        left = stack.pop()
        stack.push(merge(left, right, NORMAL))   # now known not to be final
    stack.push(leaf(bytes))            # no copy, and no merge yet
    count = count + 1
finish():                              # at least two items were given
    value = stack.pop()
    while stack.length > 1:
        value = merge(stack.pop(), value, NORMAL)
    return merge(stack.pop(), value, FINAL)
```

## blake3-007 — Save the inputs of the last step and decide its variant later

### Generic form
Before:
```text
inner = last_step(run(input), final_block, INNER)
root  = last_step(run(input), final_block, ROOT)       # replays the input
more  = last_step(run(input), final_block, ROOT, 1)    # and again
```
After:
```text
pending = { state: run(input), block: final_block }    # once
inner = last_step(pending.state, pending.block, INNER)
root  = last_step(pending.state, pending.block, ROOT)
more  = last_step(pending.state, pending.block, ROOT, 1)
```

## blake3-010 — Compose repeated permutations ahead of time and index instead of moving data

### Generic form
Before:
```text
for r in 0..ROUNDS:
    run_round(state, words)
    moved = new array of 16
    for i in 0..16:
        moved[i] = words[PERMUTATION[i]]
    words = moved
```
After:
```text
# built once: ORDER[0][i] = i
#             ORDER[r][i] = ORDER[r - 1][PERMUTATION[i]]
for r in 0..ROUNDS:
    run_round_indexed(state, words, ORDER[r])   # reads words[ORDER[r][k]]
```

## blake3-012 — Convert digits to text with a mask from the sign bit

### Generic form
Before:
```text
# n is 0..=15
if n < 10:
    code = n + 48                    # '0'
else:
    code = n - 10 + 97               # 'a'
```
After:
```text
# n is 0..=15, signed arithmetic, shift copies the sign bit
below_ten = (n - 10) >> 31           # all ones if n < 10, else 0
code = n + 87 + (below_ten & -39)    # 87 = 97 - 10, 87 - 39 = 48
```

## blake3-014 — Move the data that is ready, and leave the value just computed in place

### Generic form
Before:
```text
# rows a, b, c, d hold 4 words; b is the last one written by mix
mix(a, b, c, d, words)
b = rotate_lanes_left(b, 1)              # next step has to wait for this
c = rotate_lanes_left(c, 2)
d = rotate_lanes_left(d, 3)
mix(a, b, c, d, next_words)
undo the three lane rotations
```
After:
```text
# relative positions are the same, seen from b
mix(a, b, c, d, words)
a = rotate_lanes_left(a, 3)
c = rotate_lanes_left(c, 1)
d = rotate_lanes_left(d, 2)
mix(a, b, c, d, rotate_lanes_left(next_words, 3))   # done in the message load
undo the three lane rotations
```

## blake3-015 — Prefetch a fixed distance ahead when one loop reads many streams

### Generic form
Before:
```text
for block in 0..blocks:
    for s in 0..STREAMS:
        words[s] = load(streams[s], block * BLOCK)
    process(words)
```
After:
```text
AHEAD = a few blocks, found by measurement
for block in 0..blocks:
    for s in 0..STREAMS:
        words[s] = load(streams[s], block * BLOCK)
    for s in 0..STREAMS:
        prefetch(streams[s], block * BLOCK + AHEAD)   # a hint, never faults
    process(words)
```

## blake3-016 — Align small scratch buffers so that a wide store can feed the next load

### Generic form
Before:
```text
state = { buffer: 64 bytes, any alignment }
copy(state.buffer, input, 64)            # wide store, address varies by run
words = load(state.buffer)               # may have to wait for the cache
```
After:
```text
state = { buffer: 64 bytes, aligned to 64 }
copy(state.buffer, input, 64)            # one line, always the same case
words = load(state.buffer)               # taken from the pending store
```

## blake3-017 — Build 64-bit lane counters from two 32-bit vectors with a compare as the carry

### Generic form
Before:
```text
for i in 0..LANES:
    wide = base + i                      # 64-bit addition per lane
    low[i] = wide & 0xFFFFFFFF
    high[i] = wide >> 32
```
After:
```text
base_low = base & 0xFFFFFFFF
low = splat(base_low) + [0, 1, 2, ..., LANES - 1]     # wraps at 32 bits
carry = 1 where low < splat(base_low) else 0          # unsigned compare
high = splat(base >> 32) + carry
```

## blake3-018 — Count set bits by clearing the lowest one each step

### Generic form
Before:
```text
count = 0
while x != 0:
    count = count + (x & 1)
    x = x >> 1                   # one step per bit position
```
After:
```text
count = 0
while x != 0:
    count = count + 1
    x = x & (x - 1)              # one step per set bit
```

## blake3-019 — Write the plain idiom when the compiler can select a better instruction from it

### Generic form
Before:
```text
rotate_right_8(x):
    return pick_bytes(x, ROTATE_8_TABLE)     # one fixed way to do it
```
After:
```text
rotate_right_8(x):
    return (x >> 8) | (x << 24)   # compiled to a rotate where one exists
```

## blake3-023 — Return a full vector of results from recursion so inner nodes are batched too

### Generic form
Before:
```text
reduce(low, high):                     # high - low >= 1
    if high - low == 1:
        return leaf(low)
    middle = low + largest power of two below (high - low)
    left = reduce(low, middle)
    right = reduce(middle, high)
    return merge(left, right)          # one merge at a time
```
After:
```text
wide(low, high):          # returns 1..=LANES values, LANES = 2, 4, 8, ...
    if high - low <= LANES:
        return leaves_in_lanes(low, high)
    middle = low + largest power of two below (high - low)
    values = concat(wide(low, middle), wide(middle, high))
    return merge_pairs_in_lanes(values)     # an odd last value is copied
values = wide(0, n)                         # n >= 1
while values.length > 1:
    values = merge_pairs_in_lanes(values)
root = values[0]
```

## blake3-025 — Keep the lane layout for the whole loop and convert only at the ends

### Generic form
Before:
```text
for block in 0..blocks:
    lanes = transpose(states)            # record layout to lane layout
    words = transpose(load(inputs, block))
    lanes = compress(lanes, words)
    states = transpose(lanes)            # and back, every time
```
After:
```text
lanes = transpose(states)                # once
for block in 0..blocks:
    words = transpose(load(inputs, block))
    lanes = compress(lanes, words)       # state never leaves this layout
states = transpose(lanes)                # once
```

## blake3-027 — Broadcast the shared inputs and vary only the counter lane

### Generic form
Before:
```text
for i in 0..blocks:
    out[i] = expand(key, message, counter + i)
```
After:
```text
key_lanes = splat(each word of key)
message_lanes = splat(each word of message)
i = 0
while blocks - i >= LANES:
    counters = splat(counter + i) + [0, 1, 2, ..., LANES - 1]
    result = expand_lanes(key_lanes, message_lanes, counters)
    out[i..i + LANES] = transpose(result)
    i = i + LANES
while i < blocks:
    out[i] = expand(key, message, counter + i)
    i = i + 1
```

## blake3-028 — Do byte-aligned rotations as one byte shuffle

### Generic form
Before:
```text
# x holds 32-bit words; both shifts and the OR are needed
x = (x >> 8) | (x << 24)
y = (y >> 16) | (y << 16)
```
After:
```text
# bytes of each word, lowest first: b0 b1 b2 b3
x = pick_bytes(x, [1, 2, 3, 0] for each word)      # right by 8
y = pick_bytes(y, [2, 3, 0, 1] for each word)      # right by 16
```

## blake3-029 — Emulate a missing lane select with AND, AND, OR and constant masks

### Generic form
Before:
```text
# select has one bit per 16-bit lane; lane i is taken from b if bit i is set
for i in 0..8:
    top = (select * (1 << (15 - i))) as signed 16-bit    # bit i to the sign
    mask = top >> 15                                     # copies the sign
    out[i] = (b[i] & mask) | (a[i] & ~mask)
```
After:
```text
for i in 0..8:
    bit = 1 << i
    mask = all ones if (select & bit) == bit else 0      # AND, then compare
    out[i] = (b[i] & mask) | (a[i] & ~mask)
# select fixed at compile time: store mask and ~mask as two constants
```

## blake3-034 — Write whole blocks directly into the destination and use a scratch block only at the ends

### Generic form
Before:
```text
while length > 0:
    temp = make_block(position / BLOCK)
    skip = position % BLOCK
    take = min(BLOCK - skip, length)
    copy temp[skip..skip + take] to out
    advance out and position by take
    length = length - take
```
After:
```text
skip = position % BLOCK
if skip > 0 and length > 0:
    take = min(BLOCK - skip, length)
    copy make_block(position / BLOCK)[skip..skip + take] to out
    advance out and position by take
    length = length - take
whole = length / BLOCK
make_many_blocks(position / BLOCK, whole, out)     # no temporary
advance out and position by whole * BLOCK
length = length - whole * BLOCK
if length > 0:
    copy make_block(position / BLOCK)[0..length] to out
    position = position + length
```

## blake3-035 — Size scratch arrays from the proven bound, not from a copied constant

### Generic form
Before:
```text
values = array of 2 * LANES entries     # copied from the recursive function
used = wide(input, values)              # returns at most LANES
```
After:
```text
values = array of LANES entries         # the proven maximum
used = wide(input, values)
assert used <= LANES
```

## blake3-036 — Let workers compute partitions at their own offset and merge the small results

### Generic form
Before:
```text
result = compute(read_all(parts))    # one place reads everything, in order
```
After:
```text
# PART is a power-of-two number of leaves; only the last part may be shorter
# at least two parts; each task may run on another machine
for p in 0..parts.length in parallel:
    values[p] = compute_subtree(parts[p], offset = p * PART)
while values.length > 2:
    values = merge_neighbours(values)        # an odd last value is copied
result = merge_final(values[0], values[1])
```

## blake3-037 — Write the recursion once and pass in how two halves are joined

### Generic form
Before:
```text
serial(range):
    if range is small: return leaves(range)
    a = serial(left of range)
    b = serial(right of range)
    return combine(a, b)
# and a second copy of the whole function that uses threads
```
After:
```text
reduce<JOIN>(range):                     # JOIN is fixed at compile time
    if range is small: return leaves(range)
    a, b = JOIN(
        () => reduce<JOIN>(left of range),
        () => reduce<JOIN>(right of range))
    return combine(a, b)
# serial_join(f, g): return f(), g()
# pool_join(f, g):   g may be taken by an idle thread
```

## blake3-040 — Shape one system call so that its result answers several questions

### Generic form
Before:
```text
info = metadata(file)
if info is not a regular file: return read_normally(file)
if info.size < MIN: return read_normally(file)
return map(file, info.size)
```
After:
```text
# MIN > 1; cursor starts at 0
position = seek(file, MIN - 1 bytes before the end)
if failed or position == 0:              # unseekable, or shorter than MIN
    return read_normally(file)           # cursor is still at 0
length = position + MIN - 1              # so length >= MIN
result = map(file, length)
if failed:
    seek(file, start)                    # undo the move before reading
    return read_normally(file)
return result
```

## blake3-041 — Size the I/O buffer for the widest batch the consumer can use

### Generic form
Before:
```text
# library default buffer: 8 KiB; the widest kernel wants 16 KiB at once
generic_copy(reader, consumer)
```
After:
```text
buffer = 64 KiB                          # several of the widest batches
loop:
    n = read(reader, buffer)
    if interrupted: continue
    if failed: return error
    if n == 0: break
    consumer.update(buffer[0..n])
```

## blake3-043 — When the widest kernel is missing, loop over the next best one, not the portable one

### Generic form
Before:
```text
make_many_blocks(count):
    if has_widest:
        widest_many(count)
    else:
        for i in 0..count:
            portable_one(i)              # ignores the mid-level kernels
```
After:
```text
make_many_blocks(count):
    if has_widest:
        widest_many(count)
    else:
        for i in 0..count:
            best_available_one(i)        # dispatched: any SIMD level, or portable
```

## blake3-046 — Vary the buffer offset within a page while benchmarking

### Generic form
Before:
```text
input = random_bytes(length)
repeat:
    measure(() => run(input))            # always the same address
```
After:
```text
memory = random_bytes(length + PAGE)
offsets = shuffle([0, 1, ..., PAGE - 1])
i = 0
repeat:
    input = memory[offsets[i] .. offsets[i] + length]
    i = (i + 1) % PAGE
    measure(() => run(input))
```
