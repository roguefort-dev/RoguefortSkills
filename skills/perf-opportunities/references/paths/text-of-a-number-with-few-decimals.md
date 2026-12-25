# Text of a number with few decimals

Problem: Write 32-bit floats with a fixed number of decimals (at most 6) and without zeros at the end.

Search words: float to string, itoa, printf, fixed point, precision

## Versions

- **A**: the general routine of the library makes a new text; the zeros at its end are cut and it is appended
- **B** `pebble-058`: the general routine writes straight into the output; the zeros at the end are cut there
- **C** `redis-114`: the number times a power of ten becomes a whole number; its digits are made from the back, one division each. Not if a number may be 100 million or more, infinite or NaN, or if more than 6 decimals are wanted.
- **D** `redis-114` + `fmt-048`: the same whole number; the decimals are taken from the front of a fraction by multiplications. Not if a number may be 100 million or more, infinite or NaN, or if more than 6 decimals are wanted.
- **E** `redis-114`: the same whole number is split at the point; both parts are written in pairs of digits from a table. Not if a number may be 100 million or more, infinite or NaN, or if more than 6 decimals are wanted.
- **F** `redis-114` + `abseil-056`: the same split; eight digits are made at once inside one 64-bit word. Not if a number may be 100 million or more, infinite or NaN, or if more than 6 decimals are wanted.

## Go straight to

- size: any: **F** (`redis-114` + `abseil-056`). Gain over A 4.3-23x, B 3.2-21x, C 0.89-2.4x, D 1.18-1.85x, E 1.13-1.86x. Slower than C in "below 1, 0 decimals, ns per number" (compiled for plain x86-64).
  - If a number may be 100 million or more, infinite or NaN, or if more than 6 decimals are wanted: **B** (`pebble-058`). Gain over A 1.09-1.33x.

## Notes

- See the path `decimal-text-of-a-number` if whole numbers are written.
- See the path `zeros-behind-the-last-digit-of-a-text` if the 16 digits stand there already and only the zeros at the end must go.
- See the path `double-with-very-many-digits` if more decimals are wanted, up to thousands.
- See the path `point-inside-a-row-of-digits` if 16 digits and the place of the point are known already.
- Tested with values up to 100,000. A 64-bit float does not keep the exact product with a power of ten, so its last digit can differ.
- The product must be rounded to even on a tie, as the library does.
- If numbers can be out of these limits, test for that first and send them to the general routine.
- All versions write a small negative number that is rounded to zero as "0", without its sign.
