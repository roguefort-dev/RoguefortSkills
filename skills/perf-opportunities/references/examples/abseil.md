# Before/after examples for abseil cards (80 cards)

Each `## <card id>` section holds one or more examples. A "Generic form" example is language-neutral pseudocode of the technique; the others are real changes, cut down to the lines that show the technique and distilled from the cited commits, not verbatim. Fetch one card's examples with:
awk '/^## abseil-NNN /{p=1;print;next} /^## /{p=0} p' abseil.md

## abseil-001 — Avoid tombstones by proving that no probe ever passed over the slot

### Generic form
Before:
```text
function erase(i):
    tag[i] = DELETED
    tombstones += 1
```
After:
```text
function erase(i):
    if n <= GROUP: tag[i] = EMPTY; growth_left += 1; return
    after  = count of non-empty tags from i forward, at most GROUP
    before = count of non-empty tags ending at i - 1 going back, at most GROUP
    if after < GROUP and before < GROUP and before + after < GROUP:
        tag[i] = EMPTY;  growth_left += 1
    else:
        tag[i] = DELETED
```

## abseil-002 — Grow a one-group table by copying it shifted, not by rehashing

### Generic form
Before:
```text
new = empty table of size 2 * n + 1
for each full slot i in old:
    h = hash(old.key[i])
    j = first_empty(new, h)
    new.tag[j] = old.tag[i];  new.slot[j] = old.slot[i]
```
After:
```text
# valid only while the new table fits in one probe group
new = empty table of size 2 * n + 1
copy old.tag[0..n]  -> new.tag[1..=n]
copy old.slot[0..n] -> new.slot[1..=n]
# next insert goes to position 0 or n + 1
```

## abseil-003 — When doubling, place unprobed elements directly in one of two known positions

### Generic form
Before:
```text
for each full slot i in old:
    h = hash(old[i])
    j = find_first_free(new, h)      # probe loop on a half-written table
    new[j] = old[i]
```
After:
```text
# n = old size (power of two), window = probe group width
for each full slot i in old:
    h = hash(old[i])
    dist = (i - h) mod n
    if dist < window:
        new[(h + dist) mod (2 * n)] = old[i]   # i or i + n, always free
    else:
        displaced.append(i, h)
for (i, h) in displaced:
    new[find_first_free(new, h)] = old[i]
```

## abseil-004 — Make triangular probing complete for sizes that are not powers of two

### Generic form
Before:
```text
# n is a power of two
step = 0
loop:
    visit(pos)
    step += GROUP
    pos = (pos + step) & (n - 1)
```
After:
```text
# n is any multiple of GROUP
step = GROUP
loop:
    visit(pos)
    pos += step
    if pos >= n: pos -= n
    if step + GROUP < n: step += GROUP    # else stays: same as one group back
```

## abseil-006 — Visit occupied slots by group mask and stop when the count is used up

### Generic form
Before:
```text
for i in 0..n:
    if tag[i] is FULL: visit(slot[i])
```
After:
```text
left = size
pos = 0
while left > 0:
    for bit in full_mask(tags at pos .. pos + GROUP):
        visit(slot[pos + bit])
        left -= 1
    pos += GROUP
# tags past n must read as not full; size counts exactly the full slots
```

## abseil-007 — Start with the simplest search and switch algorithm when it wastes too much work

### Generic form
Before:
```text
pos = 0
while (pos = find_byte(hay, needle[0], pos)) != NONE:
    if matches(hay, pos, needle): return pos
    pos += 1
return NONE
```
After:
```text
# find_byte only returns positions where the whole needle still fits, m >= 1
pos = 0;  wasted = 0
while (pos = find_byte(hay, needle[0], pos)) != NONE:
    if hay[pos + m - 1] == needle[m - 1]:
        if matches(hay, pos, needle): return pos
        wasted += m
    wasted += 8                              # cost of a false start
    pos += 1
    if wasted > pos + 256:
        return linear_time_search(hay, needle, pos)
return NONE
```

## abseil-008 — Let the shift table itself signal a candidate and unroll the skip loop

### Generic form
Before:
```text
while pos <= limit:
    c = hay[pos + m - 1]
    if c == last and matches(hay, pos): return pos
    pos += shift[c]
```
After:
```text
skip = shift[last];  shift[last] = 0
while pos <= limit:
    while pos + 3 * MAX_SHIFT <= limit:
        pos += shift[hay[pos + m - 1]]
        pos += shift[hay[pos + m - 1]]
        k = shift[hay[pos + m - 1]]
        if k == 0: break
        pos += k
    k = shift[hay[pos + m - 1]]
    if k != 0: pos += k;  continue
    if matches(hay, pos): return pos
    pos += skip
```

## abseil-009 — Do the rounding with one wide multiply and recognize the rare unsafe cases

