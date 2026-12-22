# Before/after examples for re2 cards (58 cards)

Each `## <card id>` section holds one or more examples. A "Generic form" example is language-neutral pseudocode of the technique; the others are real changes, cut down to the lines that show the technique and distilled from the cited commits, not verbatim. Fetch one card's examples with:
awk '/^## re2-NNN /{p=1;print;next} /^## /{p=0} p' re2.md

## re2-001 — Evaluate one representative per equivalence class and share the answer

### Generic form
Before:
```text
for c in 0..256:
  out[c] = expensive(state, c)
```
After:
```text
for k in 0..num_classes:
  seen[k] = false
for c in 0..256:
  k = cls[c]
  if not seen[k]:
    seen[k] = true
    result[k] = expensive(state, c)
  out[c] = result[k]
```

## re2-002 — Stop reading as soon as the answer can no longer change

### Generic form
Before:
```text
s = START
for i in 0..n:
  s = next[s][input[i]]
return accepting[s]
```
After:
```text
// absorbing[s]: every next[s][c] == s   (computed at build time)
s = START
for i in 0..n:
  if absorbing[s]: break
  s = next[s][input[i]]
return accepting[s]
```

## re2-003 — Read a property off the high-level description instead of probing the compiled form

### Generic form
Before:
```text
// after compiling: explore the machine to find a common first byte
b = NONE
for id in reachable_without_input(prog):
  if prog[id] can match empty: return NONE
  if not single_byte(prog[id]): return NONE
  if b != NONE and b != prog[id].lo: return NONE
  b = prog[id].lo
return b
```
After:
```text
// while compiling: the tree already says it
(prefix, ignore_case) = leading_literal(tree)
prog.prefix = prefix               // may be many bytes
prog.first_byte = NONE
if length(prefix) > 0 and not ignore_case:
  prog.first_byte = prefix[0]
// note: may accept fewer patterns, but yields a longer prefix
```

## re2-005 — Find where the answer is with a cheap pass, then run the expensive pass only there

### Generic form
Before:
```text
return detail_engine(text, 0, n)      // heavy work on all of text
```
After:
```text
(found, lo, hi) = locate_engine(text, 0, n)
if not found:
  return NONE                        // most inputs end here
if no_detail_wanted:
  return (lo, hi)
return detail_engine(text, lo, hi)   // anchored at both ends
```

## re2-006 — Run a mirrored scan backwards to find the end you are missing

### Generic form
Before:
```text
// find the longest suffix of text accepted by M
for i in 0..n+1:
  if accepts(M, text[i .. n]):   // rescans for each start
    return i
return NONE
```
After:
```text
// R accepts the reversed language of M
s = R.start
best = accepting(s) ? n : NONE
i = n
while i > 0 and s != DEAD:
  i = i - 1
  s = R.next[s][text[i]]
  if accepting(s): best = i
return best                      // smallest accepted start
```

## re2-007 — Compare the fixed prefix directly and run the general machinery on the rest

### Generic form
Before:
```text
return run(compile(PREFIX + rest), text, 0)
```
After:
```text
// built once: machine = compile(rest)
m = length(PREFIX)
if length(text) < m: return false
if not equal(text[0 .. m], PREFIX): return false
return run(machine, text, m)
```

## re2-009 — Detect inputs that need no search and run them on a single track

### Generic form
Before:
```text
threads = [START]
for i in 0..n:
  next_threads = []
  for t in threads:
    advance(t, input[i], next_threads)   // copies its captures
  threads = next_threads
return best(threads)
```
After:
```text
// build time: is_unambiguous(prog) == true, else use the code above
s = START
for i in 0..n:
  a = action[s][cls[input[i]]]
  if a == NONE: return NO_MATCH
  record(caps, a, i)
  s = target(a)
return finish(s, caps)
```

## re2-010 — Make backtracking linear with one visited bit per state and position

### Generic form
Before:
```text
function explore(s, p):
  if is_match(s, p): return true
  for (t, q) in moves(s, p):
    if explore(t, q): return true
  return false
for i in 0..n+1:
  if explore(START, i): return i
return NONE
```
After:
```text
function explore(s, p):
  if seen[s * (n + 1) + p]: return false     // failed before
  seen[s * (n + 1) + p] = true
  if is_match(s, p): return true
  for (t, q) in moves(s, p):
    if explore(t, q): return true
  return false
clear(seen)                                  // once, not per i
for i in 0..n+1:
  if explore(START, i): return i
return NONE
```

