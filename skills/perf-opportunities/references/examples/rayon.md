# Before/after examples for rayon cards (46 cards)

Each `## <card id>` section holds one or more examples. A "Generic form" example is language-neutral pseudocode of the technique; the others are real changes, cut down to the lines that show the technique and distilled from the cited commits, not verbatim. Fetch one card's examples with:
awk '/^## rayon-NNN /{p=1;print;next} /^## /{p=0} p' rayon.md

## rayon-001 — Let a source report its exact length and take the direct path when it does

### Generic form
Before:
```text
fn collect(source) {
  let segments = collect_segments(source)
  return join_segments(segments)
}
```
After:
```text
fn collect(source) {
  let count = source.exact_length      // NONE after a filter or a flatten
  if count == NONE { return join_segments(collect_segments(source)) }
  let output = new_array(count)        // not cleared
  fill_indexed(source, output)         // workers write output[i] directly
  return output
}
```

## rayon-002 — Stop only the pieces that can no longer beat the best position found

### Generic form
Before:
```text
fn search_piece(items, lo, hi) {       // the caller takes the minimum over all pieces
  for i in lo..hi {
    if matches(items[i]) { return i }
  }
  return items.length                  // means: no match
}
```
After:
```text
// best is shared and starts at items.length, which means: no match
fn search_piece(items, lo, hi) {
  for i in lo..hi {
    if load(best) < lo { return }      // relaxed; nothing here can beat that
    if matches(items[i]) {
      atomic_min(best, i)
      return
    }
  }
}
```

## rayon-003 — Compare sequences by searching for the first difference

### Generic form
Before:
```text
fn compare(a, b) {                     // negative, zero or positive
  let result = 0
  for i in 0..min(a.length, b.length) {
    let c = order(a[i], b[i])
    if result == 0 { result = c }      // a reduction: still visits every pair
  }
  if result == 0 { result = order(a.length, b.length) }
  return result
}
```
After:
```text
fn compare(a, b) {                     // negative, zero or positive
  let n = min(a.length, b.length)
  let i = find_first_difference(a, b, n)     // parallel, stops early; n if none
  if i < n { return order(a[i], b[i]) }
  return order(a.length, b.length)
}
```

## rayon-004 — Search in parallel blocks of doubling size

### Generic form
Before:
```text
fn find_first(items) {
  return parallel_find_first(items, 0, items.length)     // NONE if there is no match
}
```
After:
```text
fn find_first(items) {
  let start = 0
  let size = worker_count              // above zero
  while start < items.length {
    let end = min(items.length, start + size)
    let hit = parallel_find_first(items, start, end)
    if hit != NONE { return hit }
    start = end
    size = size * 2
  }
  return NONE
}
```

## rayon-005 — Walk trees with an explicit stack and give away its oldest half

### Generic form
Before:
```text
fn walk(node) {                        // prefix order
  visit(node)
  let children = list_children(node)   // a fresh list for every node
  for child in children { walk(child) }
}
```
After:
```text
fn walk(pending) {                     // starts as [root]; the top is the last element
  while pending.length > 0 {
    let node = pop_last(pending)
    visit(node)
    push_children_reversed(pending, node)    // so that the first child is on top
  }
}
fn give_away(pending) {                // bottom half; empty if fewer than two entries
  return remove_first(pending, floor(pending.length / 2))
}
```

## rayon-006 — Split delimited text near the middle and remember what was already searched

### Generic form
Before:
```text
// returns two halves without the separator, or NONE if there is none
fn split(text) {
  let mid = floor(text.length / 2)
  let cut = find_forward(text, mid, text.length)
  if cut == NONE { cut = find_backward(text, 0, mid) }
  if cut == NONE { return NONE }       // the next split of a half starts from scratch
  return [slice(text, 0, cut), slice(text, cut + 1, text.length)]
}
```
After:
```text
// text[open..] is known to hold no separator; open = text.length at the start
fn split(text, open) {                 // returns two [text, open] pairs, or NONE
  let mid = floor(open / 2)
  let right_open = 0                   // a backward hit leaves the right side clean
  let left_open = mid                  // a forward hit leaves mid..cut clean
  let cut = find_forward(text, mid, open)
  if cut != NONE {
    right_open = open - cut - 1
  } else {
    cut = find_backward(text, 0, mid)
    if cut == NONE { return NONE }
    left_open = cut
  }
  return [[slice(text, 0, cut), left_open], [slice(text, cut + 1, text.length), right_open]]
}
```

