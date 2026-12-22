# Before/after examples for luajit cards (70 cards)

Each `## <card id>` section holds one or more examples. A "Generic form" example is language-neutral pseudocode of the technique; the others are real changes, cut down to the lines that show the technique and distilled from the cited commits, not verbatim. Fetch one card's examples with:
awk '/^## luajit-NNN /{p=1;print;next} /^## /{p=0} p' luajit.md

## luajit-001 — Hash a fixed number of samples from a long key

### Generic form
Before:
```text
function hash(key, len):
    h = len
    for i in 0..len:
        h = mix(h, key[i])
    return h
```
After:
```text
// differs by design: another hash value, less data read
function hash(key, len):
    h = len
    if len >= 4:
        a = load32(key)
        b = load32(key + (len >> 1) - 2)
        c = load32(key + (len >> 2) - 1)
        d = load32(key + len - 4)
    else if len > 0:
        a = key[0]; b = key[len >> 1]; c = 0; d = key[len - 1]
    else: return h
    return mix(mix(mix(mix(h, a), b), c), d)
```

## luajit-002 — Use a cheap hash first and a strong one only for crowded buckets

### Generic form
Before:
```text
function bucket_for(key):
    return table[strong_hash(seed, key) & mask]
```
After:
```text
function bucket_for(key):
    b = table[sparse_hash(seed, key) & mask]
    if b.crowded:                      // rare
        return table[strong_hash(seed, key) & mask]
    return b

function after_insert(b):
    if b.length > 32 and not b.crowded:
        b.crowded = true
        move_all_entries_by_strong_hash(b)
```

## luajit-003 — Find free slots with one pointer that only moves down

### Generic form
Before:
```text
function find_free(nodes):
    for i in 0..nodes.length:        // from the start each time
        if nodes[i] is unused: return i
    return NONE
```
After:
```text
// table.free_top starts at nodes.length; nodes are only freed
// by a rebuild, which resets free_top
function find_free(table):
    while table.free_top > 0:
        table.free_top -= 1
        if table.nodes[table.free_top] is unused:
            return table.free_top
    return NONE                      // caller rebuilds the table
// differs by design: returns the highest free slot
```

## luajit-004 — Choose an array size from a power-of-two histogram of the keys

### Generic form
Before:
```text
size = max_key(keys)              // sparse keys waste memory
```
After:
```text
// bins[b] counts keys k with 2^(b-1) < k <= 2^b; bins[0]: k = 1
function best_array_size(bins, total):
    best = 0; sum = 0; b = 0
    while b < bins.length and total * 2 > (1 << b):
        sum += bins[b]
        if sum * 2 > (1 << b): best = 1 << b
        b += 1
    return best                   // over half of 1..=best is used
```

## luajit-008 — Search only items of the same kind, and stop where no match can be

### Generic form
Before:
```text
for i in reversed(0..items.length):
    if items[i].op == op and items[i].a == a and items[i].b == b:
        return i
return append(op, a, b)
```
After:
```text
// item i may only refer to items below i
limit = max(a, b)
i = newest[op]                       // -1 if there is none
while i > limit:
    if items[i].a == a and items[i].b == b: return i
    i = items[i].previous            // same op, older
i = append(op, a, b)
items[i].previous = newest[op]
newest[op] = i
return i
```

## luajit-009 — Generate in reverse so that unused work never appears

### Generic form
Before:
```text
changed = true
while changed:                       // repeats until stable
    changed = false
    for op in ops:
        if not op.effect and count_uses(ops, op) == 0:
            ops.remove(op); changed = true
for op in ops: emit(op)
```
After:
```text
// ops[i] refers only to operations with a smaller index
for i in reversed(0..ops.length):
    op = ops[i]
    if not op.effect and not op.needed: continue
    for j in op.operands: ops[j].needed = true
    emit_in_front(op)
```

## luajit-011 — Assume the common case and redo the pass when it fails

### Generic form
Before:
```text
renames = count_renames(ops)           // a full extra pass
buffer = allocate(ops.length + renames)
assemble(ops, buffer)
```
After:
```text
reserve = 1                            // enough in most cases
loop:
    buffer = allocate(ops.length + reserve)
    needed = assemble(ops, buffer)     // stops writing if full
    if needed <= reserve: break
    reserve = needed
```

## luajit-012 — Use simple facts to prove that two accesses are independent

