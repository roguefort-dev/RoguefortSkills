# Before/after examples for valkey cards (20 cards)

Each `## <card id>` section holds one or more examples. A "Generic form" example is language-neutral pseudocode of the technique; the others are real changes, cut down to the lines that show the technique and distilled from the cited commits, not verbatim. Fetch one card's examples with:
awk '/^## valkey-NNN /{p=1;print;next} /^## /{p=0} p' valkey.md

## valkey-001 — Fill a deleted slot from the end of its chain instead of leaving a tombstone

### Generic form
Before:
```text
fn remove(chain, key) {
  // chain is one bucket chain, stored as a list; DEAD marks a tombstone
  for i in 0..chain.length {
    if chain[i] === key { chain[i] = DEAD; return true }
  }
  return false
}
```
After:
```text
fn remove(chain, key) {
  for i in 0..chain.length {
    if chain[i] === key {
      let last = chain.pop()             // last used slot of the last bucket
      if i < chain.length { chain[i] = last }
      return true                        // an emptied last bucket can be freed
    }
  }
  return false
}
```

## valkey-002 — Reverse a half-done shrink by swapping the two tables

### Generic form
Before:
```text
fn on_insert(t) {
  // t.old is being emptied into the smaller t.next
  t.next.used += 1
  return t                            // chains in t.next just get longer
}
```
After:
```text
fn on_insert(t) {
  t.next.used += 1
  let shrinking = t.next.slots < t.old.slots
  let total = t.old.used + t.next.used
  if shrinking && total > t.next.slots * 5 {
    let small = t.next                // the big table becomes the target
    t.next = t.old
    t.old = small
    t.cursor = 0                      // migrate the small table from its start
  }
  return t
}
```

## valkey-004 — Draw a new random bucket for each probe when one fair item is wanted

### Generic form
Before:
```text
fn pick(buckets, random) {
  // at least one bucket is not empty
  let i = random(buckets.length)
  while buckets[i].length == 0 {
    i = (i + 1) % buckets.length          // items after a gap are picked more often
  }
  return buckets[i][random(buckets[i].length)]
}
```
After:
```text
fn pick(buckets, random) {
  // at least one bucket is not empty
  let i = random(buckets.length)
  while buckets[i].length == 0 {
    i = random(buckets.length)            // every filled bucket is equally likely
  }
  return buckets[i][random(buckets[i].length)]
}
```

## valkey-005 — Decide from the cursor alone whether a scan has already passed a key

### Generic form
Before:
```text
fn has_passed(seen, key) {
  return seen.has(key)                 // one stored entry per emitted key
}
```
After:
```text
fn has_passed(hash, cursor, bits) {
  // the table has 2^bits buckets, bits >= 1; cursor is the next bucket to visit
  // cursor 0 means that the scan has not started
  if cursor == 0 { return false }
  let mask = 2 ** bits - 1
  return reverse_bits(hash & mask, bits) < reverse_bits(cursor & mask, bits)
}
```

## valkey-007 — Detach the first or last item by following edge links, not by its key

### Generic form
Before:
```text
fn pop_min(tree, index, reply) {
  let name = copy(tree.first().name)       // temporary copy
  reply(name)
  index.delete(name)
  tree.delete_by_key(name)                 // compares keys on every level
}
```
After:
```text
fn pop_min(tree, index, reply) {
  // the tree is not empty
  let item = tree.detach_first()           // no comparison, item stays alive
  index.delete(item.name)
  reply(item.name)
  tree.free_item(item)                     // last use was the reply
}
```

## valkey-010 — Repack sparse leaves at 50% fill into leaves at 80% fill

### Generic form
Before:
```text
fn after_delete(leaves) {
  // only empty leaves are given back
  return leaves.filter(l => l.length > 0)
}
```
After:
```text
fn after_delete(leaves, cap) {
  let total = 0
  for l in leaves { total += l.length }          // from cached counts in real use
  if total * 100 >= leaves.length * cap * 50 { return leaves.filter(l => l.length > 0) }
  let need = ceil(total / floor(cap * 80 / 100))
  if need >= leaves.length { return leaves.filter(l => l.length > 0) }
  let all = leaves.flat(), out = [], at = 0
  for i in 0..need {
    let n = floor(total / need) + (i < total % need ? 1 : 0)
    out.push(all.slice(at, at + n)); at += n
  }
  return out
}
```

## valkey-029 — Record which parts to hide and hide them only if someone looks

