# Scale of decimal floats

Problem: Choose for each block of floats that were decimal numbers the two powers of ten that turn most of them into small whole numbers.

Search words: alp, sampling, lossless, exponent, compression

## Versions

- **A**: all 190 pairs are tried on all values of the block, one value after the other
- **B** `opus-095`: the same, but in short loops over eight values, each of which does one step of the work
- **C** `opus-095` + `duckdb-068`: all pairs are tried on 32 values of the block. Not if a result that is a few percent larger is too much. Not if no block may become larger than with the best pair.
- **D** `opus-095` + `arrow-007`: all pairs are tried on 32 values of every eighth block; the five that won most often are tried on all values of each block. Not if no block may become larger than with the best pair.
- **E** `opus-095` + `arrow-007` + `duckdb-068`: the same, but the five are tried on 32 values of each block. Not if a result that is a few percent larger is too much. Not if no block may become larger than with the best pair.

## Go straight to

- use: the time to choose: **E** (`opus-095` + `arrow-007` + `duckdb-068`). Gain over A 158-647x, B 177-238x, C 6.4-9.7x, D 2.9-4.6x.
  - If a result that is a few percent larger is too much: **D** (`opus-095` + `arrow-007`). Gain over A 42-225x, B 47-73x.
    - If no block may become larger than with the best pair: **B** (`opus-095`). Gain over A 0.86-3.5x. Slower than A in "random bits, choose, per value" (compiled for plain x86-64).
- use: the size of the result (fewest bits per value): **A**. Gain over B 1.00x, C 1.00-1.09x, D 1.00x, E 1.00-1.04x.

## Notes

- See the path `decimal-floats-to-scaled-integers` to write the values when the pair is chosen.
- See the path `decimal-floats-in-few-bits` to choose between the forms for such a column.
- See the path `settings-tried-on-a-picture` for the same idea with pictures.
- D found pairs as good as A here, but nothing guarantees it: a column whose kind changes between the sampled blocks can lose size with D and E.
- The short loops of B alone gained most in the plain build with numbers of mixed length, and nothing with AVX-512.
- Values that do not come back bit for bit are stored apart and count in the size.
- Not exactly the same result: within the size of the block: another pair can be chosen; every value comes back bit for bit.
