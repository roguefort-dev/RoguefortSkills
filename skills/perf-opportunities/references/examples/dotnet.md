# Before/after examples for dotnet cards (28 cards)

Each `## <card id>` section holds one or more examples. A "Generic form" example is language-neutral pseudocode of the technique; the others are real changes, cut down to the lines that show the technique and distilled from the cited commits, not verbatim. Fetch one card's examples with:
awk '/^## dotnet-NNN /{p=1;print;next} /^## /{p=0} p' dotnet.md

## dotnet-003 — Drop the second check when the filter has already compared everything

### Generic form
Before:
```text
fn index_of(text, pat, count) {        // 2 <= pat.length; the filter looks at two characters
  let d = pat.length - 1;
  for i in 0..text.length - d {
    if (text[i] == pat[0] && text[i + d] == pat[d]) {
      count.verified++;
      if (matches(text, i, pat)) return i;
    }
  }
  return -1;
}
```
After:
```text
fn index_of(text, pat, count) {        // 2 <= pat.length; the filter looks at two characters
  let d = pat.length - 1;
  let filter_is_exact = pat.length == 2;
  for i in 0..text.length - d {
    if (text[i] == pat[0] && text[i + d] == pat[d]) {
      if (filter_is_exact) return i;
      count.verified++;
      if (matches(text, i, pat)) return i;
    }
  }
  return -1;
}
```

## dotnet-008 — Remove zero low-order words before expensive arithmetic

### Generic form
Before:
```text
fn multiply(a, b) {                    // little-endian lists of words
  return long_multiply(a, b);
}
```
After:
```text
fn zeros(a) {
  let n = 0;
  while (n < a.length && a[n] == 0) n++;
  return n;
}
fn multiply(a, b) {
  let za = zeros(a), zb = zeros(b);    // usually ends at the first word
  if (za + zb == 0) return long_multiply(a, b);
  let short = long_multiply(a.slice(za), b.slice(zb));
  return [...array(za + zb, 0), ...short];
}
```

## dotnet-013 — Copy or mirror a balanced tree node by node instead of inserting again

### Generic form
Before:
```text
fn reverse(tree) {
  let out = null;
  for x in in_order(tree) {
    out = insert_first(out, x);        // walks down and rebalances for each element
  }
  return out;
}
```
After:
```text
fn reverse(node) {                     // depth is limited by the balance of the tree
  if (node == null) return null;
  return new_node(reverse(node.right), node.value, reverse(node.left));
}
```

## dotnet-014 — Append many elements to a heap unsorted and repair it once

### Generic form
Before:
```text
fn push_all(heap, items) {
  for x in items { push(heap, x); }       // each may climb to the root
}
```
After:
```text
fn push_all(heap, items) {
  if (heap.length > 0) {                  // the general case stays as it was
    for x in items { push(heap, x); }
    return;
  }
  for x in items { heap.push(x); }        // plain copy
  let i = (heap.length - 2) >> 1;         // last node that has a child
  while (i >= 0) { sift_down(heap, i); i--; }
}
```

## dotnet-024 — Merge a chain of wrappers into one flat operator

### Generic form
Before:
```text
fn concat(first, second) {
  return {
    each: f => { first.each(f); second.each(f); }      // one more level for every concat
  };
}
```
After:
```text
fn concat(first, second) {               // first has no other user from here on
  if (first.parts != undefined) { first.parts.push(second); return first; }
  let parts = [first, second];
  return {
    parts: parts,
    each: f => { for p in parts { p.each(f); } }       // always one level
  };
}
```

## dotnet-029 — Search for the literal behind a leading loop and walk backwards

### Generic form
Before:
```text
fn search(text) {                        // one or more letters, then "@"
  let start = 0;
  while (start < text.length) {
    let end = start;
    while (is_letter(text[end])) end++;             // walks through every word
    if (end > start && text[end] == "@") return start;
    start = end + 1;
  }
  return -1;
}
```
After:
```text
fn search(text) {                        // one or more letters, then "@"
  let from = 0;
  while (true) {
    let at = text.indexOf("@", from);    // vectorised; "@" is not a letter
    if (at < 0) return -1;
    let start = at;
    while (start > from && is_letter(text[start - 1])) start--;
    if (start < at) return start;
    from = at + 1;
  }
}
```

