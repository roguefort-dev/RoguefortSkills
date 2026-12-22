# Before/after examples for envoy cards (1 cards)

Each `## <card id>` section holds one or more examples. A "Generic form" example is language-neutral pseudocode of the technique; the others are real changes, cut down to the lines that show the technique and distilled from the cited commits, not verbatim. Fetch one card's examples with:
awk '/^## envoy-NNN /{p=1;print;next} /^## /{p=0} p' envoy.md

## envoy-091 — For a handful of entries, use a linear MRU vector instead of a hash-based LRU

### Generic form
Before:
```text
node = hash_map.find(key)            // hash, bucket, pointer chase
if node: move_to_front(list, node); return node.value
if hash_map.size == 4: evict(list.tail)
value = make(key)
hash_map[key] = list.push_front(new Node(key, value))
return value
```
After:
```text
i = linear_find(recent, key)         // array of at most 4 entries, most recent first
if i not found:
    if recent.size < 4: append an empty slot
    i = recent.size - 1              // reuse the last slot, evicting the oldest
    recent[i] = (key, make(key))
rotate recent[0..i] right by one     // entry i moves to the front
return recent[0].value
```
