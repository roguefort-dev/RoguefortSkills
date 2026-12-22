# Before/after examples for dav1d cards (50 cards)

Each `## <card id>` section holds one or more examples. A "Generic form" example is language-neutral pseudocode of the technique; the others are real changes, cut down to the lines that show the technique and distilled from the cited commits, not verbatim. Fetch one card's examples with:
awk '/^## dav1d-NNN /{p=1;print;next} /^## /{p=0} p' dav1d.md

## dav1d-001 — Thread a linked list of the interesting elements through the output array itself

### Generic form
Before:
```text
for i in last down to 1:
  cell[scan[i]] = read_level()
for i in 1..=last:
  p = scan[i]
  if cell[p] != 0:              // unpredictable
    cell[p] = finish(cell[p])
```
After:
```text
next = 0                        // slot 0 is handled apart
for i in last down to 1:
  p = scan[i]                   // 1 <= p < 1024
  v = read_level()              // 0 <= v < 2^21
  k = -(v != 0)                 // all ones or 0: no branch
  cell[p] = ((v << 10) | next) & k
  next ^= (next ^ p) & k
while next != 0:
  word = cell[next]
  cell[next] = finish(word >> 10)
  next = word & 1023            // same visiting order
```

## dav1d-003 — Collapse runs of identical inputs into one weighted step

### Generic form
Before:
```text
for cell in cells:
  add_candidate(list, project(cell), 2)
// add_candidate: if value is present, add the weight
//                else append value with the weight
```
After:
```text
i = 0
while i < count:
  n = 1
  while i + n < count and cells[i + n] == cells[i]: n += 1
  add_candidate(list, project(cells[i]), 2 * n)
  i += n
```

## dav1d-004 — Use a stable insertion sort for lists of a handful of elements

### Generic form
Before:
```text
end = count
while end > 0:                   // bubble passes
  last = 0
  for i in 1..end:
    if list[i - 1].weight < list[i].weight:
      swap(list[i - 1], list[i]); last = i
  end = last
```
After:
```text
for i in 1..count:
  item = list[i]
  j = i
  while j > 0 and list[j - 1].weight < item.weight:
    list[j] = list[j - 1]; j -= 1
  list[j] = item
// both are stable, so the order is identical
```

## dav1d-005 — Compute related statistics together and slide the window

### Generic form
Before:
```text
for i in 1..n - 1:
  sum[i] = s[i - 1] + s[i] + s[i + 1]
for i in 1..n - 1:
  squares[i] = s[i - 1] * s[i - 1] + s[i] * s[i]
             + s[i + 1] * s[i + 1]
```
After:
```text
if n < 3: return
a = s[0]; a2 = a * a
b = s[1]; b2 = b * b
for i in 1..n - 1:
  c = s[i + 1]; c2 = c * c
  sum[i] = a + b + c
  squares[i] = a2 + b2 + c2
  a = b; a2 = b2
  b = c; b2 = c2
```

## dav1d-008 — Point at constant defaults instead of copying them for each job

### Generic form
Before:
```text
start(job):
  copy(job.tables, DEFAULT_TABLES)     // every job
  for r in regions(job):
    r.tables = copy(job.tables)
```
After:
```text
start(job):
  job.tables = pointer_to(DEFAULT_TABLES)
  for r in regions(job):
    r.tables = copy(job.tables)        // first private copy
```

## dav1d-009 — Decide once per frame whether a stage has any work

### Generic form
Before:
```text
for row in rows:
  backup_lines(row)
  for block in row:
    for p in planes:
      if strength[block.group][p] != 0:
        filter(block, p)
```
After:
```text
active = 0                       // once per frame
for g in groups: for p in planes:
  if strength[g][p] != 0: active |= 1 << p

if active != 0:
  for row in rows:
    backup_lines(row, active)
    for block in row:
      for p in planes_of(active):
        if strength[block.group][p] != 0:
          filter(block, p)
```

## dav1d-010 — Back up shared pixels only if the neighbour will be modified