### Generic form
Before:
```text
// any write in between forces a new load
a = t.x
u.y = 5
b = t.x                               // loaded again
```
After:
```text
function may_alias(p, q):
    if p.key and q.key are constants and p.key != q.key:
        return false
    if p.object is new and q.object is new:
        return p.object is q.object
    if p.object is new and not stored_between(p.object, q.object):
        return p.object is q.object
    return true
// here the keys x and y differ, so b = a
```

## luajit-013 — Look up before you insert if the insert may be redirected

### Generic form
Before:
```text
slot = table.find_or_insert(key)     // may grow the table
if slot is empty and table.has_store_handler:
    table.store_handler(key, value)  // the new slot stays empty
else:
    slot.value = value
```
After:
```text
slot = table.find(key)               // read only
if slot is none:
    if table.has_store_handler:
        table.store_handler(key, value)
        return
    slot = table.insert(key)
slot.value = value
```

## luajit-014 — Keep memory pre-initialised instead of clearing it at each use

### Generic form
Before:
```text
function enter(frame, nargs, nparams, frame_size):
    for i in nargs..frame_size:     // clears every slot, each call
        frame[i] = NIL
```
After:
```text
// precondition: the stack is filled with valid values when it
// is allocated or grown; code writes locals before reading them
// differs by design: slots above nparams hold stale values
function enter(frame, nargs, nparams, frame_size):
    for i in nargs..nparams:        // usually empty
        frame[i] = NIL
```

## luajit-015 — Borrow input memory and copy only on the first write

### Generic form
Before:
```text
function set(buf, data, len):
    buf.data = allocate(len)
    copy(buf.data, data, len)
    buf.used = len; buf.capacity = len
```
After:
```text
function set(buf, data, len, owner):
    buf.data = data                // no copy
    buf.used = len; buf.capacity = len    // no room left
    buf.borrowed = true
    buf.owner = owner              // keeps the source alive

function grow(buf, extra):
    if buf.borrowed: take_private_copy(buf, extra)
    else: enlarge(buf, extra)
```

## luajit-017 — Save only the slots that differ from what is already stored

### Generic form
Before:
```text
snapshot = copy of all slots           // at each guard
```
After:
```text
// recorded once, used only if the guard fails
function take_snapshot(slots, loaded, live):
    list = []
    for s in 0..slots.length:
        if slots[s] is NONE: continue            // not touched
        if slots[s] is loaded[s]: continue       // unchanged
        if not live[s]: continue                 // never read again
        list.push((s, slots[s]))
    return list
```

## luajit-018 — Remove a guard when nobody needs what it protects

### Generic form
Before:
```text
t = a * b
if overflowed(t): leave()             // keeps t alive
// t is not used below
```
After:
```text
// each operation has a flag: guard = NONE, WEAK or STRONG
if op.result is unused and op.guard != STRONG:
    skip(op)                          // removes the check as well
```

## luajit-020 — Swap the meaning of a mark instead of clearing all marks

### Generic form
Before:
```text
for obj in all_objects: obj.marked = false      // extra pass
mark_reachable()
for obj in all_objects:
    if not obj.marked: free(obj)
```
After:
```text
// new objects get mark = current; marking sets mark = REACHED
mark_reachable()
old = current
current = other(current)          // one assignment
for obj in all_objects:           // can run in small steps
    if obj.mark == old: free(obj)
    else: obj.mark = current      // reached, or created since
```

## luajit-021 — Record the changed container once, not each stored value

### Generic form
Before:
```text
function store(table, i, value):
    table.slots[i] = value
    if scanning and table.scanned and value is unvisited:
        visit(value)               // for each stored value
```
After:
```text
function store(table, i, value):
    table.slots[i] = value
    if table.scanned:              // one bit test
        table.scanned = false
        rescan_list.push(table)    // once per round
```

## luajit-022 — Keep one copy of each string and compare by address

### Generic form
Before:
```text
function find(node, key):
    h = hash(key)                       // each time
    for n in node.chain(h):
        if equal_bytes(n.key, key): return n.value
```
After:
```text
function intern(text):                  // at creation
    h = hash(text)
    for s in strings.chain(h):
        if equal_bytes(s.text, text): return s
    return strings.add(text, h)         // stores h in the object

function find(node, key):               // key is interned
    for n in node.chain(key.hash):
        if n.key is key: return n.value // same address
```