### Generic form
Before:
```text
function to_double(digits, exponent10):
    return exact_big_integer_conversion(digits, exponent10)
```
After:
```text
function to_double(digits, exponent10):
    d = digits shifted left until its top bit is set
    p = d * POWER10_HIGH[exponent10]               # 128-bit product
    if low bits of p could carry into the kept bits:
        refine p with POWER10_LOW[exponent10]
        if still undecided: return exact_big_integer_conversion(...)
    if p is exactly halfway: return exact_big_integer_conversion(...)
    return assemble(top bits of p, rounded; exponent)
```

## abseil-010 — Match wildcards with one remembered backtrack point

### Generic form
Before:
```text
function match(p, s):
    if p is empty: return s is empty
    if p[0] == '*':
        return match(p[1..], s) or (s not empty and match(p, s[1..]))
    return s not empty and (p[0] == '?' or p[0] == s[0])
           and match(p[1..], s[1..])
```
After:
```text
i = 0; j = 0; star = NONE; mark = 0
while i < s.length:
    if j < p.length and p[j] == '*':   j += 1; star = j; mark = i
    elif j < p.length and (p[j] == '?' or p[j] == s[i]): i += 1; j += 1
    elif star != NONE:                 mark += 1; i = mark; j = star
    else: return false
while j < p.length and p[j] == '*': j += 1
return j == p.length
```

## abseil-011 — Represent large strings as a shallow tree of shared blocks

### Generic form
Before:
```text
c = concat(a, b)          # allocate |a| + |b|, copy both
s = substring(c, p, n)    # allocate n, copy
```
After:
```text
c = node(a.tree, b.tree)           # reference counts + 1, no byte copied
s = (n <= SMALL) ? copy(c, p, n)
                 : path of new nodes down to both cut points, sharing blocks
```

## abseil-012 — Answer a read-only question by walking the structure instead of building a trimmed copy

### Generic form
Before:
```text
function ends_with(rope, suffix):
    tail = rope.copy()
    tail.remove_prefix(rope.length - suffix.length)
    return tail == suffix
```
After:
```text
function ends_with(rope, suffix):
    if suffix.length > rope.length: return false
    for block in rope.blocks_from_back():
        if suffix is empty: return true
        k = min(block.length, suffix.length)
        if last k bytes of block != last k bytes of suffix: return false
        suffix = suffix without its last k bytes
    return suffix is empty
```

## abseil-014 — Count across blocks by adding block sizes instead of stepping

### Generic form
Before:
```text
n = 0
while it != end: it = next(it);  n += 1
```
After:
```text
if it.block == end.block: return end.pos - it.pos
n = it.block.count - it.pos
for block between it.block and end.block: n += block.count
return n + end.pos
```

## abseil-017 — Link runs of equivalent waiters so a scan can jump over them

### Generic form
Before:
```text
for w in queue:
    if w.condition() is true: return w
```
After:
```text
w = queue.first
while w != END:
    if w.condition() is true: return w
    w = last_in_run(w).next
function last_in_run(w):
    while w.skip != null:                 # with path compression
        if w.skip.skip != null: w.skip = w.skip.skip
        w = w.skip
    return w
```

## abseil-018 — Sample from a weighted list in constant time

### Generic form
Before:
```text
u = random_real(0, 1)
return first i where cumulative[i] > u          # O(log n)
```
After:
```text
build: scale each weight to p[i] with mean 1
    while a bucket lo with p < 1 and a bucket hi with p >= 1 remain:
        remove both;  alias[lo] = hi
        p[hi] -= 1 - p[lo]                      # return hi to its new class
    left-over buckets: p = 1, alias = itself
draw:
    i = random_int(0, n)                        # 0..n, end excluded
    return random_real(0, 1) < p[i] ? i : alias[i]
# same distribution, different mapping from random numbers
```

## abseil-019 — Accept most samples with one compare by covering the shape with boxes

### Generic form
Before:
```text
x = sqrt(-2 * log(u1)) * cos(2 * PI * u2)       # two draws, three functions
```
After:
```text
loop:
    bits = random_word()
    i = bits & STRIP_MASK
    x = signed_fraction(bits) * edge[i]
    if abs(x) < edge[i + 1]: return x           # inside the box
    if i == 0: return sample_tail(sign of x)
    if point in wedge i is below exp(-x * x / 2): return x
# same distribution, different mapping from random numbers
```

## abseil-020 — Leave extra bits in a match mask until someone asks for the second match

### Generic form
Before:
```text
mask = lanes_equal(tags, want) & 0x8080808080808080
while mask != 0:
    test(lowest_set_bit(mask) / 8)
    mask = mask & (mask - 1)
```
After:
```text
mask = lanes_equal(tags, want)              # 0xFF per match
while mask != 0:
    test(lowest_set_bit(mask) / 8)          # right even on the dirty mask
    mask = mask & 0x8080808080808080        # only when continuing
    mask = mask & (mask - 1)
```

## abseil-021 — Keep a borrowed view and create the owning copy only for temporaries