### Generic form
Before:
```text
for i in 0..cells:
  next_left = copy(right_border(i))     // always
  if active[i]: filter(i, left)
  left = next_left
```
After:
```text
saved = false
for i in 0..cells:
  if not active[i]: saved = false; continue
  if not saved:                         // cell i-1 untouched
    left = copy(right_border(i - 1))
  if i + 1 < cells and active[i + 1]:
    next_left = copy(right_border(i)); saved = true
  else: saved = false
  filter(i, left)
  left = next_left
// left is only read by filter; cell 0 has a fixed border
```

## dav1d-012 — Compute the base value inside the final step, not as a separate fill

### Generic form
Before:
```text
fill(block, mean_of(edges))
if alpha != 0:
  base = block[0]
  for i in block:
    block[i] = clip(base + scaled(alpha, detail[i]))
```
After:
```text
base = mean_of(edges)
if alpha == 0:
  fill(block, base)
else:
  for i in block:
    block[i] = clip(base + scaled(alpha, detail[i]))
```

## dav1d-013 — Compress a lookup table by storing small offsets from a predictable base

### Generic form
Before:
```text
// index of the k-th zero bit of an 8-bit mask, <= 3 bits set
position = -1
repeat k + 1 times:
  position += 1
  while (mask >> position) & 1: position += 1
return position
```
After:
```text
// OFFSET2[mask >> 2] holds eight 2-bit fields:
//   (k-th zero bit of (mask with bits 0, 1 clear)) - k
rank = k + (mask & 1)
rank += ((mask >> 1) & 1) & (rank > 0)
field = OFFSET2[mask >> 2] >> (2 * rank)
return rank + (field & 3)
// k < number of zero bits
```

## dav1d-015 — Shift, negate or halve table values so they fit the narrowest type

### Generic form
Before:
```text
int16 filter[]  = { 0, 128, -5, 90 }     // 128 breaks int8
int32 mode[]    = { DC, PAETH, SMOOTH }
int16 scale[]   = { 256, 255, 171, 1 }
x = (sum(filter[i] * s[i]) + 64) >> 7
y = value * scale[k]
```
After:
```text
int8  negated[] = { 0, -128, 5, -90 }
uint8 mode[]    = { DC, PAETH, SMOOTH }
uint8 from256[] = { 0, 1, 85, 255 }      // 256 - scale
x = (64 - sum(negated[i] * s[i])) >> 7
y = value * (256 - from256[k])
```

## dav1d-018 — Precompute the answers for a fixed recursive structure

### Generic form
Before:
```text
visit(x, y, size):
  has_right = top_right_available(x, y, size)     // tests
  has_below = bottom_left_available(x, y, size)
  use(has_right, has_below)
  for i in 0..4: visit(child_x(i), child_y(i), size / 2)
```
After:
```text
visit(node, x, y, size):
  use(node.has_right, node.has_below)             // loads
  for i in 0..4:
    visit(node.child[i], child_x(i), child_y(i), size / 2)

root = build_tree(top_right_available,
                  bottom_left_available)          // once
```

## dav1d-019 — Tabulate a small-domain function when its parameters change

### Generic form
Before:
```text
for edge in edges:
  limit = edge.level
  if sharpness > 0:
    limit >>= (sharpness + 3) >> 2
    limit = min(limit, 9 - sharpness)
  limit = max(limit, 1)
  filter(edge, limit, 2 * (edge.level + 2) + limit)
```
After:
```text
on_change(sharpness):
  for level in 0..64:
    inner[level] = limit_of(level, sharpness)  // as before
    outer[level] = 2 * (level + 2) + inner[level]

for edge in edges:
  filter(edge, inner[edge.level], outer[edge.level])
```

## dav1d-021 — Unroll a loop into straight decisions when the bound is always the same

### Generic form
Before:
```text
// callers always pass n == 8 << k
i = 0; base = 0; bits = k
while (2 << bits) < n:
  if read_bit() == 0: break
  bits = k + i; i += 1
  base = 1 << bits
return read_bits(bits) + base
```
After:
```text
assert n >> k == 8
base = 0
if read_bit():
  if read_bit():
    k += read_bit() + 1
  base = 1 << k
return read_bits(k) + base
```