## rayon-007 — Sort pairs of precomputed key and narrow index

### Generic form
Before:
```text
fn sort_by_key(items) {                // stable sort; calls key_of twice per comparison
  stable_sort(items, compare_by_key)
}
fn compare_by_key(x, y) {
  return order(key_of(x), key_of(y))
}
```
After:
```text
fn sort_by_key(items) {
  let pairs = new_array(items.length)  // index type: 8, 16 or 32 bits if the length allows
  for i in 0..items.length { pairs[i] = [key_of(items[i]), i] }      // in parallel
  unstable_sort(pairs, compare_pairs)
  move_into_order(items, pairs)        // items[i] = old items[pairs[i].index]
}
fn compare_pairs(x, y) {
  let c = order(x[0], y[0])
  if c != 0 { return c }
  return x[1] - y[1]                   // equal keys keep their original order
}
```

## rayon-008 — Apply a sort permutation in place by following already moved slots

### Generic form
Before:
```text
fn move_into_order(items, from) {      // items[i] receives the old items[from[i]]
  let copy = new_array(items.length)
  for i in 0..items.length { copy[i] = items[from[i]] }
  for i in 0..items.length { items[i] = copy[i] }
}
```
After:
```text
fn move_into_order(items, from) {      // from is a permutation and is overwritten
  for i in 0..items.length {
    let j = from[i]
    while j < i { j = from[j] }        // that element was swapped away, follow it
    from[i] = j
    swap_items(items, i, j)
  }
}
```

## rayon-009 — Merge two sorted runs in parallel by cutting the longer one in half

### Generic form
Before:
```text
fn merge_runs(a, b, out, at) {
  merge_serial(a, b, out, at)          // one core, while the others wait
}
```
After:
```text
fn merge_runs(a, b, out, at) {         // SMALL is at least 3
  if a.length + b.length < SMALL { return merge_serial(a, b, out, at) }
  let i = floor(a.length / 2)
  let j = floor(b.length / 2)
  if a.length >= b.length {
    j = first_not_less(b, a[i])        // elements of b equal to a[i] go right
  } else {
    i = first_greater(a, b[j])         // elements of a equal to b[j] go left
  }
  // the two calls are independent: run them as a fork
  merge_runs(slice(a, 0, i), slice(b, 0, j), out, at)
  merge_runs(slice(a, i, a.length), slice(b, j, b.length), out, at + i + j)
}
```

## rayon-010 — Detect runs that are already in order and leave them alone

### Generic form
Before:
```text
fn join_runs(v, lo, mid, hi, tmp) {    // both halves are sorted and not empty
  merge(v, lo, mid, hi, tmp)
}
```
After:
```text
fn join_runs(v, lo, mid, hi, tmp) {    // both halves are sorted and not empty
  if v[mid - 1] <= v[mid] { return }   // already one sorted run
  merge(v, lo, mid, hi, tmp)
}
```

## rayon-011 — Split off all keys equal to the pivot when the pivot repeats

### Generic form
Before:
```text
fn sort_range(v, lo, hi) {
  if hi - lo < 2 { return }
  let mid = partition_less(v, lo, hi, pick_pivot(v, lo, hi))     // final index of the pivot
  sort_range(v, lo, mid)
  sort_range(v, mid + 1, hi)
}
```
After:
```text
fn sort_range(v, lo, hi, left_pivot) {           // left_pivot is NONE for the whole array
  if hi - lo < 2 { return }
  let p = pick_pivot(v, lo, hi)                  // an index in lo..hi
  if left_pivot != NONE && !(left_pivot < v[p]) {
    let rest = move_equal_to_front(v, lo, hi, v[p])        // first index with a greater key
    return sort_range(v, rest, hi, left_pivot)
  }
  let mid = partition_less(v, lo, hi, p)         // final index of the pivot
  sort_range(v, lo, mid, left_pivot)
  sort_range(v, mid + 1, hi, v[mid])
}
```