## luajit-024 — Remember that an optional entry is missing

### Generic form
Before:
```text
function get_handler(type, event):
    return type.handlers.find(event)   // nearly always missing
```
After:
```text
function get_handler(type, event):     // event in 0..8
    if type.absent & (1 << event): return NONE
    h = type.handlers.find(event)
    if h is NONE: type.absent |= 1 << event
    return h

function set_handler(type, event, h):
    type.handlers.set(event, h)
    type.absent = 0                    // forget all negatives
```

## luajit-028 — Store the compiled form of a source file

### Generic form
Before:
```text
program = parse(read_file("app.src"))     // on every start
```
After:
```text
// build step, once
write_file("app.bin", serialize(parse(read_file("app.src")), strip = true))

// on every start
program = deserialize(read_file("app.bin"))
```

## luajit-030 — Give equal constants the same index

### Generic form
Before:
```text
function same_value(a, b):
    return a.is_constant and b.is_constant
        and a.type == b.type and a.value == b.value
```
After:
```text
function add_constant(type, value):
    for ref in chain_of(type):          // usually short
        if constants[ref].value == value: return ref
    return append_constant(type, value)

function same_value(ref_a, ref_b): return ref_a == ref_b
```

## luajit-031 — Recompute a cheap value instead of saving and reloading it

### Generic form
Before:
```text
k = load_constant(BIG_ADDRESS)
save(slot, k)                      // registers are needed
... long code ...
k = load(slot)
```
After:
```text
k = load_constant(BIG_ADDRESS)
... long code reuses k's register ...
k = load_constant(BIG_ADDRESS)     // recreated, nothing saved
// or, if another register still holds a near-by constant:
k = other + (BIG_ADDRESS - OTHER_ADDRESS)
```

## luajit-032 — Widen the specialisation key when variants multiply

### Generic form
Before:
```text
function compiled_for(fn):
    return cache.get_or_compile(key = fn)     // each closure
```
After:
```text
// 3-bit saturating counter per code body
function on_create_closure(body):
    if body.created < 7: body.created += 1

function compiled_for(fn):
    if fn.body.created >= 3:
        return cache.get_or_compile(key = fn.body)
    return cache.get_or_compile(key = fn)
```

## luajit-033 — Remember recent results of a recursive analysis in a few slots

### Generic form
Before:
```text
function can_narrow(node, depth):
    if node is leaf: return leaf_ok(node)
    if depth > LIMIT: return false
    return can_narrow(node.left, depth + 1)
        and can_narrow(node.right, depth + 1)
```
After:
```text
function can_narrow(node, depth):
    for slot in cache:                        // 16 slots
        if slot.node is node: return slot.result
    if node is leaf: return leaf_ok(node)
    if depth > LIMIT: return false            // not stored
    r = can_narrow(node.left, depth + 1)
        and can_narrow(node.right, depth + 1)
    cache[next % 16] = (node, r); next += 1
    return r
// differs by design: a hit can succeed beyond the depth limit
```

## luajit-036 — Match rewrite rules through a hash table computed at build time

### Generic form
Before:
```text
if op == ADD and right is CONSTANT: return fold_add(...)
if op == MUL and right is CONSTANT: return fold_mul(...)
if op == SUB and left is NEG: return fold_sub_neg(...)
// ... several hundred more tests
```
After:
```text
// RULES and hash() are generated at build time
key = (op << 14) | (kind(left) << 7) | kind(right)
for mask in [EXACT, ANY_RIGHT, ANY_LEFT, ANY_BOTH]:
    k = key | mask                 // wildcard fields: all ones
    h = hash(k)
    if RULES[h].key == k: return RULES[h].action(left, right)
    if RULES[h + 1].key == k: return RULES[h + 1].action(left, right)
return NO_RULE
```

## luajit-039 — Predict the common case from the source, run a fast version, revert if wrong

### Generic form
Before:
```text
// general protocol: a call and a key search per element
iter, state, key = make_iterator(collection)
loop:
    key, value = iter(state, key)   // finds key again, then steps
    if key is END: break
    body(key, value)
```
After:
```text
iter, state, key = make_iterator(collection)
if iter is builtin_next and collection is plain:   // one check
    for slot in 0..collection.slot_count:
        if collection.used(slot):
            body(collection.key(slot), collection.value(slot))
else:
    run_general_loop(iter, state, key)             // the before version
```

