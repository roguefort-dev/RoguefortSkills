# Before/after examples for caffeine cards (23 cards)

Each `## <card id>` section holds one or more examples. A "Generic form" example is language-neutral pseudocode of the technique; the others are real changes, cut down to the lines that show the technique and distilled from the cited commits, not verbatim. Fetch one card's examples with:
awk '/^## caffeine-NNN /{p=1;print;next} /^## /{p=0} p' caffeine.md

## caffeine-002 — Compare two regions by gain per unit of space inside one sample, not by total before and after

### Generic form
Before:
```text
// true if the first region should grow; was_growing is the last direction
fn grow_first(hit_rate, last_hit_rate, was_growing) {
  if hit_rate >= last_hit_rate { return was_growing }
  return not was_growing   // also turns when only the load became harder
}
```
After:
```text
// true if the first region should grow; sizes are at least 1, products must not overflow
fn grow_first(first_hits, first_size, second_hits, second_size) {
  return (first_hits * second_size) > (second_hits * first_size)   // hits per slot, no division
}
```

## caffeine-003 — Break a rule at random now and then so that a bad state cannot last

### Generic form
Before:
```text
fn admit(candidate_count, victim_count) {
  return candidate_count > victim_count   // a victim with a colliding hash stays for good
}
```
After:
```text
fn admit(candidate_count, victim_count) {
  if candidate_count > victim_count { return true }
  if candidate_count < 6 { return false }   // cold keys get no exception
  return random(128) == 0                   // a number of 0..128, seeded unpredictably
}
```

## caffeine-005 — Keep one list per use count to find the least used entry in constant time

### Generic form
Before:
```text
// items maps key to { count, stamp }; a larger stamp was used later
fn victim(items) {
  let best = null
  for [key, item] in items {   // looks at every entry
    if best == null or item.count < items.get(best).count { best = key }
    let least = items.get(best)
    if item.count == least.count and item.stamp < least.stamp { best = key }
  }
  return best
}
```
After:
```text
// c.group(n) gives the ordered set of keys used n times; insert sets c.least to 1
fn hit(c, key) {
  let n = c.count.get(key)
  c.group(n).delete(key)
  if c.least == n and c.group(n).size == 0 { c.least = n + 1 }
  c.count.set(key, n + 1)
  c.group(n + 1).add(key)
}
fn victim(c) {   // ask for it only while c.least is valid, that is before an insert
  return first(c.group(c.least))
}
```

## caffeine-006 — Link the entries that will be dropped next in a queue of their own

### Generic form
Before:
```text
// list holds live entries and ghosts mixed, oldest first
fn trim(list, state, max_ghosts) {
  let i = 0
  while state.ghosts > max_ghosts {
    if list[i].ghost {
      remove_at(list, i)
      state.ghosts -= 1
    } else {
      i += 1   // walks over all the live ones
    }
  }
}
```
After:
```text
// queue holds the ghosts only, in the order in which they became ghosts
fn trim(queue, list, max_ghosts) {
  while length(queue) > max_ghosts {
    let ghost = queue.shift()
    unlink(list, ghost)   // the entry knows its own neighbours
  }
}
```

## caffeine-008 — Try many settings on a small copy fed with a sample of the keys

### Generic form
Before:
```text
// each shadow has the full capacity and another setting
fn observe(shadows, key) {
  for shadow in shadows { shadow.access(key) }
}
```
After:
```text
// each miniature has capacity / rate and another setting; the result is approximate
fn observe(miniatures, key, rate) {
  if (mix(key) % rate) != 0 { return }   // the same keys are always chosen
  for mini in miniatures { mini.access(key) }
}
```

## caffeine-009 — Round priorities to a few leading bits so that a heap of items becomes a heap of lists

