# Before/after examples for simdjson cards (62 cards)

Each `## <card id>` section holds one or more examples. A "Generic form" example is language-neutral pseudocode of the technique; the others are real changes, cut down to the lines that show the technique and distilled from the cited commits, not verbatim. Fetch one card's examples with:
awk '/^## simdjson-NNN /{p=1;print;next} /^## /{p=0} p' simdjson.md

## simdjson-001 — Split the work into a wide indexing pass and a narrow building pass

### Generic form
Before:
```text
function parse(text):
    for i in 0..len(text):                   // a branch on every byte, most of them of no interest
        c = text[i]
        if c == ",": on_comma(i)
        else if c == ":": on_colon(i)
        else if c == "{": on_open(i)
        else if c == "}": on_close(i)
```
After:
```text
function parse(text):
    marks = []                               // room for len(text) positions in the worst case
    for i in 0..len(text) step 16:
        bits = mask_of_equal(text, i, ",:{}")            // 16 bytes at once; bytes past the end give 0
        while bits != 0:
            marks.append(i + ctz(bits))
            bits = bits & (bits - 1)         // clears the lowest one
    for i in marks:                          // the branches see interesting bytes only
        c = text[i]
        if c == ",": on_comma(i)
        else if c == ":": on_colon(i)
        else if c == "{": on_open(i)
        else: on_close(i)
// 4-6x with a mark every 30 bytes, 1.1x with one every 2 bytes
```

## simdjson-002 — Make the index mark where every item starts, not just the delimiters

### Generic form
Before:
```text
function read_all(text):                     // commas: bit k is set when text[i + k] is ","
    at = 0
    for i in 0..len(text) step 32:
        m = commas(text, i)
        while m != 0:
            end = i + ctz(m)
            while text[at] == " ": at += 1   // searches for the value, byte by byte
            value(at)
            at = end + 1
            m = m & (m - 1)
```
After:
```text
function read_all(text):
    before = 1                               // the start of the text counts as a delimiter
    for i in 0..len(text) step 32:
        d = commas(text, i) | spaces(text, i)            // positions past the end count as spaces
        starts = ~d & ((d << 1) | before)    // an ordinary byte right after a delimiter; 32 bits
        before = d >>> 31                    // unsigned shift: the last bit goes to the next block
        while starts != 0:
            value(i + ctz(starts))
            starts = starts & (starts - 1)
// 1.7-2.4x with up to 12 spaces on each side, 0.9-1.1x without spaces
// differs on input without a last comma or with "1 2": check the grammar in the second pass
```

## simdjson-005 — Walk nested structure with an explicit stack and a flat state machine

### Generic form
Before:
```text
function walk(t, at, depth):                 // t[at] is just behind an opening "["
    s = 0
    while t[at] != "]":
        if t[at] == "[":
            v, at = walk(t, at + 1, depth + 1)       // a call per nested list
            s += v
        else:
            s += depth
            at += 1
    return s, at + 1
```
After:
```text
function walk(t, at, depth):                 // assumes balanced input, as above
    s = 0
    open = 1                                 // all that is needed to continue the outer list
    while open > 0:
        c = t[at]
        if c == "[":
            open += 1
            depth += 1
        else if c == "]":
            open -= 1
            depth -= 1
        else: s += depth
        at += 1
    return s, at
// 1.82x for deep nesting, 1.15-1.17x for shallow lists
// where levels differ in kind, push one flag per level on a small array and enforce a maximum depth
```

## simdjson-006 — Separate traversal from building with a compile-time visitor

### Generic form
Before:
```text
function walk(text, handler):                // handler: any object, called through a table
    i = 0
    while i < len(text):
        if is_digit(text[i]):
            [n, i] = read_number(text, i)
            handler.number(n)                // an indirect call for each event
        else:
            handler.separator()
            i += 1
```
After:
```text
function walk<Builder>(text, builder):       // compiled once per Builder type
    i = 0
    while i < len(text):
        if is_digit(text[i]):
            [n, i] = read_number(text, i)
            builder.number(n)                // known at compile time, so it is inlined
        else:
            builder.separator()
            i += 1
// 2.2x for one-digit items, 1.04-1.2x for eight digits: it saves the calls, not the scan
// the walk exists once per builder in the program: keep the number of builder types small
```

## simdjson-007 — Handle leaves inline in the loop; recurse only for containers

### Generic form
Before:
```text
function total(node):                        // a leaf is {value}, a container {items}
    if node.items == null: return node.value
    s = 1
    for c in node.items: s += total(c)       // a call for every leaf
    return s
```
After:
```text
function total_items(items):
    s = 1
    for c in items:
        if c.items == null: s += c.value     // leaves stay in the loop
        else: s += total_items(c.items)
    return s
function total(node):
    return if node.items == null then node.value else total_items(node.items)
// 1.7-1.8x when 20% of the children are containers, 1.45-1.5x at 45%
```

## simdjson-009 — Convert a value only when the caller asks for it, in the type they ask for

### Generic form
Before:
```text
function load(text, offsets):
    out = []
    for p in offsets: out.append(parse_int(text, p))       // every field of every record
    return out
function field(values, record, i): return values[record * 8 + i]
```
After:
```text
function field(text, offsets, record, i):    // offsets come from the scan that found the structure
    return parse_int(text, offsets[record * 8 + i])
// records of 8 integers: 6x when 1 field is read, 1.2-1.3x when each is read once
// loses (0.35x) when each is read three times: keep the converted value in that case
```

## simdjson-010 — Skip unwanted subtrees by counting depth over the index

### Generic form
Before:
```text
function skip_value(text, p):                // p is at the opening bracket
    depth = 0
    in_string = false
    while true:
        c = text[p]
        if in_string:
            if c == '\\': p += 1
            else if c == '"': in_string = false
        else if c == '"': in_string = true
        else if c is '{' or '[': depth += 1
        else if c is '}' or ']':
            depth -= 1
            if depth == 0: return p
        p += 1
```
After:
```text
function skip_value(text, index, i):         // index = positions of { } [ ] : , outside strings
    depth = 0
    while true:
        c = text[index[i]]
        if c is '{' or '[': depth += 1
        else if c is '}' or ']':
            depth -= 1
            if depth == 0: return i
        i += 1
// 4.6-7x for a value with 2 pairs, 5.5-8.3x with 64, when the index already exists
// brackets must be balanced: bound i by the index length on input that was not checked
```

