# Before/after examples for datafusion cards (38 cards)

Each `## <card id>` section holds one or more examples. A "Generic form" example is language-neutral pseudocode of the technique; the others are real changes, cut down to the lines that show the technique and distilled from the cited commits, not verbatim. Fetch one card's examples with:
awk '/^## datafusion-NNN /{p=1;print;next} /^## /{p=0} p' datafusion.md

## datafusion-004 — Replace a bitmap by one number if the marked rows are always a suffix

### Generic form
Before:
```text
fn mark(visited, k) { // sorted side: row k and all after it match
  for i in k..visited.length { visited[i] = true } // under a lock
}
fn unmatched(rows, visited) {
  let out = []
  for i in 0..rows.length { if !visited[i] { out.push(rows[i]) } }
  return out
}
```
After:
```text
fn mark(shared, k) { // shared.lowest starts at rows.length
  shared.lowest = min(shared.lowest, k) // one atomic minimum
}
fn unmatched(rows, shared) {
  return rows.slice(0, shared.lowest) // the marks always form a suffix
}
```

## datafusion-005 — Compare each row with the extreme of the sorted side before you sort or search

### Generic form
Before:
```text
fn less_join(left, right) { // left ascending; pairs with left > right
  let out = []
  for r in sort_ascending(right) {
    let k = 0
    while k < left.length && left[k] <= r { k += 1 } // linear walk
    for i in k..left.length { out.push([left[i], r]) }
  }
  return out
}
```
After:
```text
fn less_join(left, right) {
  if left.length == 0 { return [] }
  let largest = left[left.length - 1], out = []
  let alive = right.filter(r => r < largest) // one comparison per row
  for r in sort_ascending(alive) { // the others cost no sort and no search
    let k = first_true(left.length, i => left[i] > r) // binary search
    for i in k..left.length { out.push([left[i], r]) }
  }
  return out
}
```

## datafusion-020 — Rewrite a distinct count per group as two ordinary groupings

### Generic form
Before:
```text
fn distinct_per_group(parts) { // parts: [group, value] rows per worker
  let sets = new Map()
  for part in parts { // sets of values travel to one place
    for row in part {
      if !sets.has(row[0]) { sets.set(row[0], new Set()) }
      sets.get(row[0]).add(row[1])
    }
  }
  return counts_of([...sets].map(entry => [entry[0], entry[1].size]))
}
```
After:
```text
fn distinct_per_group(parts, workers) {
  let owned = array(workers, null).map(() => new Set())
  for part in parts { // step 1: plain grouping by (group, value)
    for key in unique(part.map(pack)) { owned[hash(key) % workers].add(key) }
  }
  let counts = new Map() // step 2: each pair now exists once, count rows
  for set in owned {
    for key in set { counts.set(group(key), (counts.get(group(key)) ?? 0) + 1) }
  }
  return counts_of([...counts])
}
```

## datafusion-021 — Keep only k groups when a query wants the k best by a maximum

### Generic form
Before:
```text
fn largest_groups(rows, k) { // max(value) per key, best k, order by it
  let best = new Map()
  for row in rows { // the table grows with the number of keys
    best.set(row.key, max(best.get(row.key) ?? LOWEST, row.value))
  }
  return [...best].sort((x, y) => y[1] - x[1]).slice(0, k)
}
```
After:
```text
fn largest_groups(rows, k) { // k >= 1; works for max because it only rises
  let kept = new Map(), floor_value = LOWEST // never more than k keys
  for row in rows {
    if kept.size == k && row.value <= floor_value { continue } // no lookup
    if row.value <= (kept.get(row.key) ?? LOWEST) { continue }
    if !kept.has(row.key) && kept.size == k { kept.delete(key_of_smallest(kept)) }
    kept.set(row.key, row.value)
    floor_value = smallest(kept) // both from a heap over the kept keys
  }
  return [...kept].sort((x, y) => y[1] - x[1])
}
```

## datafusion-022 — Merge partial results with a branch number per row and a cursor per branch

