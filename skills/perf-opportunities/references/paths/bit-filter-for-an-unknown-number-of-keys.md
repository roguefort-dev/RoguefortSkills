# Bit filter for an unknown number of keys

Problem: Build a Bloom filter of the right size for a stream of keys whose number is known only at the end.

Search words: false positive

## Versions

- **A**: the hashes of all keys are kept in a list; at the end the filter is sized and filled
- **B** `lucene-104`: a large filter is filled first; at the end its parts are joined by OR into one of the right size
- **C** `scylladb-010`: a filter of a guessed size is filled; if the guess was wrong, the filter is built again from the keys. Not if the keys can be read only once.
- **D**: the filter is made in the right size and filled once. Not if the number of keys is not known before.

## Go straight to

- size: up to about 100,000 keys; rate: the first guess is wrong by about 4 times: **D**. Gain over A 1.11-2.3x, B 1.00-1.47x, C 1.82-2.0x.
  - If the number of keys is not known before: **B** (`lucene-104`). Gain over A 1.09-2.2x, C 1.25-1.97x.
- size: up to about 100,000 keys; rate: the first guess is wrong by 64 times: **D**. Gain over A 1.11-2.1x, B 1.78-19x, C 1.69-1.98x.
  - If the number of keys is not known before: **A**. Gain over B 1.60-9.1x, C 0.87-1.73x. Slower than C in "100000 keys, 1 bits each, first filter 64 times too large" (compiled for plain x86-64).
- size: tens of millions of keys: **D**. Gain over A 1.03-1.22x, B 1.59-1.70x, C 1.22-1.74x.
  - If the number of keys is not known before: **A**. Gain over B 1.31-1.55x, C 1.12-1.43x.
- use: memory while building counts; rate: the first guess is about 4 times too large (fewest bytes): **D**. Gain over A 4.9-7.1x, B 5.0-65x.
  - If the number of keys is not known before: **A**. Gain over B 0.70-13x. Slower than B in "100000 keys, 1 bits each, first filter 4 times too large, memory while building" (compiled for plain x86-64).
- use: memory while building counts; rate: the first guess is 64 times too large (fewest bytes): **D**. Gain over A 4.9-7.1x, B 65x.
  - If the number of keys is not known before: **A**. Gain over B 9.2-13x.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `size-of-a-filter-from-an-estimate` if there is an estimate that can be wrong.
- The parts can be joined only if the sizes are powers of two and a place is the hash under a mask.
- The first filter of B must be at least as large as the right one: it can be made smaller at the end, not larger.
- C was measured with a first filter that was too small and is always built twice; with a good guess it costs the same as D.
