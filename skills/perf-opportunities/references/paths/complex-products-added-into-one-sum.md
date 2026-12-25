# Complex products added into one sum

Problem: Multiply several pairs of arrays of complex numbers and add all products into one array.

Search words: fast convolution, multiply-accumulate, simd, fdl

## Versions

- **A**: a plain loop, one complex number after the other
- **B** `volk-024`: real and imaginary parts are separated after each load and joined again before each store. Needs AVX2.
- **C** `cmsisdsp-027`: the pairs stay as they are; two fused operations, the second subtracts and adds in turn. Needs AVX2.
- **D** `volk-024`: the sum stays separated between the steps and is joined once at the end. Needs AVX2.
- **E** `volk-024`: all arrays lie in memory as real parts first, then imaginary parts. Needs AVX2. Not if the numbers must stay in pairs (real, imaginary) in memory.
- **F** `volk-024`: one side and the sum are turned from pairs into that order and back, the other side already has it. Needs AVX2.

## Go straight to

- size: arrays that fit the first cache: **C** (`cmsisdsp-027`). Gain over A 1.18-1.78x, B 1.05-1.09x, D 1.02x, E 1.00-1.03x, F 1.83-1.85x.
  - On a processor without AVX2: **A**.
- size: arrays that fit the second or third cache: **C** (`cmsisdsp-027`). Gain over A 1.20-1.58x, B 1.02-1.23x, D 1.19-1.24x, E 0.93-1.17x, F 1.19-1.25x.
  - On a processor without AVX2: **A**.
- size: arrays far larger than the caches: **B** (`volk-024`). Gain over A 1.08-1.19x, C 0.97-1.05x, D 0.99-1.03x, E 1.00-1.02x, F 1.54-1.60x.
  - On a processor without AVX2: **A**.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `complex-array-multiply` if there is one product and nothing is added up.
- Not exactly the same result: within rounding.