## luajit-043 — Test at the bottom of the loop and enter through one check

### Generic form
Before:
```text
loop:
    if not (i < n): goto done
    body(i)
    i += 1
    goto loop
done:
```
After:
```text
if i < n:
    do:
        body(i)
        i += 1
    while i < n
```

## luajit-048 — Return to the general path when a rare phase needs full state

### Generic form
Before:
```text
loop:
    work_in_registers()
    if collector_due():
        write_all_registers_to_stack()     // code at each check
        collector_step()
        reload_registers()
```
After:
```text
loop:
    work_in_registers()
    if collector_due():
        if collector_step_simple() needs full state:
            leave_to_interpreter()         // restores the state
```

## luajit-049 — Index two related arrays around one midpoint

### Generic form
Before:
```text
struct Ref: is_constant: bool, index: 16-bit
function get(r):
    if r.is_constant: return constants[r.index]
    return instructions[r.index]
```
After:
```text
BIAS = 32768
// constants: BIAS-1, BIAS-2, ...   instructions: BIAS, BIAS+1, ...
function is_constant(ref): return ref < BIAS
function get(ref): return items[ref - lowest_index]
```

## luajit-052 — Pass on what an earlier stage has already checked

### Generic form
Before:
```text
function enter(stage):
    if stack_space() < stage.needed: grow_stack()
    run(stage)
```
After:
```text
// decided once, when a stage is linked behind its parent
if stage.needed > parent.verified:
    stage.checks = true
    stage.verified = stage.needed
else:
    stage.checks = false
    stage.verified = parent.verified
```

## luajit-054 — Start fetching the next item while the current one is still finishing

### Generic form
Before:
```text
while i < n:
    result = compute(item)
    store(result)
    i += 1
    item = load(i)          // the core waits here
```
After:
```text
while i < n:
    if i + 1 < n:
        next = load(i + 1)  // starts now, overlaps the work below
    result = compute(item)
    store(result)
    i += 1
    item = next
```

## luajit-056 — Write a value with one store of the width that will be read

### Generic form
Before:
```text
store32(slot + 0, low)
store32(slot + 4, high)
v = load64(slot)              // spans two pending stores: stall
```
After:
```text
store64(slot, (high << 32) | low)   // little-endian layout
v = load64(slot)              // forwarded from the store
```

## luajit-058 — Choose registers and constants that encode in fewer bytes

### Generic form
Before:
```text
// hot values sit in registers that need a prefix byte,
// and the hot field is far from the base
base = r12
load a, [base + 400]          // long offset
```
After:
```text
// hot values get the short registers, hot fields come first
base = rbx
load a, [base + 16]           // one-byte offset
```

## luajit-059 — Align a small loop only when its final size justifies it

### Generic form
Before:
```text
code = emit_loop(align = none)
```
After:
```text
code = emit_loop(align = none)
if code.size <= 128:                  // short jump range
    code = emit_loop(align = 16)      // one retry at most
```

## luajit-060 — Compare strings one machine word at a time

### Generic form
Before:
```text
function equal(a, b, len):
    for i in 0..len:
        if a[i] != b[i]: return false
    return true
```
After:
```text
// precondition: both buffers can be read up to 3 bytes past len
function equal(a, b, len):
    i = 0
    while i < len:
        diff = load32_le(a + i) ^ load32_le(b + i)
        if diff != 0:
            left = len - i
            // bytes past the end do not count
            return left < 4 and (diff << (32 - 8 * left)) == 0
        i += 4
    return true                      // shifts keep 32 bits
```

## luajit-062 — Merge an operation into its user only if nobody else needs it

### Generic form
Before:
```text
// two instructions where one would do
t = x >> 5
field = t & 0x3F
// one load repeated for two users
a = p + memory[q]
b = r * memory[q]
```
After:
```text
field = extract_bits(x, start = 5, count = 6)
v = memory[q]                     // two users: load once
a = p + v
b = r * v
```

## luajit-064 — Carry integers as integers next to a floating-point number type

### Generic form
Before:
```text
function add(a, b):
    return as_float(a) + as_float(b)
index = float_to_int(x)       // conversion before every access
```
After:
```text
// precondition: both are 32-bit integers, or fall through
function add(a, b):
    if is_int(a) and is_int(b):
        r = a + b             // computed with an overflow check
        if r >= -2147483648 and r <= 2147483647: return r
    return as_float(a) + as_float(b)
// integers are used as an index without a conversion
```

