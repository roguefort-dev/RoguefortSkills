# Before/after examples for ggmlvk cards (24 cards)

Each `## <card id>` section holds one or more examples. A "Generic form" example is language-neutral pseudocode of the technique; the others are real changes, cut down to the lines that show the technique and distilled from the cited commits, not verbatim. Fetch one card's examples with:
awk '/^## ggmlvk-NNN /{p=1;print;next} /^## /{p=0} p' ggmlvk.md

## ggmlvk-001 — Decode each compressed block once and apply it to all columns

### Generic form
Before:
```text
for j in 0..cols {
  for r in 0..rows {
    let s = 0
    for b in 0..blocks {
      s += dot(decode(a, r, b), x[j], b)       // decoded again for every j
    }
    y[j][r] = s
  }
}
```
After:
```text
for r in 0..rows {
  let s = zeros(cols)                          // few columns: stays in registers
  for b in 0..blocks {
    let w = decode(a, r, b)
    for j in 0..cols { s[j] += dot(w, x[j], b) }
  }
  for j in 0..cols { y[j][r] = s[j] }
}
```

## ggmlvk-003 — Turn a sparse mask into an index list before the heavy loop

### Generic form
Before:
```text
for q in 0..queries {
  for i in 0..n {
    if keep[i] { acc[q] += heavy(q, i) }       // walks over every position
  }
}
```
After:
```text
let len = ceil(n / segs)
for s in 0..segs {                             // one segment per subgroup
  cnt[s] = 0
  for i in (s * len)..min(n, (s + 1) * len) { if keep[i] { cnt[s] += 1 } }
}
barrier()
for s in 0..segs {
  let o = 0
  for p in 0..s { o += cnt[p] }
  for i in (s * len)..min(n, (s + 1) * len) { if keep[i] { list[o] = i; o += 1 } }
}
barrier()
for q in 0..queries { for i in list { acc[q] += heavy(q, i) } }
```

## ggmlvk-004 — Keep a running maximum so that softmax needs one pass and can be split

### Generic form
Before:
```text
let m = -Infinity
for i in 0..n { m = max(m, score(i)) }
let sum = 0, out = 0
for i in 0..n {
  let e = exp(score(i) - m)                  // every score a second time
  sum += e; out += e * v[i]
}
return out / sum
```
After:
```text
// at least one score is finite; equal up to rounding; N: block length, such as 64
let m = -Infinity, sum = 0, out = 0, s = array(N)
for a in 0..n step N {
  let c = min(N, n - a), top = -Infinity
  for i in 0..c { s[i] = score(a + i); top = max(top, s[i]) }
  if top == -Infinity { continue }           // the whole block is masked
  if top > m {
    let r = exp(m - top)                     // 0 for the first block
    sum = sum * r; out = out * r; m = top    // at most once for a block
  }
  for i in 0..c { let e = exp(s[i] - m); sum += e; out += e * v[a + i] }
}
return out / sum
// parts of the input give (m, sum, out) each and are joined by the same rule
```

## ggmlvk-006 — Select the top K in rounds and discard the rest after each

### Generic form
Before:
```text
let all = with_index(x)
sort_descending(all)                         // the full list, for K results
return all.slice(0, K)
```
After:
```text
// B >= 2 * K, K >= 1; equal values may come in another order
let cur = with_index(x), groups = 0
while groups != 1 {
  let next = []
  groups = max(1, ceil(cur.length / B))
  for g in 0..groups {                       // blocks run in parallel
    let block = cur.slice(g * B, (g + 1) * B)
    sort_descending(block)
    append(next, block.slice(0, K))
  }
  barrier()
  cur = next
}
return cur
```

## ggmlvk-007 — Find the K-th value by counting digits instead of sorting

### Generic form
Before:
```text
sort_descending(keys)
barrier()
for i in 0..min(K, n) { keep(keys[i]) }
```
After:
```text
// keys are unsigned 32-bit numbers in the order of the values; digits of 4 bits
let low = 0, want = min(K, n), shift = 28
while shift >= 0 {
  let cnt = zeros(16)
  for t in 0..n {
    let d = floor((keys[t] - low) / pow2(shift))
    if d >= 0 && d < 16 { cnt[d] += 1 }
  }
  barrier()
  let b = 15
  while cnt[b] < want { want -= cnt[b]; b -= 1 }
  low += b * pow2(shift); shift -= 4                  // low ends as the K-th key
}
for t in 0..n { if keys[t] > low { keep(keys[t]) } }
for i in 0..want { keep(low) }                        // copies equal to the limit
```

