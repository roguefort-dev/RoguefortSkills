# Keys that agree in the low bits

Problem: Look up numbers in an open-addressing table with a power of two as size.

Search words: linear probing, cache line, probing, hash function

## Versions

- **A**: the number itself is the hash; high bits come in only after the first jump
- **B** `cpython-006`: the number itself is the hash; high bits are mixed in before the first jump
- **C** `rocksdb-135`: the number itself is the hash; some neighbouring slots are tried before each jump
- **D** `box2d-010`: the number itself is the hash; only neighbouring slots are tried
- **E** `abseil-004`: the number itself is the hash; steps of 1, 2, 3 ... slots
- **F** `meshopt-006` + `rocksdb-135`: high bits are folded down and multiplied, then neighbouring slots

## Go straight to

- shape: low bits that differ (numbers in a row, or up to tens of thousands of random numbers): **A**. Gain over B 0.97-1.02x, C 0.85-1.26x, D 0.86-0.97x, E 0.93-1.84x, F 1.11-1.69x. Slower than C in "1000000 keys, numbers in a row" (compiled for plain x86-64), D in "1000000 keys, numbers in a row" (compiled with AVX-512).
- shape: random numbers; size: about a million keys: **F** (`meshopt-006` + `rocksdb-135`). Gain over A 1.45-1.48x, B 1.38-1.47x, C 1.08-1.19x, D 1.09-1.12x, E 1.19-1.22x.
- shape: low bits that agree (multiples of a power of two, whole numbers stored as floats, pairs with a small second part): **F** (`meshopt-006` + `rocksdb-135`). Gain over A 1.04-3.3x, B 0.98-3.8x, C 2.0-8.6x, D 3.2-8.3x, E 1.16-9.1x.
- Anything else: **F** (`meshopt-006` + `rocksdb-135`), the best over all measured cases without special needs. Gain over A 0.59-3.3x. Slower than A in "100 keys, numbers in a row" (compiled for plain x86-64).

## Notes

- One number marks an empty slot: it cannot be stored as a key.