## luajit-065 — Round to an integer by masking the bits of the float

### Generic form
Before:
```text
function trunc(x):
    // valid for abs(x) < 2^52; a chain of dependent operations
    y = abs(x)
    r = (y + TWO_52) - TWO_52       // rounds to nearest
    if r > y: r -= 1.0
    return copy_sign(r, x)
```
After:
```text
function trunc(x):
    bits = bits_of(x)               // unsigned 64-bit
    e = ((bits >> 52) & 0x7FF) - 1023
    if e < 0: return copy_sign(0.0, x)
    if e >= 52: return x            // whole, infinite or NaN
    fraction = (1 << (52 - e)) - 1
    return float_of(bits & ~fraction)
```

## luajit-066 — Convert float to integer by adding a large constant

### Generic form
Before:
```text
function to_int32(x):
    r = round_half_even(x)
    r = r - floor(r / 4294967296.0) * 4294967296.0
    if r >= 2147483648.0: r -= 4294967296.0
    return int(r)
```
After:
```text
BIAS = 6755399441055744.0           // 2^52 + 2^51
function to_int32(x):
    // precondition: abs(x) < 2^51, rounding mode is nearest-even
    return signed_low_32_bits(bits_of(x + BIAS))
```

## luajit-067 — Convert once and let a sentinel carry the failure

### Generic form
Before:
```text
if x == floor(x) and x >= -2147483648.0 and x <= 2147483647.0:
    i = int(x)
    if i >= 0 and i < size:
        use(array[i])
```
After:
```text
function checked_int(x):             // 64-bit result
    i = to_int32(x)                  // any value if out of range
    if float(i) == x: return zero_extend(i)
    return 0x80000000                // sentinel in the low half

// the sentinel fails this test, as negative numbers do
i = checked_int(x)
if i < size: use(array[i])           // size <= 0x80000000
```

## luajit-070 — Fold chains of masks and shifts into one mask and one shift

### Generic form
Before:
```text
a = ((x & 0xFF00) >> 8) & 0xFF
b = (y >> 24) & 0xFF              // y is unsigned 32-bit
c = (z | 0x0F) & 0xF0
```
After:
```text
a = (x >> 8) & 0xFF
b = y >> 24                       // the shift cleared the rest
c = z & 0xF0                      // the OR bits were masked off
```

## luajit-071 — Build a random float by filling the mantissa bits

### Generic form
Before:
```text
function random_unit(r):       // r: 64 random bits
    return float(r >> 12) / 4503599627370496.0      // 2^52
```
After:
```text
function random_unit(r):       // r: 64 random bits
    bits = (r & 0x000FFFFFFFFFFFFF) | 0x3FF0000000000000
    return float_of(bits) - 1.0
// differs by design: uses the low 52 bits, not the high 52
```

## luajit-072 — Print integers from the front, in groups, by multiplication

### Generic form
Before:
```text
function write_uint(out, n):
    tmp = []
    do:
        tmp.push('0' + n % 10); n = n / 10
    while n > 0
    for i in reversed(0..tmp.length): out.append(tmp[i])
```
After:
```text
function write_group(out, v, width):   // v < 10000, 1..=4 digits
    if width >= 4: d = (v * 8389) >> 23; out.append('0' + d); v -= d * 1000
    if width >= 3: d = (v * 41) >> 12;   out.append('0' + d); v -= d * 100
    if width >= 2: d = (v * 103) >> 10;  out.append('0' + d); v -= d * 10
    out.append('0' + v)

function write_uint(out, n):            // n < 100000000
    high = n / 10000; low = n - high * 10000
    if high > 0:
        write_group(out, high, digits(high))
        write_group(out, low, 4)
    else: write_group(out, low, digits(low))   // digits(0) = 1
```

## luajit-075 — Hold decimal big numbers in limbs of a large power of ten

