# Before/after examples for rocksdb cards (1 cards)

Each `## <card id>` section holds one or more examples. A "Generic form" example is language-neutral pseudocode of the technique; the others are real changes, cut down to the lines that show the technique and distilled from the cited commits, not verbatim. Fetch one card's examples with:
awk '/^## rocksdb-NNN /{p=1;print;next} /^## /{p=0} p' rocksdb.md

## rocksdb-133 — Software-pipeline batched probes: prefetch all, then probe

### Generic form
Before:
```text
for key in queries:
    sum += table.probe(key)                 // misses served one after another
```
After:
```text
for batch in queries, 16 at a time:
    for key in batch: prefetch(table.slot_address(key))
    for key in batch: sum += table.probe(key)
```
