# Records in repetition levels

Problem: A level of 0 marks the start of a record; find the place where the next so many records end.

Search words: repetition level, parquet, nested, popcount, record boundary

## Versions

- **A**: one level after the other, with a branch for each start
- **B**: one level after the other, the starts are added up without a branch
- **C** `arrow-002`: as many levels at a time as records are still missing; their starts are added up without a test
- **D** `arrow-002`: the same directly on the 16-bit levels, without a list of marks
- **E** `croaring-049`: 64 levels become a word; whole words are counted, the last one is halved until the place is found
- **F**: whole words are counted, in the last one the lowest set bit is cleared again and again
- **G** `folly-155`: whole words are counted, a bit deposit finds the place in the last one. Needs BMI2.

## Go straight to

- size: about 10 records wanted at a time: **G** (`folly-155`). Gain over A 0.62-8.1x, B 0.74-11x, C 0.52-23x, D 0.58-28x, E 0.81-3.0x, F 0.99-1.56x. Slower than A in "records of 1, 10 at a time, per level" (compiled for plain x86-64), B in "records of 1, 10 at a time, per level" (compiled for plain x86-64), C in "records of 1, 10 at a time, per level" (compiled for plain x86-64), D in "records of 1, 10 at a time, per level" (compiled for plain x86-64), E in "records of about 2000, 10 at a time, per level" (compiled for plain x86-64).
  - On a processor without BMI2: **F**. Gain over A 0.49-8.1x, B 0.58-11x, C 0.41-23x, D 0.46-28x, E 0.81-1.95x. Slower than A in "records of 1, 10 at a time, per level" (compiled for plain x86-64), B in "records of 1, 10 at a time, per level" (compiled for plain x86-64), C in "records of 1, 10 at a time, per level" (compiled for plain x86-64), D in "records of 1, 10 at a time, per level" (compiled for plain x86-64), E in "records of about 2000, 10 at a time, per level" (compiled for plain x86-64).
- size: 1,000 records or more wanted at a time:
  - Compiled for plain x86-64: **C** (`arrow-002`). Gain over A 4.8-51x, B 7.0-21x, D 1.01-1.39x, E 1.12-3.8x, F 1.38-4.6x, G 1.38-4.2x.
  - Compiled with AVX-512 allowed: **F**. Gain over A 7.5-49x, B 7.2-12x, C 0.59-2.4x, D 0.59-2.8x, E 0.99-1.33x, G 0.68-1.04x. Slower than C in "records of 1, 1000 at a time, per level" (compiled with AVX-512), D in "records of 1, 1000 at a time, per level" (compiled with AVX-512), G in "records of 1, 1000 at a time, per level" (compiled with AVX-512).
- Anything else: **F**, the best over all measured cases without special needs. Gain over A 0.49-49x. Slower than A in "records of 1, 10 at a time, per level" (compiled for plain x86-64).

## Notes

- See the path `values-counted-in-a-shared-scan` if the scan also counts the values.
