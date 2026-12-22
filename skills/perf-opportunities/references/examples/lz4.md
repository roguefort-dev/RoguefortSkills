# Before/after examples for lz4 cards (38 cards)

Each `## <card id>` section holds one or more examples. A "Generic form" example is language-neutral pseudocode of the technique; the others are real changes, cut down to the lines that show the technique and distilled from the cited commits, not verbatim. Fetch one card's examples with:
awk '/^## lz4-NNN /{p=1;print;next} /^## /{p=0} p' lz4.md

## lz4-001 — Copy a repeating pattern by doubling the already-written span

### Generic form
Before:
```text
for k in 0..len:
  dst[o + k] = dst[o + k - period]
```
After:
```text
s = o - period                      # period >= 1
while len > o - s:
  avail = o - s                     # doubles at each round
  copy(dst, o, dst, s, avail)       # never overlaps
  o = o + avail;  len = len - avail
copy(dst, o, dst, s, len)
```

## lz4-002 — Hash a little more than the minimum key length when wide registers make it free

### Generic form
Before:
```text
key = load4(data, p)                       # shortest useful match
slot = (key * PRIME4) keep high bits
```
After:
```text
# by design, repeats of exactly 4 bytes are no longer indexed
key = load8(data, p) & 0xFFFFFFFFFF        # 5 bytes, same single load
slot = (key * PRIME5) keep high bits
```

## lz4-004 — Try the successor of the previous hit before a full lookup

### Generic form
Before:
```text
for k in 0..n:
  at = find(sorted, key[k])            # full search each time
  emit(at)
```
After:
```text
at = NONE                             # keys in the table are unique
for k in 0..n:
  if at != NONE and at + 1 < m and sorted[at + 1] == key[k]:
    at = at + 1                        # sequential access: one compare
  else:
    at = find(sorted, key[k])
  emit(at)
```

## lz4-005 — Reject candidates by first checking the position that would make them better

### Generic form
Before:
```text
for each c in candidates:
  k = commonLength(data, c, cur, limit)
  if k > best:
    best = k;  where = c
```
After:
```text
for each c in candidates:
  if cur + best >= limit: break                         # cannot improve
  if data[c + best] != data[cur + best]: continue       # cannot beat best
  k = commonLength(data, c, cur, limit)
  if k > best:
    best = k;  where = c
```

## lz4-006 — Stop the search when the result can no longer improve, and test that only when it changes

### Generic form
Before:
```text
for each c in candidates:
  k = score(c)
  if k > best:
    best = k;  where = c
```
After:
```text
if best < maximum:                 # nothing to do if already perfect
  for each c in candidates:
    k = score(c)
    if k > best:
      best = k;  where = c
      if best == maximum: break    # tested only on improvement
```

## lz4-007 — Treat a run of identical items as one candidate and jump over it

### Generic form
Before:
```text
for s in 0..n:                       # every start inside each run
  k = 0
  while s + k < n and k < want and data[s + k] == v: k = k + 1
  if k > best:
    best = k;  where = s
```
After:
```text
s = 0
while s < n:
  run = 0
  while s + run < n and data[s + run] == v: run = run + 1
  if min(run, want) > best:
    best = min(run, want);  where = s
  s = s + run + 1                    # over the whole run
```

## lz4-008 — Search through the rarest feature of the target, not its first one

### Generic form
Before:
```text
for each d in list[words[0]]:              # whatever comes first
  if containsAll(d, words): hit(d)
```
After:
```text
pick = 0
for w in 1..count:
  if size(list[words[w]]) < size(list[words[pick]]): pick = w
for each d in list[words[pick]]:           # the rarest one
  if containsAll(d, words): hit(d)
```

## lz4-009 — Skip the expensive step at states that a cheaper neighbour already dominates