### Generic form
Before:
```text
// each item has priority = clock at arrival + cost
fn take_least(items) {
  let best = 0
  for i in 1..length(items) {
    if items[i].priority < items[best].priority { best = i }
  }
  return remove_at(items, best)
}
```
After:
```text
fn class_of(cost) {   // cost is an integer of 1..=0x7FFFFFFF; keeps its top 3 bits
  let drop = max(0, 29 - clz32(cost))
  return (cost >>> drop) << drop
}
// each list holds one class; priority = clock at arrival + class, the clock never goes back
fn take_least(lists) {   // at least one list has items
  let best = null
  for list in lists {
    if length(list) > 0 and (best == null or list[0].priority < best[0].priority) { best = list }
  }
  return best.shift()
}
```

## caffeine-014 — Compute the next occurrence of each element by one pass from the end

### Generic form
Before:
```text
fn next_use(keys) {
  let places = new_map()                  // a list of positions for each key
  for i in 0..length(keys) {
    if not places.has(keys[i]) { places.set(keys[i], []) }
    places.get(keys[i]).push(i)
  }
  let next = []
  for i in 0..length(keys) {
    let list = places.get(keys[i])
    list.shift()
    if length(list) > 0 { next.push(list[0]) } else { next.push(NEVER) }
  }
  return next
}
```
After:
```text
fn next_use(keys) {
  let next = new_array(length(keys))
  let seen = new_map()                    // one number for each key
  let i = length(keys) - 1
  while i >= 0 {
    let later = seen.get(keys[i])
    if later == null { next[i] = NEVER } else { next[i] = later }
    seen.set(keys[i], i)
    i -= 1
  }
  return next
}
```

## caffeine-016 — Skip the bookkeeping for a limit until the limit is in sight

### Generic form
Before:
```text
fn on_hit(cache, key) {
  record_use(cache, key)   // costs the same whether eviction is near or far
  return cache.map.get(key)
}
```
After:
```text
fn on_hit(cache, key) {
  if cache.recording { record_use(cache, key) }
  return cache.map.get(key)
}
fn after_insert(cache) {   // under the lock of the policy
  if not cache.recording and cache.map.size >= (cache.capacity / 2) {
    cache.sketch = new_sketch(cache.capacity)
    cache.recording = true
  }
}
```

## caffeine-021 — Describe what a class can do outside its instances, so that you can filter before you create

### Generic form
Before:
```text
fn choose(kinds, needs) {
  let chosen = []
  for kind in kinds {
    let policy = kind.create()       // may allocate gigabytes
    if needs.every(n => policy.supports(n)) { chosen.push(policy) }
  }
  return chosen
}
```
After:
```text
fn choose(kinds, needs) {
  let chosen = []
  for kind in kinds {
    if needs.every(n => kind.features.has(n)) { chosen.push(kind.create()) }
  }
  return chosen
}
```

## caffeine-022 — Age a large table a slot at a time with a cursor instead of all at once

### Generic form
Before:
```text
// halve_word ages all the counters in one word
fn added(state, words, period) {
  state.count += 1
  if state.count < period { return }
  state.count = 0
  for i in 0..length(words) { words[i] = halve_word(words[i]) }   // one long pause
}
```
After:
```text
// one word every step additions; step = period / length(words) gives the same rate
fn added(state, words, step) {
  state.count += 1
  if state.count < step { return }
  state.count = 0
  words[state.cursor] = halve_word(words[state.cursor])
  state.cursor += 1
  if state.cursor == length(words) { state.cursor = 0 }
}
```

## caffeine-024 — Let a new cache entry in only if it is used more than the one it would push out

### Generic form
Before:
```text
// cache keeps its keys in order of last use; key is not in it
fn insert(cache, key, capacity) {
  cache.set(key, 1)
  if cache.size > capacity {
    cache.delete(oldest(cache))   // a key used once pushes out a popular one
  }
}
```
After:
```text
// capacity is at least 1; by design some new keys are not kept
fn insert(cache, key, capacity, estimate) {
  if cache.size >= capacity {
    let victim = oldest(cache)
    if estimate(key) <= estimate(victim) { return }   // a tie keeps the old entry
    cache.delete(victim)
  }
  cache.set(key, 1)
}
```