### Generic form
Before:
```text
fn merge(branch_of, partial, n) { // partial[b]: results of its rows only
  let out = array(n, null)
  for b in 0..partial.length {
    let wide = array(n, null), k = 0 // spread out to all rows first
    for i in 0..n { if branch_of[i] == b { wide[i] = partial[b][k]; k += 1 } }
    out = out.map((v, i) => branch_of[i] == b ? wide[i] : v)
  }
  return out
}
```
After:
```text
fn merge(branch_of, partial, n) { // branch_of[i] is NONE if no branch fits
  let next = array(partial.length, 0), out = []
  for i in 0..n { // each value moves once
    let b = branch_of[i]
    if b == NONE { out.push(null); continue }
    out.push(partial[b][next[b]])
    next[b] += 1
  }
  return out
}
```

## datafusion-026 — Evaluate groups that end inside a batch directly and keep state only for the open one

### Generic form
Before:
```text
fn window_max(batches) { // batch: array of [key, value], sorted by key
  let states = new Map(), out = []
  for batch in batches {
    for row in batch { // a state object even for groups of one row
      if !states.has(row[0]) { states.set(row[0], { best: LOWEST }) }
      let state = states.get(row[0])
      state.best = max(state.best, row[1]); out.push(state.best)
    }
  }
  return out
}
```
After:
```text
fn window_max(batches) {
  let open = { key: null, best: LOWEST }, out = []
  for batch in batches {
    let i = 0
    while i < batch.length {
      let key = batch[i][0], best = key == open.key ? open.best : LOWEST
      while i < batch.length && batch[i][0] == key {
        best = max(best, batch[i][1]); out.push(best); i += 1
      }
      if i == batch.length { open = { key: key, best: best } }
    } // only the last group of a batch can continue, all others leave no state
  }
  return out
}
```

## datafusion-027 — Find the n-th earlier value with a small queue in one pass

### Generic form
Before:
```text
fn lag_ignoring_nulls(values, offset) { // offset >= 1
  let filled = [] // positions of all values that are not null
  for i in 0..values.length { if values[i] != null { filled.push(i) } }
  return values.map((v, i) => {
    let before = lower_bound(filled, i) // binary search per row
    return before >= offset ? values[filled[before - offset]] : null
  })
}
```
After:
```text
fn lag_ignoring_nulls(values, offset) {
  let recent = [], head = 0, picks = [] // the last offset filled positions
  for i in 0..values.length {
    let full = recent.length - head == offset
    picks.push(full ? recent[head] : null)
    if values[i] != null {
      recent.push(i)
      if full { head += 1 } // a ring buffer in real code
    }
  }
  return picks.map(p => p == null ? null : values[p]) // one gather
}
```

## datafusion-028 — Test a long value list against block ranges with one binary search

### Generic form
Before:
```text
fn may_contain_any(block, wanted) { // block: { min, max } of a column
  for v in wanted { // one comparison pair per wanted value
    if block.min <= v && v <= block.max { return true }
  }
  return false
}
```
After:
```text
fn prepare(wanted) { // once per query, no nulls
  return sort(unique(wanted))
}
fn may_contain_any(block, sorted) {
  let at = first_not_less(sorted, block.min) // binary search
  return at < sorted.length && sorted[at] <= block.max
}
```

## datafusion-039 — Cut the batch to the part that can survive before you convert and append it

### Generic form
Before:
```text
fn keep_last(kept, batch, n) { // the last n values seen so far
  for v in batch { kept.push(convert(v)) } // converts rows that are dropped
  if kept.length > n { kept.splice(0, kept.length - n) }
}
```
After:
```text
fn keep_last(kept, batch, n) {
  let skip = max(0, batch.length - n) // these can never be in the result
  let fresh = batch.length - skip
  let drop = max(0, kept.length + fresh - n)
  if drop > 0 { kept.splice(0, drop) }
  for i in skip..batch.length { kept.push(convert(batch[i])) }
}
```

## datafusion-040 — Apply a selection only to the columns that the next expression reads

### Generic form
Before:
```text
fn evaluate_where(columns, mask, expression) {
  let filtered = columns.map(column => filter(column, mask)) // copies all
  return expression.run(filtered)
}
```
After:
```text
fn evaluate_where(columns, mask, expression) {
  let filtered = columns.map((column, c) => {
    // a placeholder keeps the column numbers valid
    return expression.reads.includes(c) ? filter(column, mask) : null
  })
  return expression.run(filtered)
}
```

