# Before/after examples for faust cards (11 cards)

Each `## <card id>` section holds one or more examples. A "Generic form" example is language-neutral pseudocode of the technique; the others are real changes, cut down to the lines that show the technique and distilled from the cited commits, not verbatim. Fetch one card's examples with:
awk '/^## faust-NNN /{p=1;print;next} /^## /{p=0} p' faust.md

## faust-002 — Compute a value and its opposite once

### Generic form
Before:
```text
// h1 and h2 are rings of 64 cells
fn process(out, x, n, h1, h2, s) {
  for i in 0..n {
    let a = (0.3 * x[i]) - (0.7 * s.x1)
    let b = (-0.3 * x[i]) + (0.7 * s.x1)
    s.x1 = x[i]
    h1[s.w & 63] = a
    h2[s.w & 63] = b
    out[i] = h1[(s.w - 10) & 63] + (0.5 * h2[(s.w - 20) & 63])
    s.w = s.w + 1
  }
}
```
After:
```text
// h1 is a ring of 64 cells
fn process(out, x, n, h1, s) {
  for i in 0..n {
    let a = (0.3 * x[i]) - (0.7 * s.x1)
    s.x1 = x[i]
    h1[s.w & 63] = a
    out[i] = h1[(s.w - 10) & 63] - (0.5 * h1[(s.w - 20) & 63])
    s.w = s.w + 1
  }
}
```

## faust-003 — Extract the sums and differences that several outputs share

### Generic form
Before:
```text
fn mix4(x, y) {
  let a = x[0]; let b = x[1]; let c = x[2]; let d = x[3]
  y[0] = a + b + c + d
  y[1] = a - b + c - d
  y[2] = a + b - c - d
  y[3] = a - b - c + d
}
```
After:
```text
fn mix4(x, y) {
  let s = x[0] + x[1]
  let d = x[0] - x[1]
  let t = x[2] + x[3]
  let e = x[2] - x[3]
  y[0] = s + t
  y[1] = d + e
  y[2] = s - t
  y[3] = d - e
}
```

## faust-005 — Evaluate Lagrange interpolation by a chain of differences

### Generic form
Before:
```text
// h[k] is the input k steps ago; the result is the input d steps ago, for order N
fn read(h, d) {
  let y = 0
  for k in 0..=N {
    let w = 1
    for j in 0..=N {
      if j != k { w = (w * (d - j)) / (k - j) }
    }
    y = y + (w * h[k])
  }
  return y
}
```
After:
```text
// z[i] holds the previous difference of order i, all 0 at the start; one call per input x
fn read(x, d, z) {
  let y = x
  let v = x
  let w = 1
  for i in 0..N {
    let next = v - z[i]
    z[i] = v
    v = next
    w = (w * (i - d)) / (i + 1)
    y = y + (w * v)
  }
  return y
}
```

## faust-012 — Test once per block whether the smoothers have settled, then run a shorter loop

### Generic form
Before:
```text
// target and p are fixed during the block; s.y is the smoothed value
fn process(out, x, n, target, p, s) {
  for i in 0..n {
    s.y = target + (p * (s.y - target))
    out[i] = x[i] * exp(s.y)
  }
}
```
After:
```text
fn process(out, x, n, target, p, s) {
  let next = target + (p * (s.y - target))
  if same_bits(next, s.y) {          // fixed point: every update gives this value
    let g = exp(next)
    for i in 0..n { out[i] = x[i] * g }
    return
  }
  for i in 0..n {
    s.y = target + (p * (s.y - target))
    out[i] = x[i] * exp(s.y)
  }
}
```

## faust-018 — Stop computing a released source when its level falls under a limit

### Generic form
Before:
```text
fn mix(voices, out, tmp, n) {
  for i in 0..n { out[i] = 0 }
  for v in voices {
    v.render(tmp, n)
    for i in 0..n { out[i] = out[i] + tmp[i] }
  }
}
```
After:
```text
// LIMIT is for example 0.00003, about -90 dB
fn mix(voices, out, tmp, n) {
  for i in 0..n { out[i] = 0 }
  for v in voices {
    if v.state == FREE { continue }
    v.render(tmp, n)
    let sum = 0
    for i in 0..n {
      out[i] = out[i] + tmp[i]
      sum = sum + (tmp[i] * tmp[i])
    }
    if v.state == RELEASED and sqrt(sum / n) < LIMIT { v.state = FREE }
  }
}
```

## faust-031 — Raise to a variable power with one select per bit of the exponent

