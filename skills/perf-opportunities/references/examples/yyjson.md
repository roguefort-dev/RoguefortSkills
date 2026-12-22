# Before/after examples for yyjson cards (32 cards)

Each `## <card id>` section holds one or more examples. A "Generic form" example is language-neutral pseudocode of the technique; the others are real changes, cut down to the lines that show the technique and distilled from the cited commits, not verbatim. Fetch one card's examples with:
awk '/^## yyjson-NNN /{p=1;print;next} /^## /{p=0} p' yyjson.md

## yyjson-001 — Detect a uniform layout from stored sizes and switch to direct indexing

### Generic form
Before:
```text
function element(array, index):             # index < array.count
    child = array.first
    for i in 0..index:
        child += span(child)
    return child
```
After:
```text
function element(array, index):             # index < array.count
    # span counts the array node itself plus all descendants
    if array.span == array.count + 1:       # no element has descendants
        return array.first + index
    child = array.first
    for i in 0..index:
        child += span(child)
    return child
```

## yyjson-003 — Point at the tail of a circular list to reach both ends

### Generic form
Before:
```text
struct List: head                      # append walks to the end
function append(list, node):
    last = list.head                   # list is not empty
    while last.next != null: last = last.next
    last.next = node
```
After:
```text
struct List: tail                      # tail.next is the first element
function add(list, node, at_front):
    if list.tail == null:
        node.next = node
        list.tail = node
        return
    node.next = list.tail.next
    list.tail.next = node
    if not at_front:
        list.tail = node
```

## yyjson-004 — Copy a packed tree as one array and compute the links from positions

### Generic form
Before:
```text
function clone(node):
    copy = new_node(node.payload)
    for child in children(node):
        append(copy, clone(child))
    return copy
```
After:
```text
# source: preorder array, span = subtree size in nodes, count = direct children
target = new_nodes(total)                     # one block
for i in 0..total:
    target[i].payload = source[i].payload
    child = i + 1
    for k in 0..source[i].count:
        following = child + source[child].span
        is_last = (k + 1 == source[i].count)
        target[child].next = target[i + 1] if is_last else target[following]
        if is_last: target[i].tail = target[child]
        child = following
```

## yyjson-007 — Delay a copy until something needs it, then share it

### Generic form
Before:
```text
for entry in entries:
    if entry.key == old_name:
        entry.key = duplicate(new_name)       # one copy for every match
```
After:
```text
shared = null
for entry in entries:
    if entry.key == old_name:
        if shared == null:
            shared = duplicate(new_name)      # at most one copy
        entry.key = shared                    # keys are never changed in place
return shared != null                         # also tells if anything matched
```

## yyjson-008 — Delay a destructive write until the byte is no longer needed

### Generic form
Before:
```text
start = pos
pos = end_of_token(pos)
token = copy_with_terminator(buffer, start, pos)     # a copy for each token
```
After:
```text
if pending_end != none:
    buffer[pending_end] = 0          # its separator was read long ago
start = pos
pos = end_of_token(pos)
pending_end = pos                    # still holds ',' or ']'
token = view(buffer, start, pos)
# after the last token: buffer[pending_end] = 0, one byte of padding needed
```

## yyjson-009 — Derive error details from the position only after a failure

### Generic form
Before:
```text
line = 1
column = 1
for byte in input:
    if not step(byte): return Error(line, column)
    if byte == LF:
        line += 1
        column = 1
    else:
        column += 1
```
After:
```text
for pos in 0..length(input):
    if not step(input[pos]): return Error(pos)

function locate(input, pos):                # called only to print the error
    line = 1
    column = 1
    for i in 0..pos:
        if input[i] == LF: line += 1; column = 1
        else:              column += 1
    return (line, column)
```

## yyjson-010 — Record a property you prove while reading and use it to skip work when writing

### Generic form
Before:
```text
function read_text(): return Text(bytes)
function write_text(text):
    for byte in text.bytes:
        if needs_escape[byte]: emit_escape(byte)
        else:                  emit(byte)
```
After:
```text
function read_text():
    # set only if the scan met plain bytes and nothing else
    return Text(bytes, clean = scan_met_only_plain_bytes)

function write_text(text):
    if text.clean and options_are_default:
        copy_block(output, text.bytes)
    else:
        for byte in text.bytes:
            if needs_escape[byte]: emit_escape(byte)
            else:                  emit(byte)
```

## yyjson-014 — Trim trailing zeros by looking up the last digit pair

### Generic form
Before:
```text
while out[end - 1] == '0':        # the number is not zero
    end -= 1
```
After:
```text
# zeros_of_pair[p] for p in 0..100: 2 for 0, 1 for 10, 20, ... 90, else 0
# last and previous are the final two pairs; not both are 0
if last != 0:
    end -= zeros_of_pair[last]
else:
    end -= 2 + zeros_of_pair[previous]
```

