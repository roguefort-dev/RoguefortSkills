# Check sum over binary polynomials

Problem: Work out the check sum h = (h xor block) * k over blocks of 16 bytes, with products of binary polynomials modulo one of degree 128 (GHASH, POLYVAL).

Search words: gcm, carry-less, pclmul

## Versions

- **A**: one step for each bit, with masks instead of branches
- **B**: a table with the 16 products of the key, read for each half byte. Its time depends on the input: not for secrets.
- **C** `highway-058`: ordinary multiplications of numbers in which only every fourth bit is used, so that carries fall into the gaps
- **D** `highway-024`: 32 small tables for the key, one for each half byte of a block, looked up with a byte shuffle
- **E** `rocksdb-120`: the instruction, one block at a time, with a reduction for each. Not if the processor has no instruction for products without carries.
- **F** `rocksdb-120` + `mold-047` + `h2o-075`: the instruction, four blocks times four powers of the key, added up and reduced once. Not if the processor has no instruction for products without carries.
- **G** `rocksdb-120` + `mold-047` + `h2o-075`: the same with eight blocks and eight powers. Not if the processor has no instruction for products without carries.
- **H** `rocksdb-120` + `mold-047` + `h2o-075` + `h2o-025`: eight blocks from 256 bytes on; shorter messages one block at a time, without powers. Not if the processor has no instruction for products without carries.

## Go straight to

- size: up to 64 bytes; use: a new key for each message: **E** (`rocksdb-120`). Gain over A 24-83x, B 6.5-17x, C 1.76-9.2x, D 8.8-25x, F 1.33-3.7x, G 1.50-3.7x, H 1.00-1.01x.
  - If the processor has no instruction for products without carries: **C** (`highway-058`). Gain over A 4.2-30x, B 1.73-4.5x, D 1.57-7.2x.
- size: up to 64 bytes; use: one key for many messages:
  - Compiled for plain x86-64: **E** (`rocksdb-120`). Gain over A 29-46x, B 10-17x, C 6.5-9.7x, D 2.9-4.2x, F 0.84-1.15x, G 1.06-1.15x, H 1.00-1.01x. Slower than F in "64 bytes, one key, made ready" (compiled for plain x86-64).
    - If the processor has no instruction for products without carries: **D** (`highway-024`). Gain over A 9.9-11x, B 3.6-4.1x, C 2.2-2.3x.
  - Compiled with AVX-512 allowed: **F** (`rocksdb-120` + `mold-047` + `h2o-075`). Gain over A 87-175x, B 13-26x, C 3.6-5.7x, D 3.4-6.1x, E 0.99-1.26x, G 1.25-1.37x, H 1.24-1.37x.
    - If the processor has no instruction for products without carries: **C** (`highway-058`). Gain over A 24-31x, B 3.5-4.5x, D 0.95-1.08x.
- size: 256 bytes or more; use: a new key for each message: **G** (`rocksdb-120` + `mold-047` + `h2o-075`). Gain over A 51-236x, B 19-35x, C 4.2-18x, D 7.5-9.0x, E 1.06-2.0x, F 1.00-1.06x, H 1.00-1.01x.
  - If the processor has no instruction for products without carries:
    - Compiled for plain x86-64: **D** (`highway-024`). Gain over A 6.4-10x, B 2.4-3.9x, C 1.31-2.1x.
    - Compiled with AVX-512 allowed: **C** (`highway-058`). Gain over A 32-33x, B 4.8-4.9x, D 1.26-1.77x.
- size: 256 bytes or more; use: one key for many messages: **G** (`rocksdb-120` + `mold-047` + `h2o-075`). Gain over A 80-237x, B 30-35x, C 6.4-18x, D 7.6-8.9x, E 1.49-2.0x, F 1.00-1.06x, H 0.99-1.01x.
  - If the processor has no instruction for products without carries:
    - Compiled for plain x86-64: **D** (`highway-024`). Gain over A 10x, B 3.9-4.0x, C 2.1x.
    - Compiled with AVX-512 allowed: **C** (`highway-058`). Gain over A 32-33x, B 4.8-4.9x, D 1.22-1.27x.
- Anything else: **C** (`highway-058`), the best over all measured cases without special needs. Gain over A 4.2-33x.

## Notes

- See the path `polynomial-check-sum-of-a-message` if the sum is taken modulo 2^130 - 5 (Poly1305).
- See the path `square-of-a-binary-polynomial` if a number is multiplied by itself.
- B reads places in memory that depend on the key and the data: use it only for data that everybody may know.
- The shuffle of D needs SSSE3.
- Compare a check sum with the expected one in a time that does not depend on where they differ.
