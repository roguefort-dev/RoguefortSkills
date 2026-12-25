# Numbers for large sets

Problem: Give each different set of bits a number, in the order of first appearance.

Search words: intern, lexer

## Versions

- **A**: an ordered map with the whole set as key; the key is copied first, and there are two searches
- **B** `duckstation-244`: an ordered map; the set is looked up first and copied only if it is new
- **C** `dolphin-055`: a hash map with the slow, safe hash of the library; the key is copied first
- **D** `dolphin-055`: a hash map with a fast hash over 8 bytes at a time, from 512 bits on in four rows side by side; the key is copied first
- **E** `dolphin-055`: a hash map with a fast hash; up to three searches for each set, no copy of a known one
- **F** `dolphin-055` + `duckstation-244`: a hash map with a fast hash; the set is looked up first and copied only if it is new
- **G** `dolphin-055` + `redis-001`: a table of its own: one search finds the number or the free slot, and the sets lie side by side in one array
- **H** `dolphin-055` + `redis-001` + `duckdb-094`: the same, but the set is compared with the one before it first

## Go straight to

- size: sets of up to about 1,000 bits: **G** (`dolphin-055` + `redis-001`). Gain over A 4.9-11x, B 2.2-6.2x, C 4.2-7.9x, D 2.8-4.7x, E 1.84-4.0x, F 1.22-3.6x, H 0.93-1.19x.
- size: sets of about 8,000 bits; shape: the sets differ in their first words; hits: most sets are new:
  - Compiled for plain x86-64: **H** (`dolphin-055` + `redis-001` + `duckdb-094`). Gain over A 4.2x, B 1.89x, C 7.7x, D 3.8x, E 4.6x, F 3.7x, G 1.12x.
  - Compiled with AVX-512 allowed: **G** (`dolphin-055` + `redis-001`). Gain over A 2.6x, B 2.1x, C 8.8x, D 4.0x, E 4.7x, F 3.7x, H 1.01x.
- size: sets of about 8,000 bits; shape: the sets differ only near their end: **G** (`dolphin-055` + `redis-001`). Gain over A 10-11x, B 3.9-4.1x, C 4.5-5.3x, D 2.5-2.6x, E 2.2x, F 1.22-1.25x, H 1.11-1.13x.
- order: a set is mostly equal to the one before: **H** (`dolphin-055` + `redis-001` + `duckdb-094`). Gain over A 5.3-11x, B 2.0-5.4x, C 11-16x, D 6.7-7.6x, E 3.0-6.7x, F 2.2-4.0x, G 1.20-2.9x.
- size: sets of about 8,000 bits; shape: the sets differ in their first words; hits: 9 sets in 10 are known: **B** (`duckstation-244`). Gain over A 2.5-2.6x, C 5.8-6.6x, D 3.2x, E 2.8x, F 1.55-1.58x, G 1.25-1.31x, H 1.26-1.31x.
- Anything else: **G** (`dolphin-055` + `redis-001`), the best over all measured cases without special needs. Gain over A 1.86-11x.

## Notes

- An ordered map stops comparing at the first word that differs, while a hash reads the whole set.
- If the sets come from strangers, the fast hash can be attacked. Give it a secret seed.
- The numbers were given in many runs, one after the other. G and H kept their large array from run to run. A table that is made only once also pays for the growth of that array.