## re2-011 — Record visits only where paths can meet again

### Generic form
Before:
```text
// nodes in a list are entered at its head and walked in order
visit(id, p):
  if test_and_set(seen, id * (n + 1) + p): return
  run(id, p)
  if not is_last[id]: visit(id + 1, p)
```
After:
```text
visit(head, p):
  if test_and_set(seen, dense[head] * (n + 1) + p): return
  id = head
  while true:                        // same list: no test needed
    run(id, p)
    if is_last[id]: return
    id = id + 1
```

## re2-012 — Test a candidate against the next input before queueing it

### Generic form
Before:
```text
for i in 0..n:
  for t in cur:
    if matches(t, input[i]):
      for u in successors(t): next.add(u)
  swap(cur, next); next.clear()
return any accepting in cur
```
After:
```text
c = n > 0 ? input[0] : END
cur = those in cur that match c or accept
for i in 0..n:
  c = i + 1 < n ? input[i + 1] : END        // END matches nothing
  for t in cur:                             // accept states have no successors
    for u in successors(t):
      if is_accept(u) or matches(u, c): next.add(u)
  swap(cur, next); next.clear()
return any accepting in cur
```

## re2-013 — After a hit, jump to the next candidate that could also hit

### Generic form
Before:
```text
for i in 0..k:
  if lo[i] <= c and c <= hi[i]:
    visit(i)
```
After:
```text
// link[i] = smallest j > i whose range overlaps range i, or k
i = 0
while i < k:
  if lo[i] <= c and c <= hi[i]:
    visit(i)
    i = link[i]
  else:
    i = i + 1
```

## re2-014 — Use a sparse/dense pair of arrays for a set you clear constantly

### Generic form
Before:
```text
flag = new bool[MAX]
for each step:
  fill(flag, false)                    // MAX writes per step
  for x in produced(step):
    if not flag[x]: flag[x] = true
  for x in 0..MAX:
    if flag[x]: use(x)                 // ascending order
```
After:
```text
dense = new int[MAX]; sparse = new int[MAX]
for each step:
  count = 0
  for x in produced(step):
    j = sparse[x]
    if not (j < count and dense[j] == x):   // unsigned compare
      sparse[x] = count; dense[count] = x; count = count + 1
  for i in 0..count:
    use(dense[i])                      // same members, insertion order
```

## re2-015 — Detect duplicates by looking only at the last element

### Generic form
Before:
```text
for id in 0..n:
  uniq = set()
  for child in children[id]:
    if not uniq.contains(child):
      uniq.add(child)
      parents[child].push(id)
```
After:
```text
for id in 0..n:                    // each id is handled in one go
  for child in children[id]:
    p = parents[child]
    if p is empty or p.last != id:
      p.push(id)
```

## re2-016 — Build sequences from the end and reuse identical tails

### Generic form
Before:
```text
for seq in sequences:
  next = END
  for k from length(seq)-1 down to 0:
    next = new_node(seq[k], next)
  roots.push(next)
```
After:
```text
cache = map()
for seq in sequences:
  next = END
  for k from length(seq)-1 down to 0:
    key = (seq[k], next)
    if key not in cache:
      cache[key] = new_node(seq[k], next)
    next = cache[key]
  roots.push(next)              // same strings, fewer nodes
```

## re2-017 — Special-case the common input and allow a harmless superset

### Generic form
Before:
```text
// exact ranges for the 3-byte form of a code
if b0 == 0xE0: ok = 0xA0 <= b1 <= 0xBF
else:          ok = 0xE1 <= b0 <= 0xEF and 0x80 <= b1 <= 0xBF
ok = ok and 0x80 <= b2 <= 0xBF
```
After:
```text
// also accepts overlong forms: differs only on invalid input
ok = 0xE0 <= b0 <= 0xEF
     and 0x80 <= b1 <= 0xBF
     and 0x80 <= b2 <= 0xBF
```

## re2-018 — Put the variant flag on one entry rather than list every variant

### Generic form
Before:
```text
// one entry per variant
hit = c == 'a' or c == 'A'
```
After:
```text
// one entry: value 'a', flag FOLD
if entry.fold and 'A' <= c and c <= 'Z':
  c = c + ('a' - 'A')
hit = c == entry.value
```