## datafusion-044 — Walk the text only as far as the wanted character

### Generic form
Before:
```text
fn from_character(bytes, start) { // start counts from 0
  let characters = decode(bytes) // decodes and allocates for the whole text
  if start >= characters.length { return [] }
  return encode(characters.slice(start).join(""))
}
```
After:
```text
fn from_character(bytes, start) {
  let seen = 0
  for at in 0..bytes.length {
    if is_start(bytes[at]) {
      if seen == start { return bytes.slice(at) } // the rest is not read
      seen += 1
    }
  }
  return []
}
```

## datafusion-045 — Compute a window once if its frame is the same for every row

### Generic form
Before:
```text
fn running_total(values, frame) {
  return values.map((v, i) => {
    let range = frame(i, values.length)
    return sum(values.slice(range[0], range[1]))
  })
}
```
After:
```text
fn running_total(values, frame, both_ends_unbounded) { // known in the plan
  if both_ends_unbounded {
    let total = sum(values) // the frame is the partition for each row
    return array(values.length, total)
  }
  return values.map((v, i) => {
    let range = frame(i, values.length)
    return sum(values.slice(range[0], range[1]))
  })
}
```

## datafusion-049 — Create error text inside the failure branch

### Generic form
Before:
```text
fn field(schema, name) {
  let message = "no field " + name + ", valid: " + schema.names.join(", ")
  let at = schema.names.indexOf(name)
  if at < 0 { fail(message) } // the text was built for every call
  return at
}
```
After:
```text
fn field(schema, name) {
  let at = schema.names.indexOf(name)
  if at < 0 { fail("no field " + name + ", valid: " + list_names(schema)) }
  return at
}
fn find_field(schema, name) { // for callers that expect a missing field
  return schema.names.indexOf(name) // -1 and no error object at all
}
```

## datafusion-053 — Change a reservation by the difference and not by release and acquire

### Generic form
Before:
```text
fn next_chunk(pool, held, size) { // returns the new reservation or -1
  pool_release(pool, held) // shared state, twice for each chunk
  if !pool_acquire(pool, size) { return -1 }
  return size
}
```
After:
```text
fn next_chunk(pool, held, size) {
  if size == held { return held } // the usual case: no shared access
  if size < held { pool_release(pool, held - size); return size }
  if !pool_acquire(pool, size - held) { return -1 } // held stays reserved
  return size
}
```

## datafusion-059 — Expand a constant into an array once and pass views of it

### Generic form
Before:
```text
fn sum_constant(batches, constant, total) {
  for batch in batches {
    let column = array(batch.length, constant) // filled again every time
    total = add_column(total, column)
  }
  return total
}
```
After:
```text
fn sum_constant(batches, constant, total) {
  let filled = []
  for batch in batches {
    if filled.length < batch.length { filled = array(batch.length, constant) }
    total = add_column(total, view(filled, 0, batch.length)) // no copy
  }
  return total
}
```

## datafusion-068 — Turn a chain of constant comparisons into one table lookup

### Generic form
Before:
```text
fn case_value(values, when, then, otherwise) { // when: distinct constants
  let out = array(values.length, null), done = array(values.length, false)
  for b in 0..when.length { // one pass over the rows per branch
    let mask = values.map((v, i) => !done[i] && v == when[b])
    for i in 0..values.length { if mask[i] { out[i] = then[b]; done[i] = true } }
  }
  for i in 0..values.length { if !done[i] { out[i] = otherwise } }
  return out
}
```
After:
```text
fn make_lookup(when) { // once per query
  let branch = new Map()
  for b in 0..when.length { branch.set(when[b], b) }
  return branch
}
fn case_value(values, branch, then, otherwise) {
  let results = then.concat([otherwise]) // the last entry is the default
  let picks = values.map(v => branch.get(v) ?? then.length)
  return picks.map(p => results[p]) // one gather
}
```

## datafusion-081 — Replace a hash lookup by comparisons with all candidates when there are few

