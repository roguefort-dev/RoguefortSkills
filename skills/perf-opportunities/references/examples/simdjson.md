# Before/after examples for simdjson cards (6 cards)

Each `## <card id>` section holds one or more examples. A "Generic form" example is language-neutral pseudocode of the technique; the others are real changes, cut down to the lines that show the technique and distilled from the cited commits, not verbatim. Fetch one card's examples with:
awk '/^## simdjson-NNN /{p=1;print;next} /^## /{p=0} p' simdjson.md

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