### Generic form
Before:
```text
digits = [d0, d1, d2, ...]              // one decimal digit each
function times_two(digits):
    carry = 0
    for i in 0..digits.length:
        v = digits[i] * 2 + carry
        carry = v >= 10 ? 1 : 0
        digits[i] = v - carry * 10
    if carry > 0: digits.push(carry)
```
After:
```text
groups = [g0, g1, ...]                  // nine digits each
function times_power_of_two(groups, k): // 0 <= k <= 29
    carry = 0
    for i in 0..groups.length:
        v = (groups[i] << k) + carry    // 64-bit
        carry = v / 1000000000
        groups[i] = v - carry * 1000000000
    if carry > 0: groups.push(carry)
```

## luajit-077 — Use known value ranges to remove conversions

### Generic form
Before:
```text
for i in 0..n:                        // i: signed 32-bit
    address = base + sign_extend_64(i) * 4
    use(load(address))
```
After:
```text
for i in 0..n:                        // starts at 0, only grows
    address = base + zero_extend_64(i) * 4    // free
    use(load(address))
```

## luajit-078 — Collect constant parts of an address into one offset

### Generic form
Before:
```text
left = load(base + (i - 1) * 16 + 8)
mid = load(base + i * 16 + 8)
right = load(base + (i + 1) * 16 + 8)
```
After:
```text
p = base + i * 16
left = load(p - 8)
mid = load(p + 8)
right = load(p + 24)
```

## luajit-079 — Compute in integers when only an integer result is needed

### Generic form
Before:
```text
// i is a whole number stored as a double
index = to_int(i + 1.0)
v = array[index]
```
After:
```text
// precondition: i is whole and small enough not to overflow
k = to_int(i)                        // often already available
v = array[k + 1]
```

## luajit-080 — Write the small helper on the caller's side of the language boundary

### Generic form
Before:
```text
// native library calls back into the script for each point
result = native_integrate(script_function, 0.0, 1.0, steps)
```
After:
```text
// the loop is in the script too; script_function gets inlined
function integrate(f, lo, hi, steps):
    width = (hi - lo) / steps
    sum = 0.0
    for i in 0..steps:
        sum += f(lo + (i + 0.5) * width)
    return sum * width
result = integrate(script_function, 0.0, 1.0, steps)
```

## luajit-081 — Merge neighbouring initialisations into one range operation

### Generic form
Before:
```text
function emit_set_nil(slot):
    emit(SET_NIL, first = slot, last = slot)
```
After:
```text
function emit_set_nil(slot):
    // precondition: prev is no jump target
    prev = last_emitted()
    if prev exists and prev.op is SET_NIL and prev.last + 1 == slot:
        prev.last = slot            // extend the range
    else:
        emit(SET_NIL, first = slot, last = slot)
```

## luajit-083 — Fuse a producer into its only consumer

### Generic form
Before:
```text
a = join(["x=", to_string(x)])
b = join([a, ";"])                 // a is used only here
write(out, b)
```
After:
```text
append(out, "x=")
append_number(out, x)
append_char(out, ";")
```

## luajit-084 — Assign registers while emitting code backwards

### Generic form
Before:
```text
ranges = compute_live_ranges(ops)      // extra passes
assign_registers(ranges)
for op in ops: emit(op)
```
After:
```text
for i in reversed(0..ops.length):
    op = ops[i]
    if not op.effect and op.reg is NONE: continue   // unused
    dest = op.reg                      // chosen by a later use
    release(dest)                      // free above this point
    for v in op.operands:
        if v.reg is NONE: v.reg = take_register(hint = v.hint)
    emit_in_front(op, dest)
```

## luajit-085 — Specialise straight-line code for the path that really runs

### Generic form
Before:
```text
loop over items:
    x = generic_add(x, generic_call(f, item))   // tests types
```
After:
```text
// recorded: items is an array of floats, f is square()
loop over items:
    guard(items is float array and f is square)
    v = items.data[i]
    x = x + v * v
// a failed guard restores the state and continues in the
// general loop at the same iteration
```

## luajit-086 — Extend the fast path where its exits are taken often

### Generic form
Before:
```text
fast_loop:
    if not (x > 0): leave_to_general_code()     // often taken
    y = root(x)
```
After:
```text
fast_loop:
    if not (x > 0): goto side_path    // patched after N exits
    y = root(x)
    ...
side_path:                            // compiled on demand
    y = 0
    goto fast_loop_start
```

## luajit-087 — Split a fast region around an unsupported operation

### Generic form
Before:
```text
region = record(loop)
if region contains unsupported operation:
    abort()                          // everything stays slow
```
After:
```text
part1 = record_until_unsupported(loop)
// at run time:
run(part1)
run_general(unsupported_operation)
run(part2)                           // compiled when reached
```