## re2-019 — Nest optional steps so that failing one skips the rest

### Generic form
Before:
```text
// up to k optional x: x? x? x? ...
active = {0..k}                      // any step may be next
for i in 0..n:
  if input[i] != x: break
  new = {}
  for j in active:
    if j < k: add all of j+1..k to new
  active = new
  if active is empty: break
  used = i + 1
return used or 0
```
After:
```text
// (x (x (x ...)?)?)?
j = 0                                // exactly one next step
used = 0
for i in 0..n:
  if input[i] != x or j == k: break
  j = j + 1
  used = i + 1
return used
```

## re2-020 — Normalise the description before compiling it

### Generic form
Before:
```text
prog = compile(tree)                 // a* a a* b,  ((c)*)*
```
After:
```text
simplify(node):
  children = [simplify(c) for c in node.children]
  if node is REPEAT of a REPEAT:      return merged_repeat(node)
  if node is REPEAT of zero-width:    return node with counts <= 1
  if node is SEQUENCE:
    join neighbours over the same item: x{a,b} x{c,d} -> x{a+c,b+d}
  return node with children
prog = compile(simplify(tree))       // a{1,} b,  c*
```

## re2-021 — Factor shared prefixes out of alternatives, sorting them first if order is free

### Generic form
Before:
```text
for w in words:
  if starts_with(text, w): hits.add(w)
```
After:
```text
// built once: words sorted, then merged into a trie
node = root
for i in 0..n+1:
  hits.add_all(words_ending_at[node])
  if i == n: break
  node = child[node][text[i]]
  if node == NONE: break
```

## re2-022 — Give expansion and analysis passes a hard work budget

### Generic form
Before:
```text
expand(node):
  if node is REPEAT:
    out = []
    for i in 0..node.count:
      out.append_all(expand(node.child))
    return out
  return [node]
```
After:
```text
size_ok(node, budget):                // before expanding
  if node is REPEAT:
    if node.count == 0: return true
    return size_ok(node.child, floor(budget / node.count))
  return budget >= 1

if not size_ok(root, LIMIT): return TOO_LARGE   // differs by design
return expand(root)
```

## re2-023 — Combine many patterns into one machine and scan the input once

### Generic form
Before:
```text
for k in 0..num_patterns:
  s = START[k]
  for i in 0..n:
    s = next[k][s][input[i]]
  if accepting[k][s]: hits.add(k)
```
After:
```text
// one machine; ids[s] = patterns accepted in state s
s = START
for i in 0..n:
  s = next[s][input[i]]
for k in ids[s]:
  hits.add(k)
```

## re2-024 — Record a result where it occurs instead of carrying a marker along

### Generic form
Before:
```text
step(state, c):
  out = set()
  for x in state:
    if x is ACCEPT(k): out.add(x)      // dragged along
    else: out.add_all(moves(x, c))
  return intern(out)
// end of input: read ids of ACCEPT items in the state
```
After:
```text
step(state, c):
  out = set(); ids = set()
  for x in state.items:
    if x is ACCEPT(k): ids.add(k)      // consumed here
    else: out.add_all(moves(x, c))
  return intern(out, ids)
// feed one END symbol, then read the state's ids
// here ids mean "matched exactly at this point"
```

## re2-025 — Derive a cheap necessary condition and run the full test only where it holds

### Generic form
Before:
```text
for r in rules:
  if full_match(r, text): hits.add(r)
```
After:
```text
// built once: need[r] = literals of which r requires at least one,
//             or ANY if nothing can be derived
found = search_all_literals(text)          // one pass
for r in rules:
  if need[r] == ANY or intersects(need[r], found):
    if full_match(r, text): hits.add(r)
```

## re2-026 — Evaluate many AND/OR conditions by counting satisfied inputs upwards

### Generic form
Before:
```text
for r in rules:
  if eval(r.condition, facts): fire(r)     // every rule, every time
```
After:
```text
// need[x] = number of distinct children for AND, 1 for OR and leaves
work = ids of true facts                   // set with insertion order
count = sparse_map()
for x in work:                             // grows while iterating
  for r in rules_at[x]: fire(r)
  for p in parents[x]:
    if need[p] > 1:
      count[p] = count.get(p, 0) + 1
      if count[p] < need[p]: continue
    work.add_if_absent(p)
```

## re2-027 — Drop filter terms that fire often and add little precision