## simdjson-012 — Search forward from where you are, with a cheap checkpoint for misses

### Generic form
Before:
```text
function find_field(fields, key):
    for i in 0..len(fields):
        if fields[i].key == key: return i
    return none
```
After:
```text
function find_field(cur, fields, key):       // cur.pos = 0 at the start of the object
    for i in cur.pos..len(fields):
        if fields[i].key == key:
            cur.pos = i + 1
            return i
    for i in 0..cur.pos:                     // wrap around once
        if fields[i].key == key:
            cur.pos = i + 1
            return i
    return none
// all fields read in stored order: 3x with 8 fields, 17-21x with 64
// in random order about a tie (1.0-1.1x); with duplicate keys it may return a later one
```

## simdjson-013 — Skip at the coarsest framing available

### Generic form
Before:
```text
function next_record(text, index, i):        // walks the brackets of the record that starts at i
    depth = 0
    while true:
        c = text[index[i]]
        if c is '{' or '[': depth += 1
        else if c is '}' or ']':
            depth -= 1
            if depth == 0: return i + 1
        i += 1
```
After:
```text
function next_record(text, index, i):        // records end with a newline, none inside a record
    end = find_byte(text, index[i], '\n')    // vector search; the text length if there is none
    step = 1
    low = i
    while low + step < len(index) and index[low + step] < end:
        low += step
        step *= 2
    return first position in low + 1 .. min(low + step, len(index)) with index[position] >= end,
           or min(low + step, len(index)) if there is none               // binary search
// records of 200 pairs (1,200 index entries) 7x, of 4 pairs (24 entries) 1.1-1.2x
```

## simdjson-014 — Count by skipping, rewind, then fill a pre-sized container

### Generic form
Before:
```text
function read_array(p):
    out = []
    while has_next(p):
        append(out, read_value(p))       // the array is copied each time it grows
    return out
```
After:
```text
function read_array(p):
    at = p.pos
    n = 0
    while has_next(p):
        skip_value(p)                    // cheap with an index of the commas and brackets
        n += 1
    p.pos = at
    out = filled(n, 0)
    for i in 0..n:
        has_next(p)                      // steps over the comma
        out[i] = read_value(p)
    return out
// 64 numbers 1.5x, 4 numbers the same, 4,096 numbers 0.8x: there growing costs less than counting
// without such an index the first pass costs as much as the second: let the array grow
```

## simdjson-016 — Process input in fixed-size blocks and carry only a few bits between them

### Generic form
Before:
```text
function commas_outside_quotes(s):        // s: bytes
    inside = false; n = 0
    for c in s:
        if c == QUOTE: inside = not inside
        else if c == COMMA and not inside: n += 1
    return n
```
After:
```text
function commas_outside_quotes(s):        // len(s) a multiple of 32: pad the last block with zeros
    carry = 0; n = 0                      // carry: all ones when a block starts inside quotes
    for i in 0..len(s) step 32:           // 64 per word on 64-bit machines
        q = mask_equal(s, i, QUOTE)       // bit k is set where s[i + k] is a quote
        for k in [1, 2, 4, 8, 16]: q = q ^ (q << k)       // or one carry-less multiply: XOR of all lower bits
        q = q ^ carry                     // ones from an opening quote up to the closing one
        carry = q >> 31                   // arithmetic shift: the top bit everywhere
        n += popcount(mask_equal(s, i, COMMA) & ~q)
    return n
// blocks of 64: 7.6-8.6x for 64 KB, 5.7-7.1x for 1,000 bytes, 0.9-1.2x for 40
```

## simdjson-017 — Process record streams in fixed batches, cut at the last complete record

### Generic form
Before:
```text
function batch_end(s, tokens):            // tokens: positions of brackets, commas, colons in this batch
    depth = 0; last = 0
    for t in tokens:                      // the whole batch again, only to find where to cut
        if is_open(s[t]): depth += 1
        if is_close(s[t]):
            depth -= 1
            if depth == 0: last = t + 1
    return last
```
After:
```text
function batch_end(s, tokens):            // records are objects or arrays with no comma between them
    depth = 0
    for k in len(tokens) - 1 down to 0:
        if is_close(s[tokens[k]]): depth += 1
        if is_open(s[tokens[k]]):
            depth -= 1
            if k == 0 or is_close(s[tokens[k - 1]]):      // a record starts here: the last one
                if depth == 0: return tokens[len(tokens) - 1] + 1      // and it is complete
                if k > 0: return tokens[k - 1] + 1
    return 0                              // a record longer than the batch: grow the batch
// 1 MB batch of 37-byte records: about 25,000x, 8 ns instead of 0.2 ms
```

## simdjson-018 — Build the expensive index once and rewind it for every further pass

### Generic form
Before:
```text
function run(queries, text):
    out = []
    for q in queries: append(out, q(build_index(text), 0))     // indexes the text for each query
    return out
```
After:
```text
function run(queries, text):
    index = build_index(text)
    out = []
    for q in queries: append(out, q(index, 0))                 // only the cursor goes back to 0
    return out
// 64 KB, each query walks a quarter of the index: 2.9-3.7x for 4 queries, 15-17x for 32
// text decoded in place by an earlier query is overwritten by the next one
```

## simdjson-020 — Coalesce many small appends into one checked write

### Generic form
Before:
```text
function write_field(out, digit):
    out.append(",")                       // each call: capacity check and a tiny copy
    out.append('"identifier"')
    out.append(":")
    out.append(digit)
```
After:
```text
KEY = ',"identifier":' + "??"             // 14 characters, padded to 16
function write_field(out, digit):
    out.reserve(17)                       // one check for the whole field
    out.write_at_end(KEY)                 // one 16-byte store, the padding is overwritten
    out.set(out.size + 14, digit)
    out.size += 15
// 24x per field
// reserve in blocks, not for the worst case of a whole array: that can take ten times the output
```

