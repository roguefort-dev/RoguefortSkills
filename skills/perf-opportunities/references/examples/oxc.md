# Before/after examples for oxc cards (18 cards)

Each `## <card id>` section holds one or more examples. A "Generic form" example is language-neutral pseudocode of the technique; the others are real changes, cut down to the lines that show the technique and distilled from the cited commits, not verbatim. Fetch one card's examples with:
awk '/^## oxc-NNN /{p=1;print;next} /^## /{p=0} p' oxc.md

## oxc-013 — Label strongly connected groups before searching for cycles

### Generic form
Before:
```text
fn find_cycles(files) {
  let out = []
  for f in files {
    let path = search_path_back(f, null)          // walks everything that f can reach
    if path != null { out.push(path) }
  }
  return out
}
```
After:
```text
// GROUP[f]: number of the strongly connected component of f, one linear pass for all files
fn find_cycles(files) {
  let out = []
  for f in files {
    if SIZE[GROUP[f]] > 1 {                       // otherwise no path can lead back
      out.push(search_path_back(f, GROUP[f]))     // and the search never leaves the group
    }
  }
  return out
}
```

## oxc-016 — Compute the column only for the last line of a chunk

### Generic form
Before:
```text
fn advance(pos, chunk) {
  for c in chunk {
    if c == "\n" {
      pos.line += 1
      pos.column = 0
    } else { pos.column += utf16_units(c) }   // work for lines whose column nobody asks for
  }
}
```
After:
```text
fn advance(pos, chunk) {
  let from = 0
  let nl = find(chunk, "\n", 0)
  while nl >= 0 {
    pos.line += 1
    pos.column = 0
    from = nl + 1
    nl = find(chunk, "\n", from)
  }
  pos.column += count_utf16_units(chunk, from)  // the tail after the last break only
}
```

## oxc-018 — Record problems as small codes and write the message at the end

### Generic form
Before:
```text
fn check(p, start, end) {
  p.errors.push({                             // text, labels and help built on the spot
    message: "Unexpected " + slice(p.text, start, end),
    range: [start, end]
  })
}
fn finish(p) { return p.errors }
```
After:
```text
fn check(p, start, end) {
  p.errors.push([UNEXPECTED, start, end])     // three small numbers
}
fn finish(p) {                                // runs once, and only for errors that survived
  let out = []
  for [code, start, end] in p.errors {
    out.push({ message: PREFIX[code] + slice(p.text, start, end), range: [start, end] })
  }
  return out
}
```

## oxc-027 — Decode the text once and cut the small strings out of it

### Generic form
Before:
```text
// source is UTF-8; every name in it is decoded by its own call
fn text_at(source, start, end) {
  return decode_utf8(source, start, end)
}
```
After:
```text
// one_byte_text holds each byte of source as one character, made once per file;
// before first_other and from after_other on, all bytes are ASCII
fn text_at(source, start, end) {
  if start >= after_other or end <= first_other {
    return cut(one_byte_text, start, end)            // shares the memory of the large text
  }
  for i in start..end {
    if source[i] >= 128 { return decode_utf8(source, start, end) }
  }
  return cut(one_byte_text, start, end)
}
```

## oxc-035 — Look up the binding strength in a table that covers every token

### Generic form
Before:
```text
fn binds_tighter(kind, minimum) {       // asked after every operand
  if kind == PLUS or kind == MINUS { return 10 > minimum }
  if kind == TIMES or kind == DIVIDE { return 11 > minimum }
  if kind == LESS { return 9 > minimum }
  return false                          // the most frequent answer comes last
}
```
After:
```text
// STRENGTH has an entry for all 256 kinds; 0 means "not a binary operator"
fn binds_tighter(kind, minimum) {       // minimum is at least 0
  return STRENGTH[kind] > minimum
}
```

## oxc-045 — Switch to a simpler loop as soon as a question is answered

### Generic form
Before:
```text
// at is behind the opening of the comment; the result says where it ends and if it has a line break
fn comment_end(text, at) {
  let has_break = false
  loop {
    at = find_star_or_break(text, at)          // stops at every line of a long comment
    if at < 0 { return null }
    if text[at] == "\n" { has_break = true }
    else if starts_with(text, "*/", at) { return [at + 2, has_break] }
    at += 1
  }
}
```
After:
```text
fn comment_end(text, at) {
  loop {
    at = find_star_or_break(text, at)
    if at < 0 { return null }
    if text[at] == "\n" { break }              // the answer cannot change any more
    if starts_with(text, "*/", at) { return [at + 2, false] }
    at += 1
  }
  let end = find(text, "*/", at)               // one fast search over all further lines
  if end < 0 { return null }
  return [end + 2, true]
}
```