## caffeine-025 — Give new entries a short stay in a small window before they must prove their frequency

### Generic form
Before:
```text
// main keeps its keys in order of last use; main_max is at least 1
fn insert(main, key, main_max, estimate) {
  if main.size >= main_max {
    let victim = oldest(main)
    if estimate(key) <= estimate(victim) { return }   // a burst misses again and again
    main.delete(victim)
  }
  main.set(key, 1)
}
```
After:
```text
fn insert(window, main, key, window_max, main_max, estimate) {
  window.set(key, 1)
  if window.size <= window_max { return }
  let candidate = oldest(window)
  window.delete(candidate)
  if main.size >= main_max {
    let victim = oldest(main)
    if estimate(candidate) <= estimate(victim) { return }
    main.delete(victim)
  }
  main.set(candidate, 1)
}
```

## caffeine-027 — Let the program find a tuning value itself by moving it and watching the result

### Generic form
Before:
```text
fn window_for(max) {
  return floor(max / 100)   // the same share for every load
}
```
After:
```text
// called once per sample; state.step starts at max / 16
fn adapt(state, hit_rate, max) {
  let change = hit_rate - state.last_rate
  state.last_rate = hit_rate
  if change < 0 { state.step = -state.step }   // it got worse: turn round
  state.window = max_of(0, min(max, state.window + state.step))
  if abs(change) >= 0.05 {
    state.step = sign(state.step) * max / 16   // the load changed: large steps again
  } else {
    state.step = state.step * 0.98
  }
}
```

## caffeine-029 — Note the first sighting of a key in a bitmap and count only from the second on

### Generic form
Before:
```text
fn seen(sketch, key) {
  sketch.add(key)            // every key takes counters, also those seen once
}
fn estimate(sketch, key) {
  return sketch.count(key)
}
```
After:
```text
fn seen(door, sketch, key) {
  if door.has(key) { sketch.add(key) } else { door.add(key) }
}
fn estimate(door, sketch, key) {
  if door.has(key) { return sketch.count(key) + 1 }
  return sketch.count(key)
}
```

## caffeine-030 — Set one bit on a hit and do the ordering work only when something is evicted

### Generic form
Before:
```text
fn hit(list, node) {
  unlink(list, node)       // changes up to six links and needs the lock
  push_newest(list, node)
}
fn evict(list) {
  let node = list.oldest
  unlink(list, node)
  return node
}
```
After:
```text
// an approximation of the same order, so other victims are possible
fn hit(node) { node.visited = true }
fn evict(list) {   // list is not empty; list.hand starts as null
  let node = list.hand
  if node == null { node = list.oldest }
  while node.visited {
    node.visited = false
    node = node.newer
    if node == null { node = list.oldest }
  }
  list.hand = node.newer   // stays there, entries do not move
  unlink(list, node)
  return node
}
```

## caffeine-032 — Reuse boxed values through an array with one slot per hash

### Generic form
Before:
```text
fn boxed(value) {
  return new_box(value)              // garbage for each event
}
```
After:
```text
// slots starts with nulls; its length is a power of two
fn boxed(slots, value) {
  let i = mix(value) & (length(slots) - 1)
  let box = slots[i]
  if box == null or box.value != value {
    box = new_box(value)
    slots[i] = box                   // replaces whatever was there
  }
  return box
}
```

## caffeine-039 — Pack small saturating counters into words and halve a whole word with one shift

### Generic form
Before:
```text
// counts holds one number of 0..=15 per element
fn add(counts, i) {
  if counts[i] < 15 { counts[i] += 1 }
}
fn halve(counts) {
  for i in 0..length(counts) { counts[i] = counts[i] >>> 1 }
}
```
After:
```text
// words holds eight 4-bit counters per unsigned 32-bit element
fn add(words, i) {
  let shift = (i & 7) << 2
  if ((words[i >>> 3] >>> shift) & 15) < 15 { words[i >>> 3] += (1 << shift) }
}
fn halve(words) {   // >>> shifts in zeros; the mask drops the bit from the neighbour
  for i in 0..length(words) { words[i] = (words[i] >>> 1) & 0x77777777 }
}
```

