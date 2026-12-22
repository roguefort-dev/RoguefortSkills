# Before/after examples for seastar cards (1 cards)

Each `## <card id>` section holds one or more examples. A "Generic form" example is language-neutral pseudocode of the technique; the others are real changes, cut down to the lines that show the technique and distilled from the cited commits, not verbatim. Fetch one card's examples with:
awk '/^## seastar-NNN /{p=1;print;next} /^## /{p=0} p' seastar.md

## seastar-082 — Software-prefetch a batch of pointers ahead of processing

### Generic form
Before:
```text
for i in 0..n:
    sum += table.probe(q[i])
```
After:
```text
for i in 0..n:
    if i + D < n: prefetch(table.slot_address(q[i + D]))   // D tuned, here 8
    sum += table.probe(q[i])
```
