# Evenly spread points scrambled

Problem: Make evenly spread points for each pixel, scrambled with a seed so that neighbouring pixels do not use the same ones.

Search words: sobol, low discrepancy, sampling, blue noise

## Versions

- **A**: a loop over all bits; each bit is flipped by a hash of the seed and all higher bits
- **B** `cycles-094`: the bits are reversed, a few multiplications mix them, and they are reversed back
- **C** `cycles-094` + `boringssl-003`: the same, and the loop over the index ends at the highest bit that the run can use
- **D** `cycles-094`: four tables of 256 entries take the place of the loop over the bits of the index
- **E**: 64 scrambled sets are stored, and the seed picks one. Not if no two pixels of a large picture may use the same points. Takes more memory.
- **F** `ffx-015`: one stored set is moved by a random amount for each pixel. Not if the average must be as exact as with A.
- **G** `folly-012`: plain random numbers from a hash of a counter. Not if the average must be as exact as with A.

## Go straight to

- size: any:
  - Compiled for plain x86-64: **E**. Gain over A 275-362x, B 100-112x, C 22-62x, D 18-23x, F 1.22-1.34x, G 1.56-1.93x.
    - If no two pixels of a large picture may use the same points: **F** (`ffx-015`). Gain over A 211-297x, B 77-92x, C 17-51x, D 14-19x, G 1.20-1.58x.
      - If the average must be as exact as with A: **D** (`cycles-094`). Gain over A 15-16x, B 4.9-5.6x, C 1.20-2.7x.
  - Compiled with AVX-512 allowed: **G** (`folly-012`). Gain over A 349-519x, B 214-309x, C 36-157x, D 9.0-11x, E 2.1-2.7x, F 3.4-4.2x.
    - If the average must be as exact as with A: **E**. Gain over A 135-237x, B 83-148x, C 14-75x, D 3.5-5.0x.
      - If no two pixels of a large picture may use the same points: **D** (`cycles-094`). Gain over A 39-49x, B 24-30x, C 4.0-15x.

## Notes

- See the path `random-picks-from-a-long-list` if the random numbers pick records of a long list.
- C needs a number of points that is a power of two and known before.
- E has only as many different pixels as stored sets. E and F have no more points than a stored set holds.
- G is ahead of E only with AVX-512 DQ, which has the multiplication of 64-bit numbers in lanes.
- Not exactly the same result: within the error of an average over the points: the points of each version are others. The error of A to E is the same, that of F and G is larger.