### Generic form
Before:
```text
// condition fires when all terms are seen
for t in condition.terms:
  parents[t].push(condition)
need[condition] = length(condition.terms)
```
After:
```text
// passes a superset of the original: verified by the full test
terms = sort_by(condition.terms, t -> uses[t])     // rarest first
expected = num_rules
kept = []
for t in terms:
  if expected > 1:
    kept.push(t); expected = expected * uses[t] / num_rules
  else if uses[t] <= MANY:
    kept.push(t)
for t in kept: parents[t].push(condition)
need[condition] = length(kept)
```

## re2-028 — Remove implied terms by processing the strongest first

### Generic form
Before:
```text
for a in terms:
  for b in terms:
    if a != b and contains(b, a):
      remove b                  // all pairs, both directions
```
After:
```text
sort terms by (length, value)   // unique terms
for i in 0..length(terms):
  if removed[i]: continue
  for j in i+1..length(terms):
    if length(terms[j]) > length(terms[i]) and not removed[j]:
      if contains(terms[j], terms[i]):
        removed[j] = true
```

## re2-029 — When uniting two sets you own, move the larger and insert the smaller

### Generic form
Before:
```text
out = new set()
for x in a: out.insert(copy(x))
for x in b: out.insert(copy(x))
free(a); free(b)
return out
```
After:
```text
if size(a) < size(b): swap(a, b)
out = take_over(a)               // constant time
for x in b: out.insert(x)
free(b)
return out
```

## re2-030 — Turn a predicate into a key range so an index can skip most rows

### Generic form
Before:
```text
for key in sorted_keys:
  if matches(pattern, key): emit(key)
```
After:
```text
(known, lo, hi) = possible_range(pattern, MAX_LEN)
if not known:
  (lo, hi) = (first key, last key)
i = lower_bound(sorted_keys, lo)
while i < n and sorted_keys[i] <= hi:
  if matches(pattern, sorted_keys[i]): emit(sorted_keys[i])
  i = i + 1
```

## re2-031 — Refine a partition through range boundaries instead of per-element labels

### Generic form
Before:
```text
label = new int[256] filled with 0
for r in 0..num_ranges:
  for c in 0..256:
    inside = lo[r] <= c and c <= hi[r]
    label[c] = id_of(label[c], inside)     // 256 steps per range
renumber(label)
```
After:
```text
// intervals are stored by their last value
ends = {255}; colour[255] = 0
for r in 0..num_ranges:
  split_after(lo[r] - 1)                   // no-op if < 0 or present
  split_after(hi[r])                       // new end copies its colour
  fresh = map()
  for e in ends from first >= lo[r] to hi[r]:
    if colour[e] not in fresh: fresh[colour[e]] = new_colour()
    colour[e] = fresh[colour[e]]
renumber(colour)
```

## re2-032 — Let a failed lookup report the next entry so that callers can jump ahead

### Generic form
Before:
```text
for v in lo..hi+1:
  e = find(table, v)                 // NONE on a miss
  if e != NONE: use(e, v, v)
```
After:
```text
v = lo
while v <= hi:
  e = find_or_next(table, v)         // entry holding v, or the next
  if e == NONE: break                // nothing at or above v
  if v < e.lo:
    v = e.lo; continue               // skip the gap
  end = min(hi, e.hi)
  use(e, v, end)                     // whole piece at once
  v = end + 1
```

## re2-033 — Build a huge transition table one visited edge at a time

### Generic form
Before:
```text
table = all_states_and_edges(rules)     // may be exponential
s = START
for i in 0..n:
  s = table[s][input[i]]
return accepts(s)
```
After:
```text
s = START
for i in 0..n:
  next = edge[s][input[i]]
  if next == UNKNOWN:
    next = intern(step(s, input[i]))    // new or existing id
    edge[s][input[i]] = next
  s = next
return accepts(s)
```

## re2-036 — Drop laziness for facts that are cheap or always needed

### Generic form
Before:
```text
function field_count(o):
  once(o.guard):
    o.count = count_fields(o)
  return o.count
```
After:
```text
function create(source):
  ...
  o.count = count_fields(o)      // once, while building
  return o

function field_count(o):
  return o.count
```

## re2-037 — Append in place and grow by doubling, using the length itself as the trigger