## dotnet-032 — Resolve “..” in a path with one pass from the end

### Generic form
Before:
```text
fn compress(path) {                        // absolute path, such as "/a/../b"
  let parts = split(path.slice(1), "/"), i = 0;
  while (i < parts.length) {
    if (parts[i] == ".") { remove(parts, i, 1); }
    else if (parts[i] == "..") {
      let n = i > 0 ? 2 : 1;               // removes the parent as well, if there is one
      remove(parts, i - n + 1, n);         // moves all later parts
      i -= n - 1;
    } else i++;
  }
  return "/" + join(parts, "/");
}
```
After:
```text
fn compress(path) {                        // absolute path, such as "/a/../b"
  let out = new_text(path.length), w = path.length, up = 0, end = path.length;
  while (end > 0) {
    let start = last_index(path, "/", end - 1);        // the segment begins with its "/"
    if (is_part(path, start + 1, end, "..")) up++;
    else if (!is_part(path, start + 1, end, ".")) {
      if (up > 0) up--;                    // cancelled by a later ".."
      else { w -= end - start; copy(path, start, out, w, end - start); }
    }
    end = start;
  }
  return w == path.length ? "/" : text_from(out, w);   // ".." beyond the root is dropped
}
```

## dotnet-033 — Append and reverse once instead of inserting at the front

### Generic form
Before:
```text
fn collect_reversed(source) {
  let out = [];
  for x in source { insert(out, 0, x); }       // moves everything each time
  return out;
}
```
After:
```text
fn collect_reversed(source) {
  let out = [];
  for x in source { out.push(x); }
  let i = 0, j = out.length - 1;
  while (i < j) {
    let t = out[i]; out[i] = out[j]; out[j] = t;
    i++; j--;
  }
  return out;
}
```

## dotnet-035 — Let old entries of a side table drop out of the frequent scan

### Generic form
Before:
```text
fn scan(blocks, level, visit) {        // level 0: young data only
  for b in blocks {
    for e in b.entries {               // looks at every entry every time
      if (e.age <= level) visit(e);
    }
  }
}
fn point_to(b, i, age) { b.entries[i].age = age; }
```
After:
```text
fn scan(blocks, level, visit) {
  for b in blocks {
    if (b.youngest > level) continue;
    let y = 255;
    for e in b.entries {
      if (e.age <= level) visit(e);
      y = min(y, e.age);
    }
    b.youngest = y;                    // recomputed while the entries are at hand
  }
}
fn point_to(b, i, age) {
  b.entries[i].age = age; b.youngest = min(b.youngest, age);
}
```

## dotnet-037 — Keep a front pointer so that an item across two ranges is handled once

### Generic form
Before:
```text
fn scan(ranges, items, visit) {
  for r in ranges {                    // ascending
    for it in overlapping(items, r) {
      visit(it);                       // again for each range it reaches into
    }
  }
}
```
After:
```text
fn scan(ranges, items, visit) {
  let front = 0;
  for r in ranges {
    for it in overlapping(items, r) {  // ascending by start
      if (it.start < front) continue;
      visit(it);
      front = it.start + it.size;      // sizes are at least 1
    }
  }
}
```

## dotnet-043 — Choose merge sort if a comparison costs more than a move

### Generic form
Before:
```text
fn sort_items(a, compare) {
  quick_sort(a, compare);              // about 1.4 n log2 n comparisons
  return a;
}
```
After:
```text
fn sort_items(a, compare) {
  if (a.length <= 6) return insertion_sort(a, compare);    // few elements: no new arrays
  let mid = a.length >>> 1;            // large halves: sort in parallel
  let l = sort_items(a.slice(0, mid), compare);
  let r = sort_items(a.slice(mid), compare);
  let out = [], i = 0, j = 0;
  while (i < l.length && j < r.length) {
    if (compare(l[i], r[j]) <= 0) { out.push(l[i]); i += 1; }
    else { out.push(r[j]); j += 1; }
  }
  return [...out, ...l.slice(i), ...r.slice(j)];
}
```