### Generic form
Before:
```text
fn redact(req, i) {
  if req.shown == null { req.shown = req.args.slice() }    // copy every time
  req.shown[i] = '(redacted)'
}
fn log_entry(req) { return (req.shown ?? req.args).slice() }
```
After:
```text
fn redact(req, i) {
  req.hidden |= 1 << i                         // i < 32
}
fn log_entry(req) {
  return req.args.map((a, i) => ((req.hidden >>> i) & 1) == 1 ? '(redacted)' : a)
}
```

## valkey-033 — Do maintenance in proportion to the work that the missing maintenance caused

### Generic form
Before:
```text
fn draws(old_buckets, count) {
  let left = old_buckets, work = 0
  for d in 0..count {
    work += left                     // each draw walks what is still unmoved
    left = max(0, left - 10)         // but cleans only a fixed amount
  }
  return work
}
```
After:
```text
fn draws(old_buckets, count) {
  let left = old_buckets, work = 0
  for d in 0..count {
    let walked = left
    work += walked
    left = max(0, left - max(10, walked))   // clean as much as was walked
  }
  return work
}
```

## valkey-036 — Ask the object you already hold before you ask a second index

### Generic form
Before:
```text
fn overwrite(db, key, object, value) {
  object.value = value
  db.expiry.delete(key)                  // lookup even if the key never expires
  object.expires = -1
}
```
After:
```text
fn overwrite(db, key, object, value) {
  object.value = value
  // invariant: object.expires != -1 exactly when db.expiry has the key
  if object.expires != -1 {
    db.expiry.delete(key)
    object.expires = -1
  }
}
```

## valkey-038 — Keep the finished reply bytes and drop them when the source changes

### Generic form
Before:
```text
fn topology_reply(state, version) {
  return render(state, version)               // formats every node each time
}
fn change(state, node) { state.nodes.push(node) }
```
After:
```text
fn topology_reply(state, version) {
  if state.cached[version] == null {
    state.cached[version] = render(state, version)
  }
  return state.cached[version]
}
fn change(state, node) {
  state.nodes.push(node)
  state.cached = {}                           // all variants are stale now
}
```

## valkey-043 — Repeat a safety lookup only for back ends that can call back into you

### Generic form
Before:
```text
fn on_done(id, clients, conn) {
  conn.update()                          // may free the client on some back ends
  let c = clients.get(id)                // lookup on every completion
  if c == null { return 'gone' }
  return c.state
}
```
After:
```text
fn on_done(id, clients, conn, c) {
  // conn.may_call_back is a constant of the back end
  conn.update()
  if conn.may_call_back {
    c = clients.get(id)
    if c == null { return 'gone' }
  }
  return c.state
}
```

## valkey-051 — At the end of a resumable scan step, prefetch what the next step will read

### Generic form
Before:
```text
fn scan_step(buckets, i, emit) {
  // visits buckets in bit-reversed order; returns 0 at the end
  emit(buckets[i])
  return next_reversed(i, buckets.length)
}
```
After:
```text
fn scan_step(buckets, i, emit, will_continue) {
  let next = next_reversed(i, buckets.length)     // known before any entry is read
  if will_continue {
    for e in buckets[i] { prefetch(e) }           // let the entry misses overlap
    if next != 0 { prefetch(buckets[next]) }      // address only, bucket not read
  }
  emit(buckets[i])
  return next
}
```

## valkey-065 — Route through a tree node by comparing a few distinguishing bytes of all keys at once

### Generic form
Before:
```text
fn child_for(node, key) {
  // keys are sorted; returns the first i with key <= keys[i]
  let lo = 0, hi = node.keys.length
  while lo < hi {
    let mid = floor((lo + hi) / 2)
    if key <= node.keys[mid] { hi = mid } else { lo = mid + 1 }   // a miss per step
  }
  return lo
}
```
After:
```text
fn child_for(node, key) {
  // node.row[j][i] = byte j after the shared prefix of keys[i], 0 past its end
  let p = node.prefix, n = node.keys.length
  let head = key.slice(0, p.length)
  if head != p { return head < p ? 0 : n }
  let lo = 0, hi = n                          // candidates that tie so far
  for j in 0..4 {
    let c = byte_at(key, p.length + j)        // 0 past the end
    let smaller = count_in(node.row[j], lo, hi, b => b < c)      // vector compare
    let same = count_in(node.row[j], lo, hi, b => b == c)
    lo += smaller; hi = lo + same
  }
  while lo < hi && key > node.keys[lo] { lo += 1 }               // real keys: rare
  return lo
}
```

## valkey-071 — Give each hash bucket one cache line with a presence mask and a tag byte per slot