### Generic form
Before:
```text
append(s, x):
  t = alloc(s.len + 1)
  copy(t, s.data, s.len)
  free(s.data); s.data = t
  s.data[s.len] = x
  s.len = s.len + 1
```
After:
```text
append(s, x):
  if s.len == 0:
    s.data = alloc(8)
  else if s.len >= 8 and (s.len & (s.len - 1)) == 0:
    t = alloc(s.len * 2)
    copy(t, s.data, s.len)
    free(s.data); s.data = t
  s.data[s.len] = x
  s.len = s.len + 1
```

## re2-038 — When a rebuildable cache fills up, drop all of it and keep only the live entries

### Generic form
Before:
```text
v = cache.get(key)
if v exists:
  recency.move_to_front(key)     // write on every hit
  return v
if cache.size == LIMIT:
  cache.remove(recency.pop_back())
v = build(key)
cache.put(key, v); recency.push_front(key)
return v
```
After:
```text
v = cache.get(key)
if v exists:
  return v                       // hits write nothing
if cache.size == LIMIT:
  keep = copy_of(entries in use)
  cache.clear()
  cache.put_all(keep)
v = build(key)
cache.put(key, v)
return v
```

## re2-040 — Cache the set-up result per small context, not per call

### Generic form
Before:
```text
function run(input, before, anchored):
  s = build_start(flags_for(before), anchored)   // every call
  return loop(s, input)
```
After:
```text
function run(input, before, anchored):
  k = 2 * context_kind(before) + anchored        // 0..7
  if start[k] == EMPTY:
    start[k] = build_start(flags_for(before), anchored)
  return loop(start[k], input)
```

## re2-041 — Index tables by symbol class instead of raw symbol

### Generic form
Before:
```text
row = new int[states][256]
for i in 0..n:
  s = row[s][input[i]]
```
After:
```text
cls = classes_from(rules)        // 256 bytes, values 0..k-1
row = new int[states][k]
for i in 0..n:
  s = row[s][cls[input[i]]]
```

## re2-042 — Pack a small automaton so that a step is one load and one shift

### Generic form
Before:
```text
s = 0
for i in 0..n:
  s = next[s][input[i]]       // load waits for the previous s
return s
```
After:
```text
// word[c] holds, at bit 6*s, the value 6*next[s][c]; at most 10 states
s = 0
for i in 0..n:
  s = (word[input[i]] >> s) & 63
return s / 6
```

## re2-043 — Give special states the smallest values so one comparison catches them all

### Generic form
Before:
```text
for i in 0..n:
  s = next[s][input[i]]
  if s == UNKNOWN: return slow_path(i)
  if s == DEAD:    return NO_MATCH
  if s == ALL:     return MATCH
return finish(s)
```
After:
```text
// UNKNOWN = 0, DEAD = 1, ALL = 2, real states start at 3
for i in 0..n:
  s = next[s][input[i]]
  if s <= 2:
    if s == UNKNOWN: return slow_path(i)
    return s == DEAD ? NO_MATCH : MATCH
return finish(s)
```

## re2-044 — Make the final state sticky and test for it once per block

### Generic form
Before:
```text
for i in 0..n:
  s = next[s][input[i]]
  if s == FINAL: return i + 1
return NONE
```
After:
```text
i = 0                          // next[FINAL][c] == FINAL for all c
while i + 8 <= n:
  t[0] = next[s][input[i]]
  for k in 1..8: t[k] = next[t[k-1]][input[i+k]]
  if t[7] == FINAL:
    for k in 0..8:
      if t[k] == FINAL: return i + k + 1
  s = t[7]; i = i + 8
while i < n:
  s = next[s][input[i]]; i = i + 1
  if s == FINAL: return i
return NONE
```

## re2-045 — Do not record a provisional result that the next step will certainly replace

### Generic form
Before:
```text
for i in 0..n:
  if accepting[s]:
    best = copy(caps); best_end = i
  s = next[s][input[i]]
  if s == DEAD: return best
if accepting[s]: best = copy(caps); best_end = n
return best
```
After:
```text
for i in 0..n:
  t = next[s][input[i]]
  if accepting[s] and not (t != DEAD and accepting[t]):
    best = copy(caps); best_end = i    // t would not replace it
  s = t
  if s == DEAD: return best
if accepting[s]: best = copy(caps); best_end = n
return best
```

## re2-046 — Continue with the last child directly instead of pushing and popping it

