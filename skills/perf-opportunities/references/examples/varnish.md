# Before/after examples for varnish cards (4 cards)

Each `## <card id>` section holds one or more examples. A "Generic form" example is language-neutral pseudocode of the technique; the others are real changes, cut down to the lines that show the technique and distilled from the cited commits, not verbatim. Fetch one card's examples with:
awk '/^## varnish-NNN /{p=1;print;next} /^## /{p=0} p' varnish.md

## varnish-049 — Store the length with constant strings

### Generic form
Before:
```text
copy(out, o, word, 0, measure(word))
o = o + measure(word)
copy(out, o, sep, 0, measure(sep))
o = o + measure(sep)
```
After:
```text
n = wordLen[id];  m = sepLen            # measured once at start-up
copy(out, o, word, 0, n)
o = o + n
copy(out, o, sep, 0, m)
o = o + m
```

## varnish-108 — Accept approximate answers to stay off the lock: trylock-or-skip, rate-limited updates

### Generic form
Before:
```text
on hit(e):
    unlink(e); push_front(list, e)       // four pointer writes per hit
on evict():
    return pop_back(list)
```
After:
```text
on hit(e):
    if now - e.last_move > WINDOW and try_lock(list):
        e.last_move = now
        unlink(e); push_front(list, e)
        unlock(list)
on evict():
    return pop_back(list)
// the gain is avoided lock traffic; single-threaded it is no faster
```

## varnish-115 — Keep serial threads thin: push every movable step to the parallel workers

### Generic form
Before:
```text
for item in items:               // order dependent
  records[item] = parse(stream)
  masks[item]   = build_masks(records[item])
parallel for item in items:
  render(records[item], masks[item])
```
After:
```text
for item in items:
  records[item] = parse(stream)
parallel for item in items:
  masks[item] = build_masks(records[item])
  render(records[item], masks[item])
```

## varnish-158 — Lock only to reserve space; publish by writing the header last behind a barrier

### Generic form
Before:
```text
lock
p = write_pos;  write_pos += size
copy the record to p                     // copied while others wait
unlock
```
After:
```text
lock
p = write_pos;  write_pos += size        // only the reservation is locked
unlock
copy the payload to p + HEADER
store_release(header at p, tag)          // record becomes visible here
// readers load the header with acquire and stop at an empty one
// slightly slower for records of a few words
```