## simdjson-021 — Make readable slack past the end of the input part of the contract

### Generic form
Before:
```text
function load_up_to_8(p, n):                 // n in 0..=8
    x = 0
    for k in 0..n: x = x | (p[k] << (8 * k))
    return x
```
After:
```text
// contract: every input buffer has at least 7 readable bytes after its end
function load_up_to_8(p, n):
    if n == 0: return 0                      // and avoids a shift by 64
    return load64_little_endian(p) & (ALL_ONES >> (64 - 8 * n))
// 2.0-2.3x for lengths 0 to 8 at random positions
// buffers that come from outside must be copied into padded ones, or have their last bytes treated apart
```

## simdjson-022 — Store a tree as one flat array of tagged fixed-width words in document order

### Generic form
Before:
```text
function sum(node):                  // one allocation per node, plus a child list
    if node.kind == 1: return node.value
    s = 0
    for c in node.children: s += sum(c)
    return s
```
After:
```text
function flatten(node, tape):        // done directly while parsing; top 8 bits: tag, low 56: payload
    if node.kind == 1:
        tape.append((1 << 56) | node.value)
        return
    tape.append(2 << 56)
    for c in node.children: flatten(c, tape)
    tape.append(3 << 56)
function sum(tape):                  // one forward pass, no pointers
    s = 0
    for w in tape:
        if (w >> 56) == 1: s += w & ((1 << 56) - 1)
    return s
// 5.7-19x to sum, 4.5-5.6x to build
// values above 56 bits need a second word; inserting in the middle shifts everything after it
```

## simdjson-023 — Record the matching end of every container so subtrees can be skipped in O(1)

### Generic form
Before:
```text
function next_sibling(tape, i):      // skips the value at i; tags: 2 opens, 3 closes, others are leaves
    depth = 0
    loop:
        t = tape[i] >> 56
        if t == 2: depth += 1
        if t == 3: depth -= 1
        i += 1
        if depth == 0: return i
```
After:
```text
function close(tape, open):          // at build time, when the container started at open ends
    tape.append((3 << 56) | open)
    tape[open] = (2 << 56) | len(tape)         // index just past the close
function next_sibling(tape, i):
    if (tape[i] >> 56) == 2: return tape[i] & ((1 << 56) - 1)
    return i + 1
// more than 100x when skipping large containers; nothing to gain when every element is read anyway
```

## simdjson-024 — Put variable-length strings in one length-prefixed bump arena, and roll it back for temporaries

### Generic form
Before:
```text
strings = []
for w in words: strings.append(copy(w))      // one allocation per string
```
After:
```text
arena.clear()                                // kept between documents
refs = []
for w in words:
    refs.append(len(arena))                  // an offset, because the arena may move while it grows
    arena.append32(len(w))
    arena.extend(w)
function get(ref):
    n = load32(arena, ref)
    return view(arena, ref + 4, n)
// 5.4-5.7x for 261 short words
// all strings of a document go at once; copy one that has to outlive it
```

## simdjson-026 — Over-allocate output buffers so writes can be fixed-size and unconditional

### Generic form
Before:
```text
function emit(out, at, src, from, n):          // n is 0..=16
    copy(out, at, src, from, n)      // variable length: a call or a byte loop
    return at + n
```
After:
```text
function emit(out, at, src, from, n):          // both buffers have 16 spare bytes at the end
    copy(out, at, src, from, 16)     // always 16: one load, one store
    return at + n                    // the next write covers the excess
// 7.4-7.7x for pieces of 0 to 15 bytes; 2.6-2.9x for 0 to 40 bytes with a loop of 16-byte copies
// only for output written front to back: bytes after the piece are overwritten
```

## simdjson-027 — Satisfy padding without copying: check for existing slack, map zero pages, or copy only the tail

### Generic form
Before:
```text
function parse(input):
    buf = buffer(len(input) + 64)            // the scanner reads up to 64 bytes too far
    copy_bytes(buf, input)
    fill_zero(buf, len(input), 64)
    return scan(buf, 0, len(input))
```
After:
```text
function parse(input):
    n = len(input)
    if capacity(input) >= n + 64:
        fill_zero(input, n, 64)              // the slack is there and belongs to us
        return scan(input, 0, n)
    cut = max(n - 64, 0) & ~63               // blocks that can be read safely in place
    tail = array(192, 0)                     // on the stack
    copy_bytes(tail, input[cut..n])
    a = scan(input, 0, cut)
    return join_scans(a, scan(tail, 0, n - cut))
// 2.5-5x for 1,000 bytes, 9-18x for 1 MB, with a scan that touches 8 bytes in 64
// the scanner must be able to stop at a block boundary and go on in another buffer
```

## simdjson-028 — Reserve a header slot and back-fill it once when the enclosed content is done

### Generic form
Before:
```text
function encode(node):
    if node is a number: return bytes32(node)
    body = []
    for c in node.children: body.extend(encode(c))       // each level copies all below it
    return bytes32(len(body)) + body
```
After:
```text
function encode(node, out):
    if node is a number:
        out.append32(node)
        return
    at = len(out)
    out.append32(0)                          // room for the length
    for c in node.children: encode(c, out)
    store32(out, at, len(out) - at - 4)      // now it is known
// 30x for 16 bytes, 40x for 184 bytes at depth 4, 42x for 6 KB at depth 9
// not possible once the first bytes have been sent; a variable-width length needs a fixed-width form
```

## simdjson-029 — Make in-memory tag values directly usable as the public type and as comparison constants

### Generic form
Before:
```text
function type_of(word):                      // 8-bit tag in the top byte
    t = tag(word)
    if t == "[":
        return ARRAY
    if t == "{":
        return OBJECT
    if t == "l":
        return INTEGER
    if t == "d":
        return DOUBLE
    return STRING
function count_type(words, wanted):
    n = 0
    for w in words:
        if type_of(w) == wanted:
            n += 1
    return n
```
After:
```text
ARRAY = "["                                  // the public constants are the stored tags
OBJECT = "{"
INTEGER = "l"
DOUBLE = "d"
STRING = "s"
function count_type(words, wanted):
    n = 0
    for w in words:
        if tag(w) == wanted:
            n += 1
    return n
// 17.5x (baseline) to 62x (native vectors) against a translation behind a call and mixed tags
```

