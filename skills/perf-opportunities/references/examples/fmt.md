# Before/after examples for fmt cards (57 cards)

Each `## <card id>` section holds one or more examples. A "Generic form" example is language-neutral pseudocode of the technique; the others are real changes, cut down to the lines that show the technique and distilled from the cited commits, not verbatim. Fetch one card's examples with:
awk '/^## fmt-NNN /{p=1;print;next} /^## /{p=0} p' fmt.md

## fmt-002 — Replace arbitrary-precision arithmetic with a bounded fixed-point computation

### Generic form
Before:
```text
// floor(m * 10^k / 2^s) with big numbers
num = big(m)
for i in 0..k:
    num = num * 10                   // grows limb by limb
result = num >> s                    // shift across all limbs
```
After:
```text
// m < 2^53; power[k] = 10^k rounded down to its top 128 bits
// 10^k = power[k] * 2^extra[k], plus a remainder that is
// proven not to change the result for the inputs in use
product = m * power[k]               // 192-bit result, two multiplies
result = product >> (s - extra[k])
```

## fmt-003 — Try a cheap approximation that knows when it may be wrong

### Generic form
Before:
```text
return exact_result(input)           // big-number arithmetic every time
```
After:
```text
estimate, error = approximate(input)
low = finish(estimate - error)
high = finish(estimate + error)
if low == high:
    return low                       // every value in the range agrees
return exact_result(input)
```

## fmt-004 — Remove a large factor first, then continue in a narrower type

### Generic form
Before:
```text
zeros = 0
while n % 10 == 0:                   // 64-bit, one zero per step; n != 0
    n = n / 10
    zeros += 1
```
After:
```text
// n != 0 and n < 10^8 * 2^32, so the quotient fits in 32 bits
zeros = 0
if n % 100000000 == 0:
    n = to_u32(n / 100000000)
    zeros = 8
while n % 10 == 0:                   // 32-bit arithmetic if narrowed
    n = n / 10
    zeros += 1
```

## fmt-005 — Stop computing where the input holds no more information

### Generic form
Before:
```text
for i in 0..precision:               // precision may be 100000
    digits[i] = next_digit(state)
```
After:
```text
// a double has at most 767 significant decimal digits
n = min(precision, 767)
for i in 0..n:
    digits[i] = next_digit(state)
fill digits from n to max(n, precision) with '0'
```

## fmt-006 — Compute a power by squaring and take out the factors of two

### Generic form
Before:
```text
result = 1
for i in 0..exp:
    result = result * 10
```
After:
```text
// 10^exp = 5^exp * 2^exp
result = 1
for bit in bits_of(exp) from highest to lowest:
    result = result * result
    if bit == 1:
        result = result * 5
result = result << exp
```

## fmt-007 — Measure output by counting instead of producing it

### Generic form
Before:
```text
text = format(args)                  // allocates the full text
length = text.length
```
After:
```text
scratch = stack_array(256)
sink = Buffer(scratch, grow_fn = discard)    // adds size to total, size = 0
format_core(sink, args)
length = sink.total + sink.size
```

## fmt-008 — Copy runs between special characters as blocks

### Generic form
Before:
```text
for ch in text:
    if needs_escape(ch): out.append(escape(ch))
    else:                out.push(ch)
```
After:
```text
start = 0
while start < n:
    i = start
    while i < n and not needs_escape(text[i]): i += 1
    out.append(text[start..i])       // possibly empty
    if i == n: break
    out.append(escape(text[i]))
    start = i + 1
```

## fmt-010 — Collect all needed results in a single pass

### Generic form
Before:
```text
count = 0; width = 0
for cp in decode(text):              // pass 1
    width += width_of(cp)
    if width > limit: break
    count += 1
return byte_index_of(text, count)    // pass 2 decodes again
```
After:
```text
width = 0
for cp, position in decode_with_position(text):
    width += width_of(cp)
    if width > limit:
        return position              // byte offset of this code point
return text.length
```

## fmt-012 — Copy a configuration only if this call modifies it

