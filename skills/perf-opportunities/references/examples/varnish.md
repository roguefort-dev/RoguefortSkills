# Before/after examples for varnish cards (1 cards)

Each `## <card id>` section holds one or more examples. A "Generic form" example is language-neutral pseudocode of the technique; the others are real changes, cut down to the lines that show the technique and distilled from the cited commits, not verbatim. Fetch one card's examples with:
awk '/^## varnish-NNN /{p=1;print;next} /^## /{p=0} p' varnish.md

## varnish-073 — Approximate LRU: rate-limit recency moves and skip them when the lock is busy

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
