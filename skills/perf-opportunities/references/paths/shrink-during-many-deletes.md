# Shrink during many deletes

Problem: Delete many keys of an open hash table in one go; the table is allowed to get smaller.

Search words: bulk delete, rehash, rebuild, tombstone

## Versions

- **A**: after each delete the table is tested, and halved if it is nearly empty
- **B**: after each delete the table is tested, and gets the size that fits
- **C** `redis-030`: the deletes only count; one test at the end gives the table the size that fits
- **D**: the table keeps its size. Takes more memory.

## Go straight to

- rate: 60% of the keys are deleted: **A**. Gain over B 0.98-1.00x, C 0.97-1.00x, D 0.96-1.00x.
- rate: 99% of the keys are deleted: **D**. Gain over A 1.46-2.2x, B 1.44-2.1x, C 1.08-1.19x.
  - If memory is tight: **C** (`redis-030`). Gain over A 1.35-1.87x, B 1.33-1.79x.
- Anything else: **C** (`redis-030`), the best over all measured cases without special needs. Gain over A 1.00-1.87x.

## Notes

- See the path `inserts-while-a-table-shrinks` if the shrink is spread over later calls.
- C holds the large table until the end of the deletes.
- D is the lower limit for the time, but walking through the nearly empty table later costs as much as before the deletes. This was not timed.
- With 60% deleted no version made the table smaller, as it does so only below an eighth of its places. The times there show the cost of the tests alone.