### Generic form
Before:
```text
for k in 0..n:                         # cost[0] = 0, the others INF
  relax(k + 1, cost[k] + 1)            # one unit step
  far = search(k)                      # expensive
  for j in k + 1..k + far + 1:
    relax(j, cost[k] + 3)              # any shorter jump is allowed too
return cost[n]
```
After:
```text
for k in 0..n:
  relax(k + 1, cost[k] + 1)
  if cost[k + 1] <= cost[k]: continue  # k + 1 reaches the same places
  far = search(k)
  for j in k + 1..k + far + 1:
    relax(j, cost[k] + 3)
return cost[n]
```

## lz4-014 — Cap the output of a speculative transform at the size where it stops being useful

### Generic form
Before:
```text
size = encode(work, worstCase(n), src, n)     # runs to the end
if size >= n:
  return raw(src, n)
return packed(work, size)
```
After:
```text
size = encode(work, n - 1, src, n)      # returns 0 once it exceeds n - 1
if size == 0:
  return raw(src, n)
return packed(work, size)
```

## lz4-015 — Skip saving state for a successor that will not come

### Generic form
Before:
```text
for b in 0..count:
  emit(decode(b, history))
  history = saveTail(b)              # also after the last one
```
After:
```text
for b in 0..count:
  emit(decode(b, history))
  if b + 1 < count:                  # peek: does anything follow?
    history = saveTail(b)
```

## lz4-018 — Choose between clearing and reusing a table from the job size

### Generic form
Before:
```text
# always reuse: old entries are filtered one by one
for p in 0..n:
  old = table[slot[p]]
  if old >= base and same(old - base, p): found(p, old - base)
  table[slot[p]] = base + p
base = base + n
```
After:
```text
if n >= slots / 4:             # break-even: measure it per table size
  fill(table, 0)               # empty now reads as position 0
  for p in 1..n:               # slot[0] already holds position 0
    old = table[slot[p]]       # no staleness test left to mispredict
    if same(old, p): found(p, old)
    table[slot[p]] = p
  base = n
else:
  run the loop above, starting from the current base
# slot[p] depends only on the content compared by same()
```

## lz4-020 — Pack several small results into one buffer before handing it to the next stage

### Generic form
Before:
```text
for each r in results:
  handOff([r])                     # one wake-up per tiny result
```
After:
```text
batch = [];  used = 0
for each r in results:
  batch.push(r)
  used = used + size(r)
  if used >= LIMIT:                # keeps it cache-sized
    handOff(batch)
    batch = [];  used = 0
if batch.length > 0: handOff(batch)
```

## lz4-022 — Record resume points at a minimum spacing while reading, to make backward seeks cheap

### Generic form
Before:
```text
function seek(target):
  pos = 0;  state = START
  while pos < target:
    state = step(state, pos);  pos = pos + 1
  return state
```
After:
```text
function passed(pos, state):               # called while reading
  if pos >= points[points.length - 1].pos + SPAN:
    points.push({pos: pos, state: state})
function seek(target):                     # points[0] is the start
  k = points.length - 1
  while points[k].pos > target: k = k - 1
  pos = points[k].pos;  state = points[k].state
  while pos < target:
    state = step(state, pos);  pos = pos + 1
  return state
```

## lz4-028 — Peel the first iteration out of a loop that usually runs once

### Generic form
Before:
```text
len = 15
loop:
  s = src[i];  i = i + 1
  len = len + s
  if s != 255: break
```
After:
```text
s = src[i];  i = i + 1
len = 15 + s
if s == 255:                 # rare: its own, well-predicted branch
  loop:
    s = src[i];  i = i + 1
    len = len + s
    if s != 255: break
```

## lz4-029 — Select between two memory regions with a conditional move

### Generic form
Before:
```text
for k in 0..n:
  if idx[k] < split: sum = sum + mem[oldStart + idx[k]]
  else: sum = sum + mem[newStart + idx[k] - split]
```
After:
```text
for k in 0..n:
  rel = idx[k] - split                       # negative: older region
  base = select(rel < 0, oldStart + split, newStart)
  sum = sum + mem[base + rel]                # one load, no branch
```