## ggmlvk-008 — Fit the sorting network to the input and carry the keys along

### Generic form
Before:
```text
const SIZE = 1024
for t in 0..SIZE { idx[t] = t }
for k in stages(SIZE) {
  for j in substeps(k) {
    exchange_if(idx, k, j, SIZE, key_from_global)   // loads x[idx[t]] each time
    barrier()
  }
}
```
After:
```text
let size = 1
while size < n { size = size * 2 }                  // builds exist for each power of two
for t in 0..size { idx[t] = t; key[t] = (t < n) ? x[t] : Infinity }
barrier()
for k in stages(size) {
  for j in substeps(k) {
    exchange_pairs(key, idx, k, j, size)            // key and index move together
    barrier()
  }
}
```

## ggmlvk-010 — Recognize a structured matrix and run its fast transform

### Generic form
Before:
```text
for i in 0..N {                          // N is a power of two
  y[i] = 0
  for j in 0..N { y[i] += H[i][j] * x[j] }
}
```
After:
```text
for i in 0..N { y[i] = x[i] }
let h = 1
while h < N {
  for i in 0..N {
    if (i & h) == 0 {
      let a = y[i], b = y[i + h]
      y[i] = a + b
      y[i + h] = a - b
    }
  }
  h = h * 2
}
```

## ggmlvk-024 — Subtract a constant from four packed bytes with one integer subtraction

### Generic form
Before:
```text
fn minus4(v) {
  let r = 0
  for k in 0..4 {
    let x = (v >> (8 * k)) & 255
    r = r | (((x - 4) & 255) << (8 * k))
  }
  return r
}
```
After:
```text
// every byte of v is < 128; results are signed bytes; 32-bit wrap-around
fn minus4(v) {
  return ((v ^ 0x80808080) - 0x04040404) ^ 0x80808080
}
```

## ggmlvk-029 — Write constant choices as expressions and drop the extra optimizer

### Generic form
Before:
```text
fn block_size() {                  // a call: its value is unknown to the next stage
  if TYPE == 4 { return 256 }
  return 32
}
fn build(source) {
  return driver_compile(optimize(front_end(source)))
}
```
After:
```text
const BLOCK_SIZE = (TYPE == 4) ? 256 : 32      // a constant expression
fn block_size() { return BLOCK_SIZE }
fn build(source) {
  return driver_compile(front_end(source))
}
```

## ggmlvk-031 — Pad rows of shared memory so that threads hit different banks

### Generic form
Before:
```text
// 32 banks, one element per bank: thread t writes row t, later reads a column
const STRIDE = 32
for t in 0..32 { for c in 0..32 { shared[(t * STRIDE) + c] = load(t, c) } }
barrier()
for c in 0..32 {
  for t in 0..32 { out[(c * 32) + t] = shared[(t * STRIDE) + c] }   // all in one bank
}
```
After:
```text
const STRIDE = 33                         // one unused element per row
for t in 0..32 { for c in 0..32 { shared[(t * STRIDE) + c] = load(t, c) } }
barrier()
for c in 0..32 {
  for t in 0..32 { out[(c * 32) + t] = shared[(t * STRIDE) + c] }   // 32 banks
}
```

## ggmlvk-034 — Drop the sizing pass: grow on demand and flush first

### Generic form
Before:
```text
let need = 0
for node in nodes {
  need = max(need, scratch_size(node))    // a full pass only for sizes
}
if need > scratch.size { flush_and_wait(); scratch = allocate(need) }
for node in nodes {
  record(node, scratch)
}
```
After:
```text
for node in nodes {
  let need = scratch_size(node)
  if need > scratch.size {
    flush_and_wait()                      // earlier nodes still use the old one
    scratch = allocate(need)
  }
  record(node, scratch)
}
```