### Generic form
Before:
```text
wrapper(arg):
    owned = copy(arg)                 # always
    view = view_of(owned)
```
After:
```text
wrapper(arg):
    if arg is a temporary: owned = move(arg);  view = view_of(owned)
    else: view = view_of(arg)
is_owned() = (view.data == owned.data)
```

## abseil-022 — Do expensive bookkeeping only when it can matter

### Generic form
Before:
```text
on_lock(m):
    global_lock();  id = graph.node_for(m);  global_unlock()
    if held is not empty: check_edges(held, id)
    held.push(m, id)
```
After:
```text
on_lock(m):
    if held is not empty:
        global_lock()
        for h in held: h.id = graph.node_for(h)     # created on demand
        check_edges(held, graph.node_for(m))
        global_unlock()
    held.push(m, NO_ID)
```

## abseil-023 — Record "unchanged" instead of copying unmodified state

### Generic form
Before:
```text
save():    for e in entries: saved.append(clone(e.value()))    # initializes e
restore(): for i in 0..entries.length: entries[i].set(saved[i])
```
After:
```text
save():
    for e in entries: saved.append(e.is_modified() ? clone(e.value()) : UNMODIFIED)
restore():
    for i in 0..entries.length:
        if saved[i] != UNMODIFIED: entries[i].set(saved[i])
        else if entries[i].is_modified(): entries[i].set(default_of(entries[i]))
```

## abseil-024 — Purge tombstones in place by relabelling states instead of allocating a new table

### Generic form
Before:
```text
if growth_left == 0:
    new = allocate(2 * n)
    for each element e: insert(new, e)
```
After:
```text
if growth_left == 0:
    if size * 32 <= n * 25:                       # much of the load is tombstones
        relabel: DELETED -> EMPTY, FULL -> PENDING   # 16 bytes per step
        for i in 0..n while tag[i] == PENDING:       # retry i after a swap
            t = first non-full slot on the probe path of element i
            if t is i, or both lie in the first probe group: tag[i] = hash tag
            elif tag[t] == EMPTY: move i -> t; set tag[t]; tag[i] = EMPTY
            else: swap elements i and t; set tag[t]      # look at i again
    else: grow to the next size
```

## abseil-028 — Interpolate an expensive clock from a cheap counter

### Generic form
Before:
```text
now(): return system_clock()
```
After:
```text
now():
    d = cycle_counter() - s.base_cycles
    if d < s.min_cycles_per_sample:            # also false for a step back
        return s.base_ns + ((d * s.ns_scaled_per_cycle) >> 30)
    return resample_under_lock()
# returns a close approximation of the system clock
```

## abseil-029 — Cache a configuration decision at each call site and push updates

### Generic form
Before:
```text
if level <= lookup_level(file_name): log(...)      # pattern match each time
```
After:
```text
static site = { cached = MAX, file, next }         # constant-initialized
if level <= load_relaxed(site.cached):             # usually false
    if slow_is_enabled(site, level): log(...)
slow_is_enabled(site, level):
    if site.cached == MAX: register site and compute its level
    return level <= site.cached
on configuration change: for each site in registry: site.cached = compute(site)
```

## abseil-030 — Do not invalidate a cache for a key that cannot exist

### Generic form
Before:
```text
find(key):
    if r = cache.find(key): return r
    cache = reload();  r = cache.find(key)
    if r is none: cache.clear()
    return r
```
After:
```text
find(key):
    if key < MIN_VALID or key has impossible high bits: return none
    if r = cache.find(key): return r
    cache = reload()
    return cache.find(key)            # keep the fresh data either way
```

## abseil-032 — Permute the tables, not the data

### Generic form
Before:
```text
x = swap_bytes(load(p))
y = T0[byte3(x)] XOR T1[byte2(x)] XOR T2[byte1(x)] XOR T3[byte0(x)]
store(q, swap_bytes(y))
```
After:
```text
x = load(p)                                  # S[k][v] = swap_bytes(Tk[v])
y = S0[byte0(x)] XOR S1[byte1(x)] XOR S2[byte2(x)] XOR S3[byte3(x)]
store(q, y)
```

## abseil-033 — Pack a condition bit above a counter so one compare tests both

### Generic form
Before:
```text
if growth_left > 0 and not has_deleted:
    fast_insert()
else:
    slow_insert()
```
After:
```text
NO_DELETED = 256                       # counter uses the low 8 bits
info = NO_DELETED * no_deleted + growth_left
if info > NO_DELETED:                  # both conditions hold
    info -= 1
    fast_insert()
else:
    slow_insert(info)                  # info == NO_DELETED: full, clean; 0: full, dirty
```

## abseil-034 — Give the first round of a match loop its own branch hint

### Generic form
Before:
```text
for c in candidates(mask):
    if equals(slot[c], key): return c
```
After:
```text
if mask != 0:                        # likely
    do:
        c = lowest_bit(mask)
        if equals(slot[c], key): return c      # likely
        mask = mask & (mask - 1)
    while mask != 0                  # unlikely
```

