# Gradient noise at one place

Problem: Compute gradient noise in three dimensions: eight corners with a hash and a product, then seven mixes.

Search words: perlin, lerp, permutation

## Versions

- **A**: one corner after the other, each with its own hash and products
- **B** `fnl-011`: each coordinate is multiplied by its constant once; the neighbour adds the constant
- **C**: a table of 512 bytes in place of the hash. Not if the pattern of the noise is fixed already.
- **D** `cycles-057` + `fnl-011`: each corner in a lane of one register of eight, mixed by halving. Needs AVX2.
- **E** `cycles-057` + `fnl-011`: the corners in two registers of four lanes. Not on a processor without SSE4.1.
- **F** `wgn-001` + `cycles-057`: a polynomial modulo 289 in place of the hash, each corner in a lane. Not if the pattern of the noise is fixed already. Needs AVX2.
- **G**: eight points at once, each in a lane. Not if the code asks for one point at a time. Needs AVX2.

## Go straight to

- use: a list of points is known: **G**. Gain over A 9.2-17x, B 9.0-17x, C 9.6-18x, D 1.84-1.88x, E 2.1-2.3x, F 3.2-4.5x.
  - If the code asks for one point at a time: **D** (`cycles-057` + `fnl-011`). Gain over A 4.9-9.3x, B 4.8-9.1x, C 5.1-9.7x, E 1.11-1.22x, F 1.71-2.4x.
    - On a processor without AVX2: **E** (`cycles-057` + `fnl-011`). Gain over A 7.6x, B 7.4x, C 7.9x.
      - On a processor without SSE4.1: **A**. Gain over B 0.97x, C 1.04x.
- use: each place depends on the last value: **D** (`cycles-057` + `fnl-011`). Gain over A 2.9-4.9x, B 2.9-4.9x, C 3.0-5.1x, E 1.00-1.03x, F 1.83-1.85x.
  - On a processor without AVX2: **E** (`cycles-057` + `fnl-011`). Gain over A 4.8x, B 4.8x, C 4.9x.
    - On a processor without SSE4.1: **A**. Gain over B 1.00x, C 1.04x.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- The pattern of F repeats after 289 cells, that of C after 256.
- The coordinates must fit into whole numbers of 32 bits. In G the points that do not fill a group of eight are left for another version.
- Not exactly the same result: within rounding; C and F give another pattern of the same kind.
