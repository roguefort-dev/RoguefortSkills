# Free place for several registers

Problem: Find the first free place for a value of one to eight registers with an alignment.

Search words: register allocation, bitmask, set bits

## Versions

- **A**: every start is tested against all taken ranges
- **B** `mimalloc-004`: the test gives the end of the range in the way, and the search goes on there
- **C** `mimalloc-004`: the same, and the scan of the list goes on from where it was
- **D** `haproxy-013`: the ranges are sorted first, then one walk over the gaps
- **E** `dolphin-173`: the taken places are written into a bit set, which is searched with shifted words
- **F** `dolphin-173`: the bit set is kept up to date all the time and only searched. Not if only a list of the taken ranges exists.

## Go straight to

- rate: file nearly empty: **F** (`dolphin-173`). Gain over A 0.76-8.5x, B 0.78-14x, C 0.76-19x, D 1.29-97x, E 2.0-23x. Slower than A in "128 places, nearly empty: ns per question" (compiled for plain x86-64), B in "128 places, nearly empty: ns per question" (compiled with AVX-512), C in "128 places, nearly empty: ns per question" (compiled with AVX-512).
  - If only a list of the taken ranges exists: **A**. Gain over B 1.00-1.68x, C 0.97-2.3x, D 1.70-12x, E 2.0-2.8x.
- rate: about half of the file taken: **F** (`dolphin-173`). Gain over A 6.2-119x, B 3.4-98x, C 3.9-142x, D 6.7-836x, E 3.7-144x.
  - If only a list of the taken ranges exists: **B** (`mimalloc-004`). Gain over A 1.08-1.85x, C 1.16-1.45x, D 2.0-8.5x, E 0.93-1.47x.
- rate: file full up to a gap near the end: **F** (`dolphin-173`). Gain over A 99-3145x, B 18-1075x, C 28-2423x, D 10-52x, E 4.1-8.7x.
  - If only a list of the taken ranges exists: **E** (`dolphin-173`). Gain over A 23-371x, B 4.1-128x, C 6.4-304x, D 2.4-6.5x.
- Anything else: **E** (`dolphin-173`), the best over all measured cases without special needs. Gain over A 0.36-371x. Slower than A in "128 places, nearly empty: ns per question" (compiled for plain x86-64).

## Notes

- See the path `run-of-free-units-in-a-map` if the map has thousands of units.
- The words of the bit set need set bits behind the end of the file. A wanted size must fit into 64 places.
- In E and F each alignment needs a mask of its own, and a taken range of 64 places or more must be written word by word.
