# Texts for known numbers

Problem: Give the text for one of about a thousand numbers, such as error numbers, that are all known when the program is built.

Search words: perfect hash, string table, sparse

## Versions

- **A**: a hash map is filled at every start of the program
- **B** `curl-012`: a constant table of numbers and pointers to the texts, sorted; binary search
- **C** `curl-012` + `ffmpeg-144`: a sorted constant table; number and place of the text in one pool share a word of 32 bits
- **D** `curl-012` + `ffmpeg-144`: the same, and the search always takes the same number of steps, without a branch
- **E** `fmt-024` + `ffmpeg-144`: a constant hash table with open addressing and at least twice as many slots as numbers; places in the pool
- **F** `haproxy-009` + `ffmpeg-144`: a constant table without collisions, found at build time: a first hash picks a seed, the second one the slot; places in the pool

## Go straight to

- use: many lookups in a program that runs on, tables in the cache: **A**. Gain over B 6.3-11x, C 6.4-11x, D 3.8-5.0x, E 1.53-2.1x, F 0.99-1.11x.
- use: a whole run of a program with up to 10,000 lookups, its start included: **F** (`haproxy-009` + `ffmpeg-144`). Gain over A 1.02-1228x, B 4.7-8.7x, C 4.5-8.5x, D 2.3-4.1x, E 1.06-1.45x.
- use: the bytes in the program file count (fewest bytes): **C** (`curl-012` + `ffmpeg-144`). Gain over A 4.2x, B 2.5x, D 1.00x, E 1.12x, F 1.14x.
- use: a lookup now and then, tables not in the cache: **B** (`curl-012`). Gain over A 1.58-1.65x, C 1.47-1.48x, D 3.2-3.3x, E 1.25-1.26x, F 1.83-1.84x.
- Anything else: **F** (`haproxy-009` + `ffmpeg-144`), the best over all measured cases without special needs. Gain over A 0.86-1228x. Slower than A in "tables not in the cache, for each lookup" (compiled for plain x86-64).

## Notes

- See the path `scattered-cases` if each number leads to a piece of code and not to a text.
- See the path `text-for-a-result-code` if the numbers are few and lie close together.
- Tables that are not in the cache were pushed out line by line before each round, and each lookup waited for the one before. B has the length of the text beside the pointer; the others must read it from the pool first.
- From about 10,000 lookups on, the time to fill the hash map of A hardly counts any more.
- The hash map of A was measured with a cheap hash; the safe hash of a library is slower.
- Tables with pointers must be patched by the loader if the program can lie at any address; tables with places in a pool need nothing at the start.
- In the whole runs of a program the constant tables were in the cache.
