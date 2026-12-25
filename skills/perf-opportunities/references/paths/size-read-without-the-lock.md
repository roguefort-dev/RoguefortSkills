# Size read without the lock

Problem: Under a lock, the weights of removed items are taken off a total that other threads read without the lock.

Search words: plain store, eviction, single writer

## Versions

- **A**: for each item a load and a store in the strongest order. Not if some writer changes the total without holding the lock.
- **B**: for each item one atomic subtraction in the strongest order
- **C** `rocksdb-166`: for each item one atomic subtraction in the weakest order
- **D** `jemalloc-157`: for each item a plain (relaxed) load and store. Not if some writer changes the total without holding the lock.
- **E** `jemalloc-157`: the total is loaded once, changed in a local variable and stored once at the end. Not if some writer changes the total without holding the lock.

## Go straight to

- size: one item for each lock: **D** (`jemalloc-157`). Gain over A 1.48-1.77x, B 1.49-1.70x, C 1.49-1.65x, E 0.99-1.40x.
  - If some writer changes the total without holding the lock: **C** (`rocksdb-166`). Gain over B 0.99-1.04x.
- size: 16 items or more for each lock: **E** (`jemalloc-157`). Gain over A 5.9-94x, B 5.7-81x, C 5.7-76x, D 1.12-12x.
  - If some writer changes the total without holding the lock: **C** (`rocksdb-166`). Gain over B 0.98-1.10x.
- Anything else: **C** (`rocksdb-166`), the best over all measured cases without special needs. Gain over A 1.00-1.55x.

## Notes

- The total must stay an atomic variable, so that readers never see half of a store.
- With one item D and E do the same work. Their different times beside two readers say nothing about the code.
- Writer and readers ran on cores that share their last cache.
- Not exactly the same result: within what a reader can see: in E the total changes only after a whole group.
