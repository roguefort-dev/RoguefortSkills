# Table of recent positions

Problem: A compressor (Snappy) remembers for each word of four bytes where it stood last; the table is cleared for each block of up to 64 KB.

Search words: lz77, hash table, match finder, 16-bit, hash function

## Versions

- **A**: a hash map of the library from the word to its last place
- **B**: an exact table with open addressing; each slot holds the word and the place
- **C** `zstd-001`: one slot for each hash, with the word and the place; a new word replaces the old one
- **D** `zstd-001`: one slot for each hash with a place of 8 bytes; an empty mark is tested, and the word is compared in the data
- **E** `zstd-001` + `sqlite-103`: the same without a mark: zero is place 0, and the comparison with the data decides
- **F** `zstd-001` + `sqlite-103`: the same with places of 4 bytes
- **G** `zstd-001` + `snappy-066`: places of 2 bytes, an empty mark is tested. Not if a block can be longer than 64 KB.
- **H** `zstd-001` + `snappy-066` + `sqlite-103`: places of 2 bytes, zero is place 0. Not if a block can be longer than 64 KB.
- **I** `zstd-001` + `lz4-048` + `sqlite-103`: places of 2 bytes, and twice as many slots. Not if a block can be longer than 64 KB.
- **J** `zstd-001` + `zstd-047` + `highway-018`: more bits of the hash stand beside the place and are compared first. Not if a block can be longer than 64 KB.
- **K** `zstd-001` + `libdeflate-070` + `snappy-066`: two places of 2 bytes in each slot, the newer one in front. Not if a block can be longer than 64 KB.

## Go straight to

- use: speed counts: **H** (`zstd-001` + `snappy-066` + `sqlite-103`). Gain over A 1.19-3.4x, B 1.31-6.5x, C 1.06-2.8x, D 1.10-2.7x, E 1.08-2.7x, F 1.03-1.57x, G 0.98-1.85x, I 1.01-1.57x, J 1.02-1.83x, K 1.01-1.15x.
  - If a block can be longer than 64 KB: **F** (`zstd-001` + `sqlite-103`). Gain over A 0.82-3.1x, B 0.97-5.6x, C 0.98-1.79x, D 0.99-1.87x, E 0.98-1.73x. Slower than A in "long runs, 4 KB, ns per KB" (compiled for plain x86-64).
- use: the size of the output counts; shape: text or records (fewest percent): **A**. Gain over B 1.00x, C 1.00-1.05x, D 1.00-1.05x, E 1.00-1.05x, F 1.00-1.05x, G 1.00-1.05x, H 1.00-1.05x, I 1.00-1.02x, J 1.00-1.05x, K 1.00-1.04x.

## Notes

- See the path `matches-that-save-more` if better matches are the question.
- See the path `table-cleared-for-every-input` if clearing the table costs too much for small inputs.
- See the path `positions-indexed-after-a-match` if the table is settled, and it is open which positions are entered.
- See the path `slot-for-a-word-in-a-match-table` if the table is an array already, and the place of a word in it is worked out.
- Without an empty mark, place 0 must hold real data and every candidate must be compared with the data.
- Place 65,535 of a block of 64 KB must not be taken for the empty mark in G.
- Not exactly the same result: within the size of the output; each output decodes to the same bytes.