## dotnet-053 — Clean a block when it is next used, not at the end of the phase

### Generic form
Before:
```text
fn end_of_phase(blocks) {
  for b in blocks { sweep(b); }        // the whole heap, inside the pause
}
fn take_slot(b) { return b.free.pop(); }
```
After:
```text
fn end_of_phase(blocks) {
  for b in blocks { b.swept = false; }
}
fn take_slot(b) {
  if (!b.swept) { sweep(b); b.swept = true; }
  return b.free.pop();
}
```

## dotnet-060 — Fill a block with random bytes and mask each byte

### Generic form
Before:
```text
fn pick_many(choices, count, rng) {
  let out = [];
  while (out.length < count) out.push(choices[rng.below(choices.length)]);   // one call per item
  return out;
}
```
After:
```text
fn pick_many(choices, count, rng) {          // 1 <= choices.length <= 256; other draws than before
  let n = choices.length, out = [];
  let mask = n == 1 ? 0 : (2 << log2(n - 1)) - 1;
  let buf = array(512);                      // on the stack
  while (out.length < count) {
    rng.fill(buf);                           // one call for up to 512 items
    for b in buf {
      let k = b & mask;
      if (k < n && out.length < count) out.push(choices[k]);
    }
  }
  return out;
}
```

## dotnet-088 — Keep one byte of facts per memory region, indexed by the high bits

### Generic form
Before:
```text
fn needs_record(ranges, from, to) {
  return age_of(ranges, to) < age_of(ranges, from);
}
fn age_of(ranges, address) {
  for r in ranges {                    // sorted list of address ranges
    if (address >= r.start && address < r.end) return r.age;
  }
  return 255;
}
```
After:
```text
fn needs_record(age, from, to) {
  return age[to >>> 12] < age[from >>> 12];    // regions of 4096, one byte each
}
fn build(ranges, regions) {            // run again whenever a region changes its owner
  let age = array(regions, 255);
  for r in ranges {
    for i in (r.start >>> 12)..(r.end >>> 12) { age[i] = r.age; }
  }
  return age;
}
```

## dotnet-116 — Give paired saves a position that cannot straddle a page

### Generic form
Before:
```text
fn frame_layout(saved, locals) {       // each saved register has 8 bytes
  return { save_at: locals, size: round_up(locals + (saved * 8), 16) };
}
```
After:
```text
fn frame_layout(saved, locals) {       // the stack pointer is a multiple of 16
  let at = round_up(locals, 16);       // every pair starts at a multiple of 16
  return { save_at: at, size: round_up(at + (saved * 8), 16) };
}
```

## dotnet-124 — Use a separate routine when both factors are the same

### Generic form
Before:
```text
fn square(a) {                              // digits in base 1000, little-endian
  let r = array(2 * a.length, 0);
  for i in 0..a.length {
    for j in 0..a.length { count.products++; r[i + j] += a[i] * a[j]; }
  }
  return carry(r);
}
```
After:
```text
fn square(a) {                              // digits in base 1000, little-endian
  let r = array(2 * a.length, 0);
  for i in 0..a.length {
    for j in 0..i { count.products++; r[i + j] += 2 * a[i] * a[j]; }
    count.products++;
    r[2 * i] += a[i] * a[i];
  }
  return carry(r);
}
```

## dotnet-132 — Look for the plain array behind a general sequence

### Generic form
Before:
```text
fn sum(source) {
  let it = source.iterator(), total = 0;
  while (it.move_next()) total += it.current();    // two indirect calls per element
  return total;
}
```
After:
```text
fn sum(source) {
  let total = 0;
  if (source.kind == "array") {                    // exact type, not a derived one
    let a = source.data;
    for i in 0..source.length { total += a[i]; }   // can be vectorised
    return total;
  }
  let it = source.iterator();
  while (it.move_next()) total += it.current();
  return total;
}
```

## dotnet-144 — Weigh the gain of a second copy against its size

### Generic form
Before:
```text
fn should_copy(loop) {
  return loop.checks > 0;              // any gain is good enough
}
```
After:
```text
fn should_copy(loop) {
  let gain = loop.checks * 2 * loop.rounds;    // cycles per call, estimated
  let limit = min(MAX_SIZE, ceil_div(gain, MIN_RATIO));
  let size = 0;
  for n in loop.nodes {                // stops as soon as the answer is clear
    size += 1;
    if (size > limit) return false;
  }
  return gain > 0;
}
```