### Generic form
Before:
```text
fn branch_of(values, table, count) { // table: literal -> index
  return values.map(v => table.get(v) ?? count) // hash and probe per value
}
```
After:
```text
fn branch_of(values, literals) { // distinct, for example at most 32
  let count = literals.length, out = array(values.length, count)
  for from in blocks(values.length, CHUNK) {
    let to = min(from + CHUNK, values.length)
    for k in 0..count { // the literal is constant in the inner loop
      for i in from..to { out[i] = values[i] == literals[k] ? k : out[i] }
    }
  }
  return out // the inner loop has no branch: compare and select
}
```

## datafusion-085 — Compute the edit distance a column at a time in machine words

### Generic form
Before:
```text
fn distance(p, t) { // edit distance of two byte strings
  let row = p.map((c, i) => i + 1)
  for j in 0..t.length {
    let diagonal = j, left = j + 1
    for i in 0..p.length { // one cell at a time
      let cost = min(diagonal + (p[i] == t[j] ? 0 : 1), min(row[i], left) + 1)
      diagonal = row[i]; row[i] = cost; left = cost
    }
  }
  return p.length == 0 ? t.length : row[p.length - 1]
}
```
After:
```text
fn distance(p, t) { // p.length <= 32, the bits of one machine word
  if p.length == 0 { return t.length }
  let where = array(256, 0), up = -1, down = 0, score = p.length
  for i in 0..p.length { where[p[i]] |= 1 << i } // positions of each byte
  for byte in t { // one whole column per step
    let match = where[byte]
    let same = (((match & up) + up) ^ up) | match | down // wraps at 32 bits
    let plus = down | ~(same | up), minus = up & same
    score += (plus >>> (p.length - 1)) & 1
    score -= (minus >>> (p.length - 1)) & 1
    plus = (plus << 1) | 1; minus = minus << 1
    up = minus | ~(same | plus); down = plus & same
  }
  return score
}
```

## datafusion-088 — Evaluate a cross product row by batch and keep only what passes

### Generic form
Before:
```text
fn join(left, right, test) {
  let pairs = []
  for l in left { for r in right { pairs.push([l, r]) } } // left x right rows
  return pairs.filter(pair => test(pair[0], pair[1]))
}
```
After:
```text
fn join(left, right, test) {
  let out = []
  for l in left { // the scratch never exceeds one batch of right rows
    let mask = right.map(r => test(l, r)) // l stays a constant
    for i in 0..right.length { if mask[i] { out.push([l, right[i]]) } }
  }
  return out
}
```

## datafusion-090 — Describe pending output as runs and copy each value once

### Generic form
Before:
```text
fn emit(matches, left, right, out_left, out_right) {
  for m in matches { // m.start, m.len in left, m.row in right
    let l = slice(left, m.start, m.len)
    let r = gather(right, array(m.len, m.row)) // first copy
    append(out_left, l); append(out_right, r) // second copy
  }
}
```
After:
```text
fn emit(matches, left, right, out_left, out_right) {
  let total = 0
  for m in matches { total += m.len }
  reserve(out_left, total); reserve(out_right, total)
  for m in matches { append_range(out_left, left, m.start, m.len) }
  for m in matches { append_repeated(out_right, right[m.row], m.len) }
}
```

## datafusion-091 — Let the merge produce positions and gather the columns afterwards

### Generic form
Before:
```text
fn merge_rows(batches, next_position, columns) {
  let out = array(columns, null).map(() => [])
  loop {
    let at = next_position() // [batch, row] of the next smallest key
    if at == null { return out }
    for c in 0..columns { out[c].push(batches[at[0]][c][at[1]]) }
  }
}
```
After:
```text
fn merge_rows(batches, next_position, columns) {
  let positions = [], out = []
  loop {
    let at = next_position()
    if at == null { break }
    positions.push(at)
  }
  for c in 0..columns { // one typed loop per column
    let sources = batches.map(batch => batch[c]), values = []
    for at in positions { values.push(sources[at[0]][at[1]]) }
    out.push(values)
  }
  return out
}
```

## datafusion-093 — Compact the dictionary when a slice refers to only a few of its values