### Generic form
Before:
```text
fn run(value):
    opts = copy(self.options)
    opts.width = resolve(opts.width_ref, opts.width)
    write(value, opts)
```
After:
```text
fn run(value):
    if self.options.width_ref == NONE:
        write(value, self.options)           // no copy
        return
    opts = copy(self.options)
    opts.width = resolve(opts.width_ref, opts.width)
    write(value, opts)
```

## fmt-013 — Do not build an options object for default handling

### Generic form
Before:
```text
fn write_int(out, value, opts = DEFAULTS):
    prefix = make_prefix(value, opts)
    pad = opts.width - size(value, opts)
    ...                              // tests for each option
```
After:
```text
fn write_int(out, value):            // no options: digits only
    if value < 0: out.push('-')
    out.append_digits(magnitude(value))
fn write_int_with(out, value, opts): // the general version
```

## fmt-018 — Fold a threshold comparison into one addition with carry

### Generic form
Before:
```text
d = max_digits[bit_length(n | 1) - 1]
if n < threshold[d]:
    d -= 1
return d
```
After:
```text
// n is a 32-bit value, step[] holds 64-bit values, b in 0..32
// T(b) = largest power of ten below 2^(b+1), or 0 when b < 3
// step[b] = (digits(T(b)) << 32) - T(b), where digits(0) = 1
b = bit_length(n | 1) - 1
return (n + step[b]) >> 32
```

## fmt-020 — Precompute complete encoded pieces for a small domain

### Generic form
Before:
```text
out[0] = 'e'
out[1] = '-' if exp < 0 else '+'
exp = abs(exp); pos = 2              // abs(exp) < 1000
if exp >= 100:
    out[pos] = '0' + exp / 100; pos += 1
    exp = exp % 100
out[pos] = '0' + exp / 10
out[pos + 1] = '0' + exp % 10
return pos + 2
```
After:
```text
// entry = 7 text bytes, then the length in the highest byte
entry = table[exp - MIN_EXP]
store_little_endian(out, entry)      // needs 8 writable bytes
return entry >> 56
```

## fmt-021 — Store a tiny lookup table inside an integer constant

### Generic form
Before:
```text
// length by the top five bits of the first byte, invalid bytes count as 1
lengths = [1,1,1,1, 1,1,1,1, 1,1,1,1, 1,1,1,1,
           1,1,1,1, 1,1,1,1, 2,2,2,2, 3,3,4,1]
return lengths[first_byte >> 3]
```
After:
```text
// entry i holds length - 1 in bits 2*i..2*i+2, 64-bit unsigned
return ((0x3a55000000000000 >> (2 * (first_byte >> 3))) & 3) + 1
```

## fmt-022 — Encode a sparse yes/no table as run lengths and exceptions

### Generic form
Before:
```text
// one bit per value of a 16-bit domain: 8192 bytes
return ((bits[x >> 3] >> (x & 7)) & 1) == 1
```
After:
```text
// runs of alternating answers, the first run is "true"
// one byte below 128, else two bytes: 0x80 | high, low
rest = x; answer = true; i = 0
while i < runs.length:
    len = runs[i]; i += 1
    if len >= 128:
        len = ((len & 127) << 8) | runs[i]; i += 1
    rest -= len
    if rest < 0: break
    answer = not answer
return answer
```

## fmt-024 — Build a sparse lookup table at compile time

### Generic form
Before:
```text
for entry in entries:
    if entry.key == key: return entry.name
return none
```
After:
```text
const SIZE = power_of_two_at_least(2 * entries.length)
const TABLE = build_time_insert_all(entries, SIZE)   // linear probing
i = hash(key) & (SIZE - 1)
while TABLE[i] is used:
    if TABLE[i].key == key: return TABLE[i].name
    i = (i + 1) & (SIZE - 1)
return none
```

## fmt-026 — Test several fields for their defaults with one comparison

