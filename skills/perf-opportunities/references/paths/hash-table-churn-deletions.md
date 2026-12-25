# Hash table churn deletions

Problem: Keep an open-addressing table fast while entries are added and deleted all the time.

Search words: tombstone, open addressing, backward shift, linear probing

## Versions

- **A**: deleted slots are marked and not counted when the table decides to rebuild
- **B** `capnp-011`: deleted slots count as filled; the rebuild takes the size for the live entries
- **C** `capnp-011` + `hashbrown-017`: the same, but the table doubles if the live entries fill more than a third of the slots at a rebuild. Takes more memory.
- **D** `box2d-010`: no marks: later entries are shifted back

## Go straight to

- size: any: **C** (`capnp-011` + `hashbrown-017`). Gain over A 1.57-16x, B 1.01-1.58x, D 0.96-1.53x.
  - If memory is tight: **D** (`box2d-010`). Gain over A 1.30-12x, B 0.66-1.38x. Slower than B in "live 5000 lookups/op 1" (compiled for plain x86-64).

## Notes

- See the path `hash-table-nearly-full` if the table must stay nearly full.
- See the path `holes-in-bucket-chains` if the table has buckets that are chained when full.
- The table without marks (D) is the best way for large tables with many look-ups; with a few thousand entries counting the marks (B) is faster.
- A must always keep one empty slot, or the search for an absent key never ends.
- A, B and C need two values that are no keys, for empty and for deleted.
- D moves entries when one is deleted: keep no pointers into the table, and do not delete while you loop over it.