## dav1d-022 — Hoist an optional feature test out of the loop and simplify the common path

### Generic form
Before:
```text
for i in items:
  scale = weights ? (base * weights[i] + 16) >> 5 : base
  out[i] = min((scale * level[i]) >> shift, limit)
```
After:
```text
if weights:
  for i in items:
    scale = (base * weights[i] + 16) >> 5
    out[i] = min((scale * level[i]) >> shift, limit)
else:
  // base * max_level >> shift <= limit by table design
  for i in items:
    out[i] = (base * level[i]) >> shift
```

## dav1d-024 — Split a filter by which parameters are zero and simplify each version

### Generic form
Before:
```text
for each pixel p:
  sum = 0
  for t in primary_taps:   sum += weight * limit(t, primary)
  for t in secondary_taps: sum += weight * limit(t, secondary)
  out = clamp(p + round(sum), min_of(taps), max_of(taps))
```
After:
```text
if primary != 0 and secondary != 0:
  for each pixel: full version with clamp
elif primary != 0:
  for each pixel: out = p + round(primary_sum(p))
elif secondary != 0:
  for each pixel: out = p + round(secondary_sum(p))
else: out = p
// with zero strength, limit() is 0 for every tap
// one term alone cannot leave [min, max] of its taps
```

## dav1d-025 — Split a loop into start, middle and end so the middle has no conditions

### Generic form
Before:
```text
for x in 0..w:
  sum = 0
  for k in -3..=3:
    i = clamp(x + k, 0, w - 1)
    sum += weight[k] * s[i]
  out[x] = sum
```
After:
```text
edge(x):  the loop body above
if w < 6:
  for x in 0..w: edge(x)
else:
  for x in 0..3: edge(x)
  for x in 3..w - 3:
    sum = 0
    for k in -3..=3: sum += weight[k] * s[x + k]
    out[x] = sum
  for x in w - 3..w: edge(x)
```

## dav1d-027 — Base a branch on the earliest value that decides it

### Generic form
Before:
```text
n = popcount(mask)               // 3 cycles
if n == 0: goto nothing
use(n)
```
After:
```text
if mask == 0: goto nothing       // known at once
n = popcount(mask)
use(n)
```

## dav1d-028 — Stop a minimum or maximum search when the limit is reached

### Generic form
Before:
```text
best = 8
for y in 0..h:
  for x in 0..w:
    best = min(best, map[y][x])
```
After:
```text
best = 8
for y in 0..h:
  for x in 0..w:
    best = min(best, map[y][x])
  if best == 0: break            // nothing is below 0
```

## dav1d-029 — Fuse a chain of calls that always follow each other into one routine

### Generic form
Before:
```text
value = 3
repeat 4 times:
  digit = read_digit(state)      // loads and stores state
  value += digit
  if digit < 3: break
```
After:
```text
read_chain(state):
  s = load(state)                // once
  d = step(s); value = 3 + d
  if d == 3:
    d = step(s); value = 6 + d
    if d == 3:
      d = step(s); value = 9 + d
      if d == 3:
        value = 12 + step(s)
  store(state, s)                // once
  return value
```

## dav1d-032 — Return to the instruction after the call; report outcomes by value

### Generic form
Before:
```text
caller:
  call filter
  store_all_pixels()
after:
  ...
filter:
  if nothing_to_do: pop return address; jump after
  return
```
After:
```text
caller:
  status = call filter
  if status != NOTHING: store_all_pixels()
  ...
filter:
  if nothing_to_do: return NOTHING
  return CHANGED
```

## dav1d-033 — Derive a small step function from shifts instead of comparisons

### Generic form
Before:
```text
rate = 4
if count > 15: rate += 1
if count > 31: rate += 1
if symbols > 3: rate += 1
if count < 32: count += 1
```
After:
```text
rate = 4 + (count >> 4) + (symbols > 3)
count += (count < 32)
// count never exceeds 32, so count >> 4 is 0, 1 or 2
```