### Generic form
Before:
```text
fn slice_rows(column, from, count) { // column: { codes, values }
  return { codes: column.codes.slice(from, from + count),
           values: column.values } // each slice drags along all values
}
```
After:
```text
fn slice_rows(column, from, count) {
  let codes = column.codes.slice(from, from + count)
  if column.values.length <= count { return { codes: codes, values: column.values } }
  let renamed = new Map(), values = []
  for i in 0..codes.length {
    if !renamed.has(codes[i]) {
      renamed.set(codes[i], values.length)
      values.push(column.values[codes[i]])
    }
    codes[i] = renamed.get(codes[i])
  }
  return { codes: codes, values: values }
}
```

## datafusion-096 — Reorder all rows with one gather and give each target a slice

### Generic form
Before:
```text
fn split(columns, targets) { // targets[p]: row numbers for output p
  return targets.map(rows => {
    return columns.map(column => gather(column, rows)) // targets x columns
  })
}
```
After:
```text
fn split(columns, targets) {
  let order = [], starts = []
  for rows in targets {
    starts.push(order.length)
    for r in rows { order.push(r) }
  }
  let sorted = columns.map(column => gather(column, order)) // one per column
  return targets.map((rows, p) => {
    return sorted.map(column => slice(column, starts[p], rows.length)) // views
  })
}
```

## datafusion-098 — Return a view when the selected row numbers form an unbroken run

### Generic form
Before:
```text
fn take_rows(columns, idx) {
  let out = []
  for column in columns { out.push(gather(column, idx)) } // copies each value
  return out
}
```
After:
```text
fn is_run(idx) { // idx[k] == idx[0] + k for all k
  let n = idx.length
  if n == 0 || idx[n - 1] - idx[0] != n - 1 { return false } // cheap refusal
  let good = true
  for k in 0..n { good = good && idx[k] == idx[0] + k } // no early exit needed
  return good
}
fn take_rows(columns, idx) {
  let run = is_run(idx) && idx.length * 2 >= columns[0].length
  let out = []
  for column in columns {
    out.push(run ? slice(column, idx[0], idx.length) : gather(column, idx))
  }
  return out
}
```

## datafusion-101 — When a vector is split, copy the shorter part and hand over the buffer with the longer one

### Generic form
Before:
```text
fn take_front(list, n) { // returns the first n, list keeps the rest
  let front = list.items.slice(0, n) // copies n values, often nearly all
  list.items.splice(0, n) // and then moves the rest to the front
  return front
}
```
After:
```text
fn take_front(list, n) {
  let items = list.items, rest = items.length - n
  if n <= rest {
    let front = items.slice(0, n)
    items.splice(0, n)
    return front
  }
  list.items = items.slice(n) // only the short tail gets a new buffer
  items.length = n // the big buffer goes to the caller
  return shrink(items) // or its spare capacity stays charged
}
```

## datafusion-102 — Keep one set of (group, value) pairs in place of a set per group

### Generic form
Before:
```text
fn add(state, group_of, values) { // state.sets: one hash set per group
  for i in 0..values.length {
    if !state.sets.has(group_of[i]) { state.sets.set(group_of[i], new Set()) }
    state.sets.get(group_of[i]).add(values[i])
  }
}
fn count(state, group) { return state.sets.get(group)?.size ?? 0 }
```
After:
```text
fn add(state, group_of, values) { // state: one set, one counter array
  for i in 0..values.length {
    let before = state.pairs.size
    state.pairs.add(pair_key(group_of[i], values[i])) // both parts, exact
    if state.pairs.size != before {
      state.counts[group_of[i]] = (state.counts[group_of[i]] ?? 0) + 1
    }
  }
}
fn count(state, group) { return state.counts[group] ?? 0 }
```

## datafusion-106 — Rewrite a tree in place when you own it

### Generic form
Before:
```text
fn rewrite(node, rule) {
  let kids = node.kids.map(kid => rewrite(kid, rule))
  return rule(new_node(node.op, kids)) // a new node even without a change
}
```
After:
```text
fn rewrite(node, rule) { // the caller hands the tree over
  for i in 0..node.kids.length {
    node.kids[i] = rewrite(node.kids[i], rule) // same slot, same box
  }
  return rule(node) // returns node itself if nothing changes
}
// a node with several owners has to be copied before it is changed
```

