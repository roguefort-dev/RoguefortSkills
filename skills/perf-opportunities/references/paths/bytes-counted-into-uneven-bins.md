# Bytes counted into uneven bins

Problem: Count how many bytes of a list fall into each of 10 to 64 bins of different width; bytes outside of all bins are left out.

Search words: histogram, bucket, class table, byte frequency

## Versions

- **A**: for each byte a search in the list of edges, from the first bin on
- **B**: each byte is compared with all edges, without a branch; the number of edges that are not above it tells the bin
- **C** `highway-073`: for each edge a pass that counts the bytes not below it, with sums of 8 bits for each 128 bytes; the bins are the differences between neighbouring edges
- **D** `haproxy-097`: a table with 256 entries tells the bin of each byte; one set of counters
- **E** `haproxy-097` + `zstd-119`: the same table; four sets of counters take turns and are added up at the end
- **F** `opencv-015`: each of the 256 values is counted; then the counts of the values that belong to a bin are added up
- **G** `opencv-015` + `zstd-119`: the same with four tables of counts that take turns
- **H**: a binary search in the edges for each byte

## Go straight to

- size: 10 bins: **C** (`highway-073`). Gain over A 3.4-42x, B 5.2-19x, D 1.86-11x, E 1.69-3.6x, F 1.24-4.4x, G 1.42-3.9x, H 4.2-17x.
- size: 24 bins, a list of 64 bytes: **C** (`highway-073`). Gain over A 3.0-9.0x, B 6.6-7.6x, D 1.67-2.2x, E 1.75-1.99x, F 1.26-1.96x, G 2.2-2.5x, H 2.7-3.6x.
- size: 24 bins, a list of 1,000 bytes or more; shape: mixed bytes: **F** (`opencv-015`). Gain over A 13-28x, B 15-23x, C 0.96-1.62x, D 1.38-2.6x, E 1.11-1.43x, G 0.81-1.20x, H 6.3-11x. Slower than G in "4194304 bytes, 24 bins, most values close together" (compiled with AVX-512).
- size: 24 bins, a list of 1,000 bytes or more; shape: long runs of one byte: **C** (`highway-073`). Gain over A 4.7-8.5x, B 11-18x, D 1.58-2.1x, E 1.01-1.50x, F 1.36-1.87x, G 1.00-1.62x, H 5.1-8.1x.
- size: 64 bins, a list of 64 bytes: **C** (`highway-073`). Gain over A 2.4-5.4x, B 1.91-7.2x, D 1.88-2.7x, E 1.94-2.3x, F 0.88-1.43x, G 1.37-1.48x, H 1.65-2.2x. Slower than F in "64 bytes, 64 bins, even spread" (compiled for plain x86-64).
- size: 64 bins, a list of 1,000 bytes or more; shape: mixed bytes: **F** (`opencv-015`). Gain over A 19-41x, B 8.4-62x, C 2.2-4.2x, D 1.30-2.1x, E 1.07-1.75x, G 0.81-1.19x, H 8.3-16x. Slower than G in "4194304 bytes, 64 bins, most values close together" (compiled with AVX-512).
- size: 64 bins, a list of 1,000 bytes or more; shape: long runs of one byte: **G** (`opencv-015` + `zstd-119`). Gain over A 8.5-14x, B 5.9-39x, C 1.47-2.6x, D 1.35-1.82x, E 1.09-1.27x, F 1.12-1.54x, H 5.5-8.9x.
- Anything else: **C** (`highway-073`), the best over all measured cases without special needs. Gain over A 2.4-42x.

## Notes

- See the path `values-counted-in-equal-bins` if the bins have equal width and the values are numbers of any size.
- See the path `values-of-one-byte-counted` if every value of the byte has a counter of its own.
- See the path `counts-that-leave-out-listed-parts` if the bytes to leave out are told by their places and not by their values.
- See the path `floats-of-a-range-counted-in-bins` if the values are floats and the bins have equal width.
- See the path `counts-while-levels-are-written` if a loop writes the values and can count them at the same time.
- The time of C grows with the number of bins, because each edge is a pass of its own; the loop over the bytes in D to G stays the same.
- The times of D to G hold making and clearing their tables, once for each list.
- The edges must rise, and an upper edge does not belong to its bin. With edges of 8 bits the byte 255 is therefore in no bin; keep the edges in 16 bits if it has to count.
- D to G need a table entry or a counter for each possible value. Only bytes were measured.
