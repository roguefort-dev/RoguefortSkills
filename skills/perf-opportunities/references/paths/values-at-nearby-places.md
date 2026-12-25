# Values at nearby places

Problem: Compute an expensive value for a place in space, where many queries fall into the same small cell.

Search words: spatial hashing, irradiance, hash table, quantize, radiance

## Versions

- **A**: the value is computed for each query
- **B** `polars-038`: a table with one place for each cell; a collision overwrites the old value
- **C** `bevy-050`: a flat table with 4 places for each cell of a round and check values of 32 bits; three places are tried, entries get old, and without a free place the value is computed and not stored. Not if two cells may never be mixed up.
- **D**: a hash map of the library with a fast hash; entries that were not used for four rounds are dropped
- **E**: the hash map behind one lock
- **F**: 64 hash maps, each behind a lock
- **G** `bevy-050`: the flat table with atomic words and without a lock. Not if two cells may never be mixed up. Not if a value does not fit into one atomic word.
- **H** `bevy-050`: the same with 16 places for each cell of a round. Not if two cells may never be mixed up. Takes more memory.

## Go straight to

- threads: 1: **D**. Gain over A 4.7-340x, B 1.28-39x, C 1.17-11x, H 0.97-1.48x.
- threads: 4; use: a value costs less than a tenth of a microsecond: **G** (`bevy-050`). Gain over A 3.0-5.6x, E 15-28x, F 3.3-5.5x.
  - If two cells may never be mixed up: **A**. Gain over E 4.5-5.1x, F 0.96-1.11x.
- threads: 4; use: a value costs a microsecond or more: **G** (`bevy-050`). Gain over A 51-82x, E 10-17x, F 2.6-3.5x.
  - If two cells may never be mixed up: **F**. Gain over A 19-24x, E 3.8-5.0x.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `value-missing-in-a-shared-cache` if a missing value must be computed only once or the keys are few and fixed.
- The point of view moved by one cell in each round and came back, so that old entries were asked for again.
- A flat table that is too small for the cells in use computes again and again; give it room for all cells of the last rounds. Emptying and ageing a large table costs time in each round, too.
- Not exactly the same result: within what the value changes inside a cell: every version but the first computes it for the centre of the cell.