## caffeine-055 — Cut the link of a node that has left a linked queue

### Generic form
Before:
```text
fn take(queue) {             // queue.head is a node that was consumed already
  let next = queue.head.next
  if next == null { return null }
  let item = next.item
  next.item = null
  queue.head = next          // the old head still points into the queue
  return item
}
```
After:
```text
fn take(queue) {
  let next = queue.head.next
  if next == null { return null }
  let item = next.item
  next.item = null
  queue.head.next = null     // only this consumer reads the old head
  queue.head = next
  return item
}
```

## caffeine-061 — Start with one buffer and double their number only when threads collide

### Generic form
Before:
```text
fn new_buffers(cores) {
  let all = []
  for i in 0..(4 * cores) { all.push(new_buffer()) }   // paid by every instance
  return all
}
```
After:
```text
// s.buffers starts with one buffer; offer returns "lost" if another thread was faster
fn record(s, hash, item) {
  for attempt in 0..3 {
    let table = s.buffers
    let result = table[hash & (length(table) - 1)].offer(item)
    if result != "lost" { return result }
    hash = mix(hash + 1)                     // try another buffer next time
    if attempt > 0 and length(table) < s.max and try_lock(s.mutex) {
      if s.buffers == table { s.buffers = doubled(table) }   // keeps the old ones
      unlock(s.mutex)
    }
  }
  return "lost"
}
```

## caffeine-077 — Keep a single timer for the earliest deadline and leave it alone if it is close enough

### Generic form
Before:
```text
// start_timer(at) runs the clean-up at that time
fn deadline_added(state, due, now) {
  state.timers.push(start_timer(max_of(due, now)))   // one timer for each item
}
```
After:
```text
// the clean-up sets state.timer to null, then calls this with the next deadline
fn deadline_added(state, due, now, slack) {
  if state.timer != null {
    if state.fires_at <= due + slack { return }   // soon enough
    cancel(state.timer)
  }
  state.fires_at = max_of(due, now + slack)       // never at once
  state.timer = start_timer(state.fires_at)
}
```

## caffeine-078 — Track a background job with a small state so that it is submitted once and never missed

### Generic form
Before:
```text
fn request(s) {
  submit(s.job)      // one job per request, most of them find nothing to do
}
```
After:
```text
fn request(s) {
  loop {
    if s.state == "required" or s.state == "again" { return }
    if s.state == "running" and compare_and_set(s, "state", "running", "again") { return }
    if s.state == "idle" and compare_and_set(s, "state", "idle", "required") {
      submit(s.job)
      return
    }
  }
}
fn job(s, work) {
  s.state = "running"   // must be visible before work reads its input
  work()
  if not compare_and_set(s, "state", "running", "idle") { s.state = "required"; submit(s.job) }
}
```

## caffeine-084 — Split a long test run over machines by a hash of each test name

### Generic form
Before:
```text
// files differ a lot in size
fn my_tests(files, machine, machines) {
  let mine = []
  for i in 0..length(files) {
    if (i % machines) == machine { mine.push(...files[i].tests) }
  }
  return mine
}
```
After:
```text
// the hash must be the same on all machines
fn my_tests(files, machine, machines) {
  let mine = []
  for file in files {
    for test in file.tests {
      if (hash_of(test) % machines) == machine { mine.push(test) }
    }
  }
  return mine
}
```

## caffeine-091 — Use the result of what you measure, or the compiler measures an empty loop

### Generic form
Before:
```text
fn benchmark(table, keys, rounds) {
  for i in 0..rounds {
    lookup(table, keys[i & 1023])        // no effect, so it may be removed
  }
}
```
After:
```text
// sink stores its argument in a way that the optimizer must respect
fn benchmark(table, keys, rounds) {
  for i in 0..rounds {
    sink(lookup(table, keys[i & 1023]))
  }
}
```