## datafusion-109 — Protect the table with a read lock and update its counters atomically

### Generic form
Before:
```text
fn grow(pool, id, bytes) { // called by every worker, all the time
  lock(pool.mutex) // workers with different counters wait for each other
  let consumer = pool.consumers.get(id)
  let now = add(consumer.reserved, bytes) + bytes
  if now > load(consumer.peak) { store(consumer.peak, now) }
  unlock(pool.mutex)
}
```
After:
```text
fn grow(pool, id, bytes) {
  read_lock(pool.table) // shared: the table itself does not change
  let consumer = pool.consumers.get(id)
  let now = add(consumer.reserved, bytes) + bytes // atomic, old value returned
  add_max(consumer.peak, now) // atomic maximum of the value from this add
  read_unlock(pool.table)
}
// adding or removing a consumer and printing a report take the write lock
```

## datafusion-111 — Read blocks in the order of their statistics, best first

### Generic form
Before:
```text
fn smallest(blocks, count) { // in file order
  let kept = []
  for block in blocks {
    if kept.length == count && block.min >= kept[count - 1] { continue }
    kept = sort(kept.concat(decode(block))).slice(0, count)
  }
  return kept
}
```
After:
```text
fn smallest(blocks, count) {
  let order = blocks.slice().sort((x, y) => x.min - y.min)
  let kept = []
  for block in order { // the limit is tight after the first few blocks
    if kept.length == count && block.min >= kept[count - 1] { break }
    kept = sort(kept.concat(decode(block))).slice(0, count)
  }
  return kept
}
```

## datafusion-112 — Take rows with equal keys from the inputs in turn

### Generic form
Before:
```text
fn choose(a, b) { // heads of two inputs, a has the lower number
  return b.key < a.key ? b : a // equal keys: always drains input a first
}
```
After:
```text
fn choose(a, b) { // each input: key, wins, and the run in which it won
  if a.key != b.key {
    current.run += 1 // makes all counters stale without touching them
    return b.key < a.key ? b : a
  }
  let wins_a = a.run == current.run ? a.wins : 0
  let wins_b = b.run == current.run ? b.wins : 0
  let winner = wins_b < wins_a ? b : a // the one that was used less
  winner.wins = (winner == a ? wins_a : wins_b) + 1
  winner.run = current.run
  return winner
}
```

## datafusion-116 — Drop files that cannot match before you divide the work

### Generic form
Before:
```text
fn plan(files, workers, may_match) {
  let share = ceil(files.length / workers), out = []
  for w in 0..workers { // neighbours often hold neighbouring values
    out.push(files.slice(w * share, (w + 1) * share).filter(may_match))
  }
  return out // the few files that remain can all sit in one share
}
```
After:
```text
fn plan(files, workers, may_match) {
  let left = files.filter(may_match) // from statistics that are in memory
  let share = max(1, ceil(left.length / workers)), out = []
  for w in 0..workers { out.push(left.slice(w * share, (w + 1) * share)) }
  return out
}
```

## datafusion-117 — Start each round-robin sender at another target

### Generic form
Before:
```text
fn first_target(input, inputs, targets) {
  return 0 // every input sends its first batch to target 0
}
fn next_target(target, targets) { return (target + 1) % targets }
```
After:
```text
fn first_target(input, inputs, targets) { // 0 <= input < inputs
  return floor(input * targets / inputs) // spread over all targets
}
fn next_target(target, targets) { return (target + 1) % targets }
```

## datafusion-120 — Merge only as many files early as the last pass needs

### Generic form
Before:
```text
fn merge_all(runs, fan_in) { // sizes of sorted files on disk, fan_in >= 2
  let written = 0
  while runs.length > fan_in {
    let part = runs.splice(0, fan_in) // always as many as possible
    let size = sum(part)
    written += size; runs.push(size)
  }
  return written // the final merge goes to the consumer, not to disk
}
```
After:
```text
fn merge_all(runs, fan_in) {
  let written = 0, take = 1 + (runs.length - 1) % (fan_in - 1)
  if take == 1 { take = fan_in } // one merge of m files removes m - 1
  while runs.length > fan_in {
    runs.sort((x, y) => x - y) // smallest first
    let size = sum(runs.splice(0, take))
    written += size; runs.push(size)
    take = fan_in // only the first merge is small, so the last one is full
  }
  return written
}
```

