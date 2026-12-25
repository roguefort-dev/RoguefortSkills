# Width that fits most values

Problem: Find the width in bits for packing a block of numbers when the few that do not fit are stored apart.

Search words: patched, pfor, exception, bit packing, bit width

## Versions

- **A**: the 8 largest numbers are kept in a sorted list; the width of the smallest of them is the answer
- **B**: a copy of the block is sorted; then it is known how many numbers lie above each width
- **C** `duckdb-006`: the 8 largest numbers are kept in a heap
- **D** `redis-012`: a selection on a copy finds the eighth largest number
- **E** `lucene-001`: the bits of each number are counted into a histogram of 33 counters; one walk from the top says how many numbers lie above each width
- **F** `lucene-001`: the same with four histograms that are added at the end
- **G**: halving over the 32 widths: for each width tried, a vector loop counts the numbers above it
- **H**: a vector loop counts the numbers above each width, for every width up to that of the largest number

## Go straight to

- use: a fixed number of exceptions, here 7; size: blocks of 128 or 256 numbers: **G**. Gain over A 2.7-9.7x, B 1.23-20x, C 2.7-15x, D 4.3-13x, E 0.93-5.0x, F 1.15-6.0x.
- use: the smallest total size, whatever the number of exceptions; shape: small numbers with a few large ones, or all sizes alike: **E** (`lucene-001`). Gain over B 5.9-13x, H 0.95-3.2x.
- use: the smallest total size, whatever the number of exceptions; shape: numbers that rise through the block: **H**. Gain over B 1.09-1.88x, E 0.84-1.34x. Slower than E in "smallest size, blocks of 256, rising, ns per value" (compiled for plain x86-64).
- use: the smallest total size, whatever the number of exceptions; shape: all numbers equal: **H**. Gain over B 2.4-4.1x, E 1.38-1.87x.
- Anything else: **E** (`lucene-001`), the best over all measured cases without special needs. Gain over A 0.57-6.2x. Slower than A in "blocks of 128, equal, ns per value" (compiled with AVX-512).

## Notes

- See the path `width-of-packed-numbers` if no number may be stored apart.
- Halving answers only the question with a fixed number of exceptions: the total size can fall, rise and fall again from width to width.
- Four histograms as written here drop a rest of up to three numbers; add them by hand if a block is not a multiple of 4.
- The list, the heap and the selection were written for 7 exceptions and blocks of more than 7 numbers. The list and the heap grow with the number of exceptions; the histogram and the halving do not.