## abseil-035 — Drop leading zero digits with a bit count and one shift

### Generic form
Before:
```text
len = 1
while len < 8 and n >= POWER_OF_10[len]: len += 1     # unpredictable
write len digits
```
After:
```text
# 0 < n < 100000000; x holds 8 digit values, most significant in the lowest byte
z = trailing_zero_bits(x) rounded down to a multiple of 8
store 8 bytes of (x + 0x3030303030303030) >> z
len = 8 - z / 8
```

## abseil-036 — Compare raw bytes first and normalize only when they differ

### Generic form
Before:
```text
for i in 0..n:
    d = lower(a[i]) - lower(b[i])
    if d != 0: return d
return 0
```
After:
```text
for i in 0..n:
    if a[i] != b[i]:
        d = lower(a[i]) - lower(b[i])
        if d != 0: return d
return 0
```

## abseil-037 — Copy a constant four bytes, advance by the real length

### Generic form
Before:
```text
for c in input:
    if printable(c): out.append(c)
    elif c == '\n': out.append("\\n")
    else: out.append('\\', octal digits of c)
```
After:
```text
# TEXT[c]: 4 bytes, padded; LEN[c]: 1..=4; buffer has 3 spare bytes
for c in input:
    store 4 bytes of TEXT[c] at out
    out += LEN[c]
set_length(out)
```

## abseil-041 — Match the width of a field read to the last write and to the target CPU

### Generic form
Before:
```text
word += SIZE_ONE                  # 8-byte store
seed = load 1 byte at address(word) + 1
cap  = load 1 byte at address(word) + 2
```
After:
```text
w = word + SIZE_ONE               # one register
word = w
seed = (w >> 8) & 255
cap  = (w >> 16) & 255
```

## abseil-045 — Do short byte tests in general registers when crossing to vectors is slow

### Generic form
Before:
```text
v = load 8 bytes into vector register
m = compare lanes(v < END)
mask = move vector to integer(m)        # several cycles on some cores
```
After:
```text
w = load 8 bytes into integer register
mask = w & NOT (w << 7) & 0x8080808080808080    # empty or deleted, no crossing
```

## abseil-047 — Seed each table from a thread-local counter and feed the seed to the hash itself

### Generic form
Before:
```text
seed = random_device()                     # or shared atomic counter
h = hash(key)
pos = start(h XOR seed)
```
After:
```text
thread_local counter = 0                   # constant-initialized
counter += 0xAD53
seed = counter XOR (address(counter) >> 12)
h = hash_with_initial_state(seed, key)
pos = start(h)                             # different order by design
```

## abseil-048 — Return the small thing and let the caller rebuild the big one

### Generic form
Before:
```text
find_or_insert(k) -> { iterator { tag*, slot*, table_info }, inserted }
# four words: written to and read back from the stack
```
After:
```text
find_or_insert(k) -> { slot*, inserted }      # two registers
iterator is built from slot* only if the caller uses it
```

## abseil-049 — Construct directly in the final state

### Generic form
Before:
```text
copy(dst, src):
    dst.word0 = 0;  dst.word1 = 0
    if src.is_tree: dst.set_tree(add_ref(src.tree))
    else: dst.assign_inline(src)
```
After:
```text
copy(dst, src):
    dst.word0 = src.word0;  dst.word1 = src.word1
    if src.is_tree: add_ref(src.tree)
```

## abseil-055 — Replace the division in "size for this load" by shifts that round up

### Generic form
Before:
```text
capacity = ceil(n * 8 / 7)
```
After:
```text
t = n + 1
capacity = round_up(t + (t >> 3) + (t >> 4), BLOCK) - 1
# not equal to the exact value, but never too small for n >= 15
```

## abseil-056 — Split a number into decimal digits inside one register

### Generic form
Before:
```text
function digits8(n):                  # n < 100000000
    for k in 7 down to 0:
        out[k] = '0' + n % 10
        n = n / 10
```
After:
```text
function digits8(n):                  # n < 100000000, little-endian lanes
    x = (n / 10000) | ((n % 10000) << 32)
    q = ((x * 10486) >> 20) & 0x0000007F0000007F         # each / 100
    x = q | ((x - 100 * q) << 16)
    q = ((x * 103) >> 10) & 0x000F000F000F000F           # each / 10
    x = q | ((x - 10 * q) << 8)
    store 8 bytes of x + 0x3030303030303030
```

## abseil-057 — Detect overflow against a stored limit rather than by dividing

### Generic form
Before:
```text
for d in digits:
    if value > MAX / base: return OVERFLOW       # division each round
    value = value * base
    if value > MAX - d: return OVERFLOW
    value += d
```
After:
```text
limit = MAX_OVER_BASE[base]
for d in digits:
    if value > limit: return OVERFLOW
    value = value * base
    if value > MAX - d: return OVERFLOW
    value += d
```

