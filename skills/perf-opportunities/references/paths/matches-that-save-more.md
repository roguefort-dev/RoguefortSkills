# Matches that save more

Problem: Find matches for a fast compressor with tables of 32 KB in all.

Search words: lz4, hash table, match finder, lz77

## Versions

- **A**: one table with the last place of four bytes; the first match is taken
- **B** `lz4-002`: the key of the table is five bytes
- **C** `zstd-012`: a table with a key of eight bytes is asked first, then one of four bytes
- **D** `zstd-012`: the same, but both tables are kept up at every place, and the long one counts only if all eight bytes are equal
- **E** `zstd-012` + `zstd-005`: two tables; after a short match the long table is asked one place ahead
- **F** `snappy-006`: a match is extended backwards into bytes that were passed over
- **G** `zstd-012` + `zstd-005` + `snappy-006`: two tables, one place ahead, extended backwards
- **H** `zstd-005`: the match at the next place is taken if it gains more after the price of its distance
- **I** `zstd-002`: the distance of the last match is tried first
- **J** `libdeflate-070`: two places in each slot; the longer match is taken
- **K** `zstd-012` + `zstd-005` + `snappy-006`: both tables kept up, the next place compared by gain, extended backwards

## Go straight to

- use: time to compress: **A**. Gain over B 0.85-1.03x, C 1.03-1.21x, D 0.99-1.28x, E 0.99-1.18x, F 1.00-1.07x, G 1.08-1.31x, H 0.99-1.59x, I 0.91-1.13x, J 1.10-2.2x, K 1.14-1.58x. Slower than B in "text, compress, ns per KB" (compiled for plain x86-64).
- use: time to decode: **B** (`lz4-002`). Gain over A 0.99-1.35x, C 0.95-1.25x, D 0.93-1.25x, E 0.95-1.21x, F 0.97-1.27x, G 0.95-1.21x, H 0.94-1.35x, I 0.93-1.34x, J 0.90-1.29x, K 0.86-1.25x. Slower than J in "random, decode, ns per KB" (compiled for plain x86-64), K in "random, decode, ns per KB" (compiled for plain x86-64).
- use: size of the output; shape: text or records (fewest percent): **K** (`zstd-012` + `zstd-005` + `snappy-006`). Gain over A 1.06-1.08x, B 1.05-1.07x, C 1.04-1.08x, D 1.04-1.08x, E 1.03-1.07x, F 1.02-1.08x, G 1.02x, H 1.03-1.04x, I 1.06-1.08x, J 1.03-1.04x.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `table-of-recent-positions` if the question is what a slot of the table holds.
- See the path `positions-indexed-after-a-match` if there is one table, and only the positions inside a match are in question.
- Random bytes, long runs and short periods give nearly the same size with every version.
- Places of 16 bits in the tables hold for blocks of up to 64 KB.
- Not exactly the same result: within the size of the output; each output decodes to the same bytes.