## dotnet-158 — Decode hex digits without branches by taking the smaller of two candidates

### Generic form
Before:
```text
fn decode(c) {
  if (c >= 48 && c <= 57) return c - 48;
  if (c >= 65 && c <= 70) return c - 55;
  if (c >= 97 && c <= 102) return c - 87;
  return -1;
}
fn decode_all(text) {
  let out = [];
  for c in text { let v = decode(c); if (v < 0) return null; out.push(v); }
  return out;
}
```
After:
```text
fn decode16(v) {                                  // 16 bytes, values 0..=255
  let digit = map(v, c => c >= 48 && c <= 57 ? c - 48 : 255);     // two saturating steps
  let letter = map(vor(v, 32), c => c >= 97 && c <= 102 ? c - 87 : 255);
  return map(digit, (d, k) => min(d, letter[k]));
}
fn decode_all(text) {                             // text.length is a multiple of 16
  let out = [];
  for i in 0..text.length step 16 {
    let v = decode16(load(text, i, 16));
    if (any(map(v, x => x > 15))) return null;    // one test per block
    out.push(...v);
  }
  return out;
}
```

## dotnet-176 — Share the index part of an immutable map when only a value changes

### Generic form
Before:
```text
fn with_value(map, key, value) {
  let m = new_map(map.keys.length + 1);
  for i in 0..map.keys.length { insert(m, map.keys[i], map.values[i]); }     // hashes all keys
  insert(m, key, value);                    // replaces or adds
  return m;
}
```
After:
```text
fn with_value(map, key, value) {            // maps are never changed after creation
  let at = find(map, key);
  if (at < 0) return rebuild_with(map, key, value);
  let values = map.values.slice();          // one block copy
  values[at] = value;
  return { buckets: map.buckets, next: map.next, keys: map.keys, values: values };
}
```

## dotnet-186 — Write one record with a set in place of one record per member

### Generic form
Before:
```text
fn record_call(log, at, clobbered) {
  for r in 0..32 {
    if ((clobbered & (1 << r)) != 0) log.per_reg[r].push(at);    // up to 32 records
  }
}
fn next_event(log, r, after) {
  for at in log.per_reg[r] { if (at > after) return at; }
  return NEVER;
}
```
After:
```text
fn record_call(log, at, clobbered) {
  log.sets.push({ at: at, mask: clobbered });
}
fn next_event(log, r, after) {
  for s in log.sets {
    if (s.at > after && (s.mask & (1 << r)) != 0) return s.at;
  }
  return NEVER;
}
```

## dotnet-203 — Put a per-thread slot in front of a shared pool that is split by core

### Generic form
Before:
```text
fn rent(pool, k) {
  acquire(pool.lock);                       // shared by all threads
  let b = pool.stacks[k].pop();
  release(pool.lock);
  return b ?? new_buffer(16 << k);
}
fn give_back(pool, k, b) { acquire(pool.lock); pool.stacks[k].push(b); release(pool.lock); }
```
After:
```text
fn rent(pool, thread, k) {                  // k: size class
  let b = thread.slot[k];
  if (b != null) { thread.slot[k] = null; return b; }
  for i in 0..pool.cores.length {
    let s = pool.cores[(core_id() + i) % pool.cores.length][k];
    b = locked(s, () => s.items.pop()); if (b != undefined) return b;
  }
  return new_buffer(16 << k);
}
fn give_back(pool, thread, k, b) {
  let old = thread.slot[k]; thread.slot[k] = b;      // the newest is the warmest
  if (old == null) return;
  let s = pool.cores[core_id() % pool.cores.length][k];
  locked(s, () => { if (s.items.length < 8) s.items.push(old); });      // else drop it
}
```

## dotnet-206 — Enlarge a bounded work stack before the run that would overflow it

