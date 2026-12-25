# Sort few small items

Problem: Sort groups of 2 to 8 items by a 32-bit float; each item also holds a 32-bit number.

Search words: sorting network, insertion sort, bvh, small sort

## Versions

- **A**: the sort of the library is called for each group
- **B** `dav1d-004`: insertion sort
- **C** `kfr-021`: a fixed list of compare-and-exchange steps for each group size; key and number are exchanged with a mask made in plain code
- **D** `kfr-021`: key and number are packed into one 64-bit number, and the same steps are done with minimum and maximum. Not if a key can be negative or missing (NaN).
- **E** `highway-006`: the same packed numbers, sorted by insertion. Not if a key can be negative or missing (NaN).
- **F** `embree-044` + `kfr-021`: the last 3 bits of each key are replaced by the place of the item; the fixed steps sort these 32-bit numbers, then the items are fetched. Not exact. Not if a key can be negative or missing (NaN).
- **G** `kfr-021`: as C, but all items of a group lie in vector registers, and the mask comes from a vector comparison (SSE2)

## Go straight to

- size: groups of 3; order: random: **D** (`kfr-021`). Gain over A 3.8-6.0x, B 6.0-9.5x, C 1.06-3.3x, E 1.97-2.7x, F 1.39-2.1x, G 0.92-1.35x.
  - If a key can be negative or missing (NaN):
    - Compiled for plain x86-64: **G** (`kfr-021`). Gain over A 4.1x, B 6.5x, C 3.6x.
    - Compiled with AVX-512 allowed: **C** (`kfr-021`). Gain over A 5.6x, B 8.9x, G 1.27x.
- size: groups of 4; order: random:
  - Compiled for plain x86-64: **C** (`kfr-021`). Gain over A 5.9x, B 9.2x, D 1.36x, E 6.1x, F 1.48x, G 1.25x.
  - Compiled with AVX-512 allowed: **D** (`kfr-021`). Gain over A 7.9x, B 13x, C 1.25x, E 8.2x, F 1.94x, G 1.54x.
    - If a key can be negative or missing (NaN): **C** (`kfr-021`). Gain over A 6.3x, B 10x, G 1.23x.
- size: groups of 5 to 8, all of the same size; order: random:
  - Compiled for plain x86-64: **C** (`kfr-021`). Gain over A 5.1-6.0x, B 7.1-9.3x, D 1.18-1.25x, E 4.8-6.0x, F 1.26-1.39x, G 1.50-1.60x.
  - Compiled with AVX-512 allowed: **G** (`kfr-021`). Gain over A 3.7-4.1x, B 5.4-6.5x, C 1.36-1.49x, D 1.40-1.57x, E 3.5-4.3x, F 0.90-1.08x.
- size: groups of 2 to 8, sizes mixed; order: random: **G** (`kfr-021`). Gain over A 2.4-2.7x, B 3.0-3.3x, C 1.45-1.70x, D 1.16-1.25x, E 2.5-2.7x, F 1.01-1.17x.
- order: sorted, or two neighbours exchanged: **A**. Gain over B 0.93-1.38x, C 0.89-2.4x, D 0.78-2.6x, E 1.19-2.2x, F 1.13-1.73x, G 0.98-1.87x. Slower than C in "3 items, nearly sorted, ns per group" (compiled with AVX-512), D in "4 items, nearly sorted, ns per group" (compiled with AVX-512).
- Anything else: **G** (`kfr-021`), the best over all measured cases without special needs. Gain over A 0.54-5.1x. Slower than A in "6 items, nearly sorted, ns per group" (compiled for plain x86-64).

## Notes

- See the path `short-lists-by-falling-score` if the lists are sorted by falling score and may have more than 8 items.
- See the path `visit-hit-children` if the items are the children of a tree node that a ray hits.
- See the path `list-that-changed-a-little` if the list was in order before and only one or two items moved.
- F takes keys that differ only in their last 3 bits as equal.
- A mask in plain code, as in C, does not guarantee code without a branch: with 3 items C still took longer on random keys than on sorted ones in the plain build. Time it with keys in random order, for each size.
- C, D, F and G need a list of steps for each size. A size without a list falls back to insertion with its branches.
- With a missing number (NaN) as a key B, C and G give a wrong order; A puts it at the end, or at the start if its sign bit is set.
- Not exactly the same result: within the order of items with equal keys, which only B keeps.