## yyjson-016 — Turn options into a choice of table made once, before the loop

### Generic form
Before:
```text
for byte in text:
    if byte == '/' and escape_slashes:       emit_escape(byte)
    else if byte >= 0x80 and escape_unicode: emit_unicode(byte)
    else if byte < 0x20 or byte == QUOTE or byte == BACKSLASH:
        emit_escape(byte)
    else: emit(byte)
```
After:
```text
# four tables built once: every combination of the two options
action = action_tables[escape_slashes + 2 * escape_unicode]
for byte in text:
    switch action[byte]:
        case COPY:    emit(byte)
        case ESCAPE:  emit_escape(byte)
        case UNICODE: emit_unicode(byte)
```

## yyjson-017 — Rework two algorithms so that they share one table

### Generic form
Before:
```text
table_for_parsing  = precompute(powers of ten, 128 bits)
table_for_printing = precompute(powers of five, 128 bits)
table_for_inverse  = precompute(inverse powers of five, 128 bits)
```
After:
```text
powers = precompute(powers of ten, 128 bits, exponents -343..=324)

parse:  factor = powers[exponent]
print:  factor = powers[-k]            # inverse power from the same table
        shift  = fixed_point_log(k)    # derived, not stored
```

## yyjson-019 — Skip overflow checks for as many steps as can never overflow

### Generic form
Before:
```text
value = 0                              # MAX is the largest 64-bit unsigned value
for digit in digits:
    if value > (MAX - digit) / 10:     # integer division
        return OVERFLOW
    value = value * 10 + digit
return value
```
After:
```text
value = 0                              # digits has no leading zero
for i in 0..min(length, 19):           # 19 digits always fit
    value = value * 10 + digits[i]
if length > 19:
    last = digits[19]
    limit = MAX / 10                   # constants
    if length > 20 or value > limit or (value == limit and last > MAX % 10):
        return OVERFLOW
    value = value * 10 + last
return value
```

## yyjson-022 — Sniff the layout from a few bytes and dispatch to a loop tuned for it

### Generic form
Before:
```text
after_value:
    skip_whitespace()
    if input[pos] == ',':
        pos += 1
        skip_whitespace()
        goto next_value
```
After:
```text
# chosen when the opening bracket is followed by two whitespace bytes
after_value_pretty:
    if load_2_bytes(input, pos) == ",\n":     # the usual case in this layout
        pos += 2
        while load_2_bytes(input, pos) == "  ":
            pos += 2                          # indentation, two at a time
        goto next_value
    goto after_value_general                  # same rules as the compact loop
```

## yyjson-023 — Encode parser state as the place in the code, not as a variable

### Generic form
Before:
```text
state = VALUE
loop:
    switch state:
        case VALUE:     read_value(); state = AFTER_VALUE
        case AFTER_VALUE:
            if in_object and next == ',': state = KEY
            else if next == ',':          state = VALUE
            else:                         state = CLOSE
        # ...
```
After:
```text
array_value:
    read_value()
    if next == ',': goto array_value
    if next == ']': goto array_close
    goto array_space_or_error
object_value:
    read_value()
    if next == ',': goto object_key
    if next == '}': goto object_close
    goto object_space_or_error
```

## yyjson-024 — Keep spare slots at the end so that a group of items needs one capacity check

### Generic form
Before:
```text
ensure_capacity(1); items[count] = key;   count += 1
ensure_capacity(1); items[count] = value; count += 1
```
After:
```text
# soft_end = capacity - 1, so one more slot always exists after a check
if count >= soft_end:
    grow()                      # updates capacity and soft_end
items[count] = key
items[count + 1] = value        # covered by the same check
count += 2
```

## yyjson-027 — Always write the separator and repair the last one at the end

### Generic form
Before:
```text
append('[')
for i in 0..length(items):
    if i > 0:
        append(',')
    append(items[i])
append(']')
```
After:
```text
append('[')
if length(items) == 0:
    append(']')
else:
    for i in 0..length(items):
        append(items[i])
        append(',')
    output[cursor - 1] = ']'              # replaces the last comma
```

## yyjson-028 — Derive alternating roles from the parity of a counter

### Generic form
Before:
```text
expect_key = is_object
for each item:
    write(item)
    if is_object and expect_key: append(':')
    else:                        append(',')
    expect_key = not expect_key
```
After:
```text
# is_object is 0 or 1; pairs count as two items, so remaining starts even
remaining = count << is_object
while remaining > 0:
    write(next item)
    is_key = is_object & ~remaining & 1        # even count left: a key
    append(':' if is_key else ',')
    remaining -= 1
```

## yyjson-029 — Detect values that are really simple and send them down the cheap path