## luajit-088 — Peel one iteration so that the rest can reuse its results

### Generic form
Before:
```text
while i < n:
    check(obj is loaded)             // same result every time
    table = obj.table
    check(table.kind == ARRAY)
    sum += table.data[i]
    i += 1
```
After:
```text
if i < n:
    check(obj is loaded)             // peeled iteration
    table = obj.table
    check(table.kind == ARRAY)
    data = table.data
    sum += data[i]; i += 1
    // precondition: the loop changes neither obj nor table
    while i < n:
        sum += data[i]; i += 1
```

## luajit-089 — Detect variables that are never reassigned and treat them as constants

### Generic form
Before:
```text
function make_scaler(factor):          // never reassigned
    return function(x):
        return x * captured.factor     // loaded on every call
```
After:
```text
// the parser saw no write to factor after its initialisation
captured.factor.immutable = true

// the compiler, for one concrete closure whose factor is 4:
return x * 4
```

## luajit-091 — Cache the namespace, not each function, when the engine resolves constants

### Generic form
Before:
```text
f = library.compute                  // plain variable
for i in 0..n:
    sum += f(i)                      // indirect call
```
After:
```text
lib = library                        // constant namespace
for i in 0..n:
    sum += lib.compute(i)            // resolved to a direct call
```

## luajit-094 — Count events in a small table indexed by a hash of the address

### Generic form
Before:
```text
// one counter per site, scattered over the program
site.hits += 1
if site.hits >= LIMIT:
    site.hits = 0
    trigger(site)
```
After:
```text
// 64 counters of 16 bits for the whole program
// differs by design: sites that share a slot trigger earlier
h = (site.address >> 2) & 63
hot[h] -= 1
if hot[h] == 0:
    hot[h] = LIMIT
    trigger(site)
```

## luajit-096 — Store the pointer the hot path needs and derive the others from it

### Generic form
Before:
```text
// call: function -> descriptor -> code start
desc = fn.descriptor
pc = desc.code_start       // second dependent load
run(pc)
```
After:
```text
// the code follows the descriptor in the same allocation
pc = fn.code_start         // one load
run(pc)
// rare users recover the descriptor:
desc = fn.code_start - DESCRIPTOR_SIZE
```

## luajit-097 — Store the type tag inside the unused bit patterns of a double

### Generic form
Before:
```text
struct Value:                 // 16 bytes with padding
    tag: 32-bit integer
    payload: 64-bit union of number and pointer

function is_number(v): return v.tag == TAG_NUMBER
```
After:
```text
// 8 bytes; precondition: arithmetic only makes the one
// canonical NaN, and pointers fit in 47 bits
function box_pointer(tag, ptr):         // tag in 0..14
    return (0xFFF8 << 48) | ((tag + 1) << 47) | ptr
function is_number(bits):               // unsigned compare
    return bits <= (0xFFF8 << 48)
```

## luajit-101 — Store many small records as one flat typed array

### Generic form
Before:
```text
image = []
for i in 0..n:
    image[i] = {red: 0, green: i * f, blue: 0, alpha: 255}
```
After:
```text
struct Pixel: red, green, blue, alpha: 8-bit unsigned
image = array of n Pixel          // one zeroed block
for i in 0..n:
    image[i].green = i * f        // stored truncated to 8 bits
    image[i].alpha = 255
// differs by design: fields hold integers 0..=255 only
```

## luajit-104 — Carry neighbouring values across iterations in locals

### Generic form
Before:
```text
for i in 1..n:
    a[i] = a[i] + a[i - 1] * k        // reloads the last result
```
After:
```text
if n > 1:
    previous = a[0]
    for i in 1..n:
        previous = a[i] + previous * k
        a[i] = previous
```

## luajit-107 — Feed the observed final size back to the place that allocates

### Generic form
Before:
```text
function build(items):
    t = new_table(4)              // same small start every time
    for x in items: t.append(x)
    return t
```
After:
```text
SITE_SIZE = 4                     // one variable per site
function build(items):
    t = new_table(SITE_SIZE)
    for x in items: t.append(x)
    if t.capacity > SITE_SIZE:
        SITE_SIZE = min(t.capacity, SITE_LIMIT)
    return t
```

