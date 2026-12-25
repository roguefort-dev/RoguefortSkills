# Before/after examples for tan cards (6 cards)

Each `## <card id>` section holds one or more examples. A "Generic form" example is language-neutral pseudocode of the technique; the others are real changes, cut down to the lines that show the technique and distilled from the cited commits, not verbatim. Fetch one card's examples with:
awk '/^## tan-NNN /{p=1;print;next} /^## /{p=0} p' tan.md

## tan-002 — Use the full model for the early contributions and a cheap one for the late ones

### Generic form
Before:
```text
for a in 0..arrivals {
  for i in 0..T { add(at[a] + i, gain[a] * filter(a, i)) }
}
```
After:
```text
// differs by design: from late on, an arrival is one sample without the filter
for a in 0..arrivals {
  if at[a] < late {
    for i in 0..T { add(at[a] + i, gain[a] * filter(a, i)) }
  } else {
    add(at[a], gain[a])
  }
}
```

## tan-004 — Carry the first and last nonzero position with sparse data

### Generic form
Before:
```text
upload(response, 0, L)
for i in 0..n {
  let sum = 0
  for k in 0..L { sum = sum + response[k] * past(i - k) }
  y[i] = sum
}
clear(response, 0, L)
```
After:
```text
// the producer returns first and end: response is 0 outside first..end
upload(response, first, end)
for i in 0..n {
  let sum = 0
  for k in first..end { sum = sum + response[k] * past(i - k) }
  y[i] = sum
}
clear(response, first, end)           // the buffer is all zero again
```

## tan-008 — Compile a kernel per size so that lengths are constants

### Generic form
Before:
```text
// one kernel for every size up to MAX; n is an argument
s = shared_array(MAX)                 // must hold the largest size
let stages = 0
while (1 << stages) < n { stages = stages + 1 }
parallel i in 0..n { s[i] = x[i] }
barrier()
y = transform_stages(s, n, stages)
```
After:
```text
// host: sizes are powers of two; N and STAGES are constants in the built source
if !built[n] { built[n] = build({ N: n, STAGES: log2(n) }) }
let k = built[n]
s = shared_array(k.N)
parallel i in 0..k.N { s[i] = x[i] }
barrier()
y = transform_stages(s, k.N, k.STAGES)
```

## tan-010 — Accumulate scattered values as fixed-point integers, and clear while converting

### Generic form
Before:
```text
// many invocations add to the same places; only integer atomics exist
parallel i in 0..hits {
  let done = false
  while !done {
    let old = atomic_load(bits, place[i])
    let sum = float_to_bits(bits_to_float(old) + value[i])
    done = compare_and_swap(bits, place[i], old, sum)   // again if another was faster
  }
}
parallel k in 0..L { out[k] = bits_to_float(bits[k]) }
parallel k in 0..L { bits[k] = 0 }
```
After:
```text
// ONE: a power of two; every partial sum times ONE must fit the integer
// each value is cut to a multiple of 1 / ONE, so the result is slightly different
parallel i in 0..hits { atomic_add(sums, place[i], truncate(value[i] * ONE)) }
parallel k in 0..L {
  out[k] = sums[k] / ONE
  sums[k] = 0                         // the same pass clears for the next use
}
```

## tan-026 — Use short blocks for the start of a long filter and long blocks for the rest

### Generic form
Before:
```text
// call t brings block t of input x, B samples; the response has P parts of B samples
// H[p]: transform of part p; output is due in the same call
X[t] = forward(x, t, B)               // window of 2 * B: block t and the one before
let sum = zeros(2 * B)
for p in 0..min(P, t + 1) { mul_add(sum, X[t - p], H[p]) }
y[t] = inverse(sum)                   // the B valid samples
```
After:
```text
// parts 0..2 * R stay small; the rest is Q parts of R * B samples, transforms in G
X[t] = forward(x, t, B)
let sum = zeros(2 * B)
for p in 0..min(2 * R, t + 1) { mul_add(sum, X[t - p], H[p]) }
y[t] = inverse(sum)
add_slice(y[t], late[floor(t / R)], (t % R) * B)   // nothing is added if absent
if (t + 1) % R == 0 {                 // a long input block is complete
  let T = floor(t / R)
  Z[T] = forward(x, T, R * B)
  let big = zeros(2 * R * B)
  for q in 0..min(Q, T + 1) { mul_add(big, Z[T - q], G[q]) }
  late[T + 2] = inverse(big)          // first needed R calls from now
}
```

## tan-028 — Run old and new settings side by side only from the point where they differ

### Generic form
Before:
```text
// response changes from version old to version now during this block
let a = convolve(x, old)              // each: forward, products, inverse
let b = convolve(x, now)
for i in 0..B {
  let g = (i + 1) / B
  y[i] = g * b[i] + (1 - g) * a[i]
}
```
After:
```text
let X = forward(x)                    // the input is the same for both
let a = zeros(N)
let b = zeros(N)
mul_add2(a, b, X, old, now)           // each spectrum value is read once
a = inverse(a)
b = inverse(b)
for i in 0..B {
  let g = (i + 1) / B
  y[i] = g * b[i] + (1 - g) * a[i]
}
```