### Generic form
Before:
```text
if width == 0 and precision == -1:   // two branches
    fast_path()
if text.length == 2 and text[0] == '{' and text[1] == '}':
    whole_input_path()
```
After:
```text
if (width | (precision + 1)) == 0:   // one branch
    fast_path()
if text.length == 2 and load_u16(text, 0) == bytes_as_u16("{}"):
    whole_input_path()
```

## fmt-027 — Index a table of layouts instead of branching on the shape

### Generic form
Before:
```text
// d = 16 digits, point position p in 0..=16
if p == 0:   write("0."); write(d, 0, 16)
elif p < 16: write(d, 0, p); write("."); write(d, p, 16)
else:        write(d, 0, 16); write(".")
```
After:
```text
// layout[0] = {digits_at: 2, point_at: 1, tail_at: 2}
// layout[p] = {digits_at: 0, point_at: p, tail_at: p + 1} for p > 0
L = layout[p]
out[0] = '0'
copy 16 bytes from d to out + L.digits_at
copy 16 bytes from d + p to out + L.tail_at    // d has 32 readable bytes
out[L.point_at] = '.'
return 17 + (p == 0 ? 1 : 0)         // out has room for 40 bytes
```

## fmt-029 — Collect all rare cases behind a single test

### Generic form
Before:
```text
// exponent field e in 0..2048, fraction f
if e == 2047 and f != 0: return nan()
if e == 2047:            return infinity()
if e == 0 and f == 0:    return zero()
if e == 0:               return subnormal(f)
return normal(e, f)
```
After:
```text
if ((e - 1) mod 2^32) >= 2046:       // unsigned wrap: only 0 and 2047
    if e != 0:
        return nan() if f != 0 else infinity()
    if f == 0:
        return zero()
    return subnormal(f)
return normal(e, f)
```

## fmt-032 — Test membership in a small set with a shift and a mask

### Generic form
Before:
```text
allowed = (t == INT or t == UINT or t == LONG or
           t == ULONG or t == BOOL or t == CHAR)
```
After:
```text
const INTEGRAL = (1<<INT) | (1<<UINT) | (1<<LONG) |
                 (1<<ULONG) | (1<<BOOL) | (1<<CHAR)
allowed = ((INTEGRAL >> t) & 1) == 1     // 0 <= t < word size
```

## fmt-033 — Call the grow routine only after an inline comparison

### Generic form
Before:
```text
while count > 0:
    reserve(size + count)            // call and compare every time
    n = min(count, capacity - size)
    copy n items; size += n; count -= n
```
After:
```text
while count > 0:
    free = capacity - size
    n = count
    if free < count:
        grow(size + count)           // may enlarge or flush
        free = capacity - size       // at least 1 afterwards
        n = min(count, free)
    copy n items; size += n; count -= n
```

## fmt-036 — Peek one token ahead for the usual short form

### Generic form
Before:
```text
fn parse_spec(p):                    // [fill][align][sign][#][0][width]...
    p = parse_align(p)
    p = parse_sign(p)
    p = parse_width(p)
    p = parse_precision(p)
    return parse_type(p)
```
After:
```text
fn parse_spec(p, end):
    if end - p > 1 and p[1] == '}' and is_letter(p[0]):
        return parse_type(p)         // "{:x}", nothing else present
    p = parse_align(p)
    p = parse_sign(p)
    p = parse_width(p)
    p = parse_precision(p)
    return parse_type(p)
```

## fmt-037 — Decode variable-length items with tables of masks and shifts

### Generic form
Before:
```text
if b[0] < 0x80:    cp = b[0]; n = 1
elif b[0] < 0xe0:  cp = (b[0] & 31) << 6 | (b[1] & 63); n = 2
elif b[0] < 0xf0:  cp = (b[0] & 15) << 12 | (b[1] & 63) << 6 | (b[2] & 63); n = 3
else:              cp = (b[0] & 7) << 18 | (b[1] & 63) << 12 |
                        (b[2] & 63) << 6 | (b[3] & 63); n = 4
```
After:
```text
// four readable bytes required; valid input, checks omitted on both sides
mask  = [0, 0x7f, 0x1f, 0x0f, 0x07]
shift = [0, 18, 12, 6, 0]
n = length_of[b[0] >> 3]             // 1..=4
cp = ((b[0] & mask[n]) << 18) | ((b[1] & 63) << 12) |
     ((b[2] & 63) << 6) | (b[3] & 63)
cp = cp >> shift[n]
```

