# Sketch for each group

Problem: Estimate how many different values each of many groups has, with a sketch of 4,096 registers for each group.

Search words: hyperloglog, cardinality, sparse, distinct

## Versions

- **A**: each group owns its registers from its first row on
- **B** `croaring-013` + `redis-072`: each group begins with a list of its different hashes; when it holds more than 16, they go into registers
- **C** `redis-072`: the same with up to 128 hashes in the list
- **D** `redis-072`: a small hash table of up to 128 hashes in place of the list

## Go straight to

- size: a few different values in most groups; rate: each value comes only once: **C** (`redis-072`). Gain over A 9.0-9.4x, B 1.00x, D 1.26-1.32x.
- size: a few different values in most groups; rate: each value comes many times:
  - Compiled for plain x86-64: **D** (`redis-072`). Gain over A 2.4x, B 1.47x, C 1.46x.
  - Compiled with AVX-512 allowed: **C** (`redis-072`). Gain over A 2.8x, B 1.05x, D 1.15x.
- size: about 60 different values in a group:
  - Compiled for plain x86-64: **A**. Gain over B 1.32x, C 1.16x, D 1.21x.
  - Compiled with AVX-512 allowed: **C** (`redis-072`). Gain over A 1.20x, B 1.50x, D 1.44x.
- size: about 1,000 different values or more in a group: **A**. Gain over B 1.08-1.27x, C 1.11-1.99x, D 1.06-2.4x.
- use: memory counts; size: up to about 60 different values in a group (fewest bytes): **C** (`redis-072`). Gain over A 6.0-54x, B 1.00-6.0x, D 1.26-1.75x.
- Anything else: **C** (`redis-072`), the best over all measured cases without special needs. Gain over A 0.50-9.4x. Slower than A in "1000 groups of about 1000 rows" (compiled with AVX-512).

## Notes

- See the path `six-bit-counters-merged` if ready sketches are joined and their registers are packed.
- The list saves no memory in groups that outgrow it, and B is already past its list with 60 values.
- Estimate from the list itself while there is one: its length is the exact number of different hashes.
- The list is searched from its start for each row. With a limit of 512, where it is as large as the registers, groups with 1,000 rows took many times as long as with A.
- An exact set for each group was never clearly faster than the best of these, and much slower than A in groups with 1,000 rows or more.
- Not exactly the same result: within a few registers: B and C give exactly the registers of A, D can differ in single ones.
