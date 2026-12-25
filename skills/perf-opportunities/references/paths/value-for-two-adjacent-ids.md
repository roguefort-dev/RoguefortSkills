# Value for two adjacent ids

Problem: For every two neighbours of a sequence, find the value that belongs to this pair of ids; most ids have a list of second ids with values, and most pairs have none.

Search words: kerning, font, opentype, bloom filter, digest

## Versions

- **A**: each first id has its own list; it is walked from the start
- **B**: each first id has its own list; a binary search in it
- **C**: a binary search over all pairs in one sorted list
- **D**: a table of 64 x 64 bits says whether a pair can exist; then as C
- **E** `harfbuzz-003`: a word for each first id with a bit for the lowest 5 bits of its second ids is asked first; then the list is walked
- **F** `harfbuzz-003`: the same word, then a binary search in the list
- **G** `harfbuzz-003`: three words for each first id, made from different bits of the second id; then a binary search in the list
- **H** `dolphin-125`: both ids joined to one key in a hash table
- **I** `sqlite-033`: a Bloom filter over all pairs is asked first; then as C
- **J** `duckdb-001`: an array with a place for every first and every second id. Not if there are more than some hundred first or second ids, or their numbers have large gaps. Takes more memory.

## Go straight to

- shape: 500 second ids, but only 1 first id in 12 has a list: **E** (`harfbuzz-003`). Gain over A 1.21-2.5x, B 1.32-3.0x, C 12-26x, D 2.6-2.8x, F 1.09-1.14x, G 1.14-1.22x, H 5.3-11x, I 2.5-2.8x, J 0.89-1.13x. Slower than J in "6 of 500, only 1 first id in 12 has a list in a list, 90% follow a list, ns per pair" (compiled with AVX-512).
- shape: 500 second ids, and each first id has a list: **J** (`duckdb-001`). Gain over A 2.6-16x, B 3.9-14x, C 12-39x, D 8.9-34x, E 1.97-14x, F 2.3-13x, G 2.1-13x, H 2.2-6.5x, I 3.8-31x.
  - If there are more than some hundred first or second ids, or their numbers have large gaps: **H** (`dolphin-125`). Gain over A 1.17-2.9x, B 1.72-2.9x, C 4.9-6.9x, D 3.9-7.3x, E 0.49-2.9x, F 0.59-2.9x, G 0.39-2.8x, I 0.61-7.0x. Slower than E in "5 of 500 second ids in a list, 2% follow a list, ns per pair" (compiled for plain x86-64), F in "5 of 500 second ids in a list, 2% follow a list, ns per pair" (compiled for plain x86-64), G in "5 of 500 second ids in a list, 2% follow a list, ns per pair" (compiled for plain x86-64), I in "5 of 500 second ids in a list, 2% follow a list, ns per pair" (compiled for plain x86-64).
- shape: 60,000 second ids; hits: 2 of 100 pairs have a value: **I** (`sqlite-033`). Gain over A 2.5x, B 1.86-3.3x, C 8.0-11x, D 7.4-13x, E 1.56-1.61x, F 1.28-3.2x, G 0.80-3.1x, H 1.36-1.68x. Slower than G in "12 of 60,000 in a list, 2% follow a list, ns per pair" (compiled with AVX-512).
- shape: 60,000 second ids; hits: 30 to 90 of 100 pairs have a value: **H** (`dolphin-125`). Gain over A 1.29-1.82x, B 1.19-4.4x, C 4.3-9.2x, D 4.2-9.7x, E 1.07-1.84x, F 1.09-4.3x, G 0.98-4.5x, I 1.87-8.6x.
- Anything else: **G** (`harfbuzz-003`), the best over all measured cases without special needs. Gain over A 0.85-3.5x. Slower than A in "12 of 60,000 in a list, 90% follow a list, ns per pair" (compiled for plain x86-64).

## Notes

- See the path `rules-tried-in-order` if a pair leads to rules that must be tried one after the other.
- Measured with 500 first ids. Extra memory: 2 KB for the word, 12 KB for three words, 488 KB for the array over 500 x 500 ids, 4 KB to 4 MB for the hash table.
- A filter helps only where most pairs have no value: with 90 of 100 pairs in a list it gained little or nothing.
- J needs a mark for "no value"; here it is 0. Test the second id against the width of the array, or a larger one reads the value of another pair.