## fmt-039 — Take the high half of a product from the native widening multiplication

### Generic form
Before:
```text
// high 64 bits of x * y from 32-bit halves
a = x >> 32; b = x & 0xffffffff
c = y >> 32; d = y & 0xffffffff
mid = ((b*d) >> 32) + ((a*d) & 0xffffffff) + ((b*c) & 0xffffffff)
high = a*c + ((a*d) >> 32) + ((b*c) >> 32) + (mid >> 32)
```
After:
```text
product = widening_multiply(x, y)    // one instruction, 128-bit result
high = product >> 64
```

## fmt-040 — Keep arithmetic as narrow as the values

### Generic form
Before:
```text
fn write_decimal(value):             // always 64-bit
    v = to_u64(value)
    while v >= 100:
        ...  v % 100 ... v / 100     // 64-bit division
```
After:
```text
fn write_decimal(value):
    if fits_in_32_bits(type_of(value)):
        write_digits_u32(to_u32(value))
    else:
        write_digits_u64(to_u64(value))
```

## fmt-041 — Insert a sentinel bit instead of testing for zero

### Generic form
Before:
```text
// 64-bit x, one digit per byte, first digit in the lowest byte
if x == 0: return 0                      // the scan is undefined for zero
return 8 - leading_zero_bits(x) / 8      // bytes up to the last nonzero one
```
After:
```text
// digits are 0..=9, so the top bit of x is always clear
return (70 - leading_zero_bits((x << 1) | 1)) / 8
```

## fmt-045 — Copy the last partial block into a padded scratch buffer

### Generic form
Before:
```text
while p < end:
    if end - p >= 4: item, n = decode_block(p)
    else:            item, n = decode_careful(p, end)   // second decoder
    p += n
```
After:
```text
// decode_block reads 4 bytes and returns 1 <= n <= 4
while end - p >= 4:
    item, n = decode_block(p)
    p += n
rest = end - p                       // 0 to 3 bytes
tail = zero_filled(3 + 4)
copy rest bytes from p to tail
q = 0
while q < rest:
    item, n = decode_block(tail + q)
    q += n                           // a truncated item is an error
```

## fmt-046 — Settle four outcomes by comparison before each division

### Generic form
Before:
```text
count = 1
while n >= 10:
    n = n / 10
    count += 1
return count
```
After:
```text
count = 1
loop:
    if n < 10:    return count
    if n < 100:   return count + 1
    if n < 1000:  return count + 2
    if n < 10000: return count + 3
    n = n / 10000
    count += 4
```

## fmt-047 — Index a table with the fraction bits left by a reciprocal multiplication

### Generic form
Before:
```text
while value >= 100:
    r = value % 100
    value = value / 100
    pos -= 2
    copy pair[r] to out[pos]
```
After:
```text
// value < 100 * 2^25, so that value * scale fits in 64 bits
// build: for i in 0..100: slot[(32*i) / 25] = slot[(32*i + 3) / 25] = pair[i]
scale = 5497558139                   // 2^39 / 100, plus 1
while value >= 100:
    p = value * scale                // 64-bit product
    pos -= 2
    copy slot[(p >> 32) & 127] to out[pos]   // top 7 fraction bits
    value = p >> 39
```

## fmt-048 — Peel digits off the front of a fixed-point fraction

### Generic form
Before:
```text
// eight digits of n, n < 100000000
for i in 0..4:
    pair = n % 100
    n = n / 100
    copy pairs[pair] to out[6 - 2*i]
```
After:
```text
// n < 100000000; all values are 64-bit
x = ((n * 281474978) >> 16) + 1      // n / 10^6 with 32 fraction bits
copy pairs[x >> 32] to out[0]
for i in 1..4:
    x = (x & 0xffffffff) * 100
    copy pairs[x >> 32] to out[2*i]
```