## simdjson-034 — Hand buffers over by move only when they are well filled; otherwise copy and keep the buffer

### Generic form
Before:
```text
append(rope, string&& s):
    copy s.bytes into new blocks
```
After:
```text
append(rope, string&& s):
    if s.size <= 511 or s.size < s.capacity / 2:
        copy s.bytes into new blocks
    else:
        block = external_block(s.bytes, release = free s)
        attach(rope, block)
```

## simdjson-037 — Classify bytes with tiny in-register tables indexed by nibbles

### Generic form
Before:
```text
for i in 0..n:
    c = in[i]
    member[i] = false
    for s in set:                 // e.g. blanks and punctuation
        if c == s: member[i] = true
```
After:
```text
// build: every distinct low-nibble pattern gets one flag bit
//   HI[h] |= bit  if high nibble h uses that pattern
//   LO[l] |= bit  if low nibble l is in the pattern
for i in 0..n:                    // one vector step per 16+ lanes
    c = in[i]
    member[i] = (HI[c >> 4] & LO[c & 15]) != 0
```

## simdjson-039 — Keep lookup tables small: decompose them, compute instead, and keep one copy per program

### Generic form
Before:
```text
function reverse_16(x):
    return table_64k[x]                      // 128 KB: pushes the working data out of the fast cache
```
After:
```text
function reverse_16(x):                      // 0 <= x < 65,536
    return (table_256[x & 255] << 8) | table_256[x >> 8]
// 1.5x when mixed with 24 KB of other data; 0.68-0.81x in a loop that does nothing else
// works for functions that split into independent parts; a smooth function can become multiply and shift instead
```

## simdjson-041 — Move constant work to compile time: paths, keys and fixed output fragments

### Generic form
Before:
```text
fn render(pattern, args):
    for piece in parse(pattern):         // parsed on every call
        write piece or matching argument
```
After:
```text
const PROGRAM = compile("x={} y={}")     // at build time or once
//  = [text("x="), arg(0), text(" y="), arg(1)]
fn render(args):
    for op in PROGRAM:                   // unrolled when constant
        op.run(out, args)
```

## simdjson-044 — Write a fixed batch unconditionally and advance by the true count

### Generic form
Before:
```text
for n in lengths:                  # n is small but unpredictable
  for k in 0..n: dst[o + k] = src[i + k]
  o = o + n;  i = i + n
```
After:
```text
# 16 spare bytes after both buffers
for n in lengths:
  if n <= 16: copy16(dst + o, src + i)     # always 16 bytes
  else: copyExact(dst + o, src + i, n)     # rare
  o = o + n;  i = i + n                    # true count
```

## simdjson-045 — Let the adder's carry chain do sequential run processing

### Generic form
Before:
```text
function escaped(words):             // bit i set: byte i is a backslash
    out = [];  esc = false
    for w in words:
        e = 0
        for i in 0..64:
            if esc:
                e = e | (1 << i);  esc = false
            else if ((w >> i) & 1) != 0: esc = true
        out.append(e)
    return out
```
After:
```text
ODD = 0xAAAAAAAAAAAAAAAA
function escaped(words):             // all unsigned 64-bit, wrapping
    out = [];  carry = 0             // 1 if the next word's first byte is escaped
    for w in words:
        starts = w & u64(~carry)
        maybe = u64(starts << 1)
        runs = u64((maybe | ODD) - starts) xor ODD             // the borrow runs along each run
        out.append(runs xor (w | carry))
        carry = (runs & w) >> 63
    return out
// 27-34x, dense or sparse
```

## simdjson-046 — Compute "inside paired delimiters" as a prefix XOR of the delimiter mask

### Generic form
Before:
```text
function inside(words):              // bit i set: byte i is an unescaped quote
    out = [];  state = 0
    for w in words:
        m = 0
        for i in 0..64:
            state = state xor ((w >> i) & 1)
            m = m | (state << i)
        out.append(m)                // opening quote included, closing quote not
    return out
```
After:
```text
function inside(words):              // unsigned 64-bit
    out = [];  state = 0             // 0 or all ones
    for w in words:
        for s in [1, 2, 4, 8, 16, 32]: w = w xor u64(w << s)   // written out: six steps
        w = w xor state
        out.append(w)
        state = 0xFFFFFFFFFFFFFFFF if (w >> 63) != 0 else 0    // arithmetic shift by 63
    return out
// 18-21x; one carry-less multiply by all ones replaces the six steps: 35-43x
```

## simdjson-047 — Carry block-boundary state as a single bit or an all-ones word

### Generic form
Before:
```text
i = 0
while i + 64 <= n:
    (H, L) = masks(in, i)
    if H == 0 and L == 0: i += 64; continue
    if ((H << 1) mod 2^64) != L: return false
    if top bit of H set: i += 63       // re-read the opener
    else: i += 64
return check_rest(i)
```
After:
```text
carry = 0; bad = 0; i = 0
while i + 64 <= n:
    (H, L) = masks(in, i)
    bad |= (((H << 1) mod 2^64) | carry) ^ L
    carry = H >> 63
    i += 64
// the rest starts one element back if an opener is pending
return bad == 0 and check_rest(i - carry)
```

## simdjson-048 — Compute independent classifications in parallel and mask late

### Generic form
Before:
```text
function punctuation(block, state):      // block: 64 bytes
    q = odd_quotes_so_far(equal_mask(block, QUOTE), state)       // a long chain
    b = blank_out(block, q)              // the classification has to wait for it
    return punctuation_mask(b)
```
After:
```text
function punctuation(block, state):
    p = punctuation_mask(block)          // also counts what is inside of strings
    q = odd_quotes_so_far(equal_mask(block, QUOTE), state)
    return p & ~q                        // the two chains meet only here
// timed with SSE2 and six kinds of punctuation: 9.0 instead of 15 ns for 64 bytes. A test that
// skips blocks that lie completely in a string takes 2.6 to 3.9 ns with long strings and costs
// nothing with short ones
```