## abseil-058 — Replace a nearly linear integer table by a multiply and shift

### Generic form
Before:
```text
exponent2 = EXPONENT_TABLE[n + 342]          # 651 entries of 2 bytes
```
After:
```text
exponent2 = ((217706 * n) >> 16) - 63         # valid for -342 <= n < 309
```

## abseil-059 — Emit long decimal numbers nine digits at a time from a word array

### Generic form
Before:
```text
while value != 0:
    (value, digit) = long_divide(value, 10)
    push_front(text, digit)
```
After:
```text
chunks = []
while value != 0:
    (value, rest) = long_divide(value, 1000000000)    # drops zero top words
    push_front(chunks, rest)
text = digits of chunks[0], then 9 digits (zero-padded) for each later chunk
```

## abseil-061 — Mix with one wide multiply and fold the halves together

### Generic form
Before:
```text
h ^= x;  h ^= h >> 33;  h *= C1;  h ^= h >> 33;  h *= C2;  h ^= h >> 33
```
After:
```text
p = (h XOR x) * K              # 64 x 64 -> 128 bits
h = high64(p) XOR low64(p)
# a different hash function by design
```

## abseil-062 — Add the length cheaply when the data itself is mixed well

### Generic form
Before:
```text
h = hash_bytes(state, p, len)
h = mix(h, len)                    # another multiply on the chain
```
After:
```text
h = hash_bytes(state + (len << 24), p, len)     # one addition
# different values by design
```

## abseil-063 — Finish with the instruction that already performs the reduction

### Generic form
Before:
```text
r = fold_128_to_64(v)
r = barrett_reduce(r)               # two carry-less multiplies + shifts
```
After:
```text
r = crc_step(0, low64(v))
r = crc_step(r, high64(v))
```

## abseil-064 — Recognize the few divisors that occur in practice

### Generic form
Before:
```text
q = (ticks128(num)) / (ticks128(den))
```
After:
```text
# num = hi seconds + lo ticks, num >= 0, no overflow (checked)
if den == ONE_MILLISECOND:
    q = num.hi * 1000 + num.lo / TICKS_PER_MS
elif den.lo == 0 and den.hi > 0:
    q = num.hi / den.hi
else:
    q = wide_division(num, den)
```

## abseil-065 — Place flag bits so that a combined test becomes one compare

### Generic form
Before:
```text
ok = (v & (EVENT | WRITER)) == WRITER
     and (v & (WAIT | DESIG)) != WAIT
```
After:
```text
# EVENT and WRITER are higher bits than WAIT and DESIG
ok = ((v XOR (WRITER | DESIG)) & (EVENT | WRITER | WAIT | DESIG))
     < (WAIT | DESIG)
```

## abseil-066 — Draw a bounded integer without a division on the common path

### Generic form
Before:
```text
limit = 2^N - (2^N mod range)
repeat: x = random_bits() until x < limit
return x mod range
```
After:
```text
if range is a power of two: return random_bits() & (range - 1)
p = wide(random_bits()) * range
if low(p) < range:                      # rare
    threshold = (2^N - range) mod range
    while low(p) < threshold: p = wide(random_bits()) * range
return high(p)
# same uniform distribution, different mapping from random bits
```

## abseil-067 — Compile the slow paths once and describe each type with a small table of facts

### Generic form
Before:
```text
template<T> insert(k):
    if find(k): return
    if growth_left == 0:
        ... 200 lines of resize code, one copy per T ...
```
After:
```text
template<T> insert(k):
    if find(k): return
    slot = prepare_insert(table, FACTS<T>, hash)   # one shared copy
    construct(slot, k)
FACTS<T> = { slot_size, align_mask, hash_slot, transfer }
```

## abseil-068 — Convert arguments to one canonical type before entering generic code

### Generic form
Before:
```text
template<K> find_large(K const& key):     # one copy per key spelling
    h = hash(key)                          # each re-derives data and length
    ... equals(slot, key) ...
```
After:
```text
template<K> find(K const& key):           # thin, inlined
    return find_large(as_view(key))        # integers, pointers: as raw words
find_large(view key):                     # one copy
    h = hash(key)
    ... equals(slot, key) ...
```

## abseil-071 — Pick the mask type whose width has the instruction you want

### Generic form
Before:
```text
mask: 16-bit = movemask(tags == want)
while mask != 0:
    use(lowest_bit(mask))
    mask = 16-bit(mask & (mask - 1))        # subtract, and, truncate
```
After:
```text
mask: 32-bit = movemask(tags == want)        # upper half already zero
while mask != 0:
    use(lowest_bit(mask))
    mask = mask & (mask - 1)                 # one instruction
```

## abseil-073 — Check that outlining a slow path does not cost the fast path

### Generic form
Before:
```text
inline append(x):
    if fits: store(x);  return
    ... 40 lines of slow code at every call site ...
```
After:
```text
inline append(x):
    if fits: store(x);  return
    return append_slow(x)          # not inlined, same signature, tail call
```