## dav1d-039 — Merge two successive rounding shifts into one

### Generic form
Before:
```text
t = (sum + 2) >> 2
out = clip((t + 8) >> 4)
```
After:
```text
out = clip((sum + 2 + (8 << 2)) >> 6)
// exact, because nested floor divisions combine
```

## dav1d-040 — Delete fast paths that real data never takes

### Generic form
Before:
```text
transform(block, kind, last):
  if last == 0 and kind == COSINE:   return constant(block)
  if last == 0 and kind == SINE:     return sine_dc(block)
  if last == 0 and kind == IDENTITY: return identity_dc(block)
  return general(block, kind, last)
```
After:
```text
transform(block, kind, last):
  if last == 0 and kind == COSINE:   return constant(block)
  return general(block, kind, last)
// the general path covers the removed cases exactly
```

## dav1d-041 — Let the compiler discard fallbacks the build target can never use

### Generic form
Before:
```text
init(table):
  table.filter = filter_portable
  if cpu_flags() & BASE:  table.filter = filter_base
  if cpu_flags() & WIDE:  table.filter = filter_wide
```
After:
```text
cpu_flags():                     // inline
  flags = detected
  if TARGET_GUARANTEES_BASE: flags |= BASE   // constant
  return flags
init(table):
  if not (TRIM and TARGET_GUARANTEES_BASE):
    table.filter = filter_portable
  if cpu_flags() & BASE: table.filter = filter_base
  if cpu_flags() & WIDE: table.filter = filter_wide
```

## dav1d-043 — Let variants jump into one shared ending

### Generic form
Before:
```text
variant_a(block):
  prepare_a(block)
  transpose(block); add_to_output(block); clear(block)
variant_b(block):
  prepare_b(block)
  transpose(block); add_to_output(block); clear(block)
```
After:
```text
variant_a(block):
  prepare_a(block)
  return finish(block)           // tail jump
variant_b(block):
  prepare_b(block)
  return finish(block)           // tail jump
finish(block):
  transpose(block); add_to_output(block); clear(block)
```

## dav1d-046 — Test several small neighbours with one wide integer load

### Generic form
Before:
```text
any_different = false
for i in 0..8:
  if context[i] != 0x40: any_different = true

same = a.x0 == b.x0 and a.y0 == b.y0 and
       a.x1 == b.x1 and a.y1 == b.y1
```
After:
```text
any_different = load64(context) != 0x4040404040404040

same = as_uint64(a) == as_uint64(b)
// struct of four int16 fields without padding
```

## dav1d-048 — Fill small runs with one store chosen by size class

### Generic form
Before:
```text
for each array a in block_state:      // about 12 arrays
  fill(a + position, a.value, size)   // size is 1..32
```
After:
```text
switch log2(size):                    // one dispatch
  case 0: for each a: store8(a + position, a.value)
  case 1: for each a: store16(a + position, a.value * 0x0101)
  case 2: for each a: store32(a + position, a.value * 0x01010101)
  case 3: for each a: store64(a + position,
                              a.value * 0x0101010101010101)
  default: for each a: fill_vector(a + position, a.value, size)
// size is a power of two; value is one byte
```

## dav1d-049 — Build one element template and copy it, rather than writing fields per element

### Generic form
Before:
```text
for y in 0..h:
  for x in 0..w:
    rows[y][left + x].mv   = block.mv
    rows[y][left + x].ref  = block.ref
    rows[y][left + x].size = block.size
```
After:
```text
template = { block.mv, block.ref, block.size }  // 12 bytes
pattern  = repeat(template, 4)                  // 48 bytes
for y in 0..h:
  // whole groups of four; w a multiple of 4 or
  // the row has slack that is overwritten later
  for x in 0..w step 4:
    store48(rows[y] + left + x, pattern)
```

## dav1d-050 — Pass a whole row and its masks to the kernel rather than one cell per call

