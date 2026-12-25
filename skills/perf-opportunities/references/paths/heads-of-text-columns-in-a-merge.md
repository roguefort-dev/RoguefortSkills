# Heads of text columns in a merge

Problem: Merge several sorted columns of texts into one order; equal texts keep the order of the inputs.

Search words: k-way merge, loser tree, merge sort

## Versions

- **A**: a binary heap of the inputs; each comparison loads both texts and asks first "equal", then "less"
- **B** `tigerbeetle-003`: a tree of losers, with the same two questions
- **C** `tigerbeetle-003` + `postgresql-011`: a tree of losers, one comparison that answers less, equal or greater
- **D** `tigerbeetle-003` + `postgresql-011` + `pebble-047`: the same, and address and length of the current text stand in the cursor of each input
- **E** `tigerbeetle-003` + `postgresql-011` + `pebble-047` + `pebble-021`: the same, and its first eight bytes as a number, which are compared first
- **F** `postgresql-011` + `pebble-047`: a binary heap with the current text in the cursor and one comparison

## Go straight to

- shape: the first bytes of the texts differ: **E** (`tigerbeetle-003` + `postgresql-011` + `pebble-047` + `pebble-021`). Gain over A 1.95-3.5x, B 1.96-2.4x, C 1.49-2.0x, D 1.33-1.58x, F 1.30-1.81x.
- shape: the texts share their first 30 bytes: **D** (`tigerbeetle-003` + `postgresql-011` + `pebble-047`). Gain over A 1.61-2.1x, B 1.44-1.65x, C 0.96-1.24x, E 0.90-1.04x, F 0.94-1.23x. Slower than E in "4 inputs, same first 30 bytes" (compiled for plain x86-64).
- shape: a few different texts, repeated often; size: about 4 inputs:
  - Compiled for plain x86-64: **F** (`postgresql-011` + `pebble-047`). Gain over A 1.35x, B 1.56x, C 1.26x, D 1.04x, E 0.94x.
  - Compiled with AVX-512 allowed: **D** (`tigerbeetle-003` + `postgresql-011` + `pebble-047`). Gain over A 2.0x, B 1.74x, C 1.21x, E 1.11x, F 1.18x.
- shape: a few different texts, repeated often; size: about 64 inputs: **F** (`postgresql-011` + `pebble-047`). Gain over A 1.33-1.51x, B 3.9-4.2x, C 2.4-3.2x, D 1.62-1.81x, E 1.66-1.80x.
- Anything else: **E** (`tigerbeetle-003` + `postgresql-011` + `pebble-047` + `pebble-021`), the best over all measured cases without special needs. Gain over A 0.80-3.5x. Slower than A in "64 inputs, 50 different texts" (compiled with AVX-512).

## Notes

- See the path `merge-rows-of-many-columns` if the copying of the columns takes the time.
- See the path `merge-sorted-inputs` if the keys are numbers.
- The eight bytes must be read as a number with the first byte on top, with zeros behind a shorter text. If the numbers are equal, the whole texts are still compared, and an input at its end still has to lose.
- Texts are compared by their bytes. For the order of a language, the bytes must be those of a sort key.
- D, E and F keep the address of a text, so its block must stay in memory until the input moves on.