## oxc-049 — Remember the next special position and take the short way before it

### Generic form
Before:
```text
fn print_node(p, node) {
  let before = comments_ending_before(p, node.start)     // three searches for every node
  let inside = comments_inside(p, node)
  let after = comments_right_after(p, node.end)
  print_with_comments(p, node, before, inside, after)
}
```
After:
```text
// p.next: start of the first comment not yet printed, a very large number if there is none
fn print_node(p, node) {
  if p.next > node.reach {             // reach: as far as a comment could belong to this node
    print_plain(p, node)
    return
  }
  print_node_slowly(p, node)           // the general way
}
```

## oxc-058 — Align the block so that half an address is already the offset

### Generic form
Before:
```text
fn child_offset(words, base, at) {      // stored addresses have 64 bits, words have 32
  let low = big(words[at])
  let high = big(words[at + 1])
  return number(((high << big(32)) | low) - base)
}
```
After:
```text
// base is a multiple of 2^32, so the low word of each address inside the block is the offset;
// offset 0 is never handed out and stands for "no child"
fn child_offset(words, base, at) {
  return words[at]
}
```

## oxc-060 — Read hexadecimal, octal and binary numbers with shifts

### Generic form
Before:
```text
fn parse_hex(digits) {               // digits "0".."9", "a".."f", "A".."F" as bytes, and "_" between
  let clean = remove(digits, 95)     // a copy without the separators
  let value = 0.0
  for c in clean {
    value = value * 16.0 + digit_value(c)
  }
  return value
}
```
After:
```text
fn parse_hex(digits) {
  if length(digits) > 7 { return parse_long(digits) }   // 7 digits fit in 31 bits
  let value = 0
  for c in digits {
    if c != 95 {
      // "0" is 48, "A" is 65, "a" is 97: the low 4 bits plus 9 for letters
      value = (value << 4) | ((c & 15) + (9 * (c >> 6)))
    }
  }
  return value
}
```

## oxc-074 — Fold upper and lower case before a range test in lanes

### Generic form
Before:
```text
fn is_name_byte(c) {
  return (c >= 97 and c <= 122) or (c >= 65 and c <= 90) or (c >= 48 and c <= 57) or c == 95 or c == 36
}
fn count_name_bytes(block) {              // 16 bytes
  let n = 0
  while n < 16 and is_name_byte(block[n]) { n += 1 }
  return n
}
```
After:
```text
// all lines but the last work on 16 lanes at once; comparisons give all ones or zero
fn count_name_bytes(block) {              // 16 bytes
  let mask = 0
  for i in 0..16 {
    let c = block[i]
    let letter = (((c | 32) - 97) & 255) < 26       // one range for both cases
    let digit = ((c - 48) & 255) < 10
    let other = (c == 95) | (c == 36)
    mask = mask | ((letter | digit | other) << i)
  }
  return lowest_bit(~mask | (1 << 16))    // position of the first byte that is not part of a name
}
```

## oxc-087 — Keep all columns of a table in one allocation

### Generic form
Before:
```text
fn new_table(n) {                         // three growable lists: three pointers, lengths, capacities
  return { parent: new_list(n), node: new_list(n), flags: new_list(n) }
}
fn add(t, parent, node, flags) {
  t.parent.push(parent)                   // each push tests its own capacity
  t.node.push(node)
  t.flags.push(flags)
}
fn row(t, i) { return [t.parent[i], t.node[i], t.flags[i]] }
```
After:
```text
fn new_table(n) {                         // one block: n parents, then n nodes, then n flags
  return { block: allocate(3 * n), length: 0, capacity: n }
}
fn add(t, parent, node, flags) {
  if t.length == t.capacity { grow(t) }   // moves the three columns to a larger block
  let i = t.length
  t.block[i] = parent
  t.block[t.capacity + i] = node
  t.block[(2 * t.capacity) + i] = flags
  t.length += 1
}
fn row(t, i) { return [t.block[i], t.block[t.capacity + i], t.block[(2 * t.capacity) + i]] }
```

