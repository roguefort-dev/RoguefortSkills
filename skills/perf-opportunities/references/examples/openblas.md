# Before/after examples for openblas cards (19 cards)

Each `## <card id>` section holds one or more examples. A "Generic form" example is language-neutral pseudocode of the technique; the others are real changes, cut down to the lines that show the technique and distilled from the cited commits, not verbatim. Fetch one card's examples with:
awk '/^## openblas-NNN /{p=1;print;next} /^## /{p=0} p' openblas.md

## openblas-003 — Build a complex product from three real products

### Generic form
Before:
```text
fn complex_product(ar, ai, br, bi) {
  // mul multiplies blocks, add and sub work item by item
  let re = sub(mul(ar, br), mul(ai, bi))
  let im = add(mul(ar, bi), mul(ai, br))
  return [re, im]
}
```
After:
```text
fn complex_product(ar, ai, br, bi) {
  // rounding errors differ from the form with four products
  let p = mul(ar, br)
  let q = mul(ai, bi)
  let s = mul(add(ar, ai), add(br, bi))
  return [sub(p, q), sub(sub(s, p), q)]
}
```

## openblas-004 — Start each tile where its first nonzero step begins

### Generic form
Before:
```text
fn triangular_times(n, u, b, out) {
  // u is upper triangular, stored full: u[i + l * n] is 0 for l < i
  for i0 in 0..n step T {
    for l in 0..n {
      for i in i0..min(i0 + T, n) { out[i] += u[i + l * n] * b[l] }
    }
  }
}
```
After:
```text
fn triangular_times(n, u, b, out) {
  // same result for finite b: the skipped terms are all zero
  for i0 in 0..n step T {
    for l in i0..n {
      for i in i0..min(i0 + T, n) { out[i] += u[i + l * n] * b[l] }
    }
  }
}
```

## openblas-005 — Split a factorization in halves until the leaf is tiny

### Generic form
Before:
```text
fn factor(a, n, at, size) {
  // Cholesky, column-major; leaf works column by column
  leaf(a, n, at, size)
}
```
After:
```text
fn factor(a, n, at, size) {
  if size <= LEAF { leaf(a, n, at, size); return }
  let h = size >> 1
  factor(a, n, at, h)
  solve_below(a, n, at, h, size - h)     // the block under the first part
  update_rest(a, n, at, h, size - h)     // one large block product
  factor(a, n, at + h, size - h)
}
```

## openblas-010 — Collect row swaps and apply them to finished columns in one pass

### Generic form
Before:
```text
fn apply_swaps(cols, pivot) {
  // columns come in groups of G; step s has pivots s*G..(s+1)*G
  for s in 1..cols.length / G {
    for c in 0..s * G {                  // every finished column, each step
      for r in s * G..(s + 1) * G { swap(cols[c], r, pivot[r]) }
    }
  }
}
```
After:
```text
fn apply_swaps(cols, pivot) {
  // cols.length is a multiple of G and equals pivot.length
  for c in 0..cols.length {
    let first = (floor(c / G) + 1) * G   // swaps found after its group
    for r in first..pivot.length { swap(cols[c], r, pivot[r]) }
  }
}
```

## openblas-017 — Pack once when both operands are the same data in the same layout

### Generic form
Before:
```text
fn self_product(block) {
  let rows = pack(block, ROW_WIDTH)
  let cols = pack(block, COL_WIDTH)
  return kernel(rows, cols)
}
```
After:
```text
fn self_product(block) {
  let rows = pack(block, ROW_WIDTH)
  let cols = rows
  if COL_WIDTH !== ROW_WIDTH { cols = pack(block, COL_WIDTH) }
  return kernel(rows, cols)              // the kernel must not write to them
}
```

## openblas-020 — Apply the output factor once, then only add

### Generic form
Before:
```text
fn update(c, beta, alpha, terms) {
  // each term is a list as long as c
  for i in 0..c.length {
    let s = 0
    for t in terms { s += t[i] }
    c[i] = beta * c[i] + alpha * s
  }
}
```
After:
```text
fn update(c, beta, alpha, terms) {
  // rounding can differ; beta 0 clears NaN, alpha 0 ignores NaN in terms
  if beta === 0 { c.fill(0) }
  if beta !== 0 && beta !== 1 { for i in 0..c.length { c[i] *= beta } }
  if alpha === 0 || terms.length === 0 { return }
  for t in terms {
    for i in 0..c.length { c[i] += alpha * t[i] }
  }
}
```

