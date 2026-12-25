# Merge two hash tables

Problem: Add all entries of one hash table to another one that uses the same hash.

Search words: rehash, hash seed, aggregation

## Versions

- **A**: the entries are taken in slot order, and the target grows whenever it is too full
- **B** `clickhouse-002`: a sample of 256 keys tells how many are new; the target grows once before the first entry
- **C** `redis-085`: the target gets room for the sum of both sizes before the first entry
- **D** `clickhouse-080`: the target gets room for the size that the same job reached last time. Not if the same job has not run before, or its size changes much.
- **E**: the smaller table is added to the larger one, whichever is the target; the larger one becomes the result. Not if the added table must stay as it is.
- **F**: blocks of slots are taken in a scattered order, and the target grows on the way
- **G**: blocks of slots in a scattered order, and room for both sizes first

## Go straight to

- size: the added table is about 100 times as large as the target: **E**. Gain over A 58-3510x, B 32-550x, C 32-540x, D 32-549x, F 64-1240x, G 44-588x.
  - If the added table must stay as it is: **C** (`redis-085`). Gain over A 1.74-6.5x, B 1.00-1.04x, D 0.99-1.03x, F 1.71-2.3x, G 1.04-1.40x.
- size: both tables about equal; rate: tables at most half full: **A**. Gain over B 0.89-1.58x, C 0.88-2.1x, D 0.89-1.25x, E 0.98-1.02x, F 0.98-1.55x, G 0.94-2.7x. Slower than B in "100000 into 100000, 50% of the smaller in both" (compiled for plain x86-64), C in "100000 into 100000, 0% of the smaller in both" (compiled for plain x86-64), D in "100000 into 100000, 0% of the smaller in both" (compiled for plain x86-64).
- size: both tables about equal; rate: tables up to 7/8 full: **B** (`clickhouse-002`). Gain over A 0.88-266x, C 0.82-1.53x, D 0.87-1.01x, E 0.32-14x, F 0.92-6.1x, G 0.84-1.59x. Slower than A in "1750 into 1000, 100% of the smaller in both, up to 7/8 full" (compiled with AVX-512), C in "1750 into 1000, 100% of the smaller in both, up to 7/8 full" (compiled with AVX-512), D in "1750 into 1000, 50% of the smaller in both, up to 7/8 full" (compiled for plain x86-64), E in "1750 into 1000, 100% of the smaller in both, up to 7/8 full" (compiled with AVX-512), G in "1750 into 1000, 100% of the smaller in both, up to 7/8 full" (compiled with AVX-512).
- Anything else: **B** (`clickhouse-002`), the best over all measured cases without special needs. Gain over A 0.63-266x. Slower than A in "1000 into 1000, 100% of the smaller in both" (compiled for plain x86-64).

## Notes

- See the path `size-table-before-fill` if the keys come from rows and not from a second table.
- In slot order the keys come with rising hash values. If the target grows on the way, they pile up in one part of it, and in a table that may be 7/8 full the searches become extremely long.
- Room for both sizes is too much if most keys are in both tables; the sample avoids that.
- Another hash seed for each table takes the danger away, but then the slots of the two tables do not run side by side.
- If the added table is the smaller one, the first version already adds the smaller to the larger.
- Not exactly the same result: within the order of the slots; if the smaller table is added to the larger one, take care which value stays for a key that is in both.
