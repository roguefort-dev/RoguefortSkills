# Numbers with a mark for missing

Problem: Copy a list of 64-bit floats in which one special "not a number" pattern means "missing", change that mark to another one, and every other "not a number" to the usual one.

Search words: sentinel, nan, conversion

## Versions

- **A**: the bits of every value are compared with the mark, with a branch
- **B** `sqlite-099`: each value is first compared with itself, and only a "not a number" is compared with the mark
- **C** `sqlite-099`: the same first question for eight values at once; the block is looked at again only if one of them is "not a number"
- **D**: no branch: both answers are worked out, and one is selected
- **E** `duckdb-061`: one bit for each value says whether it is missing; it is stored beside the numbers, and not at all if nothing is missing. Needs a storage order of its own.

## Go straight to

- hits: nothing or about 1 value in 100 is missing: **E** (`duckdb-061`). Gain over A 3.0-7.2x, B 2.9-7.2x, C 0.79-3.4x, D 0.71-1.83x. Slower than C in "1,000 values, nothing missing, copied" (compiled for plain x86-64), D in "500,000 values, 1 in 100 missing, copied" (compiled with AVX-512).
  - If the storage order is given: **D**. Gain over A 1.85-6.4x, B 1.56-6.9x, C 0.46-4.5x. Slower than C in "1,000 values, nothing missing, copied" (compiled for plain x86-64).
- hits: 3 values in 10 are missing or another "not a number":
  - Compiled for plain x86-64: **E** (`duckdb-061`). Gain over A 7.1-18x, B 6.6-18x, C 7.8-22x, D 0.68-1.82x. Slower than D in "500,000 values, 3 in 10 missing, copied" (compiled for plain x86-64).
    - If the storage order is given: **D**. Gain over A 9.5-10x, B 9.3-10x, C 10-12x.
  - Compiled with AVX-512 allowed: **D**. Gain over A 22-31x, B 23-28x, C 29-33x, E 0.89-2.5x. Slower than E in "1,000 values, 3 in 10 are another not-a-number, copied" (compiled with AVX-512).
- Anything else: **D**, the best over all measured cases without special needs. Gain over A 1.85-31x.

## Notes

- See the path `sum-of-numbers-with-missing-ones` if the values are added up.
- The bits of E must be made and kept up to date by whoever writes the values. That is not part of the times.
- Move the values as bits. Some processors and compilers change the bits of a "not a number" that passes through a float register.
- Write the question of C with vector comparisons. As a loop over eight values the AVX-512 build tested them one by one, which took up to 5x as long.
