# Longest stretch in a bit mask

Problem: Find the longest run of set bits in a list of 64-bit words.

Search words: bit trick, leading zeros, clz

## Versions

- **A**: a test for each bit
- **B**: a table with 256 entries for each byte: ones at the start, ones at the end, longest run inside
- **C**: run by run: count the zeros up to the next run, then its ones
- **D** `mimalloc-032`: a run is removed by adding its lowest bit
- **E** `golang-002`: the word is ANDed with itself shifted by one; first by the longest length known so far, bit by bit
- **F** `golang-002`: the same, but the known length is reached with doubled shifts

## Go straight to

- rate: about half of the bits set, at random: **F** (`golang-002`). Gain over A 4.0-8.5x, B 0.81-1.55x, C 2.9-5.4x, D 2.5-5.5x, E 1.16-1.86x. Slower than B in "65536 words, half of the bits" (compiled for plain x86-64).
- rate: about one bit in eight set, at random: **E** (`golang-002`). Gain over A 7.0-9.4x, B 1.17-3.1x, C 2.9-3.2x, D 2.5-3.8x, F 1.21-1.26x.
- rate: about seven bits in eight set, at random: **F** (`golang-002`). Gain over A 2.6-4.9x, B 1.70-2.3x, C 1.16-1.79x, D 1.02-1.86x, E 1.24-1.86x.
- shape: long runs and long gaps: **C**. Gain over A 6.6-8.4x, B 1.92-2.8x, D 0.95-1.21x, E 2.2-2.8x, F 1.70-2.4x.
- Anything else: **F** (`golang-002`), the best over all measured cases without special needs. Gain over A 2.6-8.5x.

## Notes

- See the path `run-of-free-units-in-a-map` if runs are taken from a large map and given back.