## rayon-013 — Try a few cheap repairs before redoing the whole job

### Generic form
Before:
```text
fn ensure_sorted(v) {
  full_sort(v)
}
```
After:
```text
fn ensure_sorted(v) {                  // called when v looks nearly sorted
  let i = 1
  for attempt in 0..5 {
    while i < v.length && v[i - 1] <= v[i] { i += 1 }
    if i >= v.length { return }        // linear time, done
    swap_items(v, i - 1, i)
    shift_left(v, i - 1)               // move the smaller one down to its place
    shift_right(v, i)                  // move the larger one up past smaller ones
  }
  full_sort(v)
}
```

## rayon-014 — Share the best result so far and prune every branch against it

### Generic form
Before:
```text
fn explore(path, cost) {
  if is_complete(path) { return record_if_better(path, cost) }
  for next in choices(path) {
    explore(extend(path, next), cost + step_cost(path, next))      // always a new task
  }
}
```
After:
```text
// best is shared and starts at infinity; record_if_better lowers it; costs are never negative
fn explore(path, cost) {
  if is_complete(path) { return record_if_better(path, cost) }
  for next in choices(path) {
    let new_cost = cost + step_cost(path, next)
    if new_cost + least_remaining(path, next) >= best.v { continue }       // cannot win
    if choices_left(path) <= SERIAL_LIMIT {
      explore(extend(path, next), new_cost)      // plain call
    } else {
      spawn(explore, extend(path, next), new_cost)
    }
  }
}
```

## rayon-016 — Move the field every variant updates out of the variant

### Generic form
Before:
```text
fn finish_one(group) {
  if group.kind == WORKER_WAITS {      // tested on every completion
    if fetch_sub(group.worker.count, 1) == 1 { wake_worker(group) }
  } else {
    if fetch_sub(group.outside.count, 1) == 1 { signal_thread(group) }
  }
}
```
After:
```text
fn finish_one(group) {
  if fetch_sub(group.count, 1) != 1 { return }       // almost always ends here
  if group.kind == WORKER_WAITS {
    wake_worker(group)
  } else {
    signal_thread(group)
  }
}
```

## rayon-017 — Start reductions from an identity value instead of "nothing yet"

### Generic form
Before:
```text
fn reduce_piece(items, lo, hi) {
  let have = false
  let acc = 0
  for i in lo..hi {
    if have {
      acc = combine(acc, items[i])
    } else {
      acc = items[i]
      have = true
    }
  }
  if have { return acc }
  return IDENTITY
}
```
After:
```text
// combine(IDENTITY, x) == x for every x
fn reduce_piece(items, lo, hi) {
  let acc = IDENTITY
  for i in lo..hi { acc = combine(acc, items[i]) }
  return acc
}
```

## rayon-018 — Partition in small blocks by recording offsets without branching

### Generic form
Before:
```text
fn find_misplaced(items, start, count, pivot, offsets) {
  let found = 0
  for i in 0..count {
    if items[start + i] >= pivot {     // unpredictable
      offsets[found] = i
      found += 1
    }
  }
  return found
}
```
After:
```text
// count is at most 128, so an offset fits in a byte; offsets has room for count entries
fn find_misplaced(items, start, count, pivot, offsets) {
  let found = 0
  for i in 0..count {
    offsets[found] = i                 // always written, kept only if misplaced
    found += as_int(items[start + i] >= pivot)     // 0 or 1
  }
  return found
}
```

## rayon-020 — Test the common bound once, then pick the child without a branch

