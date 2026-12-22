# Before/after examples for memchr cards (24 cards)

Each `## <card id>` section holds one or more examples. A "Generic form" example is language-neutral pseudocode of the technique; the others are real changes, cut down to the lines that show the technique and distilled from the cited commits, not verbatim. Fetch one card's examples with:
awk '/^## memchr-NNN /{p=1;print;next} /^## /{p=0} p' memchr.md

## memchr-001 — Filter candidates by testing two positions of the pattern across a whole vector

### Generic form
Before:
```text
for i in 0..(n - m + 1):
  if text[i] == pattern[0] and equal(text + i, pattern, m):
    return i
return none
```
After:
```text
// 2 <= m <= n; p != q are positions inside the pattern
i = 0; last_start = n - m
while i + max(p, q) + V <= n:
  hit = (load V at text + i + p) == pattern[p], per lane
  hit = hit & ((load V at text + i + q) == pattern[q], per lane)
  for each set lane k of hit, ascending:
    if i + k <= last_start and equal(text + i + k, pattern, m):
      return i + k
  i += V
return search_scalar(text, from i, pattern)
```

## memchr-002 — Test the statistically rarest parts of the pattern first

### Generic form
Before:
```text
p = 0
q = m - 1                          // first and last, whatever they are
return filtered_search(text, pattern, p, q)
```
After:
```text
// rank[b]: 0 = rarest, 255 = most common; m >= 2
p, q = 0, 1
if rank[pattern[1]] < rank[pattern[0]]: swap(p, q)
for i in 2..min(m, 255):
  if rank[pattern[i]] < rank[pattern[p]]:
    q = p
    p = i
  elif pattern[i] != pattern[p] and
       rank[pattern[i]] < rank[pattern[q]]:
    q = i
return filtered_search(text, pattern, p, q)
```

## memchr-003 — Let the fast scan verify short patterns itself and cap the pattern length to stay linear

### Generic form
Before:
```text
loop:
  c = next_candidate(text, pos)    // leaves and re-enters the scan
  if c == none: return none
  if general_match_at(text, c, pattern): return c
  pos = c + 1
```
After:
```text
if 2 <= m and m <= 32:             // limit found by benchmarking
  return scan_and_verify_in_loop(text, pattern)
else:
  return linear_time_search(text, pattern,
                            accelerated by next_candidate)
```

## memchr-004 — Track how much a prefilter skips and turn it off when it stops paying

### Generic form
Before:
```text
while pos + m <= n:
  pos = next_candidate(text, pos)
  if pos == none or pos + m > n: return none
  if match_at(text, pos, pattern): return pos
  pos += 1
return none
```
After:
```text
calls = 0; skipped = 0
while pos + m <= n:
  c = next_candidate(text, pos)
  if c == none or c + m > n: return none
  calls += 1; skipped += c - pos
  pos = c
  if calls >= 50 and skipped < 8 * calls:
    // the filter no longer pays: finish without it
    return linear_time_search(text, pos, pattern)
  if match_at(text, pos, pattern): return pos
  pos += 1
return none
```

## memchr-005 — Split the pattern at a critical position to get linear search with constant memory

### Generic form
Before:
```text
for pos in 0..(n - m + 1):
  j = 0
  while j < m and pattern[j] == text[pos + j]: j += 1
  if j == m: return pos
return none
```
After:
```text
crit, period = factorize(pattern)  // O(m) once; exact smallest period
pos = 0; known = 0                 // known: matched prefix length
while pos + m <= n:
  i = max(crit, known)
  while i < m and pattern[i] == text[pos + i]: i += 1
  if i < m:
    pos += i - crit + 1; known = 0
    continue
  j = crit
  while j > known and pattern[j-1] == text[pos + j-1]: j -= 1
  if j <= known: return pos
  pos += period
  known = m - period
return none
```

## memchr-006 — Skip a whole window when its last element cannot be in the pattern

### Generic form
Before:
```text
pos = 0
while pos + m <= n:
  if match_at(text, pos, pattern): return pos
  pos += 1
return none
```
After:
```text
// m >= 1
set = 0
for b in pattern: set = set | (1 << (b % 64))
pos = 0
while pos + m <= n:
  if (set >> (text[pos + m - 1] % 64)) & 1 == 0:
    pos += m
    continue
  if match_at(text, pos, pattern): return pos
  pos += 1
return none
```

## memchr-007 — Use the algorithm with the cheapest set-up when the input is tiny

### Generic form
Before:
```text
searcher = build_searcher(pattern) // analysis, tables, dispatch
return searcher.find(text)
```
After:
```text
if n < 64:                         // threshold to be measured
  return rolling_hash_search(text, pattern)
searcher = build_searcher(pattern)
return searcher.find(text)
```

## memchr-008 — Compare windows by a rolling hash whose base is two

