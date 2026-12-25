# Cost of a block of levels

Problem: Add up the cost in bits of a block of small numbers, where the price of a number depends on its size and its context.

Search words: rate-distortion, bit cost, entropy, quantized

## Versions

- **A**: a branch on the size (0, 1, 2, more) picks one of four tables
- **B** `mesen2-001`: one table with a row for each context, read with the size clamped to 3; a branch only for large numbers
- **C** `mesen2-001`: the same without any branch; the extra cost of large numbers is masked away
- **D** `sqlite-012` + `mesen2-001`: zero is handled first, on its own; the others through the row
- **E** `ffmpeg-010` + `mesen2-001`: counts how often each entry of the table is used, then one product for each entry
- **F** `mesen2-001`: eight entries of the table with one instruction. Needs AVX2.
- **G** `svtav1-019`: a straight line over the length of the block, no look at the numbers. Not exact.

## Go straight to

- shape: many zeros (up to about half of the numbers are not zero): **G** (`svtav1-019`). Gain over A 11-1575x, B 5.1-360x, C 5.3-545x, D 9.9-1237x, E 15-502x, F 5.2-273x.
  - If the result must be exact:
    - Compiled for plain x86-64: **F** (`mesen2-001`). Gain over A 2.6-5.8x, B 1.18-1.86x, C 1.60-3.2x, D 2.0-4.5x, E 1.39-3.6x.
      - On a processor without AVX2: **B** (`mesen2-001`). Gain over A 1.83-4.4x, C 1.33-1.73x, D 1.45-3.4x, E 1.05-2.6x.
    - Compiled with AVX-512 allowed: **B** (`mesen2-001`). Gain over A 2.0-2.4x, C 0.98-1.04x, D 1.93-6.6x, E 1.86-3.0x, F 0.79-1.44x. Slower than F in "1024 numbers, mostly zeros: ns per number" (compiled with AVX-512).
- shape: nearly all numbers are not zero: **G** (`svtav1-019`). Gain over A 10-1239x, B 5.1-1095x, C 5.3-546x, D 21-1110x, E 28-1090x, F 4.8-153x.
  - If the result must be exact: **F** (`mesen2-001`). Gain over A 2.2-8.1x, B 1.05-7.2x, C 1.09-3.6x, D 4.3-7.4x, E 5.6-7.1x.
    - On a processor without AVX2: **C** (`mesen2-001`). Gain over A 2.2-2.4x, B 1.99-2.1x, D 1.97-2.1x, E 2.0-2.9x.
- Anything else: **B** (`mesen2-001`), the best over all measured cases without special needs. Gain over A 1.11-4.4x.

## Notes

- See the path `cost-needed-again-by-the-next-stage` if an earlier stage has already added up the same cost.
- The line of G must be fitted to blocks of the same kind; use it to sort out candidates, not for the final cost.
- F trusts the numbers of the contexts: one beyond the table would read past its end.
- Not exactly the same result: within a mean error of about a tenth to a seventh for G; A to F are equal.