## openblas-023 — Copy the whole block and repair the few special items afterwards

### Generic form
Before:
```text
fn pack_unit_lower(t, a, lda) {
  // T by T tile: ones on the diagonal, zeros over it
  let out = zeros(T * T)
  for j in 0..T {
    for i in 0..T {
      if i === j { out[i + j * T] = 1 }
      if i > j { out[i + j * T] = a[t + i + j * lda] }
    }
  }
  return out
}
```
After:
```text
fn pack_unit_lower(t, a, lda) {
  // reads the unused half too, so that memory must be readable
  let out = zeros(T * T)
  for j in 0..T {
    for i in 0..T { out[i + j * T] = a[t + i + j * lda] }
  }
  for j in 0..T {
    for i in 0..j { out[i + j * T] = 0 }
    out[j + j * T] = 1
  }
  return out
}
```

## openblas-039 — Sum short runs in float and add the runs in double

### Generic form
Before:
```text
fn precise_dot(n, x, y) {
  let total = 0
  for i in 0..n { total += x[i] * y[i] } // every step in double
  return total
}
```
After:
```text
fn precise_dot(n, x, y) {
  // a little less exact than before by design
  let total = 0
  for i0 in 0..n step RUN {
    let part = 0
    for i in i0..min(i0 + RUN, n) { part = f32(part + f32(x[i] * y[i])) }
    total += part                        // double addition
  }
  return total
}
```

## openblas-042 — Widen a truncated float by placing its bits in the high half

### Generic form
Before:
```text
fn widen(h) {
  // 16 bits: sign, 8 exponent bits, 7 fraction bits
  let sign = (h >> 15) !== 0 ? -1 : 1
  let e = (h >> 7) & 255
  let f = h & 127
  if e === 255 { return f !== 0 ? NaN : sign * Infinity }
  if e === 0 { return sign * f * 2 ** -133 }
  return sign * (128 + f) * 2 ** (e - 134)
}
```
After:
```text
fn widen(h) {
  return float_from_bits(h << 16)        // low 16 bits are zero
}
```

## openblas-050 — Load a group once and rotate it instead of spreading each value

### Generic form
Before:
```text
fn all_pairs(k, a, b) {
  // groups of 4; out[j][i] is the sum of a[i] * b[j]
  let out = range(0, 4).map(() => zeros(4))
  for l in 0..k {
    for j in 0..4 {                      // four spread loads of b
      for i in 0..4 { out[j][i] += a[4 * l + i] * b[4 * l + j] }
    }
  }
  return out
}
```
After:
```text
fn all_pairs(k, a, b) {
  let acc = range(0, 4).map(() => zeros(4))
  for l in 0..k {
    let v = b.slice(4 * l, 4 * l + 4)    // one load of b
    for r in 0..4 {
      for i in 0..4 { acc[r][i] += a[4 * l + i] * v[i] }
      v = [v[1], v[2], v[3], v[0]]       // rotate
    }
  }
  let out = range(0, 4).map(() => zeros(4))
  for r in 0..4 { for i in 0..4 { out[(i + r) % 4][i] = acc[r][i] } }
  return out
}
```

## openblas-055 — Mirror the stored half while packing, so the general kernel can be used

### Generic form
Before:
```text
fn pack(a, n, i0, rows, l0, depth) {
  // only items with row >= column are stored, column-major
  let full = zeros(n * n)
  for j in 0..n {
    for i in j..n { full[i + j * n] = a[i + j * n]; full[j + i * n] = a[i + j * n] }
  }
  let out = []
  for l in l0..l0 + depth {
    for i in i0..i0 + rows { out.push(full[i + l * n]) }
  }
  return out
}
```
After:
```text
fn pack(a, n, i0, rows, l0, depth) {
  let out = []
  for l in l0..l0 + depth {
    for i in i0..i0 + rows { out.push(i >= l ? a[i + l * n] : a[l + i * n]) }
  }
  return out
}
```

## openblas-056 — Read a few columns at a time when merging many streams

### Generic form
Before:
```text
fn interleave(cols, m, out) {
  // out[c + i * C] takes item i of column c; C columns
  for i in 0..m {
    for c in 0..C { out[c + i * C] = cols[c][i] }   // C streams at once
  }
}
```
After:
```text
fn interleave(cols, m, out) {
  for c0 in 0..C step GROUP {
    let end = min(c0 + GROUP, C)
    for i in 0..m {
      for c in c0..end { out[c + i * C] = cols[c][i] }
    }
  }
}
```