### Generic form
Before:
```text
fn sift_down(heap, n, node) {
  loop {
    let left = 2 * node + 1
    let right = 2 * node + 2
    let child = left
    if right < n && heap[left] < heap[right] { child = right }     // unpredictable
    if child >= n || heap[node] >= heap[child] { return }
    swap_items(heap, node, child)
    node = child
  }
}
```
After:
```text
fn sift_down(heap, n, node) {
  loop {
    let child = 2 * node + 1
    if child >= n { return }           // no children: one predictable test
    if child + 1 < n { child += as_int(heap[child] < heap[child + 1]) }
    if heap[node] >= heap[child] { return }
    swap_items(heap, node, child)
    node = child
  }
}
```

## rayon-022 — Bring random bits into range with a mask and one subtraction

### Generic form
Before:
```text
fn random_index(n) {                   // n > 0
  return random_bits() % n             // division
}
```
After:
```text
// n > 0; low indexes come up more often, so do not use this for statistics
fn random_index(n) {
  let mask = next_power_of_two(n) - 1            // smallest power of two that is >= n
  let r = random_bits() & mask         // r < 2 * n
  if r >= n { r -= n }
  return r
}
```

## rayon-024 — Pass whole runs between pipeline stages, not single items

### Generic form
Before:
```text
fn drive(items, transform, sink) {     // sink.total starts at 0
  for i in 0..items.length {
    push_one(sink, transform(items[i]))      // state stored and reloaded per item
    if is_full(sink) { return }
  }
}
fn push_one(sink, value) { sink.total += value }
```
After:
```text
fn drive(items, transform, sink) {     // sink.total starts at 0; this sink is never full
  push_run(sink, items, transform)
}
fn push_run(sink, items, transform) {
  let total = sink.total
  for i in 0..items.length { total += transform(items[i]) }
  sink.total = total
}
```

## rayon-027 — Combine many parts as a balanced tree rather than a chain

### Generic form
Before:
```text
fn combine_all(parts, lo, hi) {        // parts[lo..hi] has at least one entry
  let result = parts[lo]
  for i in (lo + 1)..hi { result = pair(result, parts[i]) }        // depth n - 1
  return result
}
```
After:
```text
fn combine_all(parts, lo, hi) {        // parts[lo..hi] has at least one entry
  if hi - lo == 1 { return parts[lo] }
  let mid = lo + floor((hi - lo) / 2)
  return pair(combine_all(parts, lo, mid), combine_all(parts, mid, hi))     // depth log2(n)
}
```

## rayon-028 — Offer a byte-level scan for the ASCII-only case

### Generic form
Before:
```text
fn next_space(text, start) {           // byte offset, or text.length if there is none
  let i = start
  while i < text.length {
    let c = decode_char(text, i)       // one to four bytes
    if is_unicode_space(c.code) { return i }
    i += c.size
  }
  return text.length
}
```
After:
```text
// same result if the only spaces are 32, 9, 10, 12 and 13; other Unicode spaces are ignored
fn next_space(text, start) {
  let i = start
  while i < text.length {
    let b = text[i]
    if b == 32 || b == 9 || b == 10 || b == 12 || b == 13 { return i }
    i += 1
  }
  return text.length
}
```

## rayon-030 — Write parallel results straight into disjoint slices of the final buffer

### Generic form
Before:
```text
fn map_piece(input, lo, hi) {          // one list per piece, joined in order afterwards
  let part = []
  for i in lo..hi { append(part, transform(input[i])) }
  return part
}
```
After:
```text
// output has room for input.length items and is not cleared first
fn map_piece(input, output, lo, hi) {
  for i in lo..hi { output[i] = transform(input[i]) }
  return hi - lo                       // the sum over all pieces must equal input.length
}
```

## rayon-031 — Iterate over a view of the storage instead of a temporary list of references

### Generic form
Before:
```text
fn sum_heap(heap) {
  let refs = []                        // serial pass and an allocation
  for item in heap.storage { append(refs, item) }
  return parallel_sum(refs, 0, refs.length)
}
```
After:
```text
fn sum_heap(heap) {
  let view = heap.storage              // already contiguous; order is not promised
  return parallel_sum(view, 0, view.length)
}
```