### Generic form
Before:
```text
for x in 0..cells:
  if mask[SMALL] & (1 << x):
    filter_cell_small(p + 4 * x, limits[x])
  elif mask[LARGE] & (1 << x):
    filter_cell_large(p + 4 * x, limits[x])
```
After:
```text
filter_row(p, mask, limits, cells)

filter_row(p, mask, limits, cells):
  for x in 0..cells step 4:
    small = expand_bits(mask[SMALL] >> x)
    large = expand_bits(mask[LARGE] >> x)
    v = load(p + 4 * x)
    v = select(small, small_result(v, limits + x),
        select(large, large_result(v, limits + x), v))
    store(p + 4 * x, v)
// cells are independent; cells is a multiple of 4
```

## dav1d-051 — Pad missing samples with a value that all later operations ignore

### Generic form
Before:
```text
for t in taps:
  if available(t):
    sum += weight * limit(value[t] - p)
    low  = min(low, value[t])
    high = max(high, value[t])
```
After:
```text
// padding holds 0x8000 = 32768 unsigned = -32768 signed
for t in taps:
  sum += weight * limit(value[t] - p)   // 0 if far away
  low  = min_unsigned(low, value[t])
  high = max_signed(high, value[t])
// real samples are below 32768
```

## dav1d-052 — Subtract a bias so intermediates fit 16-bit lanes

### Generic form
Before:
```text
int32 temp[]
temp[i] = value                         // 0 .. 40000
out = (temp[0] * w0 + temp[1] * w1 + 32) >> 6
// w0 + w1 = 64
```
After:
```text
BIAS = 8192
int16 temp[]
temp[i] = value - BIAS                  // -8192 .. 31808
out = (temp[0] * w0 + temp[1] * w1 + 32 + BIAS * 64) >> 6
// the products are accumulated in 32 bits
```

## dav1d-053 — Stay in 8-bit lanes by proving bounds and splitting the accumulator

### Generic form
Before:
```text
int16 sum = 0
for t in taps:
  sum += int16(weight[t] * limit(t))
out = clip8(p + ((8 + sum - (sum < 0)) >> 4))
```
After:
```text
int8 a = 0, b = 0                 // |a| <= 127, |b| <= 127
for t in first_taps:  a += weight[t] * limit(t)
for t in second_taps: b += weight[t] * limit(t)
half = halving_add(a, b - (a + b < 0))
//   floor((a + b - negative) / 2), computed in 9 bits
delta = (half + 4) >> 3
out = add_saturated_unsigned(p, delta)
```

## dav1d-055 — Use a rounding high multiply instead of widening to 32 bits

### Generic form
Before:
```text
product = widen(scale) * grain           // 32-bit lanes
noise = narrow((product + (1 << (s - 1))) >> s)
```
After:
```text
prepared = scale << (15 - s)             // stays in 16 bits
noise = rounding_doubling_high_multiply(prepared, grain)
//    = (2 * prepared * grain + 32768) >> 16
// scale <= 255 and s >= 8, so prepared <= 32640
```

## dav1d-058 — Pad row strides that are multiples of a large power of two

### Generic form
Before:
```text
stride = round_up(row_bytes, 64)
```
After:
```text
stride = round_up(row_bytes, 64)
if stride % 1024 == 0:
  stride += 64
// all accesses use stride, so results are unchanged
```

## dav1d-059 — Pass data between passes as a compact stream in consumption order

### Generic form
Before:
```text
// first pass
info[y][x] = { kind, eob, type }    // 12 bytes per grid cell
// second pass
for block at (x, y) in order:
  use(info[y][x])
```
After:
```text
// first pass; eob < 1024, type < 32
append16(stream, (eob << 5) | type)
if kind == PALETTE: append(stream, palette)
// second pass, same block order
for block in order:
  v = read16(stream)
  eob = v >> 5; type = v & 31
  if block.kind == PALETTE: palette = read(stream)
  use(block.kind, eob, type)
```

## dav1d-061 — Interleave separable passes over a ring of a few rows

