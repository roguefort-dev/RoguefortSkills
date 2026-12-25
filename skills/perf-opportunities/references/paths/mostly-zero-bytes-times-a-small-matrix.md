# Mostly zero bytes times a small matrix

Problem: Multiply a vector of whole numbers from 0 to 127, most of them zero, with a small matrix of signed bytes.

Search words: sparse, nonzero, nnue, neural network, matrix vector

## Versions

- **A**: output after output over all inputs
- **B** `liquiddsp-069`: input after input, zeros skipped, so the inner loop runs over neighbouring outputs
- **C** `rocksdb-131`: the same, blocks of zeros skipped a word at a time
- **D**: the matrix stored in blocks of 4 inputs; all blocks multiplied with vector instructions, none skipped. Needs AVX2.
- **E** `brotli-023`: a branch for each block that is zero. Needs AVX2.
- **F** `croaring-034`: a mask of the blocks that are not zero, a table of positions. Needs AVX2.
- **G** `jpegturbo-079` + `x264-092`: the mask, then a loop over its set bits. Needs AVX2.
- **H** `stockfish-007`: the blocks noted while the inputs are clamped. Not if the code that makes the inputs cannot be changed. Needs AVX2.
- **I** `croaring-066`: the mask, then a compress instruction. Needs AVX-512. Needs AVX2.
- **J** `stockfish-099` + `croaring-034`: inputs reordered, then the mask with a table. Not if the order of the inputs cannot be changed. Needs AVX2.

## Go straight to

- hits: about 85% zeros or more, in any place: **H** (`stockfish-007`). Gain over A 3.9-53x, B 7.9-23x, C 3.2-20x, D 1.41-4.2x, E 3.1-6.7x, F 1.06-1.28x, G 1.02-1.24x, I 0.96-1.05x.
  - If the code that makes the inputs cannot be changed: **I** (`croaring-066`). Gain over A 3.8-51x, B 7.9-23x, C 3.3-19x, D 1.48-4.2x, E 3.1-7.0x, F 1.05-1.22x, G 1.01-1.20x.
    - On a processor without AVX-512: **F** (`croaring-034`). Gain over A 17-43x, B 8.3-18x, C 7.4-18x, D 1.28-2.9x, E 2.8-6.1x, G 0.96-1.04x.
      - On a processor without AVX2: **C** (`rocksdb-131`). Gain over A 1.29-3.4x, B 0.77-1.29x. Slower than B in "32 outputs, 97% zeros" (compiled for plain x86-64).
- hits: half zeros or fewer: **D**. Gain over A 2.2-15x, B 3.9-47x, C 4.2-46x, E 0.96-1.62x, F 1.01-1.12x, G 0.98-1.18x, H 0.97-1.07x, I 0.98-1.07x.
  - On a processor without AVX2: **A**. Gain over B 2.3-3.2x, C 1.77-3.1x.
- hits: most inputs are zero, and the same groups of inputs are zero together: **J** (`stockfish-099` + `croaring-034`). Gain over A 6.3-35x, B 11-28x, C 6.6-23x, D 1.72-2.9x, E 6.2-7.5x, F 1.23-1.50x, G 1.25-1.46x, H 1.10-1.39x, I 1.06-1.40x.
  - If the order of the inputs cannot be changed:
    - Compiled for plain x86-64: **I** (`croaring-066`). Gain over A 21-28x, B 17x, C 14-19x, D 1.62-1.90x, E 5.1-7.0x, F 1.10-1.15x, G 1.08-1.18x, H 0.98-1.03x.
      - On a processor without AVX-512: **H** (`stockfish-007`). Gain over A 20-29x, B 17-18x, C 14-19x, D 1.57-1.94x, E 5.2-6.8x, F 1.12x, G 1.11-1.14x.
        - If the code that makes the inputs cannot be changed: **F** (`croaring-034`). Gain over A 18-26x, B 15-16x, C 13-17x, D 1.41-1.73x, E 4.6-6.1x, G 0.98-1.02x.
          - On a processor without AVX2: **C** (`rocksdb-131`). Gain over A 1.46-1.51x, B 0.93-1.18x.
    - Compiled with AVX-512 allowed: **F** (`croaring-034`). Gain over A 4.2-7.0x, B 7.3-20x, C 4.7-5.4x, D 1.82-1.91x, E 4.3-4.8x, G 0.96-0.97x, H 0.93x, I 0.93-0.94x.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `bytes-times-a-full-matrix` if few inputs are zero, so that there is nothing to skip.
- See the path `positions-of-matching-slots` if only the list of the places that are not zero is wanted.
- See the path `places-of-the-few-nonzero-values` if only the list of the places is wanted, for values of 16 bits.
- Putting inputs that are zero together side by side (`stockfish-099`) helps every version that skips blocks.
- The timings are for inputs of 8 bits.
- Inputs above 127 give wrong results from C on: the zero test of C carries into the next byte, and the AVX2 instruction adds two products in 16 bits and cuts them off.