### Generic form
Before:
```text
// 0 <= k <= 31; mul is the wrapping 32-bit product
fn ipow(b, k) {
  let r = 1
  while k > 0 {
    if (k & 1) == 1 { r = mul(r, b) }
    b = mul(b, b)
    k = k >> 1
  }
  return r
}
```
After:
```text
// 0 <= k <= 31; mul is the wrapping 32-bit product
fn ipow(b, k) {
  let b2 = mul(b, b)
  let b4 = mul(b2, b2)
  let b8 = mul(b4, b4)
  let b16 = mul(b8, b8)
  let low = mul(select((k & 1) != 0, b, 1), select((k & 2) != 0, b2, 1))
  let mid = mul(select((k & 4) != 0, b4, 1), select((k & 8) != 0, b8, 1))
  return mul(mul(low, mid), select((k & 16) != 0, b16, 1))
}
```

## faust-056 — Compute the terms of all groups in one loop, then add each group

### Generic form
Before:
```text
// group g has terms g * SIZE .. (g + 1) * SIZE
fn voices(out, groups, freq, t) {
  for g in 0..groups {
    let sum = 0
    for k in 0..SIZE {
      sum = sum + sin(freq[(g * SIZE) + k] * t)
    }
    out[g] = sum
  }
}
```
After:
```text
// group g has terms g * SIZE .. (g + 1) * SIZE; term is a work table
fn voices(out, groups, freq, t, term) {
  for j in 0..groups * SIZE {
    term[j] = sin(freq[j] * t)
  }
  for g in 0..groups {
    let sum = 0
    for k in 0..SIZE { sum = sum + term[(g * SIZE) + k] }
    out[g] = sum
  }
}
```

## faust-061 — Drive all ring buffers from one counter

### Generic form
Before:
```text
// ring b has its own position s.pos[b]
fn step(rings, s, x, out) {
  for b in 0..rings.length {
    let r = rings[b]
    let p = s.pos[b]
    out[b] = r[p]
    r[p] = x[b]
    p = p + 1
    if p == r.length { p = 0 }
    s.pos[b] = p
  }
}
```
After:
```text
// ring b has a power-of-two size, at least delays[b]; s.t counts the steps
fn step(rings, delays, s, x, out) {
  for b in 0..rings.length {
    let r = rings[b]
    let mask = r.length - 1
    out[b] = r[(s.t - delays[b]) & mask]
    r[s.t & mask] = x[b]
  }
  s.t = s.t + 1
}
```

## faust-064 — Read one delay line further back instead of storing a delayed copy

### Generic form
Before:
```text
// u is x delayed by K; the result is u delayed by E
fn process(out, x, n, rx, ru, s) {
  for i in 0..n {
    rx[s.w & MASK] = x[i]
    ru[s.w & MASK] = rx[(s.w - K) & MASK]
    out[i] = ru[(s.w - E) & MASK]
    s.w = s.w + 1
  }
}
```
After:
```text
// K and E are constant, and K + E <= MASK
fn process(out, x, n, rx, s) {
  for i in 0..n {
    rx[s.w & MASK] = x[i]
    out[i] = rx[(s.w - (K + E)) & MASK]
    s.w = s.w + 1
  }
}
```

## faust-076 — Cut a block into small steps only while a control is moving

### Generic form
Before:
```text
// advance(s, m) moves the control by m samples and lowers s.left, down to 0
fn process(s, n) {
  let i = 0
  while i < n {
    let m = min(STEP, n - i)
    if s.left > 0 { advance(s, m) }
    render(s, i, m)
    i = i + m
  }
}
```
After:
```text
// advance(s, m) moves the control by m samples and lowers s.left, down to 0
fn process(s, n) {
  let i = 0
  while i < n and s.left > 0 {
    let m = min(STEP, n - i)
    advance(s, m)
    render(s, i, m)
    i = i + m
  }
  if i < n { render(s, i, n - i) }
}
```

## faust-088 — Put each buffer into the fastest memory that still has room for it

### Generic form
Before:
```text
// tiers go from fast to slow; each has { free, used }
fn place(tiers, sizes) {
  let slow = tiers[tiers.length - 1]
  let where = []
  for s in sizes {
    slow.used = slow.used + s
    push(where, slow)
  }
  return where
}
```
After:
```text
// tiers go from fast to slow; each has { free, used, largest, reserve }
fn place(tiers, sizes) {
  let where = []
  for s in sizes {
    let t = tiers.find(t => s <= t.largest and s + t.reserve <= t.free - t.used)
    if t { t.used = t.used + s }
    push(where, t)                    // nothing if no tier has room
  }
  return where
}
```