## ggmlvk-039 — Hand over the first small batch early, then let batches grow

### Generic form
Before:
```text
for node in nodes {
  record(node)
}
submit()                 // the GPU sees the first command only now
wait_for_gpu()
```
After:
```text
let limit = 20, open = 0
for node in nodes {
  record(node)
  open += 1
  if open == limit {
    submit()             // the GPU starts while the CPU keeps recording
    open = 0
    limit = min(limit * 2, 100)
  }
}
if open > 0 { submit() }
wait_for_gpu()
```

## ggmlvk-040 — Cut batches by estimated work, with a device limit, not by item count

### Generic form
Before:
```text
let open = 0
for node in nodes {
  record(node)
  open += 1
  if open == 100 { submit(); open = 0 }
}
if open > 0 { submit() }
```
After:
```text
// cap: longest batch the device tolerates; a node over the cap still goes out alone
let target = min(cap, max(last_total / 40, min_work))
let open = 0, work = 0
for node in nodes {
  let w = work_of(node)
  if open > 0 && (work + w) > cap { submit(); open = 0; work = 0 }
  record(node)
  open += 1; work += w
  if work >= target { submit(); open = 0; work = 0 }
}
if open > 0 { submit() }
```

## ggmlvk-043 — Give every worker an equal range of work units, even across tile borders

### Generic form
Before:
```text
for t in 0..tiles {                      // task t runs on worker t % workers
  d[t] = sum_units(t, 0, per_tile)
}
```
After:
```text
let units = tiles * per_tile, parts = []
for w in 0..workers {
  let u = floor(w * units / workers), end = floor((w + 1) * units / workers)
  while u < end {
    let t = floor(u / per_tile)
    let stop = min(end, (t + 1) * per_tile)
    parts.push([t, sum_units(t, u - (t * per_tile), stop - (t * per_tile))])
    u = stop
  }
}
barrier()
for t in 0..tiles { d[t] = 0 }
for p in parts { d[p[0]] += p[1] }       // only cut tiles have several parts
```

## ggmlvk-050 — Let the producing pass collect the partial sums the next pass needs

### Generic form
Before:
```text
for i in 0..n { y[i] = a[i] + b[i] }
barrier()
let sum = 0
for i in 0..n { sum += y[i] * y[i] }        // one group reads the whole row
barrier()
for i in 0..n { out[i] = y[i] * inverse_root(sum / n) }
```
After:
```text
for g in 0..groups {
  partial[g] = 0
  for i in (g * W)..min(n, (g + 1) * W) {
    y[i] = a[i] + b[i]
    partial[g] += y[i] * y[i]
  }
}
barrier()
for g in 0..groups {                        // every group can work on its own
  let sum = 0
  for p in 0..groups { sum += partial[p] }
  for i in (g * W)..min(n, (g + 1) * W) { out[i] = y[i] * inverse_root(sum / n) }
}
```

## ggmlvk-051 — Give small loops a fixed bound and pad with a neutral value

### Generic form
Before:
```text
// 1 <= n <= CAP
for i in 0..n { v[i] = load(i) }          // n arrives as an argument
let best = 0
for i in 1..n {
  if v[i] > v[best] { best = i }
}
return best
```
After:
```text
// 1 <= n <= CAP; CAP is a constant of the build, every load(i) > -Infinity
for i in 0..CAP { v[i] = (i < n) ? load(i) : -Infinity }
let best = 0, top = v[0]                  // the best score stays in a variable
for i in 1..CAP {
  if v[i] > top { best = i; top = v[i] }  // padding never wins; no v[best]
}
return best
```

## ggmlvk-055 — Exchange values between lanes directly instead of through shared memory

### Generic form
Before:
```text
let h = 1
while h < LANES {
  for t in 0..LANES { shared[t] = v[t] }
  barrier()
  for t in 0..LANES {
    let p = shared[t ^ h]
    v[t] = ((t & h) == 0) ? v[t] + p : p - v[t]
  }
  barrier()
  h = h * 2
}
```
After:
```text
let h = 1
while h < LANES {
  let p = shuffle_xor(v, h)              // lane t gets the register of lane t ^ h
  for t in 0..LANES {
    v[t] = ((t & h) == 0) ? v[t] + p[t] : p[t] - v[t]
  }
  h = h * 2
}
```