### Generic form
Before:
```text
// in is defined for rows -1 ..= height
temp = array[height + 2][width]
for y in 0..height + 2:
  horizontal(temp[y], in[y - 1])
for y in 0..height:
  vertical(out[y], temp[y], temp[y + 1], temp[y + 2])
```
After:
```text
ring = array[3][width]
a, b, c = ring[0], ring[1], ring[2]
horizontal(a, in[-1])
horizontal(b, in[0])
for y in 0..height:
  horizontal(c, in[y + 1])
  vertical(out[y], a, b, c)
  a, b, c = b, c, a            // rotate pointers
```

## dav1d-062 — Pack array elements to the exact field widths they need

### Generic form
Before:
```text
struct Cell:                 // 8 bytes
  int16 dy, dx
  int8  source
  // 3 bytes of padding
cells = array[rows * columns] of Cell
```
After:
```text
struct Cell packed:          // 5 bytes
  int16 dy, dx
  int8  source
cells = array[rows * columns] of Cell
```

## dav1d-065 — Do not store array entries whose value is implied

### Generic form
Before:
```text
row = [p0, p1, p2, 0, counter]       // 0 always ends the row
i = 0
while key < row[i]: i += 1           // stops at the 0
counter = row[4]
```
After:
```text
row = [p0, p1, p2, counter]          // four aligned values
i = 0
while i < 3 and key < row[i]: i += 1 // implied 0 at index 3
counter = row[3]
// a vector compare tests all entries at once
```

## dav1d-066 — Combine two-dimensional offsets into one precomputed linear offset

### Generic form
Before:
```text
for k in 0..2:
  (dy, dx) = direction[dir][k]
  a = temp[(y + dy) * stride + x + dx]
  b = temp[(y - dy) * stride + x - dx]
```
After:
```text
// offset[dir][k] = dy * STRIDE + dx, fits in int8
p = y * STRIDE + x
for k in 0..2:
  o = offset[dir][k]
  a = temp[p + o]
  b = temp[p - o]
```

## dav1d-070 — Free and allocate instead of reallocating when the old contents are dead

### Generic form
Before:
```text
if capacity < needed:
  buffer = reallocate(buffer, needed)   // copies old bytes
  capacity = needed
fill(buffer, needed)
state = allocate(size); set_zero(state, size)
```
After:
```text
if capacity < needed:
  free(buffer)
  buffer = allocate(needed)
  capacity = needed
fill(buffer, needed)                    // overwrites all
state = allocate_zeroed(size)
```

## dav1d-071 — Save the few input lines a neighbour will overwrite so rows can run in parallel

### Generic form
Before:
```text
for r in 0..rows:              // strictly in order
  above = r > 0 ? saved_line : null
  saved_line = copy(last_line(image, r))
  filter_in_place(image, r, above, first_line(image, r + 1))
```
After:
```text
for r in 0..rows:
  first[r] = copy(first_line(image, r))
  last[r]  = copy(last_line(image, r))
parallel for r in 0..rows:
  above = r > 0        ? last[r - 1]  : null
  below = r + 1 < rows ? first[r + 1] : null
  filter_in_place(image, r, above, below)
```

## dav1d-076 — Track out-of-order completion with a bitmap and read the finished prefix with one bit scan

### Generic form
Before:
```text
complete(i):
  lock(l); done[i] = true; unlock(l)
prefix():
  lock(l)
  n = 0
  while n < count and done[n]: n += 1
  unlock(l)
  return n
```
After:
```text
complete(i):
  atomic_or(word[i / 32], 1 << (i % 32), release)
prefix():
  for w in 0..words:
    missing = ~load(word[w], acquire)     // 32 bits
    if missing != 0:
      return w * 32 + trailing_zeros(missing)
  return words * 32
// bits past count stay 0 unless count fills the last word
```

## dav1d-077 — Replace nested thread pools with one pool that takes any ready task