## luajit-110 — Halve an oversized buffer on each maintenance cycle

### Generic form
Before:
```text
function on_cycle(buf):
    free(buf.data)                 // the next use grows again
    buf.data = null; buf.capacity = 0
```
After:
```text
function on_cycle(buf):            // the buffer is not in use now
    if buf.capacity > 2 * MIN_SIZE:
        buf.capacity = buf.capacity / 2
        buf.data = reallocate(buf.data, buf.capacity)
        buf.used = 0
// differs by design: some capacity is kept for the next use
```

## luajit-112 — Add up all lengths first, then fill one buffer

### Generic form
Before:
```text
result = ""
for p in pieces:
    result = result + p            // copies everything again
```
After:
```text
total = 0
for p in pieces: total += p.length
out = allocate(total)
pos = 0
for p in pieces:
    copy(out + pos, p.data, p.length)
    pos += p.length
result = out
```

## luajit-115 — Move allocations to the path where the object escapes

### Generic form
Before:
```text
p = {x: 0, y: 0}
for i in 0..n:
    p = {x: p.x + dx[i], y: p.y + dy[i]}   // new each round
return p
```
After:
```text
px = 0; py = 0
for i in 0..n:
    px = px + dx[i]
    py = py + dy[i]
return {x: px, y: py}                      // built once
```

## luajit-116 — Undo speculative work by cutting back an append-only log

### Generic form
Before:
```text
backup = deep_copy(items)
ok = try_transform(items)
if not ok: items = backup
```
After:
```text
mark = items.length
ok = try_transform(items)            // appends only
if not ok:
    while items.length > mark:
        it = items.last()
        newest[it.op] = it.previous  // unlink from its chain
        items.remove_last()
```

## luajit-118 — Raise the retry cost after a failure, add randomness, then give up

### Generic form
Before:
```text
function on_failure(site):
    site.counter = HOT_LIMIT          // same try again soon
```
After:
```text
function on_failure(site):
    p = max(site.penalty, MIN_PENALTY)
    p = p * 2 + random_bits(4)
    if p > MAX_PENALTY:
        disable(site)                 // no more counting
    else:
        site.penalty = p
        site.counter = p              // events until next try
```

## luajit-119 — Weight the triggers so that the better candidate fires first

### Generic form
Before:
```text
on_loop_edge(site): count(site, 1)
on_call(site): count(site, 1)
```
After:
```text
on_loop_edge(site): count(site, 2)     // reaches the limit first
on_call(site): count(site, 1)
```

## luajit-122 — Test or gather a property of all bytes with one multiplication

### Generic form
Before:
```text
function all_bytes_0_or_255(word):
    for i in 0..8:
        b = (word >> (8 * i)) & 0xFF
        if b != 0 and b != 0xFF: return false
    return true

function repeat_byte(b):
    word = 0
    for i in 0..8: word |= b << (8 * i)
    return word
```
After:
```text
ONES = 0x0101010101010101          // unsigned 64-bit, wrapping
function all_bytes_0_or_255(word):
    return (word & ONES) * 0xFF == word

function repeat_byte(b):           // 0 <= b <= 255
    return b * ONES
```

## luajit-123 — Encode small numbers in one byte and dispatch on the first byte

### Generic form
Before:
```text
function write(p, v):                   // continuation bits
    while v >= 128:
        p[0] = (v & 127) | 128; p += 1
        v = v >> 7
    p[0] = v
    return p + 1
```
After:
```text
// differs by design: another encoding
function write(p, v):                   // 32-bit unsigned
    if v < 0xE0: p[0] = v; return p + 1
    return write_long(p, v)             // not inlined
function write_long(p, v):
    if v < 0x1FE0:
        v -= 0xE0
        p[0] = 0xE0 | (v >> 8); p[1] = v & 0xFF
        return p + 2
    p[0] = 0xFF; store32_le(p + 1, v)
    return p + 5
```

## luajit-125 — Profile with a timer that only sets a flag

### Generic form
Before:
```text
on_timer_interrupt():
    walk_stack()                       // unsafe, state may be broken
    write_sample()
```
After:
```text
on_timer_interrupt():
    samples += 1
    hook_requested = true

at_safe_point():                       // existing hook mechanism
    if hook_requested:
        hook_requested = false
        n = samples; samples = 0
        record_stack(weight = n)
```