### Generic form
Before:
```text
push(root)
while stack not empty:
  x = pop()
  visit(x)
  if right[x] != NONE: push(right[x])
  if left[x]  != NONE: push(left[x])     // popped right away
```
After:
```text
push(root)
while stack not empty:
  x = pop()
  while x != NONE:
    visit(x)
    if left[x] == NONE:
      x = right[x]
    else:
      if right[x] != NONE: push(right[x])
      x = left[x]
```

## re2-050 — Turn a per-call division into a per-object limit

### Generic form
Before:
```text
// on every call
if length(text) <= CAP / o.size:
  use_small_engine()
```
After:
```text
// when o is built
o.max_len = CAP / o.size
// on every call
if length(text) <= o.max_len:
  use_small_engine()
```

## re2-052 — Fix a sentinel at a compile-time constant so the hot loop needs no register for it

### Generic form
Before:
```text
FINAL = m                      // depends on the pattern length
number states 0..m
while i + 8 <= n:
  s = step8(s, i)
  if s == FINAL: return locate(i)   // FINAL lives in a register
  i = i + 8
```
After:
```text
const FINAL = 9                // same for every pattern, m <= 9
number states 0..m-1, and the last one 9
while i + 8 <= n:
  s = step8(s, i)
  if s == 9: return locate(i)       // immediate operand
  i = i + 8
```

## re2-056 — While in the resting state, jump to the next interesting byte with a bulk search

### Generic form
Before:
```text
for i in 0..n:
  s = next[s][input[i]]
  if s == MATCH: return i + 1
return NONE
```
After:
```text
i = 0
while i < n:
  if s == START:
    i = find_byte(input, i, n, FIRST)   // bulk search, n if absent
    if i == n: break
  s = next[s][input[i]]; i = i + 1
  if s == MATCH: return i
return NONE
```

## re2-060 — Record only the head of a contiguous group and expand it when used

### Generic form
Before:
```text
key = []
for g in active_groups:
  for id in g.first .. g.first + g.len:
    key.push(id)
...
for id in key: visit(id)
```
After:
```text
key = []
for g in active_groups:
  key.push(g.first)
...
for id in key:
  while true:
    visit(id)
    if is_last[id]: break
    id = id + 1
```

## re2-061 — Pack a transition's target, conditions and side effects into one word

### Generic form
Before:
```text
t = target[s][c]
if t == NONE: fail()
if needs[s][c] != 0 and not holds(needs[s][c]): fail()
for k in slots_of(effect[s][c]):
  caps[k] = pos
s = t
```
After:
```text
a = action[s][c]               // target | effect bits | need bits
if a & (NEED_MASK | EFFECT_MASK):
  if not holds(a & NEED_MASK): fail()   // NONE needs the impossible
  for each set bit k in (a & EFFECT_MASK):
    caps[k] = pos
s = a >> TARGET_SHIFT
```

## re2-062 — Merge consecutive stack entries that differ only by a step

### Generic form
Before:
```text
push(id, p):
  stack.add((id, p))

pop():
  return stack.remove_last()
```
After:
```text
push(id, p):
  if stack not empty:
    top = stack.last
    if top.id == id and p == top.p + top.run + 1:
      top.run = top.run + 1; return
  stack.add((id, p, run = 0))

pop():
  top = stack.last
  if top.run > 0:
    top.run = top.run - 1
    return (top.id, top.p + top.run + 1)
  stack.remove_last()
  return (top.id, top.p)
```

## re2-063 — Share parallel candidates' data by reference count and copy only on change

### Generic form
Before:
```text
for t in active:
  for u in successors(t, c):
    r = new_record()
    copy(r, t.record)                // always
    if u.writes_slot: r[u.slot] = pos
    next.add(u, r)
```
After:
```text
for t in active:
  for u in successors(t, c):
    if u.writes_slot:
      r = new_record(); copy(r, t.record)
      r[u.slot] = pos
    else:
      r = share(t.record)            // count + 1
    next.add(u, r)
  release(t.record)                  // count - 1, reuse at 0
```

## re2-066 — Keep a field narrow and move rare large values to a side table

### Generic form
Before:
```text
node { ..., ref: 64 bits }

incref(n):
  n.ref = n.ref + 1
```
After:
```text
node { ..., ref: 16 bits }          // MAX means: see table

incref(n):
  if n.ref < MAX - 1:
    n.ref = n.ref + 1
  else if n.ref == MAX:
    big[n] = big[n] + 1
  else:                             // MAX - 1 becomes MAX
    big[n] = MAX
    n.ref = MAX
```

