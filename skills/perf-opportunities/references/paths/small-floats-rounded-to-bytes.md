# Small floats rounded to bytes

Problem: Round floats that are known to be from 0 to 255 to the nearest whole number and store them as bytes.

Search words: float to int, pack, saturate, cast

## Versions

- **A**: the rounding function of the C library
- **B**: the rounding function of the language, which the compiler may turn into instructions
- **C** `faiss-053`: a half is added and the fraction is cut off

## Go straight to

- size: any: **C** (`faiss-053`). Gain over A 5.3-6.4x, B 2.3-5.3x.

## Notes

- See the path `float-to-table-index` if the fraction is cut and the value must be limited.
- Limit the values first if they can lie outside: the versions then store different bytes.
- Not exactly the same result: within one, for a float directly below a half: adding a half can round it up.
