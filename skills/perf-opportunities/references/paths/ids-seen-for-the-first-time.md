# Ids seen for the first time

Problem: List the different ids of a sequence in the order in which they first appear.

Search words: unique, distinct

## Versions

- **A**: a hash table with a quick hash (one multiplication), grown from 16 slots
- **B**: the hash set of the standard library with its slow, seeded hash
- **C** `skia-017`: ids below 512 are answered from 16 words of bits, all others from the hash table
- **D** `duckdb-001`: smallest and largest id found first, then one bit for each id between them; the hash table only if they lie more than a million apart
- **E** `croaring-001`: ids below 65,536 in pages of 512 bits that are made at the first use, all others in the hash table

## Go straight to

- shape: nearly all ids below 512; size: up to about 500 ids: **C** (`skia-017`). Gain over A 2.4-6.2x, B 4.4-9.3x, D 0.97-2.1x, E 1.29-2.5x.
- shape: nearly all ids below 512; size: 20,000 ids: **D** (`duckdb-001`). Gain over A 0.76-1.76x, B 7.5-12x, C 0.88-1.34x, E 1.25-1.57x. Slower than A in "letters, 20000 items, ns per item" (compiled for plain x86-64), C in "letters, 20000 items, ns per item" (compiled with AVX-512).
- shape: ids up to about 65,000: **D** (`duckdb-001`). Gain over A 1.96-7.2x, B 2.6-13x, C 2.0-7.5x, E 1.28-2.3x.
- shape: ids spread over 32 bits: **A**. Gain over B 1.28-1.81x, C 1.02-1.12x, D 1.00-1.03x, E 0.99-1.12x.
- Anything else: **D** (`duckdb-001`), the best over all measured cases without special needs. Gain over A 0.76-7.2x. Slower than A in "letters, 20000 items, ns per item" (compiled for plain x86-64).

## Notes

- See the path `ids-of-a-few-lists-without-repeats` if the ids come as a few short lists that have no repeats of their own.
- D reads the whole sequence once before the first answer. If the ids arrive one by one, take C or E.
- The own table of A, C, D and E marks an empty slot with the largest number of 32 bits, so that number cannot be an id there.
- The quick hash has no seed: if strangers choose the ids, they can make A slow, and also C, D and E where they use the table.