### Generic form
Before:
```text
function print_float(x):                     # finite, positive
    (digits, exponent) = shortest_decimal(x)   # general algorithm
    return format(digits, exponent)
```
After:
```text
function print_float(x):                     # finite, positive, normal
    (significand, exponent) = decode(x)      # x = significand * 2^exponent
    if -52 <= exponent and exponent <= 0
            and trailing_zero_bits(significand) >= -exponent:
        return print_integer(significand >> (-exponent)) + ".0"
    (digits, exponent10) = shortest_decimal(x)
    return format(digits, exponent10)
```

## yyjson-030 — Unroll a scan so that each step has its own exit and the position is a constant

### Generic form
Before:
```text
function skip_plain(input, pos):           # a stop byte always follows
    while is_plain(input[pos]):
        pos += 1
    return pos
```
After:
```text
function skip_plain(input, pos):           # a stop byte always follows
    loop:
        if not is_plain(input[pos + 0]): return pos + 0
        if not is_plain(input[pos + 1]): return pos + 1
        if not is_plain(input[pos + 2]): return pos + 2
        if not is_plain(input[pos + 3]): return pos + 3
        # ... generated by a macro up to 16 steps in practice
        pos += 4
```

## yyjson-034 — Write all digits in one go, then shift a fixed block to insert the point

### Generic form
Before:
```text
for i in 0..count:
    if i == point_pos:
        append('.')
    append(digits[i])
```
After:
```text
# precondition: 0 < point_pos < count, count <= 17, buffer has 33 bytes
fill(buffer, from = 0, count = 32, value = '0')
write_digits(buffer, 0, digits)                     # pairs, no test inside
block = load_16_bytes(buffer, point_pos)
store_16_bytes(buffer, point_pos + 1, block)        # opens a gap of one byte
buffer[point_pos] = '.'
cursor += count + 1
```

## yyjson-040 — Feed big-number arithmetic with the largest chunks a word can hold

### Generic form
Before:
```text
big = 0
for digit in digits:
    big = big * 10 + digit              # one pass over all words per digit
```
After:
```text
big = 0
pos = 0
while pos < length(digits):
    count = min(19, length(digits) - pos)
    chunk = 0
    for i in 0..count:
        chunk = chunk * 10 + digits[pos + i]     # one machine word
    big = big * power_of_ten[count] + chunk      # one pass per 19 digits
    pos += count
```

## yyjson-041 — Cut off excess precision and keep one sticky digit for what was lost

### Generic form
Before:
```text
value = compare_exactly(all_digits)            # cost grows with length squared
```
After:
```text
# LIMIT: digits that can decide the rounding (768 for doubles)
# digits has no trailing zeros, so the removed part is not zero
if length(digits) > LIMIT:
    exponent += length(digits) - (LIMIT + 1)
    digits = digits[0..LIMIT] + [1]            # sticky digit
value = compare_exactly(digits)                # bounded cost
```

## yyjson-042 — Let the compiler run the check when the argument is a constant

### Generic form
Before:
```text
inline function add_text(text):
    store(text, length(text), clean = false)      # checked again when written
```
After:
```text
inline function is_known_clean(text, n):
    if not is_compile_time_constant(n) or n > 32:
        return false                               # no run-time cost
    # unrolled by hand so that every compiler folds it
    if 0 < n and needs_escape(text[0]): return false
    if 1 < n and needs_escape(text[1]): return false
    # ... up to index 31
    return true

inline function add_text(text):
    n = length(text)
    store(text, n, clean = is_known_clean(text, n))
```

## yyjson-048 — Pack kind and length in one word and test or compare them together

### Generic form
Before:
```text
struct Value:
    kind: byte
    subkind: byte
    length: u64
    payload: u64            # 24 bytes with alignment

match = value.kind == STRING and value.length == n
```
After:
```text
struct Value:
    tag: u64                # bits 0..8 kind and subkind, bits 8..64 length
    payload: u64            # 16 bytes

match = value.tag == ((n << 8) | STRING)
# length = tag >> 8, kind = tag & 0xFF
```

## yyjson-050 — Keep the open-node stack inside the nodes by reusing a field that is filled later

### Generic form
Before:
```text
stack.push(current)               # separate growing array
current = new_node()
# ...
nodes[current].span = next_free - current
current = stack.pop()
```
After:
```text
node = new_node()
nodes[node].span = node - current        # distance to parent while open
current = node
# ... on close
parent = current - nodes[current].span
nodes[current].span = next_free - current
current = parent                         # the root has distance 0
```

## yyjson-052 — Size the first allocation from the input with a measured ratio

### Generic form
Before:
```text
capacity = 16
items = allocate(capacity)
# grows many times for large input
```
After:
```text
# compact text yields about one item per 6 bytes, indented text one per 16
bytes_per_item = 16 if is_indented else 6
capacity = input_length / bytes_per_item + 4
items = allocate(capacity)

function grow():
    capacity += capacity / 2
    items = reallocate(items, capacity)
```

