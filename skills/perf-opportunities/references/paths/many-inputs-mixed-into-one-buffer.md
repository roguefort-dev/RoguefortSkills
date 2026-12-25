# Many inputs mixed into one buffer

Problem: Add several input buffers into one output buffer.

## Versions

- **A**: the output is cleared, then one input after the other is added
- **B**: the first input is copied, the others are added; nothing is cleared
- **C** `eigen-008`: four inputs are added in one pass
- **D** `eigen-008`: eight inputs are added in one pass
- **E** `kfr-009`: one loop over the samples, 32 at a time, that adds all inputs before it stores
- **F** `kfr-012`: slices of 1,024 samples; inside a slice one input after the other
- **G** `kfr-012` + `eigen-008`: slices of 1,024 samples, four inputs per pass

## Go straight to

- size: buffers of about 16 samples; use: 2 inputs: **B**. Gain over A 1.39-2.8x, C 1.36-1.53x, D 1.43-1.50x, E 2.5-2.6x, F 1.60-1.64x, G 1.74-1.76x.
- size: buffers of about 16 samples; use: 5 inputs or more: **C** (`eigen-008`). Gain over A 1.35-2.9x, B 1.10-3.0x, D 0.97-1.07x, E 2.8-6.0x, F 1.63-2.6x, G 1.03-1.37x.
- size: buffers of 64 samples or more; use: 2 to 8 inputs: **E** (`kfr-009`). Gain over A 1.19-2.2x, B 0.90-2.6x, C 0.95-1.83x, D 0.98-1.80x, F 1.05-2.8x, G 0.97-1.82x. Slower than B in "2 inputs of 1024 samples" (compiled with AVX-512).
- size: buffers of 64 samples or more; use: about 64 inputs: **D** (`eigen-008`). Gain over A 0.99-2.8x, B 1.23-1.77x, C 0.98-1.10x, E 1.03-1.59x, F 1.02-2.8x, G 0.95-1.18x.
- Anything else: **D** (`eigen-008`), the best over all measured cases without special needs. Gain over A 0.93-2.9x.

## Notes

- See the path `formula-over-arrays` if a fixed formula over a few arrays is computed.
- See the path `scaled-output-plus-terms` if all lists share one factor and the output has its own.
- See the path `several-updates-of-one-triangle` if each input is scaled by factors that change with the column of a matrix.
- See the path `sums-of-several-buffers` if the sums come from a description at run time and some inputs have a gain.
- Without any input the output must still be cleared.
- Not exactly the same result: within rounding.
