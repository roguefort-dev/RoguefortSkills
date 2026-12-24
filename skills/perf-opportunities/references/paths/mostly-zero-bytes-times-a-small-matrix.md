# Mostly zero bytes times a small matrix

Problem: Multiply a vector of whole numbers from 0 to 127, most of them zero, with a small matrix of signed bytes.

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

- hits: about 85% zeros or more, in any place: **H** (`stockfish-007`). Gain over A 3.9-52x, B 7.9-24x, C 3.2-20x, D 1.41-4.2x, E 3.1-6.6x, F 1.06-1.27x, G 1.02-1.23x, I 0.95-1.07x.
  - If the code that makes the inputs cannot be changed:
    - Compiled for plain x86-64: **I** (`croaring-066`). Gain over A 19-51x, B 10-19x, C 9.2-19x, D 1.49-3.3x, E 3.3-7.0x, F 1.11-1.22x, G 1.08-1.21x.
      - On a processor without AVX-512: **F** (`croaring-034`). Gain over A 17-43x, B 8.4-17x, C 7.6-18x, D 1.28-2.8x, E 2.8-6.1x, G 0.97-1.04x.
        - On a processor without AVX2: **C** (`rocksdb-131`). Gain over A 1.29-3.4x, B 0.77-1.29x. Slower than B in "32 outputs, 97% zeros" (compiled for plain x86-64).
    - Compiled with AVX-512 allowed: **F** (`croaring-034`). Gain over A 3.6-12x, B 6.9-22x, C 2.9-5.2x, D 1.60-3.6x, E 2.8-4.8x, G 0.93-0.97x, I 0.85-0.98x. Slower than I in "16 outputs, 97% zeros" (compiled with AVX-512).
- hits: half zeros or fewer: **D**. Gain over A 2.2-15x, B 3.9-47x, C 4.2-46x, E 0.96-1.63x, F 1.02-1.12x, G 0.99-1.18x, H 0.97-1.08x, I 0.99-1.06x.
  - On a processor without AVX2: **A**. Gain over B 2.3-3.1x, C 1.76-3.1x.
- hits: most inputs are zero, and the same groups of inputs are zero together: **J** (`stockfish-099` + `croaring-034`). Gain over A 6.3-35x, B 11-27x, C 6.3-23x, D 1.72-2.9x, E 5.9-7.4x, F 1.23-1.50x, G 1.26-1.45x, H 1.10-1.38x, I 1.05-1.40x.
  - If the order of the inputs cannot be changed:
    - Compiled for plain x86-64: **I** (`croaring-066`). Gain over A 21-28x, B 17x, C 14-19x, D 1.63-1.88x, E 5.1-7.1x, F 1.11-1.16x, G 1.09-1.20x, H 0.99-1.04x.
      - On a processor without AVX-512: **H** (`stockfish-007`). Gain over A 21-29x, B 17x, C 14-19x, D 1.57-1.89x, E 5.1-6.8x, F 1.12x, G 1.10-1.15x.
        - If the code that makes the inputs cannot be changed: **F** (`croaring-034`). Gain over A 18-26x, B 15x, C 12-17x, D 1.40-1.70x, E 4.6-6.1x, G 0.98-1.03x.
          - On a processor without AVX2: **C** (`rocksdb-131`). Gain over A 1.48-1.52x, B 0.90-1.19x.
    - Compiled with AVX-512 allowed: **F** (`croaring-034`). Gain over A 4.2-7.0x, B 7.2-20x, C 4.6-5.4x, D 1.82-1.90x, E 4.3-4.8x, G 0.96-0.97x, H 0.92-0.94x, I 0.93-0.98x.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `positions-of-matching-slots` if only the list of the places that are not zero is wanted.
- Putting inputs that are zero together side by side (`stockfish-099`) helps every version that skips blocks.
- The timings are for inputs of 8 bits.
- Inputs above 127 give wrong results from C on: the zero test of C carries into the next byte, and the AVX2 instruction adds two products in 16 bits and cuts them off.