## oxc-090 — Store a checkpoint per block instead of an entry per line

### Generic form
Before:
```text
fn build(text) {
  let starts = [0]                            // one number for every line of the text
  for i in 0..length(text) {
    if text[i] == "\n" { starts.push(i + 1) }
  }
  return starts
}
fn line_of(text, starts, at) {
  return count_up_to(starts, at) - 1          // binary search
}
```
After:
```text
fn build(text) {
  let lines = [0]                             // line number at the start of each block of 1024
  let n = 0
  for i in 0..length(text) {
    if text[i] == "\n" { n += 1 }
    if (i & 1023) == 1023 { lines.push(n) }
  }
  return lines
}
fn line_of(text, lines, at) {
  let block = at >> 10
  return lines[block] + count_breaks(text, block << 10, at)    // at most 1023 bytes, in bulk
}
```

## oxc-096 — Rebuild a value in its place without a stand-in

### Generic form
Before:
```text
// slot must always hold a node, so a stand-in fills it while the old node is rebuilt
fn wrap_in_place(arena, parent) {
  let dummy = arena.new_node("dummy", null)    // stays in the arena as waste
  let old = parent.child
  parent.child = dummy
  parent.child = arena.new_node("group", old)
}
```
After:
```text
fn wrap_in_place(arena, parent) {
  // the slot is read out and overwritten in one step; nothing in between may look at it
  // or unwind through it, so a failure in make ends the program
  parent.child = make(arena, parent.child)
}
fn make(arena, old) {
  return arena.new_node("group", old)
}
```

## oxc-114 — Run independent steps of an automatic build side by side

### Generic form
Before:
```text
steps:
  - install compiler
  - install packages
  - restore cache
  - lint, then build documents              # one long chain
```
After:
```text
steps:
  - parallel: [install compiler, install packages, restore cache]
  - lint
other job:
  - build documents
```

## oxc-116 — Ask for the few possible file names instead of listing the folder

### Generic form
Before:
```text
fn find_config(folder) {
  for name in list_folder(folder) {          // reads all names, also in very large folders
    if contains(CONFIG_NAMES, name) { return name }
  }
  return null
}
```
After:
```text
fn find_config(folder) {
  for name in CONFIG_NAMES {                 // a handful of names
    if is_file(folder, name) { return exact_name(folder, name) }
  }
  return null
}
fn exact_name(folder, name) {                // rare: a file system may ignore upper and lower case
  for found in list_folder(folder) {
    if found == name { return name }
  }
  return null
}
```

## oxc-120 — Read a field of a many-shaped object once

### Generic form
Before:
```text
fn after_condition(node) {
  if node.type == "Block" { return " " }        // node may have dozens of object shapes
  if node.type == "If" { return " " }           // each read searches for the field again
  if node.type == "Empty" { return "" }
  return "\n"
}
```
After:
```text
fn after_condition(node) {
  let type = node.type                          // one search
  if type == "Block" { return " " }
  if type == "If" { return " " }
  if type == "Empty" { return "" }
  return "\n"
}
```

## oxc-121 — Give every object all of its fields from birth

### Generic form
Before:
```text
fn new_node(kind) {
  return { kind: kind }
}
fn place_of(node) {
  if not has_field(node, "place") {
    node.place = compute_place(node)    // the object changes its shape, but only on some nodes
  }
  return node.place
}
```
After:
```text
fn new_node(kind) {
  return { kind: kind, cached_place: null }   // all nodes keep one shape for life
}
fn place_of(node) {
  if node.cached_place == null { node.cached_place = compute_place(node) }
  return node.cached_place
}
```

## oxc-123 — Keep numbers in the integer type that the engine handles best

### Generic form
Before:
```text
fn middle(starts, lo, hi) {            // starts is an array of unsigned 32-bit numbers
  let mid = (lo + hi) >>> 1            // the engine must allow for results above 2^31
  return starts[mid]                   // and here too
}
```
After:
```text
fn middle(starts, lo, hi) {            // the same memory, viewed as signed 32-bit numbers
  let mid = (lo + hi) >> 1             // lo + hi < 2^31, since the input is limited to 2^30 bytes
  return starts[mid]
}
```