### Generic form
Before:
```text
fn run(state, input) {
  let s = state.stack, dropped = false; s.n = 0;
  for x in input {
    if (s.n < s.limit) { s.n += 1; } else { dropped = true; }
  }
  if (dropped) state.rescans += 1;     // slow: goes over everything again
  return input.length;
}
```
After:
```text
fn run(state, input) {
  let s = state.stack, dropped = false; s.n = 0;
  let wanted = state.expected(input);  // an estimate from the size of the data
  if (wanted > s.limit) grow(s, max(wanted, s.limit * 2));     // may fail: then as before
  for x in input {
    if (s.n < s.limit) { s.n += 1; } else { dropped = true; }
  }
  if (dropped) state.rescans += 1;
  return input.length;
}
```

## dotnet-208 — When a request does not fit, bypass the local buffer if much of it is left

### Generic form
Before:
```text
fn alloc(t, size) {
  if (t.pos + size > t.end) {
    t.wasted += t.end - t.pos;         // the rest is lost
    refill(t, max(size, t.buffer));
  }
  let p = t.pos; t.pos += size;
  return p;
}
```
After:
```text
fn alloc(t, size) {
  if (t.pos + size > t.end) {
    let rest = t.end - t.pos;
    if (size > t.buffer || rest > MAX_WASTE) return shared_alloc(size);
    t.wasted += rest;
    refill(t, t.buffer);
  }
  let p = t.pos; t.pos += size;
  return p;
}
```

## dotnet-211 — Ask for a large batch and retry with half the size when it is refused

### Generic form
Before:
```text
fn get_blocks(want) {
  let p = reserve(1);                  // small on purpose, to be sure it works
  return p == null ? null : { at: p, n: 1 };
}
```
After:
```text
fn get_blocks(want) {
  let n = want;
  while (n >= 1) {
    let p = reserve(n);
    if (p != null) return { at: p, n: n };
    n = n >>> 1;
  }
  return null;                         // not even one block is available
}
```

## dotnet-228 — Start at the shard of the current processor and move only for a clear advantage

### Generic form
Before:
```text
fn choose(pools, home, size) {
  let best = 0;
  for i in 1..pools.length {           // looks at every pool, ignores distance
    if (pools[i].free > pools[best].free) best = i;
  }
  pools[best].free -= size;
  return best;
}
```
After:
```text
fn choose(pools, home, size) {
  let best = home, gain = 0;
  for k in 1..min(pools.length, 5) {
    let i = (home + k * turn()) % pools.length;          // another subset each time
    let margin = pools[i].node == pools[home].node ? NEAR : FAR;
    let g = pools[i].free - pools[home].free - margin;
    if (g > gain) { gain = g; best = i; }
  }
  pools[best].free -= size;
  return best;
}
```

## dotnet-233 — Link the old bucket array to the new one so that readers can continue

### Generic form
Before:
```text
fn find(t, key) {
  lock(t.mutex);                       // readers wait for a resize
  let r = null;
  for e in t.buckets[key % t.buckets.length] { if (e.key == key) r = e; }
  unlock(t.mutex);
  return r;
}
```
After:
```text
fn find(t, key) {
  let b = read(t, "buckets");          // acquire
  while (b != null) {
    let e = read(b.heads, key % b.length);
    while (e != null) {
      if (e.key == key) return e;
      e = read(e, "next");             // only the last entry of a chain is ever moved
    }
    b = read(b, "successor");          // must be read after the chain: acquire
  }
  return null;
}
```

## dotnet-242 — Keep timers that are due soon apart from the others

### Generic form
Before:
```text
fn fire(t, now) {
  let run = [];
  t.all = t.all.filter(x => {
    count.visited++;                       // each firing visits every timer
    if (x.due <= now) run.push(x);
    return x.due > now;
  });
  return run;
}
```
After:
```text
fn insert(t, x) { (x.due < t.limit ? t.near : t.far).push(x); }
fn fire(t, now) {
  let run = [];
  if (now >= t.limit) {                    // rare: split the long list anew
    t.limit = now + WINDOW;
    let old = t.far;
    t.far = [];
    for x in old { count.visited++; insert(t, x); }
  }
  let near = t.near;
  t.near = [];
  for x in near { count.visited++; if (x.due <= now) run.push(x); else insert(t, x); }
  return run;
}
```