## lz4-030 — Skip a validity check on the path whose own condition already implies it

### Generic form
Before:
```text
for k in 0..n:
  pos = now[k] - dist[k]
  if pos < oldest: return error                  # every item
  if pos >= blockStart and len[k] <= 18: total = total + fast(pos, len[k])
  else: total = total + slow(pos, len[k])
```
After:
```text
for k in 0..n:                                   # blockStart >= oldest
  pos = now[k] - dist[k]
  if pos >= blockStart and len[k] <= 18:         # implies pos >= oldest
    total = total + fast(pos, len[k])
    continue
  if pos < oldest: return error                  # only the others
  total = total + slow(pos, len[k])
```

## lz4-032 — Order the tests so that the predictable, selective one comes first

### Generic form
Before:
```text
for k in 0..n:
  p = pos[k]
  if p + WINDOW < now: continue        # true about half the time
  if data[p] != wanted: continue       # true nearly always
  return k
return NONE
```
After:
```text
for k in 0..n:                         # every pos[k] must be readable
  p = pos[k]
  if data[p] != wanted: continue       # predictable: filters nearly all
  if p + WINDOW < now: continue        # only for real hits
  return k
return NONE
```

## lz4-034 — Decide the end-of-input branch before loading the data it guards

### Generic form
Before:
```text
while i < n:
  token = src[i]
  if token >= 240: break            # long form, handled elsewhere
  if i + 17 > n: break              # needs no data, yet waits for it
  copy16(dst, o, src, i + 1)
  o = o + (token >> 4);  i = i + 1 + (token >> 4)
```
After:
```text
while i + 17 <= n:                  # resolved from registers alone
  token = src[i]
  if token >= 240: break
  copy16(dst, o, src, i + 1)
  o = o + (token >> 4);  i = i + 1 + (token >> 4)
```

## lz4-036 — Issue the next pointer load before working on the current node

### Generic form
Before:
```text
while node != NONE and tries > 0:
  if data[node] == wanted: return node   # miss, then a branch
  node = next[node]                      # second miss, afterwards
  tries = tries - 1
return NONE
```
After:
```text
while node != NONE and tries > 0:
  following = next[node]                 # both loads overlap
  if data[node] == wanted: return node
  node = following
  tries = tries - 1
return NONE
```

## lz4-037 — Fold several validity conditions into one precomputed lower bound

### Generic form
Before:
```text
for k in 0..n:
  pos = now[k] - dist[k]             # dist[k] <= 65535
  if histLen < 65536 and start - pos > histLen: return k
```
After:
```text
floor = 0                            # full history: nothing to reject
if histLen < 65536: floor = start - histLen
for k in 0..n:
  if now[k] - dist[k] < floor: return k
```

## lz4-039 — Merge the bounds of parallel cursors into one before the loop

### Generic form
Before:
```text
back = 0
while i + back > iLow and j + back > jLow and a[i + back - 1] == b[j + back - 1]:
  back = back - 1
```
After:
```text
back = 0
low = max(iLow - i, jLow - j)          # the nearer limit, once
while back > low and a[i + back - 1] == b[j + back - 1]:
  back = back - 1
```

## lz4-040 — Emit a run of constant bytes with wide stores and one division

### Generic form
Before:
```text
while len >= 255:
  out[o] = 255
  o = o + 1;  len = len - 255
out[o] = len
o = o + 1
```
After:
```text
store4(out, o, 0xFFFFFFFF)             # 4 spare bytes are required
while len >= 4 * 255:
  o = o + 4
  store4(out, o, 0xFFFFFFFF)
  len = len - 4 * 255
o = o + div(len, 255)
out[o] = len mod 255
o = o + 1
```

## lz4-046 — Expand a short repeating pattern once in a register, then only store