## simdjson-050 — Make loads match the width of the stores that fed them

### Generic form
Before:
```text
store_vector(buf, v)
buf[0] = scalar_fix        # narrow store
v = load_vector(buf)       # wide load: stalls
```
After:
```text
v = insert_lane(v, 0, scalar_fix)
# or: reload only with the width that was stored
```

## simdjson-057 — Software-pipeline independent work into a long-latency instruction's shadow

### Generic form
Before:
```text
for i in 0..n:
    x = early(input[i])               // long-latency multiplies
    out[i] = late(x)                  // stalls waiting for x
```
After:
```text
if n > 0:
    x = early(input[0])               // prologue
    for i in 1..n:
        next = early(input[i])        // interleaved with late()
        out[i - 1] = late(x)
        x = next
    out[n - 1] = late(x)              // epilogue
```

## simdjson-058 — Consume intermediate results while they are still in registers

### Generic form
Before:
```text
for i in 0..n: out[i] = a[i] | b[i]
total = 0
for i in 0..n: total += popcount(out[i])
```
After:
```text
total = 0
for i in 0..n:
    w = a[i] | b[i]
    out[i] = w
    total += popcount(w)
```

## simdjson-063 — Pass small handles by value, wide aggregates by reference, and inline leaf cases

### Generic form
Before:
```text
find_large(const Key& key)
# caller: store key to stack; pass address; callee loads it again
```
After:
```text
Param<Key> = Key            if trivially copyable and size <= 2 words
           = const Key&     otherwise
find_large(Param<Key> key)
```

## simdjson-067 — Turn each block of bytes into 64-bit bitmasks with compare plus movemask

### Generic form
Before:
```text
mask = 0
for i in 0..16:
    if block[i] == c:
        mask = mask | (1 << i)
```
After:
```text
v = load_16_bytes(block)
e = compare_equal_bytes(v, splat(c))  // 0xFF or 0x00 per byte
mask = top_bit_of_each_byte(e)        // bit i belongs to byte i
// needs 16 readable bytes; pad the tail of the input
```

## simdjson-068 — Fold validation into the bulk vector pass, with a whole-block ASCII fast path

### Generic form
Before:
```text
if not valid(in, n): return error    // a pass of its own
for each block v of in:
    consume(v)
```
After:
```text
// last block padded with ASCII; consume must tolerate invalid text
state = START; bad = 0
for each block v of in:
    if no byte of v is >= 0x80:
        bad |= unfinished(state)     // a unit cut off by plain text
        state = START
    else:
        (e, state) = check(state, v)
        bad |= e
    consume(v)
bad |= unfinished(state)
if bad != 0: return error            // discard what consume produced
```

## simdjson-069 — Validate a multi-byte grammar with three nibble-table lookups ANDed together

### Generic form
Before:
```text
// RULES: at most 8 forbidden pairs, each given as three nibble sets
prev = 0
for i in 0..n:
    for (HI, LO, CUR) in RULES:
        if (prev >> 4) in HI and (prev & 15) in LO and (in[i] >> 4) in CUR:
            return false
    prev = in[i]
return true
```
After:
```text
// A, B, D: 16 zeroed bytes each, filled once
for (k, (HI, LO, CUR)) in enumerate(RULES):
    for x in 0..16:
        if x in HI:  A[x] |= 1 << k
        if x in LO:  B[x] |= 1 << k
        if x in CUR: D[x] |= 1 << k
bad = 0; prev = 0
for i in 0..n:                  // 16+ lanes a step; prev = bytes one earlier
    bad |= A[prev >> 4] & B[prev & 15] & D[in[i] >> 4]
    prev = in[i]
return bad == 0
// covers rules on two neighbours only; longer units need one more check
```

## simdjson-070 — Compact (left-pack) selected bytes with shuffle masks or a hardware compress instruction

### Generic form
Before:
```text
count = 0
for i in 0..n
    if keep(i)
        out[count] = value[i]; count += 1
```
After:
```text
// n is a multiple of 8 and out has room for 8 elements beyond the final count
// order[m] lists the positions of the set bits of m, lowest first, then zeros
count = 0
for i in 0..n step 8
    m = bitmask of keep(i) .. keep(i + 7)
    store8(out + count, shuffle(load8(value + i), order[m]))
    count += population_count(m)
```

## simdjson-071 — Size each loop step to the register file: wide enough to fill the machine, narrow enough not to spill

### Generic form
Before:
```text
function dot(a, b):                          // one register per step
    s = fill(4, 0); i = 0
    while i + 4 <= len(a):
        s = mul_add(load(a, i, 4), load(b, i, 4), s)     // each step waits for the last addition
        i += 4
    return sum_lanes(s) + scalar_dot(a, b, i)
```
After:
```text
// U: number of independent sums, 4 to 8 with 16 registers
function dot(a, b):
    s = []; i = 0
    for u in 0..U: append(s, fill(4, 0))
    while i + 4 * U <= len(a):
        for u in 0..U: s[u] = mul_add(load(a, i + 4 * u, 4), load(b, i + 4 * u, 4), s[u])
        i += 4 * U
    total = 0
    for u in 0..U: total += sum_lanes(s[u])
    return total + scalar_dot(a, b, i)
// 1,024 values: 1.25-1.37x with 4 or 8 sums; 0.8x with 32, which no longer fit the registers
// 16 to 64 values: 0.96-1.04x with 4 sums, 0.3-0.5x when the step is longer than the input
```

## simdjson-073 — Extract masks and "any set?" answers cheaply on ISAs without movemask

