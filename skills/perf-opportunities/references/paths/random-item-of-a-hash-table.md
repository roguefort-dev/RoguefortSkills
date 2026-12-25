# Random item of a hash table

Problem: Pick one random item from a hash table whose buckets hold up to 7 items; many buckets may be empty.

Search words: rejection sampling, uniform, srandmember, bias

## Versions

- **A**: a random bucket, and from there on to the next one that is not empty; then a random item of it. Not if every item must have the same chance.
- **B** `valkey-004`: a new random bucket until one is not empty; then a random item of it. Not if every item must have the same chance.
- **C** `redis-013`: from a random bucket on, up to 15 items are collected in the order of the table; one of them is chosen. Not if every item must have the same chance.
- **D** `valkey-004`: all items of new random buckets are collected until there are 9; one of them is chosen. Not if every item must have the same chance.
- **E**: a random place among all places of all buckets; if it is empty, a new place

## Go straight to

- use: time counts: **B** (`valkey-004`). Gain over A 0.57-2754x, C 3.9-12x, D 3.4-9.9x, E 1.34-8.7x. Slower than A in "1 item in 20 buckets, 1048576 buckets, one item" (compiled for plain x86-64).
  - If every item must have the same chance: **E**.
- use: chances as equal as possible (fewest times fair): **E**. Gain over A 4.6-298x, B 1.07-3.8x, C 1.70-4.1x, D 1.00-1.04x. The count is how often the luckiest item came, against a fair share; for a draw that is exactly even it shows only chance.

## Notes

- See the path `several-items-of-a-hash-table` if several different items are wanted at once.
- Every version runs for ever in an empty table: test the number of items first.
- With one bucket in twenty in use, or fewer, the search for a filled place takes most of the time: make such a table smaller.
- The exact version needs the same number of places in each bucket, so items in overflow chains have to be counted in another way.
- Not exactly the same result: within the chance of each item: only the last version gives every item exactly the same one.