## rayon-032 — Swap the roles of source and scratch buffer at each merge level

### Generic form
Before:
```text
fn sort_range(v, tmp, lo, hi) {        // result in v
  if hi - lo < 2 { return }
  let mid = lo + floor((hi - lo) / 2)
  sort_range(v, tmp, lo, mid)
  sort_range(v, tmp, mid, hi)
  merge(v, lo, mid, hi, tmp)           // v -> tmp
  for i in lo..hi { v[i] = tmp[i] }    // and all of it back again
}
```
After:
```text
fn sort_range(v, tmp, lo, hi, into_tmp) {        // result in tmp if into_tmp, else in v
  if hi - lo < 2 {
    if hi > lo && into_tmp { tmp[lo] = v[lo] }
    return
  }
  let mid = lo + floor((hi - lo) / 2)
  sort_range(v, tmp, lo, mid, !into_tmp)
  sort_range(v, tmp, mid, hi, !into_tmp)
  if into_tmp {
    merge(v, lo, mid, hi, tmp)
  } else {
    merge(tmp, lo, mid, hi, v)
  }
}
```

## rayon-033 — Shift elements through a hole instead of swapping neighbours

### Generic form
Before:
```text
fn insert_last(v, lo, last) {          // v[lo..last] is sorted; insert v[last]
  let i = last
  while i > lo && v[i] < v[i - 1] {
    swap_items(v, i, i - 1)
    i -= 1
  }
}
```
After:
```text
fn insert_last(v, lo, last) {          // v[lo..last] is sorted; insert v[last]
  let held = v[last]
  let i = last
  while i > lo && held < v[i - 1] {
    v[i] = v[i - 1]                    // one move per step
    i -= 1
  }
  v[i] = held
}
```

## rayon-034 — Merge in place by copying out only the shorter run

### Generic form
Before:
```text
fn merge(v, lo, mid, hi, tmp) {
  for i in lo..hi { tmp[i - lo] = v[i] }         // copies both runs
  merge_into(tmp, mid - lo, hi - lo, v, lo)      // writes every element again
}
```
After:
```text
// shown for mid - lo <= hi - mid; otherwise do the mirror image from the right end
fn merge(v, lo, mid, hi, tmp) {
  for i in 0..(mid - lo) { tmp[i] = v[lo + i] }  // only the shorter run
  let i = 0
  let j = mid
  while i < mid - lo {                 // when tmp is used up, the rest is in place
    if j < hi && v[j] < tmp[i] {
      v[lo + i + j - mid] = v[j]
      j += 1
    } else {
      v[lo + i + j - mid] = tmp[i]
      i += 1
    }
  }
}
```

## rayon-035 — Divide matrices into quarters until the blocks fit in cache

### Generic form
Before:
```text
fn multiply(a, b, out, n) {            // n x n matrices in row order
  for i in 0..n {
    for j in 0..n {
      let sum = 0
      for k in 0..n { sum += a[i * n + k] * b[k * n + j] }         // jumps n items each step
      out[i * n + j] = sum
    }
  }
}
```
After:
```text
// matrices hold four equal quadrants, each stored the same way; size = item count, a power of 4
fn multiply_add(a, at_a, b, at_b, out, at_out, size) {     // out starts as zeros
  if size <= LEAF { return leaf_multiply_add(a, at_a, b, at_b, out, at_out, size) }
  let q = size / 4
  for i in 0..2 {
    for j in 0..2 {
      for k in 0..2 {
        let from_a = at_a + (2 * i + k) * q
        let from_b = at_b + (2 * k + j) * q
        multiply_add(a, from_a, b, from_b, out, at_out + (2 * i + j) * q, q)
      }
    }
  }
}
```

## rayon-036 — Keep one resettable blocking primitive per thread

### Generic form
Before:
```text
fn call_pool(job) {
  let latch = new_latch()              // lock and condition variable, every call
  submit(job, latch)
  wait_set(latch)
}
```
After:
```text
thread_latch = new_latch()             // one per thread, starts unset
fn call_pool(job) {
  submit(job, thread_latch)
  wait_set(thread_latch)
  reset(thread_latch)                  // unset again for the next call
}
```