## abseil-077 — Let inline assembly accept memory operands

### Generic form
Before:
```text
asm("prefetchw (%0)" : register = base + index)     # add, then prefetch
```
After:
```text
asm("prefetchw %0" : memory = [base + index])       # one instruction
```

## abseil-078 — Do not emit clean-up for states that cannot occur

### Generic form
Before:
```text
r = call()
if r is error: return r.error
use(r.value)
at each later exit: if r is ok: destroy(r.value) else: release(r.error)
```
After:
```text
r = call()                              # no automatic clean-up
if r is error: return move(r.error)
use(r.value)
at each later exit: destroy(r.value)    # nothing at all for trivial types
```

## abseil-079 — Move instructions from the call site into the callee

### Generic form
Before:
```text
log(file, line, SEVERITY_ERROR).write(address(value), KIND_TEXT)
```
After:
```text
log_error(file, line)            # severity is part of the function
write_text(message, value)       # by value; kind is part of the function
```

## abseil-080 — Identify a type by the address of a static object

### Generic form
Before:
```text
if type_name(a) == type_name(b): ...          # string compare
```
After:
```text
id(T) = address of a static byte that belongs to T
if id(a) == id(b): ...
```

## abseil-081 — Filter hash table candidates with a dense array of 7-bit tags, a group at a time

### Generic form
Before:
```text
i = hash(key) mod n
while slot[i].state != EMPTY:
    if slot[i].key == key: return i
    i = (i + 1) mod n
return NOT_FOUND
```
After:
```text
h = hash(key);  want = h & 127;  pos = (h >> 7) mod n
loop:
    tags = load GROUP tag bytes at pos (wrapping)
    for bit in positions where tags == want:
        i = (pos + bit) mod n
        if slot[i].key == key: return i
    if any tag in tags == EMPTY: return NOT_FOUND
    pos = next group position
```

## abseil-082 — Choose sentinel byte values so every state test is one instruction

### Generic form
Before:
```text
EMPTY = 0, DELETED = 1, END = 2, FULL = 3   # hash bits kept elsewhere
is_full(b)              = (b == FULL)
is_empty_or_deleted(b)  = (b == EMPTY) or (b == DELETED)
full_mask(group)        = lanes_equal(group, FULL)
```
After:
```text
EMPTY = -128, DELETED = -2, END = -1, FULL = 0..=127 (the hash bits)
is_full(b)              = (b >= 0)
is_empty_or_deleted(b)  = (b < END)
full_mask(group)        = NOT sign_bits(group)
```

## abseil-083 — Search eight bytes with integer arithmetic and accept rare false hits

### Generic form
Before:
```text
hits = []
for k in 0..8:
    if tags[k] == want: hits.append(k)
```
After:
```text
word = load 8 tag bytes little-endian;  LOW = 0x0101..01;  HIGH = 0x8080..80
x = word XOR (LOW * want)
mask = (x - LOW) & NOT x & HIGH      # wrapping 64-bit arithmetic
hits = [bit_index / 8 for each set bit in mask]
# superset of the exact hits: may add a byte whose tag is want XOR 1,
# just above a real hit; caller compares the full key anyway
```

## abseil-084 — Change letter case with one range check and an XOR so compilers can vectorize it

### Generic form
Before:
```text
for i in 0..n:
    out[i] = LOWER_TABLE[in[i]]
```
After:
```text
for i in 0..n:
    u = (in[i] - ('A' + 128)) mod 256             # letters become -128..=-103
    is_upper = as_signed_byte(u) < -128 + 26
    out[i] = in[i] XOR (is_upper ? 32 : 0)
```

## abseil-085 — Use the checksum instruction as a cheap mixer and break its linearity

### Generic form
Before:
```text
# 17 <= len <= 32
h = mix(load8(p) ^ K1, load8(p + 8) ^ state)
h = mix(load8(p + len - 16) ^ K2, load8(p + len - 8) ^ h)
```
After:
```text
# 17 <= len <= 32; a, b = first two words, c, d = last two words
x = crc(crc(state, a), d)
y = crc(crc(byteswap(state), c), b)
h = fold_multiply(K - x, y - K)        # non-linear step, fills the high bits
# a different hash function by design
```

## abseil-086 — Hash long inputs with cipher rounds in independent lanes

### Generic form
Before:
```text
for each 32-byte block:
    s0 = mix(load8(p) ^ K1, load8(p + 8) ^ s0)
    s1 = mix(load8(p + 16) ^ K2, load8(p + 24) ^ s1)
```
After:
```text
# len > 64
while len > 64:
    s0 = aes_dec(s0 + load16(p));       s1 = aes_dec(s1 + load16(p + 16))
    s2 = aes_enc(s2 + load16(p + 32));  s3 = aes_enc(s3 + load16(p + 48))
    p += 64;  len -= 64
if len > 32: absorb the first 32 remaining bytes into s0, s1
absorb the last 32 bytes of the input into s2, s3
h = combine(s0, s1, s2, s3)            # different function by design
```