### Generic form
Before:
```text
// emulate one bit per lane; hit lanes are 0x00 or 0xFF
weights = [1, 2, 4, 8, 16, 32, 64, 128] repeated twice
bits = hit & weights, per lane
low  = sum of bits in lanes 0..8
high = sum of bits in lanes 8..16
mask = low | (high << 8)
if mask != 0: return i + count_trailing_zeros(mask)
```
After:
```text
if max_over_lanes(hit) != 0:       // yes/no test
  pairs = view hit as eight 16-bit lanes (little-endian)
  mask = low byte of each (pair >> 4), packed into 64 bits
  mask = mask & 0x8888888888888888 // keep one bit per lane
  return i + count_trailing_zeros(mask) / 4
```

## simdjson-076 — Detect what the OS enables, not only what the CPU advertises

### Generic form
Before:
```text
if cpuid(7).ebx & WIDE_BIT:           // garbage if leaf 7 is absent
    use_wide_kernels()
```
After:
```text
if max_cpuid_leaf() >= 7 and (cpuid(7).ebx & WIDE_BIT):
    if os_uses_extended_save() and saved_state_includes(WIDE_REGISTERS):
        use_wide_kernels()
```

## simdjson-077 — Enable ISA extensions per code region, per compiler, where they help

### liquid-dsp 05be016a7 2026-07-13 · `CMakeLists.txt`
Signal: build configuration that adds every SIMD architecture flag to a whole library target even though the code is meant to choose between instruction-set kernels at runtime.
Source: https://github.com/jgaeddert/liquid-dsp/commit/05be016a7 (MIT)
Before:
```cmake
# CMakeLists.txt
if (C_AVX_FOUND AND ENABLE_SIMD)
    target_compile_options(dotprod PUBLIC ${C_AVX_FLAGS})
endif()
if (C_AVX512_FOUND AND ENABLE_SIMD)
    target_compile_options(dotprod PUBLIC ${C_AVX512_FLAGS})
endif()
/* ... same for SSE4.2, NEON, AVX2, AltiVec ... */
```
After:
```cmake
# CMakeLists.txt
# SIMD instruction sets are now controlled via #pragma GCC target in each SIMD source file

/* dotprod_rrrf.avx.c */
#pragma GCC target("avx")
/* dotprod_rrrf.avx512f.c */
#pragma GCC target("avx512f,avx512dq,avx512vl,avx512bw,fma")
/* dotprod_rrrf.sse.c */
#pragma GCC target("sse")
```

## simdjson-080 — Prefer instructions that are cheap everywhere over ones that are slow on some cores

### Generic form
Before:
```text
// one instruction, non-temporal and microcoded on some CPUs
masked_store(out, pos, value, mask)
```
After:
```text
// read, select, write back: three simple operations
old = load(out, pos)
store(out, pos, (value & mask) | (old & ~mask))
```

## simdjson-082 — Make micro-choices per-ISA knobs instead of one global decision

### Generic form
Before:
```text
USE_SOFT_PREFETCH = true
USE_TABLE_REVERSE = true
USE_VARIANT_A_UP_TO = 2^14           # tuned on one machine
```
After:
```text
if family == ARM:
    USE_SOFT_PREFETCH = false
    USE_TABLE_REVERSE = false        # single instruction
    USE_VARIANT_A_UP_TO = none
else:
    USE_SOFT_PREFETCH = true
    USE_TABLE_REVERSE = true
    USE_VARIANT_A_UP_TO = 2^14
```

## simdjson-083 — Design the scalar fallback for the scalar machine, not as emulated SIMD

### Generic form
Before:
```text
function find_structure(text, kind):    // vector code rebuilt with masks of 64 bits
    out = []
    inside = false
    escaped = false
    before = false                       // the byte before belongs to a number or a word
    for at in 0..length(text) step 64:
        marks = filled(64, false)
        for i in 0..min(64, length(text) - at):
            c = kind[text[at + i]]
            quote = c == QUOTE and not escaped
            escaped = c == BACKSLASH and not escaped
            word = not inside and (c == OTHER or c == BACKSLASH)
            marks[i] = not inside and (quote or c == MARK or (word and not before))
            before = word
            if quote:
                inside = not inside
        for i in 0..64:
            if marks[i]:
                append(out, at + i)
    return out
```
After:
```text
function find_structure(text, kind):    // valid text: a word starts behind a space or a mark
    out = []
    i = 0
    n = length(text)
    while i < n:
        c = kind[text[i]]
        if c != SPACE:
            append(out, i)
        i += 1
        if c == QUOTE:
            while i < n and kind[text[i]] != QUOTE:
                i += if_else(kind[text[i]] == BACKSLASH, 2, 1)
            i += 1                       // behind the closing quote
        else if c == OTHER:
            while i < n and kind[text[i]] == OTHER:
                i += 1
    return out
// timed on JSON text: 2.1 to 3.4x faster
```

## simdjson-084 — Use native wide arithmetic where available, and emulate it so fast paths survive elsewhere

### Generic form
Before:
```text
function wide_product(a, b):             // 128 bits of result, one bit of a after the other
    high, low = 0n, 0n
    for i in 0..64:
        high = ((high << 1n) | (low >> 63n)) & MASK
        low = (low << 1n) & MASK
        if bit(a, 63 - i):
            low += b
            if low > MASK:
                low = low & MASK
                high += 1n
    return high, low
MASK = 0xffffffffffffffffn
```
After:
```text
function wide_product(a, b):
    if HAS_WIDE:                         // asked for when the program is built: compiler and processor
        return native_product(a, b)
    a0, a1 = a & HALF, a >> 32n          // four products of 32 bits; no sum below exceeds 64 bits
    b0, b1 = b & HALF, b >> 32n
    p = a0 * b0
    q = a1 * b0 + (p >> 32n)
    r = a0 * b1 + (q & HALF)
    return a1 * b1 + (q >> 32n) + (r >> 32n), ((r & HALF) << 32n) | (p & HALF)
HALF = 0xffffffffn
// timed: the wide product of the machine is 41 to 68x faster, four products are 25 to 37x
```

## simdjson-087 — Parse decimals as an exact integer mantissa plus a power, with a tiny correctly-rounded fast path