### Generic form
Before:
```text
fn find(heads, key, hash) {
  let node = heads[hash & (heads.length - 1)]
  while node != null {               // one miss per node, one per key
    if node.entry.key == key { return node.entry }
    node = node.next
  }
  return null
}
```
After:
```text
fn find(buckets, key, hash) {
  // buckets.length is a power of two; bucket = { used, tags[7], entries[7], child }
  let tag = hash >>> 24              // bits the bucket index does not use
  let b = buckets[hash & (buckets.length - 1)]
  while b != null {
    for i in 0..7 {
      if ((b.used >> i) & 1) && b.tags[i] == tag && b.entries[i].key == key { return b.entries[i] }
    }
    b = b.child                      // rare: only after a bucket overflowed
  }
  return null
}
```

## valkey-084 — Give pages of a retired array back in slices as you pass them

### Generic form
Before:
```text
fn drain(pages, per_slice, release) {
  for p in 0..pages { move_page(p) }
  release(0, pages)                    // one long pause at the end
}
```
After:
```text
fn drain(pages, per_slice, release) {
  let from = 0
  for p in 0..pages {
    move_page(p)
    if p + 1 - from == per_slice {
      release(from, p + 1)             // pages [from, p + 1) are fully drained
      from = p + 1
    }
  }
  if from < pages { release(from, pages) }
}
```

## valkey-122 — Let a worker poll for new events while the main thread works on the current ones

### Generic form
Before:
```text
fn loop_time(rounds, poll_cost) {
  // rounds[i] = time to handle the events of round i
  let t = 0
  for work in rounds { t += poll_cost + work }
  return t
}
```
After:
```text
fn loop_time(rounds, poll_cost) {
  // the poll for the next round runs on a worker during the current round
  if rounds.length == 0 { return 0 }
  let t = poll_cost                            // the first poll is not hidden
  for i in 0..rounds.length {
    let next_poll = 0
    if i + 1 < rounds.length { next_poll = poll_cost }
    t += max(rounds[i], next_poll)
  }
  return t
}
```

## valkey-129 — Run commands at once and hold back only the replies until the log is on disk

### Generic form
Before:
```text
fn run(batches, sync) {
  let out = []
  for b in batches {
    for c in b { out.push(c) }
    sync()                                   // main thread waits every turn
  }
  return out
}
```
After:
```text
fn run(batches, start_sync, synced_up_to) {
  // start_sync(n) runs in the background; synced_up_to() = durable log position
  let held = [], out = [], n = 0
  for b in batches {
    for c in b { n += 1; held.push([n, c]) }
    start_sync(n)                            // merged if one is still running
    while held.length > 0 && held[0][0] <= synced_up_to() { out.push(held.shift()[1]) }
  }
  while held.length > 0 {                    // the loop keeps turning
    if held[0][0] <= synced_up_to() { out.push(held.shift()[1]) }
  }
  return out
}
```

## valkey-132 — Send the snapshot and the live changes at the same time over two connections

### Generic form
Before:
```text
fn sync(snapshot, writes_during, leader, follower) {
  let pending = []
  for w in writes_during {
    pending.push(w)                          // kept by the busy leader
    leader.peak = max(leader.peak, pending.length)
  }
  follower.load(snapshot)
  for w in pending { follower.apply(w) }
}
```
After:
```text
fn sync(snapshot, writes_during, leader, follower) {
  // snapshot and stream start at the same offset, so nothing is lost or doubled
  let local = []
  for w in writes_during {
    local.push(w)                            // sent at once, kept by the follower
    follower.peak = max(follower.peak, local.length)
  }
  follower.load(snapshot)                    // arrived on the other connection
  for w in local { follower.apply(w) }
}
```

## valkey-134 — Give competing nodes different start delays from an order they all know

### Generic form
Before:
```text
fn start_times(nodes) {
  return nodes.map(n => 0)                     // all at once: votes collide
}
```
After:
```text
fn start_times(nodes, step) {
  // ids are unique, and all nodes see the same list
  return nodes.map(n => nodes.filter(m => m.id < n.id).length * step)
}
```

## valkey-136 — Release each object in the snapshot child as soon as it has been written

### Generic form
Before:
```text
fn peak_copies(pages, parent_writes) {
  // the child walks pages in order; at step i the parent writes parent_writes[i]
  let copied = new Set()
  for i in 0..pages {
    copied.add(parent_writes[i])             // child maps every page to the end
  }
  return copied.size
}
```
After:
```text
fn peak_copies(pages, parent_writes) {
  let copied = new Set()
  for i in 0..pages {
    // pages 0..i are written out and were released by the child
    if parent_writes[i] >= i { copied.add(parent_writes[i]) }
  }
  return copied.size
}
```