## ggmlvk-056 — Put a barrier only where memory ranges really collide

### Generic form
Before:
```text
for op in ops {
  barrier()              // drains the GPU before every operation
  dispatch(op)
}
```
After:
```text
let open = []            // operations since the last barrier
for op in ops {
  let clash = false
  for q in open {
    // read after write, write after write, write after read
    if overlap(op.reads, q.writes) || overlap(op.writes, q.writes) { clash = true }
    if overlap(op.writes, q.reads) { clash = true }
  }
  if clash { barrier(); open = [] }
  dispatch(op)
  open.push(op)
}
```

## ggmlvk-057 — Use wider worker groups when there are few rows

### Generic form
Before:
```text
const W = 32
for row in 0..rows {                  // one group of W threads per row
  for t in 0..W {
    part[t] = 0
    for k in t..cols step W { part[t] += a[row][k] * x[k] }
  }
  barrier()
  y[row] = sum_of(part, W)
}
```
After:
```text
let W = (rows <= 8192 && cols >= 1024) ? 128 : 32
for row in 0..rows {
  for t in 0..W {
    part[t] = 0
    for k in t..cols step W { part[t] += a[row][k] * x[k] }
  }
  barrier()
  y[row] = sum_of(part, W)            // subgroup sums first, then across subgroups
}
```

## ggmlvk-059 — Give each thread a whole row when rows are short

### Generic form
Before:
```text
for row in 0..rows {                   // one group of 256 threads per row
  for t in 0..256 {
    shared[t] = (t < cols) ? x[(row * cols) + t] : 0
  }
  barrier()
  let s = 128
  while s > 0 {
    for t in 0..s { shared[t] += shared[t + s] }
    barrier()
    s = floor(s / 2)
  }
  y[row] = shared[0]
}
```
After:
```text
for row in 0..rows {                   // row = number of the thread; cols <= 8
  let sum = 0
  for c in 0..cols { sum += x[(row * cols) + c] }
  y[row] = sum
}
```

## ggmlvk-060 — Let a whole subgroup share one output when its window is large

### Generic form
Before:
```text
for o in 0..outputs {                    // one lane per output
  let m = -Infinity
  for i in begin(o)..end(o) { m = max(m, x[i]) }
  y[o] = m
}
```
After:
```text
for o in 0..outputs {                    // one subgroup of S lanes per output
  for lane in 0..S {
    local[lane] = -Infinity
    for i in (begin(o) + lane)..end(o) step S {
      local[lane] = max(local[lane], x[i])
    }
  }
  y[o] = subgroup_max(local)
}
```

## ggmlvk-061 — Shrink the tile until the kernel fits into registers

### Generic form
Before:
```text
const ROWS = 16                              // best on the first test device
dispatch(kernel(ROWS, head_size))
```
After:
```text
let rows = 16
while rows > 1 && registers_needed(rows, head_size) > device.registers {
  rows = floor(rows / 2)
}
dispatch(kernel(rows, head_size))
```

## ggmlvk-062 — Load the input region of an output tile once, border included

### Generic form
Before:
```text
for tap in 0..K {
  for i in 0..T { tmp[i] = global_load(x0 + i + tap) }     // almost the same data
  barrier()
  for i in 0..T { y[i] += w[tap] * tmp[i] }
  barrier()
}
```
After:
```text
for i in 0..(T + K - 1) { box[i] = global_load(x0 + i) }   // tile and border
barrier()
for tap in 0..K {
  for i in 0..T { y[i] += w[tap] * box[i + tap] }
}
```

## ggmlvk-065 — Measure overlapping operations as a group, at barriers that already exist

### Generic form
Before:
```text
for op in ops {
  barrier()              // added only for the measurement
  stamp(op.name)
  dispatch(op)
}
barrier()
stamp("end")
```
After:
```text
let names = []
for op in ops {
  if needs_barrier(op) {
    barrier()            // is there without the profiler too
    if names.length > 0 { stamp(names.join(" + ")); names = [] }
  }
  dispatch(op)
  names.push(op.name)
}
barrier()
stamp(names.join(" + "))
```