### Generic form
Before:
```text
for k in 0..len:
  dst[o + k] = dst[o + k - period]   # waits for an earlier store
```
After:
```text
# period is 1, 2, 4 or 8; 8 spare bytes after the output
pattern = repeatTo8(dst, o - period, period)
k = 0
while k < len:
  store8(dst, o + k, pattern)        # no load at all
  k = k + 8
```

## lz4-047 — Raise stale entries in one vectorised pass so that the main loop needs no staleness test

### Generic form
Before:
```text
for k in 0..n:
  p = table[slot[k]]
  if p < oldest: continue                       # stale, unreadable
  if p + WINDOW >= now + k and data[p] == want[k]: hits = hits + 1
```
After:
```text
# oldest = now - WINDOW - 1: readable, but always out of the window
for s in 0..slots:
  table[s] = max(table[s], oldest)              # vectorised sweep
for k in 0..n:
  p = table[slot[k]]
  if data[p] == want[k] and p + WINDOW >= now + k: hits = hits + 1
```

## lz4-048 — Use narrower table entries when the input is small enough to allow it

### Generic form
Before:
```text
table = newArray(SLOTS, 4)              # 4-byte entries, always
for p in 0..n:
  s = hash(data, p) mod SLOTS
  candidate(p, table[s])
  table[s] = p
```
After:
```text
# same bytes, twice the slots: more repeats are found, by design
slots = SLOTS;  width = 4
if n <= 65536:
  slots = 2 * SLOTS;  width = 2
table = newArray(slots, width)
for p in 0..n:
  s = hash(data, p) mod slots
  candidate(p, table[s])
  table[s] = p
```

## lz4-049 — Store links as short distances in a ring sized to the window

### Generic form
Before:
```text
prev[p] = head[slot]                   # one absolute link per item, for ever
head[slot] = p
q = prev[p]
while q >= 0 and p - q <= RING - 2:
  visit(q)
  q = prev[q]
```
After:
```text
back[p mod RING] = min(p - head[slot], RING - 1)   # 2 bytes for 64 K
head[slot] = p
q = p - back[p mod RING]
while q >= 0 and p - q <= RING - 2:    # a clamped link ends the walk
  visit(q)
  q = q - back[q mod RING]
```

## lz4-051 — Copy a small input next to its history so that one contiguous loop suffices

### Generic form
Before:
```text
for k in 0..n:
  j = k - delay                          # 0 <= delay <= H
  if j < 0: out[k] = input[k] + history[H + j]
  else: out[k] = input[k] + input[j]
```
After:
```text
copy(work, 0, history, 0, H)             # often already in place
copy(work, H, input, 0, n)
for k in 0..n:                           # one region, no test
  out[k] = work[H + k] + work[H + k - delay]
```

## lz4-052 — Expand in place by loading the input at the end of the output buffer

### Generic form
Before:
```text
src = allocate(packedSize)
dst = allocate(size)
readInto(src, 0)
decode(dst, 0, src, 0, packedSize)
```
After:
```text
margin = div(packedSize, 128) + 1        # worst case of this format
dst = allocate(size + margin)
at = size + margin - packedSize          # input ends the buffer
readInto(dst, at)
decode(dst, 0, dst, at, packedSize)
```

## lz4-053 — Do not initialise memory that another table guards

### Generic form
Before:
```text
fill(head, NONE)
fill(next, NONE)                   # as large as the heads, or larger
for p in 0..n:
  next[p] = head[slot[p]]          # written before it can be reached
  head[slot[p]] = p
```
After:
```text
fill(head, NONE)                   # the only way into next[]
for p in 0..n:
  next[p] = head[slot[p]]
  head[slot[p]] = p
```

## lz4-057 — Make a sequential stream parallel by priming each segment with the preceding window

### Generic form
Before:
```text
for k in 0..n:                              # state flows through everything
  state = push(state, data[k])
  out[k] = result(state)
```
After:
```text
for s in 0..n step SEG:                     # iterations run in parallel
  st = EMPTY
  for k in max(0, s - W)..s:                # warm-up: no output
    st = push(st, data[k])
  for k in s..min(s + SEG, n):
    st = push(st, data[k])
    out[k] = result(st)
```

