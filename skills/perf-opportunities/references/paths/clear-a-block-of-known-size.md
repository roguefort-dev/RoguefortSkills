# Clear a block of known size

Problem: Set a block to zero whose size is known when the code is compiled, but not its address.

Search words: memset, bzero, constant size

## Versions

- **A**: a loop that stores one word at a time
- **B** `ffmpeg-092`: the library function with a constant size, so that the compiler can put the stores in place
- **C**: the library function with the size as an argument
- **D**: a vector store at each end, stores to aligned addresses between them
- **E** `duckstation-154`: vector stores from the start, single words for the rest
- **F** `ffmpeg-171`: vector stores from the start, the last one ends at the end of the block and overlaps the one before
- **G** `dolphin-310`: stores of 32 bytes: one at each end, aligned ones between them. Not if the processor has no AVX.

## Go straight to

- size: 24 to 56 bytes: **F** (`ffmpeg-171`). Gain over A 0.84-1.68x, B 0.98-1.02x, C 1.38-5.9x, D 1.17-1.77x, E 0.98-1.52x, G 0.98-1.28x. Slower than A in "24 bytes in 32 KB" (compiled for plain x86-64).
- size: 128 bytes:
  - Compiled for plain x86-64: **G** (`dolphin-310`). Gain over A 1.33-1.85x, B 1.19-1.26x, C 2.2-3.1x, D 1.15-1.32x, E 1.19-1.26x, F 1.19-1.27x.
    - If the processor has no AVX: **B** (`ffmpeg-092`). Gain over A 1.12-1.47x, C 1.75-2.6x, D 0.96-1.05x, E 1.00x, F 1.00-1.01x.
  - Compiled with AVX-512 allowed: **F** (`ffmpeg-171`). Gain over A 1.45-2.1x, B 1.00-1.01x, C 2.3-3.3x, D 1.19-1.31x, E 1.00x, G 1.07-1.11x.
- size: 400 to 1,000 bytes: **G** (`dolphin-310`). Gain over A 1.69-2.2x, B 1.00-4.4x, C 1.03-1.74x, D 1.03-1.83x, E 1.10-4.4x, F 1.00-3.6x.
  - If the processor has no AVX: **C**. Gain over A 1.06-2.1x, B 0.96-2.7x, D 0.96-1.76x, E 1.03-2.7x, F 0.96-2.2x.
- size: about 4,000 bytes: **C**. Gain over A 1.44-2.3x, B 0.98-1.05x, D 1.10-1.93x, E 1.40-3.9x, F 1.00-1.13x, G 1.00-1.13x.
- Anything else: **F** (`ffmpeg-171`), the best over all measured cases without special needs. Gain over A 0.48-2.3x. Slower than A in "400 bytes in 32 KB" (compiled for plain x86-64).

## Notes

- D and F need a block of at least 16 bytes, G one of at least 16 with its own way below 32.
- The loop of A was kept as it stands; an optimizing compiler often turns such a loop into the call of the library.
- Do not use this for secrets: the compiler may drop stores that nobody reads.