## rayon-038 — Collect unknown-length results as a list of segments, then reserve once

### Generic form
Before:
```text
fn join_pieces(left, right) {          // arrays: copied again at every level
  return concat(left, right)
}
```
After:
```text
fn join_pieces(left, right) {          // linked lists of arrays: constant time
  return link(left, right)
}
fn finish(target, segments) {
  let total = 0
  for part in segments { total += part.length }
  reserve(target, total)
  for part in segments { append_all(target, part) }
}
```

## rayon-039 — Fold fixed-size chunks as items arrive instead of buffering each chunk

### Generic form
Before:
```text
fn fold_chunks(items, k) {             // k is at least 1
  let results = []
  for c in 0..ceil_div(items.length, k) {
    let chunk = copy_range(items, c * k, min(items.length, c * k + k))     // allocates
    append(results, fold_all(chunk))
  }
  return results
}
```
After:
```text
fn fold_chunks(items, k) {             // k is at least 1
  let results = []
  let i = 0
  while i < items.length {
    let end = min(items.length, i + k)
    let acc = START
    while i < end {
      acc = step(acc, items[i])
      i += 1
    }
    append(results, acc)
  }
  return results
}
```

## rayon-041 — Move items out of a buffer and keep the buffer

### Generic form
Before:
```text
fn process_round(batch) {
  let mine = batch.items
  batch.items = new_array_list()       // starts empty and has to grow again
  for i in 0..mine.length { consume(mine[i]) }
}
```
After:
```text
fn process_round(batch) {
  let n = batch.items.length
  let slots = raw_slots(batch.items)   // view of the storage
  set_length(batch.items, 0)           // the list no longer owns the elements
  for i in 0..n { consume(slots[i]) }  // moved out one by one; the capacity stays
}
```

## rayon-042 — Make n minus one copies and move the original into the last slot

### Generic form
Before:
```text
fn fill(output, n, value) {
  for i in 0..n { output[i] = deep_copy(value) }
  release(value)
}
```
After:
```text
fn fill(output, n, value) {
  if n == 0 {
    release(value)
    return
  }
  for i in 0..(n - 1) { output[i] = deep_copy(value) }
  output[n - 1] = value                // moved, not copied
}
```

## rayon-046 — Look at your own queue before telling everybody you are idle

### Generic form
Before:
```text
fn wait_until(done) {
  fetch_add(idle_count, 1)
  while load(done) == 0 {
    let job = take_own()
    if job == NONE { job = steal() }
    if job != NONE {
      fetch_sub(idle_count, 1)
      run(job)
      fetch_add(idle_count, 1)
    }
  }
  fetch_sub(idle_count, 1)
}
```
After:
```text
fn wait_until(done) {
  while load(done) == 0 {
    let job = take_own()               // private: no shared write
    if job == NONE {
      fetch_add(idle_count, 1)
      while job == NONE && load(done) == 0 { job = steal() }
      fetch_sub(idle_count, 1)
    }
    if job != NONE { run(job) }
  }
}
```

## rayon-048 — Bump an event counter only when somebody has looked since the last bump

### Generic form
Before:
```text
// events starts at 0
fn announce_work() {                   // called after every push
  fetch_add(events, 1)
}
fn start_watching() {
  return load(events)
}
// later: events == ticket means nothing was posted since
```
After:
```text
// events starts at 0; odd means work was announced since somebody last started watching
fn announce_work() {                   // called after every push
  let seen = load(events)
  while seen % 2 == 0 {
    if cas(events, seen, seen + 1) { return }
    seen = load(events)
  }
}
fn start_watching() {
  let seen = load(events)
  if seen % 2 == 1 && !cas(events, seen, seen + 1) { return start_watching() }
  return seen + (seen % 2)             // always even; compared with events later
}
```

## rayon-049 — Let the waker, not the woken thread, take the sleeper off the books