## fmt-050 — Replace double-word division by a constant with a precomputed reciprocal

### Generic form
Before:
```text
quotient = wide / D                  // library call for 128 / 64 bits
remainder = wide - quotient * D
```
After:
```text
// D has its top bit set; hi < D; V = floor((2^128 - 1) / D) - 2^64
// all of q, r, lo, hi are 64-bit and wrap around
q = V * hi + (hi * 2^64 + lo)        // 128-bit, q1 = high, q0 = low
q1 = q1 + 1
r = lo - q1 * D
if r > q0: q1 = q1 - 1; r = r + D
if r >= D: q1 = q1 + 1; r = r - D
quotient = q1; remainder = r
```

## fmt-051 — Derive digit counts for power-of-two bases from the bit length

### Generic form
Before:
```text
count = 0
do:
    count += 1
    n = n >> k
while n != 0
return count
```
After:
```text
return (bit_length(n | 1) - 1) / k + 1
```

## fmt-054 — Test divisibility and divide with one modular multiplication

### Generic form
Before:
```text
zeros = 0
while n % 10 == 0:                   // n != 0
    n = n / 10
    zeros += 1
```
After:
```text
// n != 0, 32-bit wrapping arithmetic; 0xcccccccd * 5 == 1 (mod 2^32)
zeros = 0
loop:
    q = rotate_right(n * 0xcccccccd, 1)
    if q > 0xffffffff / 10: break    // not a multiple of 10
    n = q
    zeros += 1
```

## fmt-055 — Read quotient and divisibility from different bits of one product

### Generic form
Before:
```text
quotient = n / 10
is_multiple = (n % 10 == 0)
```
After:
```text
// valid for n in 0..=100
product = n * 6554                   // 2^16 / 10 rounded up
quotient = product >> 16
is_multiple = ((product >> 8) & 0xff) == 0
```

## fmt-056 — Choose the scale so that a decimal split becomes a bit split

### Generic form
Before:
```text
// scaled = value * 10^k, an integer part of 17 digits
long_part = scaled >> 64
head = long_part / 10                // depends on long_part
last = long_part - head * 10         // depends on head
```
After:
```text
// scaled = value * 10^(k-1), an integer part of 16 digits
// same digits as long as scaled holds the exact product
head = scaled >> 64
fraction = scaled & (2^64 - 1)
last = (fraction * 10) >> 64         // independent of head
```

## fmt-057 — Round half to even with one biased addition

### Generic form
Before:
```text
unit = 1 << drop                     // drop >= 1
rest = x % unit
x = x - rest
if rest > unit / 2: x += unit
elif rest == unit / 2 and (x / unit) % 2 == 1:
    x += unit
```
After:
```text
half = 1 << (drop - 1)               // drop >= 1
odd = (x >> drop) & 1
x = x + (half - 1 + odd)             // must not overflow the word
x = (x >> drop) << drop
```

## fmt-058 — Detect tag conflicts in several fields with one addition

### Generic form
Before:
```text
for field in [FOREGROUND, BACKGROUND]:
    x = a[field].tag; y = b[field].tag
    if x != UNSET and y != UNSET and (x == TERMINAL or y == TERMINAL):
        fail("cannot combine a terminal colour")
```
After:
```text
// allow merging equal kinds: tags UNSET = 00, RGB = 01, TERMINAL = 11
// 01 + 01 = 010 is fine, 01 + 11 and 11 + 11 carry into the spare bit
if (((a.bits & TAG_MASKS) + (b.bits & TAG_MASKS)) & SPARE_BITS) != 0:
    fail("cannot combine a terminal colour")
```

## fmt-059 — Turn an alignment option into a shift amount

### Generic form
Before:
```text
if align == RIGHT:    left = padding
elif align == CENTER: left = padding / 2
else:                 left = 0
right = padding - left
```
After:
```text
// padding is unsigned and below 2^31
shift_of = [31, 31, 0, 1]            // DEFAULT, LEFT, RIGHT, CENTER
left = padding >> shift_of[align]
right = padding - left
```

