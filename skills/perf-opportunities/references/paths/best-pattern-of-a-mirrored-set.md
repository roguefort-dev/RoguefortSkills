# Best pattern of a mirrored set

Problem: Find the stored pattern that is closest to a short piece of a signal, in a set that holds the negative of each pattern too.

Search words: codebook, vector quantization, dot product, nearest

## Versions

- **A**: the squared distance to every pattern
- **B** `speexdsp-003`: half of the stored energy of each pattern minus its dot product with the piece
- **C** `speexdsp-004` + `speexdsp-003`: only one pattern of each pair is stored; the sign of the dot product says which of the two is closer

## Go straight to

- size: pieces of 5 samples, up to 128 patterns with their negatives: **A**. Gain over B 1.13-1.64x, C 1.04-1.44x.
- size: pieces of 5 samples, about 1,000 patterns with their negatives: **C** (`speexdsp-004` + `speexdsp-003`). Gain over A 1.05-1.28x, B 1.44-1.72x.
- size: pieces of 10 samples, up to 128 patterns with their negatives:
  - Compiled for plain x86-64: **C** (`speexdsp-004` + `speexdsp-003`). Gain over A 1.43-1.62x, B 1.45-1.60x.
  - Compiled with AVX-512 allowed: **A**. Gain over B 1.03-1.07x, C 1.00-1.25x.
- size: pieces of 10 samples, about 1,000 patterns with their negatives: **C** (`speexdsp-004` + `speexdsp-003`). Gain over A 1.39-1.85x, B 1.45-1.81x.
- size: pieces of 20 samples: **C** (`speexdsp-004` + `speexdsp-003`). Gain over A 0.98-4.9x, B 0.95-1.84x.
- Anything else: **C** (`speexdsp-004` + `speexdsp-003`), the best over all measured cases without special needs. Gain over A 0.70-4.9x. Slower than A in "pieces of 5 samples, 32 patterns with their negatives" (compiled with AVX-512).

## Notes

- The numbers were whole. With floats the energy and the dot product round in another way than the distance, and nearly equal patterns can change places.
- The sums must fit into 32 bits: samples up to 2,047 and patterns of 8 bits did.
- If two patterns are equally close, the first one wins, and a pattern wins against its negative.