## abseil-087 — Hash arrays of plain values as one block of bytes

### Generic form
Before:
```text
for x in array: h = combine(h, x)
h = combine(h, array.length)
```
After:
```text
if bytes_define_equality(type):
    h = hash_bytes(h, array.data, array.length * SIZE)
else:
    for x in array: h = combine(h, x)
h = combine(h, array.length)
# different hash values by design
```

## abseil-088 — Clone the first bytes of a circular array after its end so block loads never wrap

### Generic form
Before:
```text
function read_group(pos):
    for k in 0..GROUP:
        out[k] = a[(pos + k) mod n]
function write(i, v):
    a[i] = v
```
After:
```text
# a has n + GROUP - 1 entries, n >= GROUP - 1
function read_group(pos):            # pos in 0..n
    out = load GROUP entries at a + pos
function write(i, v):
    a[i] = v
    j = (i < GROUP - 1) ? i + n : i  # second store is harmless when not cloned
    a[j] = v
```

## abseil-089 — Let tiny tables fill completely and cap only large ones

### Generic form
Before:
```text
max_load(n) = n * 7 / 8
```
After:
```text
max_load(n):
    if n < half a group: return n          # one group always shows an empty tag
    if n <= 4 * GROUP - 1: return n - 1    # keep one empty slot to stop searches
    return n - n / 8
```

## abseil-090 — Keep the low part of a counter inline and visit the rest once every 128 steps

### Generic form
Before:
```text
struct Header { size: 8 bytes, growth_left: 8 bytes, ... }
insert: size += 1
erase:  size -= 1
```
After:
```text
# size = hi * 128 + lo, lo in 0..=255; lo == 0 only when size == 0
insert:
    if lo == 255: hi += 1; lo = 128
    else: lo += 1
erase:
    lo -= 1
    if lo == 0 and hi > 0: hi -= 1; lo = 128
is_empty: lo == 0                    # never needs the cold part
```

## abseil-092 — Move whole elements with a block copy when the type allows it

### Generic form
Before:
```text
for i in 0..n:
    construct(dst[i], move(src[i]))
    destroy(src[i])
```
After:
```text
if type is trivially relocatable:
    copy n * SIZE bytes from src to dst      # SIZE fixed: 4, 8, 16, 24, 32
else:
    for i in 0..n: relocate(dst[i], src[i])
```

## abseil-095 — Size the inline buffer to fill the bytes that exist anyway

### Generic form
Before:
```text
struct SmallVec<T, N> { size; union { T inline[N]; { T* ptr; capacity } } }
```
After:
```text
effective_N = max(N, floor(sizeof{ptr, capacity} / sizeof(T)))
struct SmallVec<T, N> { size; union { T inline[effective_N]; { ptr; capacity } } }
```

## abseil-096 — Build a queue from linked blocks whose size grows to a limit

### Generic form
Before:
```text
push(x): if full: copy all elements into a buffer twice as large
         buffer[(head + size) mod capacity] = x;  size += 1
```
After:
```text
push(x):
    if tail.pos == tail.block.end:
        n = min(MAX_BLOCK, max(MIN_BLOCK, grow(tail.block.size)))
        link a new block of n elements after tail.block
    *tail.pos = x;  tail.pos += 1;  size += 1
```

## abseil-097 — Compute the checksum in the same pass that copies the data

### Generic form
Before:
```text
copy(dst, src, n)
crc = checksum(src, n)
```
After:
```text
for each 64-byte block at p in every stream:
    crc[s] = step(crc[s], block)
    store block to dst + p              # whole line, after computing
crc = merge(crc)
```

## abseil-099 — Split a wide field to get rid of tail padding

### Generic form
Before:
```text
struct Duration { int64 seconds; uint32 ticks }          # 16 bytes
```
After:
```text
struct Duration { uint32 seconds_lo, seconds_hi; uint32 ticks }   # 12 bytes
seconds(d) = join(d.seconds_lo, d.seconds_hi)            # one load
```

## abseil-101 — Store the common result inside the pointer word

### Generic form
Before:
```text
struct Result { code; string message; list details }   # copied everywhere
```
After:
```text
word rep
make_code(c):  rep = (c << 2) | 1          # inline
make_full(p):  rep = address(p)            # aligned, so bit 0 is clear
is_ok():       rep == OK_CONSTANT
copy():        if (rep & 1) == 0: atomic_add(pointer(rep).refs, 1)
```

## abseil-103 — Replace a pointer to common metadata by a small index

### Generic form
Before:
```text
struct Option { name*; type_name*; flags; value }
type_name(o): return o.type_name
```
After:
```text
struct Option { name*; type_id : 5 bits; flags; value }
type_name(o):
    if o.type_id != CUSTOM: return COMMON_NAMES[o.type_id]
    return text after the first zero byte of o.name     # "name\0type\0"
```