## lz4-058 — Start workers only when a job finds all existing ones busy

### Generic form
Before:
```text
function begin():
  for t in 0..limit: startWorker()       # all of them, at once
function add(job):
  enqueue(job)
```
After:
```text
function begin():
  return
function add(job):
  enqueue(job)
  if queued() > idle() and workers() < limit:
    startWorker()                        # with its own state
```

## lz4-060 — Give a sequential stage its own thread next to the parallel one

### Generic form
Before:
```text
for j in 0..total:
  digest = hash(digest, input[j])         # workers wait for this
  submit(work, input[j])
waitAll()
```
After:
```text
for j in 0..total:
  pending[j] = 2                          # two users of this buffer
  submit(workThenRelease, j)
  submitInOrder(hashThenRelease, j)       # one thread, first in first out
waitAll()
# each release: pending[j] - 1, and the buffer is reusable at 0
```

## lz4-061 — Derive the worker count from a memory budget by searching a cost model

### Generic form
Before:
```text
workers = cores                          # 166 cores: 166 sets of buffers
```
After:
```text
low = 1;  high = max(cores, 1)           # memory(w) never decreases
while low < high:
  mid = low + div(high - low + 1, 2)
  if memory(mid) <= budget: low = mid
  else: high = mid - 1
workers = low                            # by design, may be below cores
```

## lz4-064 — Hand work to others before doing your own share of the bookkeeping

### Generic form
Before:
```text
copyInto(job, piece)
digest = hash(digest, piece)       # worker idle meanwhile
submit(job)
```
After:
```text
copyInto(job, piece)
submit(job)                        # worker starts now
digest = hash(digest, piece)       # reads piece, not the job
```

## lz4-065 — Process the complete items of an unfinished block as they arrive

### Generic form
Before:
```text
for each c in chunks:
  append(buffer, c)
while hasItem(buffer):                # only once everything is there
  emit(takeItem(buffer))
```
After:
```text
for each c in chunks:
  append(buffer, c)
  while hasItem(buffer):              # stops before a partial item
    emit(takeItem(buffer))
```

## lz4-067 — Keep buffer addresses and file positions equal modulo the page size

### Generic form
Before:
```text
pos = HEADER                            # header already consumed
loop:
  got = readFile(buf, 0, BIG)           # file position is off by 4
  process(buf, 0, got)
  pos = pos + got
  if got < BIG: break
```
After:
```text
pos = HEADER                            # buf starts on a page boundary
loop:
  at = pos mod BIG                      # BIG is a multiple of the page
  got = readFile(buf, at, BIG - at)     # ends on a multiple of BIG
  process(buf, at, got)
  pos = pos + got
  if got < BIG - at: break
```

## lz4-068 — Map the input file so that workers read it in place

### Generic form
Before:
```text
while more(file):
  read(file, buffer, JOB)               # kernel to user copy
  copyInto(job.input, buffer)           # second copy, same thread
  submit(job)
```
After:
```text
view = map(file)
for start in 0..size(file) step JOB:
  submit(address view + start, length up to JOB)   # no copy at all
  release pages far behind the oldest running job  # only a hint
```

## lz4-069 — Pack two usually small fields into one byte, with an escape for large values

### Generic form
Before:
```text
# one byte per field, plus extension bytes from 255 up
o = putNumber(out, o, lenA, 255)
o = putNumber(out, o, lenB, 255)
```
After:
```text
# smaller output, by design: 1 byte when both are below 15
out[o] = min(lenA, 15) * 16 + min(lenB, 15)
o = o + 1
if lenA >= 15: o = putRest(out, o, lenA - 15)     # 255, 255, ..., rest
if lenB >= 15: o = putRest(out, o, lenB - 15)
```