### Generic form
Before:
```text
fn wake(worker) {
  lock(worker.guard)
  if worker.blocked {
    worker.blocked = false
    signal(worker.bell)
  }
  unlock(worker.guard)
}
// the sleeper runs fetch_sub(sleeping, 1) once it is scheduled again
```
After:
```text
fn wake(worker) {
  lock(worker.guard)
  if worker.blocked {
    worker.blocked = false
    signal(worker.bell)
    fetch_sub(sleeping, 1)             // correct now, not when the sleeper gets a CPU
  }
  unlock(worker.guard)
}
```

## rayon-050 — Pay for the full barrier only where a missed wake-up would be fatal

### Generic form
Before:
```text
fn push_job(queue, job) {
  append(queue, job)
  full_barrier()                       // paid on every fork
  if sleepers() > 0 { wake_one() }
}
```
After:
```text
fn push_own(queue, job) {              // the owner will pop it if nobody comes
  append(queue, job)
  if sleepers() > 0 { wake_one() }     // may miss a sleeper; costs only parallelism
}
fn push_from_outside(queue, job) {
  append(queue, job)
  full_barrier()
  if sleepers() > 0 { wake_one() }
}
fn may_block(queue) {                  // last step before blocking
  add_sleeper()
  full_barrier()
  return is_empty(queue)               // if false, unregister and search again
}
```

## rayon-052 — Broadcast one reference-counted job through per-worker inboxes

### Generic form
Before:
```text
fn broadcast(work) {
  for w in 0..worker_count {
    push(shared_queue, new_job(copy_of(work), w))     // others must skip jobs that are not theirs
  }
}
```
After:
```text
fn broadcast(work) {                   // worker_count > 0
  let job = new_job(work)              // one allocation, shared by reference
  job.references = worker_count        // set before anybody can see the job
  for w in 0..worker_count {
    push(inbox[w], job)
    wake_if_sleeping(w)
  }
}
```

## rayon-056 — Stop all workers through one relaxed flag that is read inside the bulk loop

### Generic form
Before:
```text
// found starts as 0
fn piece_has_match(items, lo, hi) {
  let hit = false
  for i in lo..hi {                    // keeps going whatever others have found
    if matches(items[i]) { hit = true }
  }
  return hit
}
```
After:
```text
// found starts as 0
fn piece_has_match(items, lo, hi) {
  for i in lo..hi {
    if load(found) != 0 { return false }     // relaxed; whoever set it returns true
    if matches(items[i]) {
      store(found, 1)
      return true
    }
  }
  return false
}
// overall answer = OR over all pieces
```

## rayon-057 — Enforce a global limit with one checked countdown

### Generic form
Before:
```text
// taken starts at 0
fn try_take() {
  lock(guard)
  let ok = taken.v < limit
  if ok { taken.v += 1 }
  unlock(guard)
  return ok
}
```
After:
```text
// remaining starts at limit; it never goes below zero
fn try_take() {
  let left = load(remaining)
  while left > 0 {
    if cas(remaining, left, left - 1) { return true }
    left = load(remaining)
  }
  return false                         // others see zero as well and stop
}
```

## rayon-061 — Split work a little at first and split again only when a piece gets stolen

### Generic form
Before:
```text
// grain must be guessed for every loop
fn process(lo, hi, grain) {
  if hi - lo <= grain { return run_items(lo, hi) }
  let mid = lo + floor((hi - lo) / 2)
  return combine(process(lo, mid, grain), process(mid, hi, grain))   // run as a fork
}
```
After:
```text
// first call: budget = worker_count, stolen = false; an empty range is fine
fn process(lo, hi, budget, stolen) {
  if hi - lo < 2 || (budget == 0 && !stolen) { return run_items(lo, hi) }
  budget = floor(budget / 2)
  if stolen { budget = max(worker_count, budget) }     // someone is idle: open up again
  let mid = lo + floor((hi - lo) / 2)
  // fork runs both ranges and tells each one whether another worker took it
  return fork(process, [lo, mid, budget], [mid, hi, budget])
}
```

