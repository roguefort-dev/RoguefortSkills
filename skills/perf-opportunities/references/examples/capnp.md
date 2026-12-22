# Before/after examples for capnp cards (24 cards)

Each `## <card id>` section holds one or more examples. A "Generic form" example is language-neutral pseudocode of the technique; the others are real changes, cut down to the lines that show the technique and distilled from the cited commits, not verbatim. Fetch one card's examples with:
awk '/^## capnp-NNN /{p=1;print;next} /^## /{p=0} p' capnp.md

## capnp-001 — Guard against cycles and overlaps with a work budget instead of a visited set

### Generic form
Before:
```text
fn total(nodes, start) {
  seen = new_set()
  sum = 0
  at = start
  while at >= 0 && !seen.has(at) {
    seen.add(at)
    sum += nodes[at].size
    at = nodes[at].next
  }
  return at >= 0 ? ERROR : sum        // a cycle was found
}
```
After:
```text
fn total(nodes, start, budget) {      // budget: more than any honest input needs
  sum = 0
  at = start
  while at >= 0 {
    cost = max(1, nodes[at].size)     // empty objects must cost something too
    if cost > budget {
      return ERROR                    // cycle, or simply too large: by design the same answer
    }
    budget -= cost
    sum += nodes[at].size
    at = nodes[at].next
  }
  return sum
}
```

## capnp-004 — Add a branch to the existing splitter instead of stacking another one on top

### Generic form
Before:
```text
fn split(branch) {
  inner = new_splitter(branch)       // reads from branch: one more level
  return [add_branch(inner, []), add_branch(inner, [])]
}
```
After:
```text
fn split(branch) {
  if branch.splitter != null {       // already an output of a splitter
    extra = add_branch(branch.splitter, copy_references(branch.pending))
    return [branch, extra]           // both continue at the same position
  }
  inner = new_splitter(branch)
  return [add_branch(inner, []), add_branch(inner, [])]
}
```

## capnp-009 — Once a placeholder has resolved, create new requests directly on the real target

### Generic form
Before:
```text
fn new_request(proxy, size) {
  return {buffer: remote_buffer(size), proxy: proxy}      // assumes a remote target
}
fn send(request) {
  target = request.proxy.resolved                         // null while unknown
  if target != null {
    copy = target.new_request(request.buffer.length)
    copy_contents(copy.buffer, request.buffer)            // everything a second time
    return target.send(copy)
  }
  return send_remote(request)
}
```
After:
```text
fn new_request(proxy, size) {
  if proxy.resolved != null {
    return proxy.resolved.new_request(size)               // built in its final form
  }
  return {buffer: remote_buffer(size), proxy: proxy}
}
// send as before: the copy remains only for requests begun before resolution
```

## capnp-011 — Count deleted slots as load, and rebuild for the live size

### Generic form
Before:
```text
fn before_insert(t) {             // t.live, t.slots, t.erased
  if 2 * t.slots < 3 * (t.live + 1) {
    rebuild(t, 3 * (t.live + 1))
  }
}
fn on_erase(t) {
  t.live -= 1
  t.erased += 1                   // never looked at
}
```
After:
```text
fn before_insert(t) {             // t.erased is 0 in a new table
  if 2 * t.slots < 3 * (t.live + 1 + t.erased) {
    rebuild(t, 3 * (t.live + 1))  // may stay the same size or shrink
    t.erased = 0
  }
}
fn on_erase(t) {
  t.live -= 1
  t.erased += 1
}
```

## capnp-013 — Build nested text as a tree of pieces and flatten it once

### Generic form
Before:
```text
fn render(node) {
  text = node.label
  for child in node.children {
    text = text + "(" + render(child) + ")"    // copies the child's text again
  }
  return text
}
```
After:
```text
fn render_pieces(node, pieces) {               // appends references, copies no text
  pieces.push(node.label)
  for child in node.children {
    pieces.push("(")
    render_pieces(child, pieces)
    pieces.push(")")
  }
}
fn render(node) {
  pieces = []
  render_pieces(node, pieces)
  return join_exact(pieces)                    // sum the lengths, allocate, copy once
}
```

## capnp-021 — Search a small sorted node with a fixed number of steps and no jumps

