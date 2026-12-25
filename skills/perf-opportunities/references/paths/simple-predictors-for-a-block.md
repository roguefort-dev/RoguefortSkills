# Simple predictors for a block

Problem: Add up the sizes of the errors of five simple predictors (orders 0 to 4) over a block of sound samples, to choose the best one.

Search words: fixed predictor, flac, rice, absolute value

## Versions

- **A**: a pass over the block for each order; the order is looked at for each sample
- **B**: a pass for each order, with a loop written for this order
- **C**: a pass for each order over a buffer that holds the differences of the order before
- **D** `jolt-008`: one pass for all five sums; the last difference of each order is kept in a variable
- **E** `jolt-008`: one pass for all five sums; each order has its own formula from the last five samples
- **F** `jolt-008`: the same, with shifts and additions in place of the products

## Go straight to

- shape: samples of 16 bits: **D** (`jolt-008`). Gain over A 1.00-2.4x, B 1.26-2.4x, C 1.25-2.5x, E 1.14-1.36x, F 1.14-1.33x.
- shape: samples of 24 bits, sums of 64 bits:
  - Compiled for plain x86-64: **C**. Gain over A 1.23x, B 1.29x, D 1.11x, E 1.23x, F 1.23x.
  - Compiled with AVX-512 allowed: **D** (`jolt-008`). Gain over A 1.21x, B 1.20x, C 1.46x, E 1.07x, F 1.07x.
- Anything else: **D** (`jolt-008`), the best over all measured cases without special needs. Gain over A 1.00-2.4x.

## Notes

- See the path `constant-block-found-from-the-sums` for blocks that hold a single value.
- The fourth difference needs four bits more than a sample. Samples of 32 bits do not fit into 32-bit arithmetic.
- A sum of 32 bits holds 4,096 errors of 16-bit samples. Longer blocks or larger samples need 64 bits.
- A is as fast as B only if the compiler takes the question about the order out of the loop. At a lower optimization level A was several times slower.
- With AVX-512, D and E do the last samples of a block one by one. In blocks of about 200 samples this can double their time; a length of 4 more than a multiple of 32 avoids it.
