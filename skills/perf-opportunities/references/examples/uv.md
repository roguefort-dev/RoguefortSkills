# Before/after examples for uv cards (10 cards)

Each `## <card id>` section holds one or more examples. A "Generic form" example is language-neutral pseudocode of the technique; the others are real changes, cut down to the lines that show the technique and distilled from the cited commits, not verbatim. Fetch one card's examples with:
awk '/^## uv-NNN /{p=1;print;next} /^## /{p=0} p' uv.md

## uv-011 — Move an item forward in a search when it keeps causing conflicts

### Generic form
Before:
```text
fn choose_order(names, conflicts) {
  return names                                     // order of discovery, for good
}
```
After:
```text
// conflicts: pairs [affected, culprit] in the order in which they happened
fn choose_order(names, conflicts) {
  let order = names.slice()
  let count = new_map()
  for [affected, culprit] in conflicts {
    let key = affected + "/" + culprit, n = 1
    if count.has(key) { n = count.get(key) + 1 }
    count.set(key, n)
    let from = order.indexOf(affected), to = order.indexOf(culprit)
    if n == LIMIT and from > to {                  // decide the affected one first
      order.splice(from, 1); order.splice(to, 0, affected)
    }
  }
  return order                                     // another order, by design
}
```

## uv-013 — Split a problem only where the parts would really differ

### Generic form
Before:
```text
// each rule: at most one of its two items may stay active
fn split(rules) {
  let branches = [[]]                                 // a branch lists what it has switched off
  for [x, y] in rules {
    let next = []
    for b in branches { next.push(with_item(b, x)); next.push(with_item(b, y)) }
    branches = next
  }
  return branches
}
```
After:
```text
fn split(rules) {
  let branches = [[]]
  for [x, y] in rules {
    let next = []
    for b in branches {
      if b.includes(x) or b.includes(y) { next.push(b) }     // rule holds here already
      else { next.push(with_item(b, x)); next.push(with_item(b, y)) }
    }
    branches = next
  }
  return branches                                     // fewer branches cover the same cases
}
```

## uv-021 — Decide the variant from the first token instead of buffering and trying each

### Generic form
Before:
```text
fn read_field(tokens) {
  let buffer = copy_all(tokens)                  // general copy of the value
  let value = try_text(buffer)
  if value == null { value = try_list(buffer) }  // walks the copy again
  return value                                   // null: neither form
}
```
After:
```text
fn read_field(tokens) {
  let kind = tokens.peek_kind()                  // each form starts differently
  if kind == "text" { return read_text(tokens) }
  if kind == "list" { return read_list(tokens) }
  return null
}
```

## uv-036 — Never ask again about replies marked immutable

### Generic form
Before:
```text
fn load(url, now) {
  let entry = cache.get(url)
  if entry != null and now < entry.fresh_until { return entry.body }
  let reply = http_get(url, entry)          // conditional if there is an old copy
  if reply.not_changed { return entry.body }
  cache.set(url, reply)
  return reply.body
}
```
After:
```text
fn load(url, now) {
  let entry = cache.get(url)
  if entry != null and (entry.immutable or now < entry.fresh_until) { return entry.body }
  let reply = http_get(url, entry)
  if reply.not_changed { return entry.body }
  cache.set(url, reply)
  return reply.body
}
```

## uv-039 — Split a cache index by key and read only the parts that are asked for

### Generic form
Before:
```text
fn open_index(disk) {
  let index = new_map()
  for [key, file] in disk.list_all() {           // grows with the whole cache
    if not index.has(key) { index.set(key, []) }
    index.get(key).push(file)
  }
  return index
}
fn files_for(index, disk, key) {
  if index.has(key) { return index.get(key) }
  return []
}
```
After:
```text
fn open_index(disk) { return new_map() }
fn files_for(index, disk, key) {
  if not index.has(key) {
    index.set(key, disk.list_folder(key))        // [] if the folder does not exist
  }
  return index.get(key)
}
```

## uv-044 — Store equal expressions once and compare them by number

### Generic form
Before:
```text
fn make(table, variable, high, low) {
  return { variable: variable, high: high, low: low }          // a new object each time
}
fn equal(x, y) {                                               // walks both trees
  if x == true or x == false or y == true or y == false { return x == y }
  return x.variable == y.variable and equal(x.high, y.high) and equal(x.low, y.low)
}
fn negate(table, x) {
  if x == true or x == false { return not x }
  return make(table, x.variable, negate(table, x.high), negate(table, x.low))
}
```
After:
```text
// ids: 0 is false, 1 is true; the lowest bit means "negated"
fn make(table, variable, high, low) {
  let flip = high & 1                                  // stored form: high is never negated
  let key = node_key(variable, high ^ flip, low ^ flip)
  if not table.ids.has(key) {                          // copy the key only when inserting
    table.ids.set(key, 2 * (table.ids.size + 1))
  }
  return table.ids.get(key) ^ flip
}
fn equal(x, y) { return x == y }
fn negate(table, x) { return x ^ 1 }
```

## uv-092 — Move decoding off the event loop only when the input is large

### Generic form
Before:
```text
fn handle(body, load) {
  load.blocked += length(body)           // the loop stands still for this long
  return decode(body)
}
```
After:
```text
// load: jobs and bytes that the workers hold at the moment; they lower it when done
fn handle(body, load) {
  let size = length(body)
  if size >= LARGE and load.jobs < MOST_JOBS and load.bytes + size <= MOST_BYTES {
    load.jobs += 1; load.bytes += size
    return worker_decode(body)           // the loop goes on with other requests
  }
  load.blocked += size                   // small, or workers busy: do it here
  return decode(body)
}
```

## uv-093 — Put the small changing part at the end of a cache file and rewrite only that

### Generic form
Before:
```text
fn refresh(file, entry, new_record) {
  // the body did not change, but it is written again with every new record
  file.write_at(0, entry.body.concat(new_record))
  file.set_size(length(entry.body) + length(new_record))
}
```
After:
```text
fn refresh(file, entry, new_record) {
  // layout: body, then record; the reader checks a checksum over the record
  let place = length(entry.body)
  file.write_at(place, new_record)
  file.set_size(place + length(new_record))      // the record may shrink
}
```

## uv-095 — Leave tiny items out of deduplication

### Generic form
Before:
```text
fn place_all(files, shared) {
  let links = 0
  for f in files {
    if not shared.has(f.hash) { shared.set(f.hash, f) }
    links += 1                                     // a link even for an empty file
  }
  return links
}
```
After:
```text
fn place_all(files, shared) {
  let links = 0
  for f in files {
    if f.size < SMALLEST { continue }              // keeps its own small copy
    if not shared.has(f.hash) { shared.set(f.hash, f) }
    links += 1
  }
  return links                                     // fewer links, by design
}
```

## uv-111 — Clone a whole folder with one call instead of handling each file

### Generic form
Before:
```text
fn place(source, target) {
  make_folder(target)
  for name in list(source) {
    let from = join(source, name), to = join(target, name)
    if is_folder(from) { place(from, to) } else { copy_file(from, to) }    // each file
  }
}
```
After:
```text
fn place(source, target) {
  if clone_tree(source, target) { return }      // false if the target exists already
  make_folder(target)                           // no effect if it exists
  for name in list(source) {                    // merge: only the shared levels are walked
    let from = join(source, name), to = join(target, name)
    if is_folder(from) { place(from, to) } else { copy_file(from, to) }
  }
}
```