### Generic form
Before:
```text
fn lower_bound(keys, count, wanted) {   // first position with keys[pos] >= wanted
  low = 0
  high = count
  while low < high {
    middle = floor((low + high) / 2)
    if keys[middle] < wanted {
      low = middle + 1
    } else {
      high = middle
    }
  }
  return low
}
```
After:
```text
fn less(a, b) {
  return a < b ? 1 : 0                  // the compare result itself, not a jump
}
fn lower_bound(keys, count, wanted) {   // 7 places; unused ones hold the maximum value
  i = 4 * less(keys[3], wanted)
  i += 2 * less(keys[i + 1], wanted)
  i += less(keys[i], wanted)
  return i                              // 0..=7
}
```

## capnp-022 — Mark list positions with permanent dummy nodes instead of nullable pointers

### Generic form
Before:
```text
fn insert_before(list, at, node) {   // at == null means the end of the list
  previous = at == null ? list.last : at.prev
  node.prev = previous
  node.next = at
  if previous == null {
    list.first = node
  } else {
    previous.next = node
  }
  if at == null {
    list.last = node
  } else {
    at.prev = node
  }
}
```
After:
```text
fn new_list() {                      // empty list: only the dummies
  head = {prev: null, next: null}
  tail = {prev: head, next: null}
  head.next = tail
  return {head: head, tail: tail}    // add more dummies for named positions
}
fn insert_before(at, node) {         // at is a node or a dummy, never null
  node.prev = at.prev
  node.next = at
  at.prev.next = node
  at.prev = node
}
```

## capnp-029 — Bind the release function to the type instead of storing or looking it up per object

### Generic form
Before:
```text
fn make_owner(object, releaser) {
  return {object: object, releaser: releaser}      // two words
}
fn drop(owner) {
  if owner.object != null {
    owner.releaser(owner.object)                   // indirect call
  }
}
```
After:
```text
fn make_owner(object) {
  return {object: object}                          // one word
}
fn drop(owner) {                                   // one version per owner type
  if owner.object != null {
    release_node(owner.object)                     // known at build time, may inline
  }
}
```

## capnp-031 — Compile the protected call into the caller and share only the error translation

### Generic form
Before:
```text
fn run_guarded(callback) {            // one shared copy, indirect call each time
  try {
    callback.invoke()
    return null
  } catch (problem) {
    return translate(problem)
  }
}
fn step(state) {
  return run_guarded(make_callback(state))
}
```
After:
```text
fn step(state) {                      // the try-block is generated at each use
  try {
    advance(state)                    // inlined directly
    return null
  } catch (problem) {
    return translate(problem)         // shared, out of line
  }
}
```

## capnp-035 — Fold ASCII case four or eight letters at a time with carry-free additions

### Generic form
Before:
```text
fn to_lower4(word) {
  result = 0
  for i in 0..4 {
    c = (word >> (8 * i)) & 0xFF
    if c >= 65 && c <= 90 {   // 'A'..='Z'
      c += 32
    }
    result |= c << (8 * i)
  }
  return result
}
```
After:
```text
fn to_lower4(word) {
  low = word & 0x7F7F7F7F                  // no byte can carry into the next one
  from_a = low + 0x3F3F3F3F                // top bit set when the byte is >= 'A'
  above_z = low + 0x25252525               // top bit set when the byte is > 'Z'
  upper = from_a & ~above_z & ~word & 0x80808080
  return word | (upper >> 2)               // logical shift: 0x80 becomes 0x20
}
```

## capnp-037 — Store each field as its difference from the default so a blank record is all zeros

### Generic form
Before:
```text
fn create(field_count, defaults) {
  record = new_array(field_count)
  for i in 0..field_count {
    record[i] = defaults[i]
  }
  return record
}
fn get(record, i, defaults) {
  return record[i]
}
fn put(record, i, value, defaults) {
  record[i] = value
}
```
After:
```text
fn create(field_count, defaults) {
  return new_zeroed_array(field_count)     // defaults are not touched
}
fn get(record, i, defaults) {              // defaults[i] is a constant at each call site
  return record[i] ^ defaults[i]
}
fn put(record, i, value, defaults) {
  record[i] = value ^ defaults[i]
}
```

## capnp-047 — Allocate a block with spare room and build later wrappers in it

### Generic form
Before:
```text
fn wrap(inner, size, make) {
  memory = allocate(size)               // one heap block per stage
  return make(memory, inner)
}
```
After:
```text
fn wrap(inner, size, make) {            // inner.block has a free part [0, inner.at)
  if inner.at >= size {
    at = inner.at - size                // filled from the end towards the start
    node = make(slice(inner.block, at, size), inner)
    node.block = inner.block            // the outermost node owns the block
    node.at = at
    return node
  }
  block = allocate(max(1024, size))
  node = make(slice(block, block.size - size, size), inner)
  node.block = block                    // inner keeps its own block
  node.at = block.size - size
  return node
}
```

