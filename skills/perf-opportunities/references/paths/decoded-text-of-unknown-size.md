# Decoded text of unknown size

Problem: Decode a text (base64 with line breaks) into memory when the exact length of the result is not known.

Search words: output size, upper bound, realloc, shrink

## Versions

- **A**: a guessed size; if it is full, the memory doubles and decoding starts again from the front
- **B** `h2o-046`: room for the longest possible result, worked out from the length of the text. Not if the result has no known upper limit, or its unused room cannot be spared.
- **C** `bun-021`: the decoder says how far it came, the memory doubles, and it goes on there
- **D** `bun-021`: the same, but the second size is enough for all that is left. Not if the result has no known upper limit, or its unused room cannot be spared.
- **E**: the letters are counted first, then the exact size is reserved
- **F** `brotli-072`: a further block when one is full, all blocks joined at the end

## Go straight to

- hits: the first guess is right: **A**. Gain over B 0.99-1.00x, C 0.99-1.00x, D 1.00x, E 1.07-1.70x, F 0.99-1.06x.
- hits: the first guess is too small: **B** (`h2o-046`). Gain over A 1.49-2.1x, C 1.01-1.25x, D 1.00-1.10x, E 1.07-1.72x, F 1.08-1.90x.
  - If the result has no known upper limit, or its unused room cannot be spared: **C** (`bun-021`). Gain over A 1.37-1.97x, E 0.88-1.66x, F 1.02-1.87x. Slower than E in "1 KB, guess is a sixteenth, ns per KB" (compiled with AVX-512).
- Anything else: **C** (`bun-021`), the best over all measured cases without special needs. Gain over A 1.00-1.97x.

## Notes

- See the path `results-of-uneven-size-to-keep` if many results are built piece by piece and kept.
- A first guess of 0 never grows by doubling: start with some bytes.