## fmt-060 — Erase argument types at the call and keep one shared worker

### Generic form
Before:
```text
generic fn log(format, args...):         // one full copy per type list
    parse format
    for each arg:
        write arg with code for its exact type
```
After:
```text
generic fn log(format, args...):         // a few instructions per call
    items = [tag_and_value(a) for a in args]     // on the stack
    log_erased(format, items)

fn log_erased(format, items):            // compiled once
    parse format
    for item in items:
        switch item.tag: write the matching basic kind
```

## fmt-062 — Store one function pointer instead of a virtual interface

### Generic form
Before:
```text
interface Sink:
    virtual write(bytes)             // indirect call per append
class MemorySink, FileSink, CountSink implement Sink
```
After:
```text
struct Sink: ptr, size, capacity, grow_fn
fn push(sink, byte):
    if sink.size == sink.capacity:
        sink.grow_fn(sink, sink.size + 1)    // rare: enlarge or flush
        if sink.size == sink.capacity: return    // cannot take more
    sink.ptr[sink.size] = byte
    sink.size += 1
```

## fmt-064 — Validate constant input at compile time

### Generic form
Before:
```text
fn print(pattern, args):
    if not matches(pattern, types_of(args)):     // on every call
        fail("bad pattern")
    format(pattern, args)
```
After:
```text
compile_time fn checked(pattern, types):
    if not matches(pattern, types): compile_error("bad pattern")
    return pattern
fn print(pattern = checked(...), args):          // no check at run time
    format(pattern, args)
```

## fmt-069 — Write hot headers so that unoptimised builds stay small

### Generic form
Before:
```text
#define TINY always_inline
fn make_item(x):
    constexpr ok = is_supported(type_of(x))   // may occupy a stack slot
    return wrap(convert(forward(x)))
```
After:
```text
#define TINY (RELEASE ? always_inline : inline)
fn make_item(x):
    enum { ok = is_supported(type_of(x)) }    // never generates code
    return Item{tag, x}
```

## fmt-072 — Replace a heavy dependency by the few lines you need

### Generic form
Before:
```text
include <algorithm>                  // for fill_n and max
include <limits>                     // for one constant
include <windows.h>                  // for one function
```
After:
```text
fn fill_n(out, count, value):
    for i in 0..count: out[i] = value
    return out + count
fn max_of(a, b): return b if a < b else a
declare WriteConsole(handle, text, count, written, reserved)
```

## fmt-073 — Refer to a heavy optional type through an opaque pointer

### Generic form
Before:
```text
include <locale>
fn format(locale: Locale, pattern, args)     // header needed everywhere
```
After:
```text
struct LocaleRef: ptr: opaque pointer = null
fn format(locale: LocaleRef, pattern, args)
// implementation file only
include <locale>
fn use(ref):
    locale = Locale() if ref.ptr == null else copy(as Locale: ref.ptr)
```

## fmt-075 — Merge call sites that differ only in data

### Generic form
Before:
```text
if is_negative:
    write_padded(out, opts, size + 1, writer_with_sign)
elif is_special:
    write_padded(out, opts, 3, writer_for_text)
else:
    write_padded(out, opts, size, writer_plain)      // three copies
```
After:
```text
sign = '-' if is_negative else NONE
text = special_text if is_special else digits
n = text.size + (1 if sign != NONE else 0)
write_padded(out, opts, n, writer(sign, text))       // one copy
```

## fmt-076 — Keep the names of generic instantiations short

### Generic form
Before:
```text
fn format_to<BackInserter<Buffer<char>>,
             BasicContext<BackInserter<Buffer<char>>, char>>(...)
```
After:
```text
class Appender: wraps pointer to Buffer<char>
class Context: BasicContext<Appender, char>
fn format_to<Appender, Context>(...)
```

## fmt-079 — Format three small fields with one multiplication