### Generic form
Before:
```text
for i in 0..(n - m + 1):
  if equal(text + i, pattern, m): return i   // up to m compares
return none
```
After:
```text
if m > n: return none
want = 0; have = 0; power = 1      // all arithmetic mod 2^32
for i in 0..m:
  want = 2 * want + pattern[i]
  have = 2 * have + text[i]
  if i > 0: power = 2 * power      // weight of the oldest byte
i = 0
loop:
  if have == want and equal(text + i, pattern, m): return i
  if i + m >= n: return none
  have = 2 * (have - text[i] * power) + text[i + m]
  i += 1
```

## memchr-009 — Run a pattern automaton as bits in one integer

### Generic form
Before:
```text
for i in 0..(n - m + 1):
  j = 0
  while j < m and text[i + j] == pattern[j]: j += 1
  if j == m: return i
return none
```
After:
```text
// 1 <= m < word_bits; a 0 bit means "still matching"
miss = table of 256 entries, all ones
for i in 0..m: miss[pattern[i]] = miss[pattern[i]] & ~(1 << i)
state = ~1
for i in 0..n:
  state = (state | miss[text[i]]) << 1
  if state & (1 << m) == 0: return i + 1 - m
return none
```

## memchr-011 — Combine hit masks first, then extract a single position

### Generic form
Before:
```text
p1 = mask1 != 0 ? count_trailing_zeros(mask1) : INFINITY
p2 = mask2 != 0 ? count_trailing_zeros(mask2) : INFINITY
p3 = mask3 != 0 ? count_trailing_zeros(mask3) : INFINITY
return base + min(p1, p2, p3)
```
After:
```text
// at least one mask is known to be non-zero
return base + count_trailing_zeros(mask1 | mask2 | mask3)
// for the last position, take the highest set bit instead
```

## memchr-012 — Choose the strategy once and store its function next to its data

### Generic form
Before:
```text
function find(searcher, text):
  switch searcher.kind:
    case EMPTY:    return 0
    case ONE_BYTE: return find_byte(text, searcher.byte)
    case VECTOR:   return find_vector(searcher.vector, text)
    case GENERAL:  return find_general(searcher.general, text)
```
After:
```text
function build(pattern):
  if length(pattern) == 0: return { run: run_empty }
  if length(pattern) == 1: return { run: run_byte, data: pattern[0] }
  if vector_suits(pattern): return { run: run_vector, data: ... }
  return { run: run_general, data: ... }

function find(searcher, text):
  return searcher.run(searcher.data, text)
```

## memchr-013 — Compare short buffers with inlined 4, 2 and 1-byte loads

### Generic form
Before:
```text
for i in 0..n:
  if a[i] != b[i]: return false
return true
```
After:
```text
i = 0; left = n
while left >= 4:
  if load4(a + i) != load4(b + i): return false
  i += 4; left -= 4
if left >= 2:
  if load2(a + i) != load2(b + i): return false
  i += 2; left -= 2
if left > 0 and a[i] != b[i]: return false
return true
```

## memchr-014 — Choose the unroll factor for each kernel by measurement, and stop where gains end

### Generic form
Before:
```text
// one factor for every kernel
UNROLL = 4
one_key_scan, two_key_scan, three_key_scan, pair_filter: UNROLL
```
After:
```text
// factor per kernel, from benchmarks
one_key_scan:   4 vectors per iteration
two_key_scan:   2
three_key_scan: 2
pair_filter:    1
```

## memchr-016 — Fill every byte of a word by multiplying with 0x0101...01

### Generic form
Before:
```text
w = (b << 8) | b
w = (w << 16) | w
w = (w << 32) | w                  // 64-bit words only
```
After:
```text
w = b * (MAX_WORD / 255)           // 0x0101...01 at any width
```

## memchr-020 — Return a bare result from the hot loop and do the bookkeeping in the caller

### Generic form
Before:
```text
function scan(data, n, key, stats):
  i = 0
  while i + V <= n:
    if hit in block at i:
      r = i + first_hit
      stats.calls += 1; stats.skipped += r
      return r
    i += V
  r = scan_bytes(data, i, n, key)
  stats.calls += 1; stats.skipped += (r == none) ? n : r
  return r
```
After:
```text
function scan(data, n, key):       // nothing but the scan
  i = 0
  while i + V <= n:
    if hit in block at i: return i + first_hit
    i += V
  return scan_bytes(data, i, n, key)

r = scan(data, n, key)
stats.calls += 1
stats.skipped += (r == none) ? n : r
```

## memchr-021 — OR the comparison results of several vectors and branch once per block

