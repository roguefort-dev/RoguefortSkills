# Histograms joined while it pays

Problem: Join pairs of histograms as long as a joined code is cheaper, the best pair first.

Search words: clustering, huffman, priority queue, entropy, jpeg xl

## Versions

- **A**: before each join the gain of every pair is computed anew
- **B** `meshopt-033`: a queue of pairs; each entry holds version numbers, and entries of joined histograms are dropped when they come up
- **C**: a square of all gains is kept, a join renews one row and one column
- **D**: only the best partner of each histogram is kept
- **E** `brotli-013`: groups of 32 are reduced first, then what is left. Not exact.
- **F** `libvips-008`: one look at all pairs, then several of the best joins at once. Not exact.

## Go straight to

- size: about 30 histograms: **C**. Gain over A 4.1-4.3x, B 1.13-1.25x, D 1.06-1.12x, E 1.17-1.30x, F 5.4-5.7x.
- size: about 100 histograms or more: **E** (`brotli-013`). Gain over A 22-24x, B 2.3-9.1x, C 2.1-18x, D 2.1-7.6x, F 8.1-22x.
  - If the result must be exact: **D**. Gain over A 9.1-11x, B 1.08-1.21x, C 0.86-2.3x. Slower than C in "few kinds, 96 histograms: ns per histogram" (compiled with AVX-512).
- Anything else: **D**, the best over all measured cases without special needs. Gain over A 3.8-11x.

## Notes

- See the path `join-the-closest-items` if points are joined by distance down to a given number.
- Not exactly the same result: within the total number of bits: E and F look at fewer pairs and may join others.
