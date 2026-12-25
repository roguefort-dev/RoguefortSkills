# Stored signal read between its samples

Problem: Read a signal at a delay between its samples, with an interpolating polynomial of order 1 to 7.

Search words: lagrange, fractional delay, interpolation, polyphase, horner

## Versions

- **A**: each weight as a product of fractions, with the divisions, for every sample
- **B**: the same with 1 / (k - j) worked out before
- **C** `faust-005`: a chain of differences of rising order, one kept value for each stage
- **D**: each weight from the product of the factors before it and that of the factors behind it
- **E** `liquiddsp-016`: weights stored for 512 fractions, the nearest row taken. Not exact.
- **F** `ffmpeg-276`: weights stored for 64 fractions, the results of two neighbouring rows mixed. Not exact.
- **G** `cmsisdsp-022`: products from both ends for eight samples at once
- **H** `ppsspp-005`: weights by products from both ends once for a block with one delay, then only the sum of products

## Go straight to

- use: delay changes for every sample, order 1 (two taps):
  - Compiled for plain x86-64: **A**. Gain over B 1.10x, C 1.09x, D 1.07x, E 6.2x, F 9.6x, G 1.45x.
  - Compiled with AVX-512 allowed: **G** (`cmsisdsp-022`). Gain over A 4.3x, B 2.7x, C 4.3x, D 4.3x, E 7.0x, F 10x.
- use: delay changes for every sample, order 3 (four taps):
  - Compiled for plain x86-64: **C** (`faust-005`). Gain over A 1.34x, B 1.45x, D 1.04x, E 3.0x, F 5.0x, G 1.15x.
  - Compiled with AVX-512 allowed: **G** (`cmsisdsp-022`). Gain over A 2.4x, B 2.1x, C 1.44x, D 1.66x, E 4.0x, F 6.4x.
- use: delay changes for every sample, order 5 or 7: **G** (`cmsisdsp-022`). Gain over A 2.5-9.1x, B 2.3-4.1x, C 1.15-1.83x, D 1.14-2.6x, E 2.5-4.0x, F 3.7-6.6x.
- use: delay stands still for a block of 64 samples, order 1 or 3:
  - Compiled for plain x86-64: **H** (`ppsspp-005`). Gain over A 1.16-2.6x, B 1.31-2.8x, C 1.29-1.91x, D 1.24-1.98x, E 5.8-7.3x, F 9.5-11x, G 1.69-2.2x.
  - Compiled with AVX-512 allowed: **G** (`cmsisdsp-022`). Gain over A 2.2-4.1x, B 1.80-2.6x, C 1.30-4.1x, D 1.50-4.1x, E 3.5-6.6x, F 5.7-9.9x, H 1.89-2.8x.
- use: delay stands still for a block of 64 samples, order 5 or 7: **H** (`ppsspp-005`). Gain over A 5.0-9.5x, B 4.2-6.1x, C 1.93-2.5x, D 2.3-2.7x, E 4.2-5.2x, F 6.9-8.8x, G 1.00-2.0x.
- Anything else: **G** (`cmsisdsp-022`), the best over all measured cases without special needs. Gain over A 0.69-9.1x. Slower than A in "order 1, delay changes once for a block" (compiled for plain x86-64).

## Notes

- The chain of differences needs every sample in turn: after a jump in the signal its kept values must be made again. Its error is a few times larger at order 7.
- H is right only if the delay is the same for the whole block.
- Not exactly the same result: within rounding (about 1e-6 of full scale); E and F read stored weights and err by up to about 5e-3.
