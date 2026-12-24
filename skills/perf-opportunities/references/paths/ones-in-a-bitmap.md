# Ones in a bitmap

Problem: Count the set bits of a byte array.

## Versions

- **A**: a table load for each byte
- **B**: 4 bytes at a time by shifts and adds
- **C**: 8 bytes at a time by shifts and adds
- **D**: the count_ones or popcount function for each word, in a plain loop
- **E** `haproxy-090`: the popcnt instruction for each word
- **F** `faiss-103`: half bytes looked up with a shuffle, wide sums each time
- **G** `faiss-103`: the same, sums kept in bytes as long as they fit
- **H** `croaring-064`: a carry-save adder tree
- **I**: a vector popcount instruction (AVX-512)

## Go straight to

- with AVX-512, 256 bytes or more: **I** (as described above). Faster than A 11-24x, B 4.3-11x, C 2.7-7.1x, D 0.82-7.2x, E 1.25-2.8x, F 1.33-2.6x, G 1.53-2.7x, H 1.41-2.9x. Slower in some cases than D (most in "256 bytes, time for 64", all instructions). A plain loop over words becomes the same code when the build allows AVX-512.
- without AVX-512, 8 KB or more: **H** (`croaring-064`). Faster than A 13x, B 5.3-5.5x, C 3.4-3.5x, D 3.9-4.1x, E 1.5-1.54x, F 1.24-1.27x, G 1.22-1.28x.
- without AVX-512, 256 to 1,000 bytes: **F** (`faiss-103`). Faster than A 8.2-9.3x, B 4.1-4.4x, C 2.7-2.9x, D 2.8-2.9x, E 1.11-1.16x, G 1.03-1.13x, H 1.1-1.6x.
- up to 100 bytes: **E** (`haproxy-090`). Faster than A 4.1-5.0x, B 2.3-2.4x, C 2.4x, D 1.88-2.1x, F 1.17-1.2x, G 1.25-1.33x, H 2.1-2.2x.

## Notes

- F, G and H are functions written for AVX2, also in the plain build; choose them at run time.
