# Uses moved to another value

Problem: Replace one value after the other in a program: every place that uses the old value shall use the new one, and after each step the number of uses of the new value is asked.

Search words: rauw, replace all uses, union-find, forwarding, ssa

## Versions

- **A**: before each replacement a table with the places of every value is made anew
- **B**: before each replacement all operands are read, the old value is replaced and the new one counted
- **C** `rocksdb-051`: the table is made once; each replacement adds the places of the old value to those of the new one
- **D** `haproxy-014`: the places of each value form a chain with a known start and end; the places are changed, and the two chains are joined in one step
- **E** `box2d-011` + `rocksdb-053`: a replacement only notes "a is now b" and adds the two counts; all operands are changed once at the end, along these notes. Not if somebody needs the places that use a value between two replacements.

## Go straight to

- rate: about 10 replacements in the whole program:
  - Compiled for plain x86-64: **E** (`box2d-011` + `rocksdb-053`). Gain over A 11-18x, B 1.01-1.26x, C 4.0-10x, D 0.82-3.2x. Slower than D in "1000 operands, even use, 10 values replaced" (compiled for plain x86-64).
    - If somebody needs the places that use a value between two replacements: **B**. Gain over A 11-15x, C 3.9-9.0x, D 0.81-2.9x. Slower than D in "1000 operands, even use, 10 values replaced" (compiled for plain x86-64).
  - Compiled with AVX-512 allowed: **B**. Gain over A 21-33x, C 7.4-16x, D 1.72-6.5x, E 1.88-1.97x.
- size: 1,000 operands; rate: a fifth of all values are replaced: **D** (`haproxy-014`). Gain over A 56-59x, B 2.3-5.3x, C 4.3-5.0x, E 1.06-1.25x.
- size: 200,000 operands; rate: a fifth of all values are replaced: **E** (`box2d-011` + `rocksdb-053`). Gain over C 2.8-5.0x, D 1.74-2.1x.
  - If somebody needs the places that use a value between two replacements: **D** (`haproxy-014`). Gain over C 1.48-2.7x.
- Anything else: **D** (`haproxy-014`), the best over all measured cases without special needs. Gain over A 5.1-59x.

## Notes

- See the path `one-value-put-in-place-of-another` if nobody asks for the number of uses between two replacements.
- The time of C and D includes making the table or the chains once, that of E the pass at the end.
- In E the notes must not form a ring: a value that was replaced is never used as a new one.
- A and B were not timed with 13,333 replacements in 200,000 operands: their time grows with both numbers.
- Skip a value that is to be replaced by itself: D would join the chain with itself, and E would count its uses twice.