### Generic form
Before:
```text
// a, b, c in 0..100; writes "aa-bb-cc"
write_two_digits(out + 0, a)
out[2] = sep
write_two_digits(out + 3, b)
out[5] = sep
write_two_digits(out + 6, c)
```
After:
```text
// a, b, c in 0..100; unsigned 64-bit; first text byte is the lowest byte
x = a | (b << 24) | (c << 48)
tens = ((x * 205) >> 11) & 0x000f00000f00000f
x = x + tens * 6                     // each lane is now BCD
x = ((x & 0x00f00000f00000f0) >> 4) | ((x & 0x000f00000f00000f) << 8)
x = x | 0x3030003030003030 | (sep << 16) | (sep << 40)
store_little_endian(out, x)
```

## fmt-080 — Jump to the next delimiter with a vectorised search

### Generic form
Before:
```text
i = 0
while i < n and text[i] != '{':
    if text[i] == '}':
        check_escape(i)                      // "}}" gives one '}'
        i += 1
    out.push(text[i])
    i += 1
```
After:
```text
end = find_byte(text, from: 0, to: n, '{')   // n if not found
p = 0
loop:                                        // literal part 0..end
    q = find_byte(text, from: p, to: end, '}')
    out.append(text[p..q])
    if q == end: break
    check_escape(q)                          // "}}" gives one '}'
    out.append("}")
    p = q + 2
```

## fmt-082 — Leave the gap while writing instead of shifting afterwards

### Generic form
Before:
```text
// n = a + b digits, point after the first a digits
write_digits(out + 1, value, n)
for i in 0..a:                       // move the front part left
    out[i] = out[i + 1]
out[a] = '.'
```
After:
```text
pos = a + 1 + b
for i in 0..b:
    pos -= 1; out[pos] = '0' + value % 10
    value = value / 10
pos -= 1; out[pos] = '.'
write_digits(out, value, a)          // the digits that remain, a >= 1
```

## fmt-084 — Pack the type tags of a short list into one integer

### Generic form
Before:
```text
items = [ {tag: INT, value: a}, {tag: TEXT, value: b} ]
call(items, 2)
tag_of(i) = items[i].tag
```
After:
```text
// 4 bits per tag, up to 15 tags, 0 means "no more items"
const TAGS = INT | (TEXT << 4)
values = [a, b]
call(TAGS, values)
tag_of(i) = (TAGS >> (4 * i)) & 15 if i < 15 else NONE
```

## fmt-085 — Keep rare metadata in a hidden slot before the array

### Generic form
Before:
```text
struct View:
    flags, items, names, name_count      // two extra words in every view
fn find(view, name): search view.names
```
After:
```text
// the creator stores {names, count} in slot 0 and passes slots + 1
struct View:
    flags, items
fn find(view, name):
    if (view.flags & HAS_NAMES) == 0: return none
    header = view.items[-1]              // valid only when flagged
    search header.names, header.count
```

## fmt-087 — Carry a very short string and its length in one integer

### Generic form
Before:
```text
prefix = byte_array(4); n = 0
if negative: prefix[n] = '-'; n += 1
if hex:      prefix[n] = '0'; prefix[n + 1] = 'x'; n += 2
for i in 0..n: out.push(prefix[i])
```
After:
```text
prefix = 0                           // bits 24..32 hold the length
if negative: prefix = '-' + (1 << 24)
if hex:
    shift = 8 * (prefix >> 24)
    prefix += (('0' | ('x' << 8)) << shift) + (2 << 24)
p = prefix & 0xffffff
while p != 0:
    out.push(p & 0xff)
    p = p >> 8
```

## fmt-088 — Write to one buffer type and adapt destinations at the edges

### Generic form
Before:
```text
generic fn format(out: ANY_OUTPUT, args):    // one copy per output type
    for ch in text:
        out.write(ch); out.advance()
```
After:
```text
fn format_core(buf: Buffer, args)            // one copy
generic fn format(out: ANY_OUTPUT, args):
    chunk = stack_array(256)
    buf = Buffer(chunk, grow_fn = flush_to(out))
    format_core(buf, args)
    flush_remaining(buf, out)
```

