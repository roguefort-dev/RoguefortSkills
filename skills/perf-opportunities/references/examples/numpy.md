# Before/after examples for numpy cards (7 cards)

Each `## <card id>` section holds one or more examples. A "Generic form" example is language-neutral pseudocode of the technique; the others are real changes, cut down to the lines that show the technique and distilled from the cited commits, not verbatim. Fetch one card's examples with:
awk '/^## numpy-NNN /{p=1;print;next} /^## /{p=0} p' numpy.md

## numpy-003 — Compute the bin of a value directly and correct it by at most one

### Generic form
Before:
```text
fn bin_of(x, edges, bins) {              // edges[0] <= x <= edges[bins]
  let lo = 0
  let hi = bins
  while hi - lo > 1 {
    let mid = (lo + hi) >> 1
    if x < edges[mid] { hi = mid } else { lo = mid }
  }
  return lo
}
```
After:
```text
fn bin_of(x, edges, bins) {              // equal widths, edges[0] <= x <= edges[bins]
  let scale = bins / (edges[bins] - edges[0])      // once per histogram
  let k = floor((x - edges[0]) * scale)
  if k >= bins { k = bins - 1 }                    // the last bin includes its end
  if x < edges[k] { return k - 1 }
  if k < bins - 1 and x >= edges[k + 1] { return k + 1 }
  return k
}
```

## numpy-007 — Cut off what is already in place before merging two sorted runs

### Generic form
Before:
```text
fn merge_runs(a, lo, mid, hi) {          // a[lo..mid] and a[mid..hi] are sorted
  merge_with_buffer(a, lo, mid, hi)
}
```
After:
```text
fn merge_runs(a, lo, mid, hi) {          // a[lo..mid] and a[mid..hi] are sorted
  if lo == mid or mid == hi { return }
  let start = upper_bound(a, lo, mid, a[mid])       // equal ones stay in front
  if start == mid { return }                        // in order already
  let end = lower_bound(a, mid, hi, a[mid - 1])     // equal ones stay behind
  merge_with_buffer(a, start, mid, end)
}
```

## numpy-008 — Invert a permutation by writing, not by sorting it

### Generic form
Before:
```text
fn ranks(order, n) {                    // order is a permutation of 0..n
  return sorted_positions(order, n)     // sorts a second time
}
```
After:
```text
fn ranks(order, n) {                    // order is a permutation of 0..n
  let rank = new_array(n)
  for i in 0..n { rank[order[i]] = i }
  return rank
}
```

## numpy-011 — Choose a few items from many without writing out the whole list

### Generic form
Before:
```text
fn choose(n, k) {                       // 0 <= k <= n
  let all = count_up(n)
  shuffle(all)
  return first(all, k)
}
```
After:
```text
fn choose(n, k) {                       // 0 <= k <= n
  let taken = new_set()
  let out = []
  for j in (n - k)..n {
    let r = random_below(j + 1)         // 0..j, both included
    if has(taken, r) { r = j }
    add(taken, r)
    append(out, r)
  }
  shuffle(out)                          // leave out if the order is free
  return out
}
```

## numpy-022 — Remember the borders found by one selection for the next one

### Generic form
Before:
```text
fn several(a, n, wanted) {               // wanted: positions
  let out = []
  for k in wanted { append(out, select(a, 0, n - 1, k, [])) }
  return out
}
```
After:
```text
fn several(a, n, wanted) {               // wanted: positions
  let out = []
  let placed = []                        // places that are final already
  for k in wanted {
    let lo = 0
    let hi = n - 1
    for p in placed {
      if p <= k { lo = max(lo, p) }
      if p >= k { hi = min(hi, p) }
    }
    append(out, select(a, lo, hi, k, placed))    // adds its pivots
  }
  return out
}
```

## numpy-024 — Store a resolved result under the original request as well

### Generic form
Before:
```text
fn find_loop(cache, types) {
  let hit = cache_get(cache, types)
  if hit != nil { return hit }
  let common = promote(types)                // slow
  let found = cache_get(cache, common)
  if found == nil {
    found = search_all(common)
    cache_set(cache, common, found)
  }
  return found
}
```
After:
```text
fn find_loop(cache, types) {
  let hit = cache_get(cache, types)
  if hit != nil { return hit }
  let common = promote(types)                // once per kind of request
  let found = cache_get(cache, common)
  if found == nil {
    found = search_all(common)
    cache_set(cache, common, found)
  }
  cache_set(cache, types, found)
  return found
}
```

## numpy-055 — Compare signed with unsigned integers by a sign test, not through floats

### Generic form
Before:
```text
fn less_mixed(s, u) {                   // s signed, u unsigned, same width
  return to_float(s) < to_float(u)      // rounds large values
}
```
After:
```text
fn less_mixed(s, u) {                   // s signed, u unsigned, same width
  return s < 0 or as_unsigned(s) < u
}
```