### Generic form
Before:
```text
// V lanes per vector
i = 0
while i + V <= n:
  hit = (load V bytes at i) == key, per lane
  if any(hit): return i + first_set(hit)
  i += V
return scan_bytes(data, i, n, key)
```
After:
```text
i = 0
while i + 4*V <= n:
  h0, h1, h2, h3 = compare the vectors at i, i+V, i+2V, i+3V
  if any(h0 | h1 | h2 | h3):       // one test per 4 vectors
    for k in 0..4:
      if any(hk): return i + k*V + first_set(hk)
  i += 4*V
return scan_one_vector_at_a_time(data, i, n, key)  // the other loop
```

## memchr-022 — Cover the unaligned head and the short tail with overlapping vector loads

### Generic form
Before:
```text
i = 0
while i < n and address(data + i) % V != 0:
  if data[i] == key: return i
  i += 1
while i + V <= n:
  if hit in aligned block at i: return its position
  i += V
while i < n:
  if data[i] == key: return i
  i += 1
return none
```
After:
```text
if n < V: return scan_bytes(data, 0, n, key)
if hit in unaligned block at 0: return its position
i = V - address(data) % V          // next aligned spot, 1..V
while i + V <= n:
  if hit in aligned block at i: return its position
  i += V
if i < n:                          // overlaps bytes known clean
  if hit in unaligned block at n - V: return its position
return none
```

## memchr-024 — Write the vector algorithm once over an abstract vector and mask type

### Generic form
Before:
```text
function scan_16(data, n, key):
  ... loop with 16-byte loads and a 16-bit mask ...
function scan_32(data, n, key):
  ... same loop, 32-byte loads and a 32-bit mask ...
// another port converts its mask to one of these formats first
```
After:
```text
function scan<V>(data, n, key):    // inlined per target
  i = 0
  while i + V.LANES <= n:
    hit = V.compare(data + i, key) // opaque, native format
    if V.any(hit): return i + V.first(hit)
    i += V.LANES
  return scan_bytes(data, i, n, key)
scan_16 = scan<Vec16>
scan_32 = scan<Vec32>
```

## memchr-025 — Step down to narrower vectors before falling back to scalar code

### Generic form
Before:
```text
if n < 32: return scan_bytes(data, 0, n, key)
return scan_vectors<32>(data, n, key)
```
After:
```text
if n < 16: return scan_bytes(data, 0, n, key)
if n < 32: return scan_vectors<16>(data, n, key)
return scan_vectors<32>(data, n, key)
```

## memchr-026 — Clear already-tested lanes in the overlapping last block when each hit is costly to verify

### Generic form
Before:
```text
// i = first untested start, last_block < i < last_block + V
for each set lane k of candidates(last_block), ascending:
  if verify(last_block + k): return last_block + k
return none
```
After:
```text
overlap = i - last_block           // lanes tested before
mask = candidates(last_block) & ~((1 << overlap) - 1)
while mask != 0:
  k = count_trailing_zeros(mask)
  if verify(last_block + k): return last_block + k
  mask = mask & (mask - 1)         // drop lowest set bit
return none
```

## memchr-027 — Count matches with a branch-free kernel instead of iterating over them

### Generic form
Before:
```text
count = 0; pos = 0
loop:
  pos = find(data, from pos, key)  // stops at every hit
  if pos == none: return count
  count += 1
  pos += 1
```
After:
```text
count = 0; i = 0
while i + V <= n:
  hit = (load V bytes at i) == key, per lane
  count += number_of_set_lanes(hit)
  i += V
while i < n:
  count += (data[i] == key) ? 1 : 0
  i += 1
return count
```

## memchr-028 — Store pattern offsets in one byte and look only at the first 255 positions

### Generic form
Before:
```text
struct Searcher:
  offset_a: 64-bit integer
  offset_b: 64-bit integer
for i in 0..m: consider(pattern[i], i)
```
After:
```text
struct Searcher:
  offset_a: 8-bit integer
  offset_b: 8-bit integer
for i in 0..min(m, 255): consider(pattern[i], i)
// may choose other offsets; search results are identical
```

## memchr-031 — Benchmark across input size, hit density and hostile inputs, and check every answer

### Generic form
Before:
```text
time(find_all(big_text, rare_word))
```
After:
```text
for size in [empty, tiny, small, huge]:
  for density in [never, rare, uncommon, common, very_common]:
    text, key, expected = case(size, density)
    time(assert count_of(find_all(text, key)) == expected)
for text, key, expected in cases_that_defeat_the_heuristics:
  time(assert count_of(find_all(text, key)) == expected)
// time "search with a prebuilt object" and "build and search" apart
// force full iteration if a shortcut such as count() exists
```

## memchr-032 — Offer optional logging of which strategy was selected

### Generic form
Before:
```text
if vector_available and suits(pattern): use(vector_search)
else: use(scalar_search)           // slow path taken silently
```
After:
```text
macro trace(message): emitted only if LOGGING is enabled at build

if vector_available and suits(pattern):
  trace("building vector searcher")
  use(vector_search)
else:
  trace("building scalar searcher")
  use(scalar_search)
```