## datafusion-121 — Store the largest batch size of each spill file and derive the merge width from it

### Generic form
Before:
```text
fn pick_files(files, budget) {
  return files.slice(0, FAN_IN) // may need more memory than there is
}
```
After:
```text
fn pick_files(files, budget) { // each file knows its largest batch
  let used = 0, picked = 0
  for file in files {
    let need = 2 * file.largest_batch // one batch in use, one read ahead
    if used + need > budget { break }
    used += need; picked += 1
  }
  if picked < 2 { return null } // cannot merge: split batches or give up
  return files.slice(0, picked)
}
```

## datafusion-125 — Turn a short string into one wide integer that sorts in the same order

### Generic form
Before:
```text
fn compare_strings(a, b) { // byte strings of at most 12 bytes
  let n = min(a.length, b.length)
  for i in 0..n { // or a call to a memory comparison
    if a[i] != b[i] { return a[i] < b[i] ? -1 : 1 }
  }
  return sign(a.length - b.length)
}
```
After:
```text
fn sort_key(s) { // 12 bytes of text and the length make 128 bits
  let key = ZERO
  for i in 0..12 { // on real machines: one load and one byte swap
    key = (key << BYTE) | wide(i < s.length ? s[i] : 0)
  }
  return (key << WORD) | wide(s.length) // the length breaks ties of padding
}
fn compare_strings(a, b) {
  let x = sort_key(a), y = sort_key(b)
  return x < y ? -1 : (x > y ? 1 : 0)
}
```

## datafusion-127 — Cut a part out of a packed short string with a shift and a mask

### Generic form
Before:
```text
fn sub_view(words, start, length) { // 12 inline bytes in three words
  let bytes = to_bytes(words), out = array(12, 0)
  for i in 0..length { out[i] = bytes[start + i] } // jump on the length
  return to_words(out)
}
```
After:
```text
fn sub_view(words, start, length) { // start + length <= 12
  let value = join_words(words) // one 96-bit number, first byte lowest
  let moved = value >> bits(8 * start)
  let mask = (ONE << bits(8 * length)) - ONE // keeps length bytes
  return split_words(moved & mask) // the rest is zero, as views require
}
```

## datafusion-129 — Store lengths and not offsets when the data will be compressed

### Generic form
Before:
```text
fn write_text_column(column, file) { // offsets: rows + 1 numbers
  file.push(compress(column.offsets)) // rising values hardly repeat
  file.push(compress(column.bytes))
}
fn read_text_column(file) {
  return { offsets: expand(file[0]), bytes: expand(file[1]) }
}
```
After:
```text
fn write_text_column(column, file) {
  let lengths = []
  for r in 1..column.offsets.length {
    lengths.push(column.offsets[r] - column.offsets[r - 1])
  }
  file.push(compress(lengths)) // small, similar numbers
  file.push(compress(column.bytes)) // offsets start at 0
}
fn read_text_column(file) {
  let offsets = [0], end = 0
  for length in expand(file[0]) { end += length; offsets.push(end) }
  return { offsets: offsets, bytes: expand(file[1]) }
}
```

## datafusion-130 — Count shared buffers once, and keep the set of known ones inline while it is small

### Generic form
Before:
```text
fn memory_of(batches) {
  let total = 0
  for batch in batches {
    for column in batch { total += column.buffer.capacity } // slices repeat it
  }
  return total
}
```
After:
```text
fn memory_of(batches) { // seen: 16 slots inline, then a hash set
  let total = 0, few = [], many = null
  for batch in batches {
    for column in batch {
      let id = column.buffer.id
      if many != null ? many.has(id) : few.includes(id) { continue }
      total += column.buffer.capacity
      if many != null { many.add(id); continue }
      if few.length == 16 { many = new Set(few); many.add(id); continue }
      few.push(id) // most batches never allocate the set
    }
  }
  return total
}
```