### Generic form
Before:
```text
value = library_parse_double(text)
```
After:
```text
negative = consume_sign()
m = 0; power = 0
while next is a digit: m = m * 10 + digit
if next is '.':
    while next is a digit: m = m * 10 + digit; power = power - 1
if next is 'e' or 'E': power = power + parse_integer()
if -22 <= power <= 0:  v = m / POW10[-power]
else if 0 < power <= 22: v = m * POW10[power]
else: v = m * library_pow(10, power)
value = negative ? -v : v
// correctly rounded double if m <= 2^53 and |power| <= 22;
// longer inputs may differ in the last digits
```

## simdjson-088 — Own the rare slow path: bigint comparison instead of decimal simulation, and no locale-dependent library calls

### Generic form
Before:
```text
function nearest(digits, low, high, locale):     // low and high: the two doubles next to the number
    text = digits.text
    return library_parse(text, locale)           // simulates decimal shifts and asks for the decimal point
```
After:
```text
function nearest(digits, low, high, locale):     // digits: value * 10^power as a large integer
    a, h = digits.value, 2n * low.mantissa + 1n  // the middle is h * 2^(low.power - 1)
    e = low.power - 1
    if digits.power >= 0:
        a = a * 10n ** BigInt(digits.power)
    else:
        h = h * 10n ** BigInt(-digits.power)
    if e >= 0:
        h = h << BigInt(e)
    else:
        a = a << BigInt(-e)
    if a < h or (a == h and low.mantissa % 2n == 0n):    // a tie goes to the even one
        return low.value
    return high.value
// timed for 25 to 60 digits next to the middle of two doubles: 1.5 to 1.8x faster
// only for the rare numbers that the fast path cannot decide
```

## simdjson-089 — Check and convert eight ASCII digits as one 64-bit word (SWAR)

### Generic form
Before:
```text
v = 0
while text[i] is a digit:
    v = v * 10 + (text[i] - '0');  i += 1
```
After:
```text
// text has 8 readable bytes past the end; words are little-endian
loop:
    w = load 8 bytes at text[i]
    high = w & 0xF0F0F0F0F0F0F0F0
    carry = ((w + 0x0606060606060606) & 0xF0F0F0F0F0F0F0F0) >> 4
    if (high | carry) != 0x3333333333333333: break      // not 8 digits
    w = w & 0x0F0F0F0F0F0F0F0F
    w = (w * 2561) >> 8                                 // pairs
    w = ((w & 0x00FF00FF00FF00FF) * 6553601) >> 16      // fours
    w = ((w & 0x0000FFFF0000FFFF) * 42949672960001) >> 32
    v = v * 100000000 + w;  i += 8
finish the last 0..7 digits with the plain loop
// all arithmetic wraps at 64 bits; loses when most numbers are under 8 digits
```

## simdjson-090 — Make variable-length digit runs branch-free and size digit blocks to the real length distribution

### Generic form
Before:
```text
v = 0
while text[i] is a digit:          // exit mispredicts when lengths vary
    v = v * 10 + (text[i] - '0');  i += 1
```
After:
```text
// text has 8 readable bytes past the end; words are little-endian
loop:
    w = load 8 bytes at text[i]
    stop = ((w + 0x4646464646464646) | (w - 0x3030303030303030)) & 0x8080808080808080
    n = trailing_zeros(stop) / 8                 // digits in w; 8 when stop == 0
    if n > 0: x = eight_digits(w << (64 - 8*n))  // zero bytes act as leading zeros
    else:     x = 0
    v = v * POW10[n] + x;  i += n
    if n < 8: return v
// eight_digits masks each byte with 0x0F, then does the three multiply-shift steps
// pays on long runs of mixed lengths; the plain loop wins on fixed or tiny lengths
```

## simdjson-091 — Check integer overflow once from the digit count, not per digit

### Generic form
Before:
```text
for each digit d:
    v = checked_mul(v, 10)         // two overflow tests per digit
    v = checked_add(v, d)
    if overflow: fail
```
After:
```text
skip leading zeros
n = 0;  v = 0
for each digit d:
    v = wrapping(v * 10 + d);  n += 1
if no digit was seen at all, zeros included: fail
if n > 20: overflow
if n == 20 and (first digit != 1 or v < 10^19): overflow     // unsigned 64-bit
```

## simdjson-092 — Classify a number's type by scanning, and parse dynamically typed numbers once into a tagged value

### Generic form
Before:
```text
function number_type(s):
    if parse_int64(s) != null: return "signed"         // converts, only to throw the value away
    if parse_uint64(s) != null: return "unsigned"
    return "double"
```
After:
```text
function number_type(s):                  // s already checked against the number grammar
    i = 0
    if s[0] == "-": i = 1
    while i < len(s) and "0" <= s[i] and s[i] <= "9": i += 1
    if i < len(s): return "double"        // a point or an exponent
    if i <= 18: return "signed"           // cannot overflow
    if parse_int64(s) != null: return "signed"
    return "unsigned"                     // too large even for that: the parser reports it
// mix of integers, decimals and exponents: 3.1-4.4x
// for a value of unknown type: convert once into a tagged number instead of trying each type
```

## simdjson-094 — Format floats with a shortest-round-trip algorithm and fixed-width digit emission

### Generic form
Before:
```text
function digits_of(v):                   // 16 digits, without zeros at the end; v is not 0
    while v % 10 == 0:
        v = v / 10
    t = []
    while v > 0:
        append(t, v % 10)
        v = floor(v / 10)
    return reversed(t)
```
After:
```text
function digits_of(v):                   // v has exactly 16 digits
    high, low = floor(v / 100000000), v % 100000000
    out = eight(high)
    if low != 0:
        append_all(out, eight(low))
    n = length(out)
    while out[n - 1] == 0:               // one instruction on the packed digits: count the zero bytes
        n -= 1
    return out[0..n]
function eight(x):                       // all pairs, then all digits at once in one 64-bit register
    a, b = floor(x / 10000), x % 10000
    p = [floor(a / 100), a % 100, floor(b / 100), b % 100]
    out = []
    for q in p:
        append(out, (q * 103) >> 10, q - 10 * ((q * 103) >> 10))
    return out
// timed for these digits: 2.8 to 15x faster; a shortest-digits algorithm in place of printing with more and
// more digits until the text reads back: 13 to 15x
```