## fmt-089 — Recognise a wrapped container and append in bulk

### Generic form
Before:
```text
fn copy_to(out, data):               // out appends to some container
    for x in data:
        out.push(x)
```
After:
```text
fn copy_to(out, data):
    container = underlying_container(out)    // known at compile time
    if container is contiguous:
        container.append_range(data)         // one check, one copy
    else:
        for x in data: out.push(x)
```

## fmt-093 — Hold one lock for the whole operation, and buffer when callbacks may lock

### Generic form
Before:
```text
fn print(stream, args):
    temp = Buffer()
    format_core(temp, args)              // always a private buffer
    stream.write(temp)
```
After:
```text
fn print(stream, args):
    if any(may_lock(type_of(a)) for a in args):    // known at compile time
        temp = Buffer()
        format_core(temp, args)          // user code runs without the lock
        stream.write(temp)
    else:
        with stream.lock:
            format_core(stream.buffer, args)
```

## fmt-094 — Use an unsynchronised, larger buffer for output with one owner

### Generic form
Before:
```text
for line in lines:
    fprintf(stream, "%s\n", line)        // lock, parse, copy, unlock
```
After:
```text
buf = Buffer(32 * 1024, grow_fn = write_all_to(fd))
for line in lines:
    format_core(buf, line)               // no lock, formats in place
    buf.push('\n')
write_all(fd, buf.contents)              // at the end; check for errors
close(fd)
```

## fmt-097 — Give a stream interface your own buffer rather than a string stream

### Generic form
Before:
```text
stream = StringStream()
library_write(stream, value)
out.append(stream.to_string())       // allocation and copy
```
After:
```text
sink = StreamAdapter(out)            // put(ch) and put_block(p, n) only
stream = Stream(sink)
library_write(stream, value)         // lands directly in out
```

## fmt-099 — Offer a size switch that drops tables and special paths

### Generic form
Before:
```text
fn count_digits(n):
    return table_version(n)          // tables always linked
```
After:
```text
const OPTIMIZE_SIZE = build_setting("OPTIMIZE_SIZE", 0)
fn count_digits(n):
    if OPTIMIZE_SIZE == 0:
        return table_version(n)
    return loop_version(n)           // no tables, same result
```

### Opus 9bac46c8 2026-10-17 · `src/mapping_matrix.h` · `mapping_matrix_get_ambisonic`
Signal: a source file that unconditionally defines very large constant arrays for every supported level of an optional feature, regardless of whether a given build uses them.
Source: https://github.com/xiph/opus/commit/9bac46c8 (BSD-3-Clause)
Before:
```c
/* Highest ambisonic order with a built-in projection matrix. */
#define MAPPING_MATRIX_MAX_AMBISONIC_ORDER 12

const opus_int16 mapping_matrix_soa_mixing_data[121] = { /* ... */ };
/* ... every order up to 12 always compiled ... */
const opus_int16 mapping_matrix_twelfthoa_mixing_data[29241] = { /* ... */ };

  if (order < 1 || order > MAPPING_MATRIX_MAX_AMBISONIC_ORDER)
    return OPUS_BAD_ARG;
```
After:
```c
#ifndef OPUS_AMBISONICS_MAX_ORDER
# define OPUS_AMBISONICS_MAX_ORDER 5
#endif
#define MAPPING_MATRIX_MAX_AMBISONIC_ORDER OPUS_AMBISONICS_MAX_ORDER

#if MAPPING_MATRIX_MAX_AMBISONIC_ORDER >= 2
const opus_int16 mapping_matrix_soa_mixing_data[121] = { /* ... */ };
#endif
/* ... */
#if MAPPING_MATRIX_MAX_AMBISONIC_ORDER >= 12
const opus_int16 mapping_matrix_twelfthoa_mixing_data[29241] = { /* ... */ };
#endif

  if (order < 1 || order > MAPPING_MATRIX_MAX_AMBISONIC_ORDER)
    return OPUS_UNIMPLEMENTED;
```