## openblas-057 — Apply pending swaps while the data is being copied

### Generic form
Before:
```text
fn take_rows(col, pivot, k) {
  // pivot[i] >= i; exchange rows, then copy the first k
  for i in 0..k {
    let p = pivot[i]
    let t = col[i]
    col[i] = col[p]
    col[p] = t
  }
  return col.slice(0, k)
}
```
After:
```text
fn take_rows(col, pivot, k) {
  // col[0..k] is left stale by design; the caller overwrites it later
  let out = zeros(k)
  for i in 0..k {
    let p = pivot[i]
    out[i] = col[p]
    col[p] = col[i]
  }
  return out
}
```

## openblas-058 — Build a strip of results in a dense buffer, then add it to the spread-out output

### Generic form
Before:
```text
fn add_product(m, n, a, x, y, inc) {
  // output item i lies at y[i * inc]
  for j in 0..n {
    for i in 0..m { y[i * inc] += a[i + j * m] * x[j] }
  }
}
```
After:
```text
fn add_product(m, n, a, x, y, inc) {
  // sum order differs
  for i0 in 0..m step B {
    let w = min(B, m - i0)
    let buf = zeros(w)
    for j in 0..n {
      for i in 0..w { buf[i] += a[i0 + i + j * m] * x[j] }
    }
    for i in 0..w { y[(i0 + i) * inc] += buf[i] }
  }
}
```

## openblas-062 — Measure several addresses for a hot buffer and keep the best

### Generic form
Before:
```text
fn place_buffer(size) {
  return map_pages(size)                 // takes what the system gives
}
```
After:
```text
fn place_buffer(size) {
  // another address by design; walk_time touches one item per page
  let start = map_pages(2 * size)
  let best = start
  for a in start..start + size step PAGE {
    if walk_time(a, size) < walk_time(best, size) { best = a }
  }
  release_outside(best, size)            // keep best..best + size only
  return best
}
```

## openblas-073 — Stop a running job with one compare-and-swap on its number

### Generic form
Before:
```text
fn run(slot, blocks) {
  for b in 0..blocks { work(b) }         // cannot be stopped
  return true
}
```
After:
```text
fn run(slot, blocks) {
  let mine = (slot.value | 1) + 1        // next even number
  slot.value = mine                      // only this thread starts jobs
  for b in 0..blocks {
    if slot.value !== mine { return false }   // result is incomplete
    work(b)
  }
  return true
}
fn cancel(slot, seen) {
  return cas(slot, seen, seen | 1)       // seen was read during the job
}
```

## openblas-076 — Prepare the next serial step while others finish the current one

### Generic form
Before:
```text
fn run(steps) {
  // update(s, c) applies step s to column block c; prepare(c) is serial
  prepare(0)
  for s in 0..steps - 1 {
    in_parallel(range(s + 1, steps).map(c => () => update(s, c)))
    prepare(s + 1)                       // all other threads are idle
  }
}
```
After:
```text
fn run(steps) {
  prepare(0)
  for s in 0..steps - 1 {
    let rest = range(s + 2, steps).map(c => () => update(s, c))
    let first = () => { update(s, s + 1); prepare(s + 1) }
    in_parallel([first, ...rest])        // returns when all are done
  }
}
```

## openblas-078 — Split the work in two dimensions so that the pieces are nearly square

### Generic form
Before:
```text
fn grid(m, n, threads) {
  return [threads, 1]                    // strips along m only
}
```
After:
```text
fn grid(m, n, threads) {
  // another split than before by design
  let best = [threads, 1]
  let cost = n * threads + m
  for tm in 1..=threads {
    if threads % tm === 0 {
      let tn = threads / tm
      let c = n * tm + m * tn            // ~ side lengths of a piece
      if c < cost { cost = c; best = [tm, tn] }
    }
  }
  return best
}
```

## openblas-085 — Answer "one thread" when asked from inside a parallel job

### Generic form
Before:
```text
fn split_sum(xs, state) {
  let parts = state.cpus                 // also when called by a worker
  return state.pool_sum(xs, parts)
}
```
After:
```text
fn split_sum(xs, state) {
  let parts = state.in_job ? 1 : state.cpus
  if parts === 1 { return plain_sum(xs) }
  return state.pool_sum(xs, parts)       // sets in_job around each part
}
```
