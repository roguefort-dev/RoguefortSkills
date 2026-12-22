# Before/after examples for aeron cards (3 cards)

Each `## <card id>` section holds one or more examples. A "Generic form" example is language-neutral pseudocode of the technique; the others are real changes, cut down to the lines that show the technique and distilled from the cited commits, not verbatim. Fetch one card's examples with:
awk '/^## aeron-NNN /{p=1;print;next} /^## /{p=0} p' aeron.md

## aeron-037 — Lay out fields by which thread uses them and how often

### Generic form
Before:
```text
Container:
  prev, next            # list links, rarely used
  remote_list           # written by other threads
  item_size, flags
  owner, free, used     # hot, spread over two lines
  local_free
```
After:
```text
Container:
  owner, free, used, local_free     # hot: allocate and free
  item_size, start_offset, capacity
  # next cache line
  remote_list                       # written by other threads
  prev, next, heap                  # slow path only
```

## aeron-047 — Reserve space in the destination and encode in place (claim, write, commit)

### Generic form
Before:
```text
tmp = array(max_out(n))
made = process(tmp, 0, input, n)
for i in 0..made:                 # extra copy
    append(queue, tmp[i])
```
After:
```text
start = length(queue)
reserve(queue, max_out(n))        # grow once if needed
made = process(queue, start, input, n)   # write in place
commit(queue, start + made)       # publish the real count
```

## aeron-070 — Replace loops and maths with a small precomputed table indexed by a bit intrinsic

### Generic form
Before:
```text
digits = 1
while v >= 10:
    v = v / 10; digits += 1
```
After:
```text
pow10 = [0, 10, 100, 1000, ...]
bits = WORD_BITS - leading_zeros(v | 1)
guess = (bits * 1233) >> 12          // bits * log10(2)
digits = guess + 1
if v < pow10[guess]: digits -= 1
```