## capnp-052 — Let the releasing thread test each waiter's condition and hand over the lock

### Generic form
Before:
```text
fn wait_until(m, predicate) {          // called with the lock held
  while !predicate() {
    release_sleep_relock(m)            // woken on every change
  }
}
fn release(m) {
  wake_all(m)
  unlock(m)
}
```
After:
```text
fn wait_until(m, predicate) {          // called with the lock held
  if !predicate() {
    w = add_waiter(m, predicate)       // w.ready = false
    release(m)
    sleep_until_ready(w)               // on return this thread owns the lock
    remove(m.waiters, w)
  }
}
fn release(m) {
  w = first_whose_predicate_holds(m.waiters)
  if w == undefined {
    return unlock(m)
  }
  w.ready = true                       // the lock stays held and now belongs to w
}
```

## capnp-053 — Keep a spare object or two per core and take it with one atomic exchange

### Generic form
Before:
```text
fn take(pool) {
  lock(pool)
  item = pool.items.length > 0 ? pool.items.pop() : null
  unlock(pool)
  return item                          // null: the caller makes a new one
}
fn give(pool, item) {
  lock(pool)
  pool.items.push(item)
  unlock(pool)
}
```
After:
```text
fn take(pool) {
  // per_core[c] sits on its own cache line and starts as null
  item = atomic_exchange(pool.per_core, current_core(), null)
  if item == null {
    return shared_take(pool)                // the locked version above
  }
  return item
}
fn give(pool, item) {
  older = atomic_exchange(pool.per_core, current_core(), item)   // newest stays here
  if older != null {
    shared_give(pool, older)
  }
}
```

## capnp-056 — If the awaited work is next in line anyway, run it and carry on without suspending

### Generic form
Before:
```text
fn await_result(task, operation) {
  arm(operation, task.resume_event)      // queues the event if already finished
  suspend(task)                          // back to the scheduler, resumed later
  return operation.result
}
```
After:
```text
fn await_result(task, operation) {
  arm(operation, task.resume_event)
  if queue_front() == task.resume_event {
    remove_front()                       // nothing would run in between
    return operation.result
  }
  suspend(task)
  return operation.result
}
```

## capnp-064 — Relay the raw bytes when both ends speak the same encoding

### Generic form
Before:
```text
fn relay_messages(a, b) {
  loop {
    message = a.receive()            // parse, allocate
    if message == null {
      return
    }
    b.send(message)                  // format again
  }
}
```
After:
```text
fn relay_messages(a, b) {
  if !same_encoding(a, b) {          // for example masking or compression differs
    return relay_by_message(a, b)    // the loop above
  }
  b.flush_pending_output()
  b.raw.write(a.take_buffered_bytes())   // read ahead but not yet parsed
  pump(a.raw, b.raw)
}
```

## capnp-066 — Write long constant fills by listing one static block many times

### Generic form
Before:
```text
fn write_zeros(sink, size) {
  zeros = new_zeroed_array(size)       // memory in proportion to the hole
  sink.write_list([zeros])
}
```
After:
```text
fn write_zeros(sink, size) {           // ZERO_BLOCK: 4096 static zero bytes
  while size > 0 {
    list = []
    while size > 0 && list.length < 16 {
      n = min(size, 4096)
      list.push(ZERO_BLOCK.subarray(0, n))
      size -= n
    }
    sink.write_list(list)              // up to 64 KiB per call
  }
}
```

## capnp-068 — Flush early at a small limit that doubles while the burst lasts

### Generic form
Before:
```text
fn enqueue(c, message) {           // flushes only when idle
  c.queue.push(message)
}
fn on_idle(c) {
  if c.queue.length > 0 {
    flush(c)
  }
}
```
After:
```text
fn enqueue(c, message) {
  c.queue.push(message)
  if c.queue.length >= c.limit {   // c.limit starts at FIRST
    flush(c)
    c.limit = min(2 * c.limit, MAXIMUM)
  }
}
fn on_idle(c) {
  if c.queue.length > 0 {
    flush(c)
  }
  c.limit = FIRST                  // the next burst starts small again
}
```

## capnp-069 — Set the amount in flight from measured bandwidth and round-trip time

