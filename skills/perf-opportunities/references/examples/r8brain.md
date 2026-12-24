# Before/after examples for r8brain cards (7 cards)

Each `## <card id>` section holds one or more examples. A "Generic form" example is language-neutral pseudocode of the technique; the others are real changes, cut down to the lines that show the technique and distilled from the cited commits, not verbatim. Fetch one card's examples with:
awk '/^## r8brain-NNN /{p=1;print;next} /^## /{p=0} p' r8brain.md

## r8brain-001 — Do the first reductions with short, relaxed filters and the steep filter last

### Generic form
Before:
```text
// steep: low-pass for the final rate, made at the input rate, so about
// 4 times as long as the same filter made at a quarter of that rate
fn filterAndKeep(x, h, keep) {
  let out = []
  for n in 0..floor(len(x) / keep) {
    let s = 0
    for k in 0..len(h) { s += h[k] * at(x, (n * keep) - k) }   // at(): 0 outside x
    out.push(s)
  }
  return out
}
fn reduceBy8(x, steep) { return filterAndKeep(x, steep, 8) }
```
After:
```text
// relaxed: short filter. It only has to remove what would fold into the
// band that the last filter keeps; the rest is left for that filter.
// filterAndKeep() is the function of the first version.
fn reduceBy8(x, relaxed, steepAtQuarterRate) {
  let y = filterAndKeep(x, relaxed, 2)
  y = filterAndKeep(y, relaxed, 2)
  return filterAndKeep(y, steepAtQuarterRate, 2)
}
```

## r8brain-002 — Do the costly irregular step at the lowest rate, then grow with cheap doublings

### Generic form
Before:
```text
// ratio = output rate / input rate
// interpolate(y, r): value at every position n / r, a long weighted sum with
// weights of its own for each output
fn raise(x, ratio) {
  let y = doubleSteep(x)
  return interpolate(y, ratio / 2)
}
```
After:
```text
// ratio >= 2. doubleRelaxed(): cheap doubling with a short fixed filter;
// enough here, because the signal fills at most half of the band
fn raise(x, ratio) {
  let y = doubleSteep(x)
  let r = ratio / 2
  let doublings = 0
  while r >= 2 { r = r / 2; doublings += 1 }
  y = interpolate(y, r)          // r is below 2, so few outputs
  for i in 0..doublings { y = doubleRelaxed(y) }
  return y
}
```

## r8brain-004 — Tune the design offline so the filter in the inner loop gets shorter

### Generic form
Before:
```text
// SHAPE fits the strictest target; lossOf(h, width): weakest damping, in dB,
// beyond the transition width
fn design(target, width) {
  let taps = 3
  let h = windowed(taps, width, SHAPE)
  while lossOf(h, width) < target {       // ends only if SHAPE can reach target
    taps += 2
    h = windowed(taps, width, SHAPE)
  }
  return h
}
```
After:
```text
// run while building, store the result in a table
fn design(target, width) {
  let taps = 3
  while taps <= MAX_TAPS {
    for shape in SHAPES {                 // each value gives another window
      let h = windowed(taps, width, shape)
      if lossOf(h, width) >= target { return h }
    }
    taps += 2
  }
  return null
}
```

## r8brain-010 — Choose the shortest filter for each step from its position and the wanted precision

### Generic form
Before:
```text
// set: filters for the first step, shortest first, each with its error
fn makeSteps(count, error, set) {
  let k = 0
  while k < len(set) - 1 and set[k].error > error { k += 1 }
  let steps = []
  for i in 0..count { steps.push(set[k].taps) }
  return steps
}
```
After:
```text
// sets[i]: filters for step i, shortest first. The signal fills half as much
// of the band as at step i - 1, so the same error needs fewer taps.
// If no filter of a set is good enough, its last one is used.
fn makeSteps(count, error, sets) {
  let steps = []
  for i in 0..count {
    let set = sets[min(i, len(sets) - 1)]
    let k = 0
    while k < len(set) - 1 and set[k].error > error { k += 1 }
    steps.push(set[k].taps)
  }
  return steps
}
```

## r8brain-011 — Store a bank of filters and follow a low-order curve between them

### Generic form
Before:
```text
// weight(k, f): costly formula, weight of tap k at fraction f (0 <= f < 1).
// Needs HALF samples on each side of pos; TAPS = 2 * HALF
fn sampleAt(x, pos) {
  let i = floor(pos)
  let s = 0
  for k in 0..TAPS { s += weight(k, pos - i) * x[i - HALF + 1 + k] }
  return s
}
```
After:
```text
// bank[p][k]: the parabola a + (b * t) + (c * t * t) that follows
// weight(k, (p + t) / PHASES) for t from 0 to 1; p from 0 to PHASES
fn sampleAt(x, pos) {
  let i = floor(pos)
  let scaled = (pos - i) * PHASES
  let row = bank[floor(scaled)]
  let t = scaled - floor(scaled)
  let s = 0
  for k in 0..TAPS {
    let w = row[k].a + (t * row[k].b) + (t * t * row[k].c)
    s += w * x[i - HALF + 1 + k]
  }
  return s
}
```

## r8brain-023 — Filter inside the caller's block and use the history buffer only at its edge

### Generic form
Before:
```text
// s.hist: the last len(w) - 1 inputs, oldest first
// dot(w, a, n): sum of w[k] * a[n + k]
fn filterBlock(s, x, w, out) {
  let all = concat(s.hist, x)             // copies the whole block
  for n in 0..len(x) { out[n] = dot(w, all, n) }
  s.hist = slice(all, len(x), len(all))
}
```
After:
```text
// out must not overlap x
fn filterBlock(s, x, w, out) {
  let h = len(w) - 1
  let edge = min(h, len(x))
  let joint = concat(s.hist, slice(x, 0, edge))      // at most 2 * h samples
  for n in 0..edge { out[n] = dot(w, joint, n) }
  for n in edge..len(x) { out[n] = dot(w, x, n - h) }   // straight from the input
  if len(x) >= h { s.hist = slice(x, len(x) - h, len(x)) }
  else { s.hist = slice(joint, edge, edge + h) }
}
```

## r8brain-032 — Trade waiting time for less work with longer transform blocks

### Generic form
Before:
```text
// taps >= 1. Smallest power of two that holds twice the filter
fn pickLength(taps) {
  let n = 2
  while n < 2 * taps { n = n * 2 }
  return n
}
```
After:
```text
fn pickLength(taps, maxWait) {            // maxWait: samples a caller may wait
  let n = 2
  while n < 2 * taps { n = n * 2 }
  let best = n
  while (n - taps) + 1 <= maxWait {
    if workPerSample(n, taps) < workPerSample(best, taps) { best = n }
    n = n * 2
  }
  return best
}
// a block of n yields n - taps + 1 new samples
fn workPerSample(n, taps) { return n * log2(n) / ((n - taps) + 1) }
```