### Generic form
Before:
```text
item_pool   = threads(4)     // each waits on its item
region_pool = threads(4)     // each waits on its region
filter_pool = threads(2)     // each waits on a row
worker(row):
  while progress[row - 1] < needed:
    wait(row_condition)      // core is idle here
  run(row)
```
After:
```text
pool = threads(cpu_count)
worker():
  loop:
    task = first task in queue where ready(task)
    if none: wait(global_condition); continue
    remove task from queue
    run(task)
ready(task):
  return progress[task.input] >= task.needed
```

## dav1d-078 — Run the tasks that unblock other work first

### Generic form
Before:
```text
order(a, b):
  if a.item != b.item: return a.item - b.item
  return a.step - b.step       // natural pipeline order
```
After:
```text
rank = { INIT: 0, PUBLISH_STATE: 1, DECODE: 2, FILTER: 3 }
order(a, b):
  // cheap setup of every item comes first
  if (a.kind == INIT) != (b.kind == INIT):
    return a.kind == INIT ? -1 : 1
  if a.item != b.item: return a.item - b.item
  return rank[a.kind] - rank[b.kind] or a.row - b.row
  // same results, different execution order
```

## dav1d-079 — Split a task at the first point where it needs someone else's result

### Generic form
Before:
```text
setup(item):
  wait_for(previous.tables)
  allocate_buffers(item)
  compute_geometry(item)
  item.tables = copy(previous.tables)
```
After:
```text
setup_head(item):              // ready immediately
  allocate_buffers(item)
  compute_geometry(item)
  enqueue(setup_tail, item)

setup_tail(item):              // ready when tables exist
  item.tables = copy(previous.tables)
```

## dav1d-081 — Wait for the part of the input that is actually read

### Generic form
Before:
```text
ready(row):
  for r in 0..inputs:
    if progress[r] < height[r]:  // whole input
      return false
  return true
```
After:
```text
parse(row):                      // need[row][*] starts at 0
  for b in blocks(row):
    need[row][b.input] = max(need[row][b.input], b.end_line)

ready(row):
  for r in 0..inputs:
    if need[row][r] > 0 and progress[r] < min(need[row][r], height[r]):
      return false
  return true
```

## dav1d-083 — Size pipeline depth with the square root of the thread count

### Generic form
Before:
```text
items_in_flight = thread_count
// 16 threads: 16 full buffer sets, 16 items of latency
```
After:
```text
items_in_flight = min(8, ceil(sqrt(thread_count)))
// 16 threads: 4 buffer sets, 4 items of latency
// different memory and latency, same output
```

## dav1d-084 — Enable look-ahead buffering only if the feature that needs it is active

### Generic form
Before:
```text
on_item(item):
  if cached != null and item.group != cached.group:
    output(cached)
  cached = item                  // always one item late
at_end: if cached != null: output(cached)
```
After:
```text
on_item(item):
  if max_layer == 0:             // one item per group
    output(item); return
  if cached != null and item.group != cached.group:
    output(cached)
  cached = item
at_end: if cached != null: output(cached)
// same items in the same order, only earlier
```

## dav1d-087 — Convert input once when it enters the window, not at every use

### Generic form
Before:
```text
refill: window ^= byte << shift

decode(limit):                   // every symbol
  value = complement(window)
  bit = value >= limit
  if bit: value -= limit
  window = complement(value)
  return bit
```
After:
```text
refill: window ^= complement8(byte) << shift
// the window always holds the complemented value

decode(limit):                   // every symbol
  bit = window >= limit
  if bit: window -= limit
  return bit
```

## dav1d-088 — Choose the decoder variant by alphabet size at the call site

### Generic form
Before:
```text
decode(table, n):                // any n
  i = 0
  while value < table[i]: i += 1
  adapt_all(table, n, i)
  return i

flag = decode(flag_table, 2)
```
After:
```text
decode_two(table):               // one compare
  bit = value < table[0]
  adapt_one(table, bit)
  return bit                     // same symbol numbering

flag = decode_two(flag_table)
mode = decode_up_to_4(mode_table, 3)
kind = decode_up_to_16(kind_table, 13)
```
