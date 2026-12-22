# Before/after examples for tokio cards (2 cards)

Each `## <card id>` section holds one or more examples. A "Generic form" example is language-neutral pseudocode of the technique; the others are real changes, cut down to the lines that show the technique and distilled from the cited commits, not verbatim. Fetch one card's examples with:
awk '/^## tokio-NNN /{p=1;print;next} /^## /{p=0} p' tokio.md

## tokio-004 — Keep an occupancy bitmap so searches skip empty candidates

### Generic form
Before:
```text
find():
    for i in 0..n:
        if queue[i] is not empty: return i
    return NONE
```
After:
```text
# bit i of mask is set exactly while queue[i] is not empty
find():
    for w in 0..ceilDiv(n, WORD):
        if mask[w] != 0:
            return w*WORD + countTrailingZeros(mask[w])
    return NONE
# push into an empty queue sets the bit
# the pop that empties a queue clears it
```

## tokio-016 — Signal a thread only if it is actually parked; coalesce repeated wakes into one

### Generic form
Before:
```text
post: publish(item);  kernel_post()           // even if the peer is running
```
After:
```text
post:
    publish(item)                    // sequentially consistent
    if exchange(parked, false): kernel_post()
consumer, when it finds nothing:
    store(parked, true)              // sequentially consistent
    if still nothing published:
        kernel_wait()
    else if not exchange(parked, false):
        kernel_wait()                // a post is on its way: consume it
```
