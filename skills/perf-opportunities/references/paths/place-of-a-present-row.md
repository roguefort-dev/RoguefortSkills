# Place of a present row

Problem: Only the values of present rows are stored, close together; find the place of a row's value.

Search words: rank, popcount, sparse

## Versions

- **A**: a sorted list of the present rows, searched by halving
- **B** `croaring-003`: the same list; the search goes on from the last place with doubled steps
- **C** `croaring-003` + `pebble-013`: the same, and after a miss the next present row is remembered
- **D** `pebble-041`: a bitmap, and a count of the ones before every 512 bits
- **E** `pebble-041`: a bitmap with the count of the ones before it beside each word
- **F** `croaring-030`: a bitmap; the count is carried from one question to the next
- **G** `croaring-001`: chunks of 65,536 rows, each a sorted list or a bitmap with counts

## Go straight to

- order: rows at random; use: speed counts: **E** (`pebble-041`). Gain over A 11-42x, D 0.85-4.6x, G 1.88-13x. Slower than D in "0.1% present, random rows, ns per question" (compiled with AVX-512).
- order: rows rising, about every 3rd one asked; use: speed counts: **E** (`pebble-041`). Gain over A 7.8-23x, B 1.17-3.2x, C 0.80-3.5x, D 1.05-2.5x, F 0.98-1.61x, G 1.67-13x. Slower than C in "0.1% present, every 3th row, ns per question" (compiled with AVX-512).
- order: rows rising, far apart; use: speed counts: **E** (`pebble-041`). Gain over A 13-68x, B 2.3-60x, C 2.3-60x, D 1.05-2.2x, F 4.5-14x, G 1.65-14x.
- use: the memory for the index counts (fewest bits): **G** (`croaring-001`). Gain over D 1.03-56x, E 1.93-105x.
- Anything else: **E** (`pebble-041`), the best over all measured cases without special needs. Gain over A 7.8-68x.

## Notes

- See the path `values-alive-at-each-block` if large sets with few members are joined.
- The versions that go on from the last place (B, C and F) need questions in rising order.