## yyjson-053 — Let output grow up and the work stack grow down in one buffer

### Generic form
Before:
```text
if output.length + needed > output.capacity: grow(output)
if stack.length + 1 > stack.capacity:        grow(stack)
```
After:
```text
# block: [ output ----> free <---- stack ], stack_top counts down from capacity
if write_pos + needed > stack_top:
    stack_size = capacity - stack_top
    new_capacity = capacity + max(capacity / 2, needed)
    block = reallocate(block, new_capacity)
    move(block, from = stack_top, to = new_capacity - stack_size, count = stack_size)
    stack_top = new_capacity - stack_size
    capacity = new_capacity
```

## yyjson-055 — Take a parent and its known children with one allocation

### Generic form
Before:
```text
array = new_node()
for value in values:
    child = new_node()              # may fail each time
    child.payload = value
    append(array, child)
```
After:
```text
nodes = new_nodes(1 + length(values))         # one request
array = nodes[0]
for i in 0..length(values):
    nodes[1 + i].payload = values[i]
    nodes[1 + i].next = nodes[2 + i] if i + 1 < length(values) else nodes[1]
array.count = length(values)
array.tail = nodes[length(values)] if length(values) > 0 else null
```

## yyjson-057 — Derive the worst-case memory from the input size and reuse one caller buffer

### Generic form
Before:
```text
for document in documents:
    tree = parse(document)              # several heap calls each
    use(tree)
    free(tree)
```
After:
```text
# at most one 16-byte value per 2 input bytes, growth factor 1.5: 12 bytes
# for each input byte, 1 more for the copied text, plus a constant
function max_memory(length): return length * 13 + 256

buffer = allocate(max_memory(longest_document))
for document in documents:
    pool = init_pool(buffer)
    tree = parse(document, allocator = pool)
    use(tree)
    free(tree)
```

## yyjson-059 — Keep freed blocks sorted by size and enlarge the largest if none fits

### Generic form
Before:
```text
function acquire(size): return system_allocate(size)
function release(block): system_free(block)
```
After:
```text
# free_blocks is sorted from small to large, sizes are multiples of 4096
function acquire(size):
    size = round_up(size, 4096)
    for block in free_blocks:
        if block.size >= size:
            remove(free_blocks, block)
            return block
    if free_blocks is empty:
        return system_allocate(size)
    block = remove_last(free_blocks)          # the largest
    return system_resize(block, size)
function release(block): insert_by_size(free_blocks, block)
```

## yyjson-060 — Tell the allocator the size the caller already knows

### Generic form
Before:
```text
interface Allocator:
    allocate(size)
    resize(block, new_size)            # must find the old size by itself
    release(block)
```
After:
```text
interface Allocator:
    allocate(size)
    resize(block, old_size, new_size)  # the caller tracks its capacity anyway
    release(block)

# arena without block headers
function resize(block, old_size, new_size):
    fresh = bump(new_size)
    copy(fresh, block, min(old_size, new_size))
    return fresh
```

## yyjson-061 — Save parser state only at token boundaries and plant a stop byte at the end of the data

### Generic form
Before:
```text
on_data(chunk):
    all = all + chunk
    tree = parse(all)                 # starts from the beginning each time
    if tree is incomplete: wait for more data
```
After:
```text
on_data(total_length):                     # the buffer keeps all earlier data
    saved_byte = buffer[total_length]
    buffer[total_length] = 0               # ends every scan
    jump to state.label with pos = state.pos
    ...
    # after each complete token
    state.label = NEXT_STATE; state.pos = pos
    ...
    # on an error at the end of the data
    buffer[total_length] = saved_byte
    return NEED_MORE_DATA
```

## yyjson-063 — Validate a multi-byte sequence with one word load, a mask and a pattern

### Generic form
Before:
```text
function is_valid_3_byte(input, pos):
    a = input[pos]; b = input[pos + 1]; c = input[pos + 2]
    if (a & 0xF0) != 0xE0: return false
    if (b & 0xC0) != 0x80: return false
    if (c & 0xC0) != 0x80: return false
    code = ((a & 0x0F) << 12) | ((b & 0x3F) << 6) | (c & 0x3F)
    return code >= 0x800 and (code < 0xD800 or code > 0xDFFF)
```
After:
```text
# word holds input[pos] in its lowest byte (little-endian load)
# precondition: 4 bytes are readable at pos
function is_valid_3_byte(input, pos):
    word = load_u32_little_endian(input, pos)
    if (word & 0x00C0C0F0) != 0x008080E0: return false
    range_bits = word & 0x0000200F
    return range_bits != 0 and range_bits != 0x0000200D
```