## simdjson-095 — Unescape strings by copying whole blocks unconditionally and patching only at escapes

### Generic form
Before:
```text
loop:
    c = in[i]
    if c is quote: return n
    if c is backslash: out[n] = unescape(in[i+1]);  i += 2
    else: out[n] = c;  i += 1
    n += 1
```
After:
```text
// both buffers have one block of slack
loop:
    block = load 32 bytes at in[i];  store it at out[n]       // always
    q = bitmask(block == quote);  e = bitmask(block == backslash)
    if ((e - 1) & q) != 0: return n + trailing_zeros(q)       // quote comes first
    if e == 0: i += 32;  n += 32
    else:
        k = trailing_zeros(e)
        out[n+k] = unescape(in[i+k+1])
        i += k + 2;  n += k + 1
// no gain when every few bytes are escapes
```

## simdjson-098 — Take the position from the same mask that answered "is there one?"

### Generic form
Before:
```text
for each block of 32 bytes:
    if any byte is special:
        scan the block byte by byte to find which      // second, slow pass
```
After:
```text
for each full block of 32 bytes at i:
    m = bitmask(byte is special)
    if m != 0: return i + trailing_zeros(m)
check the last partial block byte by byte
return length if nothing was found
```

## simdjson-100 — Write short decoded strings straight into the destination's inline buffer

### Generic form
Before:
```text
function read_string(text, at, scratch, s):      // text[at] is the first letter, a quote ends the string
    start = length(scratch)
    while text[at] != QUOTE:
        if text[at] == BACKSLASH:
            at += 1
        append(scratch, text[at])
        at += 1
    s.set(scratch[start..])              // the bytes are written a second time
    return at + 1
```
After:
```text
function read_string(text, at, scratch, s):      // needs 24 readable bytes behind the end of the text
    n = find_first(text, at, 24, QUOTE)
    if n < s.room and find_first(text, at, n, BACKSLASH) == n:   // both from one vector compare
        s.set_short(text[at..at + 24], n)        // copy of fixed size into the string itself
        return at + n + 1
    start = length(scratch)
    while text[at] != QUOTE:
        if text[at] == BACKSLASH:
            at += 1
        append(scratch, text[at])
        at += 1
    s.set(scratch[start..])
    scratch.length = start
    return at + 1
// timed: 4.0 to 4.4x faster for short strings, 1.4 to 1.6x with 20% long ones and 5% with escapes
// find_first gives the third argument if there is none; s.room is at most 24
```

## simdjson-102 — Cut input into record-aligned slices for any number of threads, bounding each slice's search to its own block

### Generic form
Before:
```text
function parse_slice(text, first, last):     // text[first..last) is one of the equal cuts
    if first > 0:
        while first < len(text) and text[first - 1] != "\n":
            first += 1                       // may run far past last, on every thread
    while first < last:
        end = first
        while end < len(text) and text[end] != "\n":
            end += 1
        handle(view(text, first, end))
        first = end + 1
```
After:
```text
function parse_slice(text, first, last):     // a slice owns the records that start in it
    if first > 0:
        while first < last and text[first - 1] != "\n":
            first += 1
        if first == last:
            return                           // inside a long record of an earlier slice
    while first < last:
        end = first
        while end < len(text) and text[end] != "\n":
            end += 1                         // the last record may end behind the slice
        handle(view(text, first, end))
        first = end + 1
// 6-7x less searching for 16 slices when one record of 4 MB covers many of them
// no difference while all records are short
```

## simdjson-105 — Benchmark only the work you mean: warm buffers, no setup copies, no loop overhead, realistic access patterns

### Generic form
Before:
```text
bench search_cached(n):
  text = random_text(n)               // different text per size
  loop:
    m = compile(PATTERN)              // rebuilt every time
    search(m, text)
```
After:
```text
buffer = random_text(MAX, fixed_seed)  // shared by all sizes
bench search_cached(n):
  m = compile(PATTERN)
  search(m, buffer[0 .. n])            // warm up
  loop:
    search(m, buffer[0 .. n])
```

## simdjson-106 — Measure the real input distribution and test against it, including small and synthetic worst cases

### Generic form
Before:
```text
fn pick(methods) {                        // compares the speed in a long run only
    let best = methods[0]
    for m in methods {
        if m.group_cost / m.group < best.group_cost / best.group { best = m }
    }
    return best
}
```
After:
```text
fn pick(methods, observed) {              // observed: size -> how often it came, counted in real use
    let best = null, least = infinity
    for m in methods {
        let sum = 0
        for (size, count) in observed {   // a group that is only partly full costs as much as a full one
            sum += count * (m.setup + (ceil(size / m.group) * m.group_cost))
        }
        if sum < least { least = sum; best = m }
    }
    return best                           // keep a test with rare large sizes too: the counts can change
}
```

## simdjson-107 — Keep naive and alternative variants behind build switches for A/B tests and parameter sweeps

### Generic form
Before:
```text
fn test_fast(inputs, expected) {
  for i in 0..length(inputs) {
    assert_equal(fast(inputs[i]), expected[i])      // a few stored results
  }
}
```
After:
```text
fn test_fast(tries) {
  for k in 0..tries {
    let input = random_input(k)                     // sizes 0, 1, odd, large
    assert_equal(fast(input), simple(input))
  }
}
```

## simdjson-111 — Use fuzzing timeouts to find algorithmic complexity cliffs

### Generic form
Before:
```text
function test(f):                        // passes, however slow f becomes for certain inputs
    for size in [10, 100, 1000]:
        f(make_input(size))
```
After:
```text
function test(f, shapes):                // shapes: also deep nesting, many equal keys, inputs a fuzzer has found
    for make in shapes:
        a = steps(f, make(1000))         // count something, or take the best of several times
        b = steps(f, make(8000))
        if b > 8 * a * 2:                // 8 times the input: at most about 8 times the work
            fail("more than linear: " + b / a + " times")
// counted: a search that starts anew at each item needs 64 times the steps for 8 times the input
```