## rayon-062 — Let callers bound the piece length from below and above

### Generic form
Before:
```text
// first call: budget = worker_count
fn process(lo, hi, budget) {
  if hi - lo < 2 || budget == 0 { return run_items(lo, hi) }
  let mid = lo + floor((hi - lo) / 2)
  budget = floor(budget / 2)
  return combine(process(lo, mid, budget), process(mid, hi, budget))   // run as a fork
}
```
After:
```text
// min_len and max_len are at least 1
fn start(count) {
  return process(0, count, max(worker_count, floor(count / max_len)))
}
fn process(lo, hi, budget) {
  let half = floor((hi - lo) / 2)
  if half < min_len || budget == 0 { return run_items(lo, hi) }
  budget = floor(budget / 2)
  return combine(process(lo, lo + half, budget), process(lo + half, hi, budget))   // run as a fork
}
```

## rayon-064 — Wake only as many sleepers as the awake idle threads cannot cover

### Generic form
Before:
```text
fn on_new_jobs(count) {
  wake(sleeping_count())               // everybody races for the same few jobs
}
```
After:
```text
fn on_new_jobs(count, queue_was_empty) {
  let asleep = sleeping_count()        // read both counts from one snapshot
  let searching = searching_count()
  if asleep == 0 { return }
  let needed = count
  if queue_was_empty { needed = max(0, count - searching) }
  wake(min(needed, asleep))
}
```

## rayon-066 — Get first-in-first-out order out of a stack by queuing tokens

### Generic form
Before:
```text
fn spawn_in_order(job) {
  push_back(ordered, job)              // a second kind of queue
}
fn next_job() {                        // every search now has to visit both kinds
  if length(ordered) > 0 { return pop_front(ordered) }
  return pop_back(stack)               // NONE when empty
}
```
After:
```text
fn spawn_in_order(job) {
  push_back(ordered, job)
  push_back(stack, TOKEN)              // may be popped or stolen from either end
}
fn run(entry) {                        // called for every entry taken off the stack
  if entry == TOKEN { entry = pop_front(ordered) }     // one token per job, never empty
  execute(entry)
}
```

## rayon-067 — Pop and run until you meet your own job instead of tracking depth

### Generic form
Before:
```text
// depth goes up on every push; start_depth was noted right after pushing mine
fn reclaim(mine, start_depth) {
  while depth.v > start_depth {
    depth.v -= 1
    let job = pop_back(own_queue)
    if job != NONE { run(job) }
  }
  return pop_back(own_queue) == mine
}
```
After:
```text
fn reclaim(mine) {                     // false means it was stolen: wait for the thief
  loop {
    let job = pop_back(own_queue)
    if job == mine { return true }
    if job == NONE { return false }
    run(job)                           // something queued later, finish it first
  }
}
```

## rayon-069 — Parallelise the outer loop and keep short inner loops serial

### Generic form
Before:
```text
fn total(row_count) {
  return parallel_sum(row_count, row_total)
}
fn row_total(row) {
  return parallel_sum(row_length(row), cell_at(row))     // forks again in every row
}
```
After:
```text
fn total(row_count) {
  return parallel_sum(row_count, row_total)
}
fn row_total(row) {
  let cell = cell_at(row)
  let sum = 0
  for i in 0..row_length(row) { sum += cell(i) }         // stays inside this task
  return sum
}
```

## rayon-072 — Measure CPU use at a fixed frame rate as well as peak speed

### Generic form
Before:
```text
fn compare_versions(step, frames) {
  let begin = wall_clock()
  for f in 0..frames { step() }        // flat out: worker threads never go idle
  return frames / (wall_clock() - begin)         // steps per second
}
```
After:
```text
fn compare_versions(step, frames, frame_time) {  // frames > 0
  let begin = wall_clock()
  let cpu_begin = process_cpu_time()   // all threads together
  for f in 0..frames {
    step()
    sleep_until(begin + (f + 1) * frame_time)
  }
  return (process_cpu_time() - cpu_begin) / (wall_clock() - begin)         // cores in use
}
```