## re2-067 — Flatten chains of branch nodes into one contiguous list

### Generic form
Before:
```text
follow(id):
  if op[id] == BRANCH:
    follow(first[id])
    follow(second[id])
  else:
    visit(id)
```
After:
```text
// built once: targets of each branch tree laid out in visit order
follow(id):
  while true:
    visit(id)
    if is_last[id]: return
    id = id + 1
```

## re2-068 — Keep the list of holes to patch inside the holes themselves

### Generic form
Before:
```text
join(a, b):                       // a, b: lists linked through holes
  if a == NONE: return b
  if b == NONE: return a
  x = a
  while field[x] != NONE:         // walk to the end
    x = field[x]
  field[x] = b
  return a
```
After:
```text
join(a, b):                       // each list is (head, tail)
  if a.head == NONE: return b
  if b.head == NONE: return a
  field[a.tail] = b.head
  return (a.head, b.tail)

patch(l, target):
  x = l.head
  while x != NONE:
    next = field[x]; field[x] = target; x = next
```

## re2-069 — Repeat an immutable subtree by reference, not by copy

### Generic form
Before:
```text
repeat(node, k):
  out = new_list(k)
  for i in 0..k:
    out[i] = deep_copy(node)
  return sequence(out)
```
After:
```text
repeat(node, k):                      // node is immutable
  out = new_list(k)
  for i in 0..k:
    out[i] = add_reference(node)
  return sequence(out)
```

## re2-072 — Grow storage as a speculative analysis progresses instead of reserving the worst case

### Generic form
Before:
```text
table = alloc(MAX_NODES * node_size)
count = 0
for each node reached:
  if conflicts(node): return FAIL
  fill(table, count, node); count = count + 1
return exact_copy(table, count)
```
After:
```text
table = growable()
count = 0
for each node reached:
  if conflicts(node): return FAIL
  table.append_zeroed(node_size)     // may move: use indices
  fill(table, count, node); count = count + 1
return exact_copy(table, count)
```

## re2-074 — Count what can be pushed and allocate the scratch stack once

### Generic form
Before:
```text
stack = alloc(2 * num_items)          // blanket bound
```
After:
```text
// only branch and marker items ever push
count[k] = number of items of kind k     // gathered while building
stack = alloc(count[BRANCH] + count[MARKER] + 1)   // + 1 for the root
```

## re2-075 — Skip clearing memory that the algorithm never trusts

### Generic form
Before:
```text
buf = alloc(cap)
for i in 0..cap: buf[i] = 0
count = 0
for x in items:
  buf[count] = x; count = count + 1
return buf[0 .. count]
```
After:
```text
buf = alloc(cap)                 // contents undefined
count = 0
for x in items:
  buf[count] = x; count = count + 1
return buf[0 .. count]           // only written elements are read
```

## re2-079 — Take the shared lock once per operation, not once per step

### Generic form
Before:
```text
for i in 0..n:
  read_lock(m)
  s = next[s][input[i]]
  read_unlock(m)
return s
```
After:
```text
read_lock(m)
for i in 0..n:
  s = next[s][input[i]]
  // rare: on cache overflow, save s, swap to the write lock,
  // reset, restore s, and keep going
read_unlock(m)
return s
```

## re2-080 — Leave the cached fast path when it stops paying for itself

### Generic form
Before:
```text
for i in 0..n:
  if cache.full():
    cache.clear()
  s = cached_step(s, input[i])   // may rebuild every time
return finish(s)
```
After:
```text
mark = 0; built = LIMIT          // entries the cache holds when full
for i in 0..n:
  if cache.full():
    if flushed_before and i - mark < 10 * built:
      return steady_algorithm(input)   // same answer, no cache
    flushed_before = true; mark = i
    cache.clear()
  s = cached_step(s, input[i])
return finish(s)
```

## re2-081 — Make tables constant and remove start-up constructors

### Generic form
Before:
```text
table = [ ... ]                       // writable data
global empty = new Text("")           // runs at start-up
global defaults = new Options(...)    // runs at start-up
```
After:
```text
const table = [ ... ]                 // read-only, shared, paged in
enum Preset { DEFAULT, QUIET }        // built from a constant when used

empty():
  once(guard): construct Text("") in static storage
  return static storage
```