### Generic form
Before:
```text
fn window_after_ack(s, sample) {
  return 65536                                 // the same for every path
}
```
After:
```text
fn window_after_ack(s, sample) {               // bytes acknowledged over an interval > 0
  growth = s.starting ? 2 : 1.25               // startup ends when growth stalls
  estimate = sample.bytes / sample.interval * s.min_round_trip
  next = min(estimate * growth, sample.window_at_send * growth)
  if sample.window_was_full {
    next = max(next, sample.window_at_send * 7 / 8)   // shrink slowly
  } else {
    next = max(next, s.window)                 // the sender was idle: proves nothing
  }
  s.window = max(SMALLEST, min(next, LARGEST))
  return s.window
}
fn may_send(s) {                               // so one huge message cannot stall the flow
  return s.in_flight < s.window + s.largest_message
}
```

## capnp-070 — Let the reply state that no clean-up message will be needed

### Generic form
Before:
```text
fn answer(server, id, result) {
  server.table.set(id, result)            // kept until the client says finish
  server.send({kind: "return", id: id, result: result})
}
fn on_return(client, message) {
  client.deliver(message.result)
  client.send({kind: "finish", id: message.id})
}
```
After:
```text
fn answer(server, id, result) {
  keep = holds_references(result)         // only these need later clean-up
  if keep {
    server.table.set(id, result)
  }
  server.send({kind: "return", id: id, result: result, no_finish: !keep})
}
fn on_return(client, message) {
  client.deliver(message.result)
  if !message.no_finish {                 // missing flag from an old peer: still finish
    client.send({kind: "finish", id: message.id})
  }
}
```

## capnp-071 — Carry a small payload inside the opening message instead of opening a stream for it

### Generic form
Before:
```text
fn send_request(c, head, body) {
  stream = c.call({head: head, streamed: true})     // the reply opens a stream
  for piece in body.pieces() {
    stream.write(piece)                             // a message and its reply
  }
  stream.end()                                      // a message and its reply
}
```
After:
```text
fn send_request(c, head, body) {
  if body.size != UNKNOWN && body.size <= 16384 {
    data = read_without_waiting(body)               // null if not all there yet
    if data != null {
      c.call({head: head, streamed: false, body: data})
      return
    }
  }
  send_streamed(c, head, body)                      // the version above
}
```

## capnp-074 — Give the two extreme cases a run count so long uniform stretches bypass the encoder

### Generic form
Before:
```text
fn encode(words, out) {
  for w in words {
    push_tag_and_bytes(out, w)    // tag 0x00 = empty, 0xFF = full
  }
}
```
After:
```text
fn encode(words, out) {           // a different format by design: decoders must match
  i = 0
  while i < words.length {
    tag = push_tag_and_bytes(out, words[i])
    i += 1
    if tag == 0x00 || tag == 0xFF {
      run = count_run(words, i, tag)   // 0..=255 further words: all zero after 0x00,
      out.push(run)                    // fewer than 2 zero bytes each after 0xFF
      if tag == 0xFF {
        copy_raw(out, words, i, run)
      }
      i += run
    }
  }
}
```

## capnp-075 — Pack constant descriptors into one string so the loader has nothing to patch

### Generic form
Before:
```text
fn make_site(file, line, condition) {
  return {file: file, line: line, condition: condition}   // pointers: patched at load
}
fn describe(site) {
  return site.file + ":" + site.line + ": " + site.condition
}
```
After:
```text
fn make_site(file, line, condition) {     // joined by the compiler, not at run time
  return file + "\0" + line + "\0" + condition
}
fn describe(site) {                       // rare path: split now
  parts = site.split("\0")                // no field may contain the separator
  return parts[0] + ":" + parts[1] + ": " + parts[2]
}
```

## capnp-077 — Let the structure detect that its performance assumption is broken and say so once

### Generic form
Before:
```text
fn rebuild(slots, new_size) {
  bigger = new_table(new_size)
  for s in slots {
    place(bigger, s)                 // returns how many slots it had to skip
  }
  return bigger
}
```
After:
```text
fn rebuild(slots, new_size) {
  bigger = new_table(new_size)
  collisions = 0
  for s in slots {
    collisions += place(bigger, s)
  }
  if collisions > 16 + 4 * slots.length && !already_warned {
    already_warned = true            // one report per process is enough
    log_with_stack("poor hash function: " + collisions + " collisions")
  }
  return bigger
}
```