## abseil-105 — Double small arrays, grow large ones by a quarter

### Generic form
Before:
```text
new_capacity = 2 * capacity
```
After:
```text
if capacity < 512:
    new_capacity = 2 * capacity
else:
    new_capacity = round_up(capacity + capacity / 4, BLOCK)
```

## abseil-107 — Take worst-case scratch space from the stack in size steps

### Generic form
Before:
```text
buffer = heap_allocate(words_needed)
use(buffer)
heap_free(buffer)
```
After:
```text
function with_scratch(words, use):
    step = ceil(words / 128)                 # 512-byte steps, words >= 1
    switch step:
        case 1: call_with_frame<128>(use)     # each one not inlined
        case 2: call_with_frame<256>(use)
        ...
        case 5: call_with_frame<640>(use)
```

## abseil-112 — Skip the atomic decrement when you are the only owner

### Generic form
Before:
```text
function release(obj):
    if atomic_sub(obj.count, 1) == 1: destroy(obj)
```
After:
```text
function release(obj):                       # sole ownership is likely
    if atomic_load_acquire(obj.count) == 1
       or atomic_sub(obj.count, 1) == 1:
        destroy(obj)
function release_shared(obj):                # sharing is likely
    if atomic_sub(obj.count, 1) == 1: destroy(obj)
```

## abseil-114 — Spin for a target time, not for a fixed number of rounds

### Generic form
Before:
```text
for i in 0..1500:
    if try_lock(): return
sleep_until_woken()
```
After:
```text
if spin_count == 0:                            # first contention only
    t = fastest of 4 timed runs of 4096 rounds on a held dummy lock
    spin_count = clamp(4096 * TARGET / t, 500, 12000)     # 1 if one CPU
for i in 0..spin_count:
    if try_lock(): return
sleep_until_woken()
```

## abseil-116 — Retry the atomic while the only competition is harmless

### Generic form
Before:
```text
v = load(m)
if (v & BLOCKS_READER) == 0 and cas(m, v, v + ONE_READER): return
lock_shared_slow(m)
```
After:
```text
v = load(m)
while (v & BLOCKS_READER) == 0:
    if cas_weak(m, v, v + ONE_READER): return    # updates v on failure
return lock_shared_slow(m)
```

## abseil-117 — Remember that a wake-up is already under way

### Generic form
Before:
```text
unlock(m):
    m.held = false
    if m.has_waiters: wake_one(m)          # on every release
```
After:
```text
unlock(m):
    if m.has_waiters and not m.waker_pending:
        m.waker_pending = true
        release and wake_one(m)
    else:
        release
woken thread, on acquiring or on going back to sleep: m.waker_pending = false
```

## abseil-119 — Release with an exchange so that no waiter is missed

### Generic form
Before:
```text
v = load(word)
store(word, FREE)                 # a waiter may have registered in between
if v has waiter mark: wake()
# sleepers use a timeout as a safety net
```
After:
```text
v = atomic_exchange(word, FREE)
if v has waiter mark: wake()
# sleepers can sleep without a timeout
```

## abseil-121 — Count down with an atomic and take the lock only for the last one

### Generic form
Before:
```text
decrement():
    lock(m);  count -= 1;  unlock(m)       # wakes or re-checks the waiter
wait():
    lock(m);  await(count == 0);  unlock(m)
```
After:
```text
decrement():
    if atomic_sub(count, 1) == 1:          # was the last
        lock(m);  done = true;  unlock(m)
wait():
    lock(m);  await(done);  unlock(m)
```

## abseil-125 — Store the allocation size in the spare values of a one-byte type tag

### Generic form
Before:
```text
struct Node { length, refcount, type: 1 byte, capacity: 4 bytes }
is_data(n) = n.type == EXTERNAL or n.type == BLOCK
```
After:
```text
struct Node { length, refcount, tag: 1 byte }
size_to_tag(s) = s <= 512  ? BASE + s / 8
               : s <= 8192 ? BASE + 64 + (s - 512) / 64
               :             BASE + 184 + (s - 8192) / 4096
is_data(n) = n.tag >= EXTERNAL        # EXTERNAL directly below BLOCK values
```

## abseil-126 — Choose the kernel at run time once, with a good default for unknown CPUs

### Generic form
Before:
```text
switch cpu_model():
    case A: return Kernel(streams 3, 0)
    case B: return Kernel(streams 3, 2)
    default: return SingleStreamKernel
```
After:
```text
switch cpu_model():
    case A: return Kernel(streams 3, 0)
    case B: return Kernel(streams 3, 2)
    default:
        if has(WIDE_VECTOR) and has(CARRYLESS_MULTIPLY): return Kernel(streams 3, 2)
        if has(CARRYLESS_MULTIPLY): return Kernel(streams 3, 1)
        return SingleStreamKernel
```
