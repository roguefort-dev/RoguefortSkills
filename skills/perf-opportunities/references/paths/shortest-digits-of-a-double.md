# Shortest digits of a double

Problem: Turn 64-bit floats into their shortest decimal that reads back to the same number, as whole digits and a power of ten.

Search words: ryu, schubfach, grisu, float to string

## Versions

- **A**: the number is printed into a text on the heap, and the text is read back
- **B**: the same with a buffer on the stack
- **C** `questdb-051`: the digits are computed as a whole number with a table of powers of ten; zeros at the end are taken off by dividing
- **D** `questdb-051`: the same, but the zeros are found by multiplication and a comparison
- **E** `questdb-051`: the same, but whole numbers take a short way first
- **F** `duckdb-077` + `questdb-051`: the number is multiplied by a power of ten, rounded and divided back; if that gives the same number, its digits are done, else as in D
- **G** `duckdb-077`: the same try, else as in B. Not if some numbers can fail the try.

## Go straight to

- shape: prices with 2 digits behind the point: **F** (`duckdb-077` + `questdb-051`). Gain over A 18-27x, B 9.3-13x, C 2.8-3.9x, D 2.3-3.2x, E 2.3-3.3x, G 1.03-1.04x.
- shape: whole numbers: **E** (`questdb-051`). Gain over A 42-54x, B 20-24x, C 8.0-9.7x, D 6.5-7.9x, F 1.26-1.32x, G 1.34-1.35x.
- shape: 1 to 6 digits behind the point, sums with rounding errors, or any bits: **D** (`questdb-051`). Gain over A 9.2-16x, B 4.8-7.5x, C 0.99-1.19x, E 0.94-1.20x, F 1.09-1.73x, G 1.28-8.4x.
- Anything else: **E** (`questdb-051`), the best over all measured cases without special needs. Gain over A 8.1-54x.

## Notes

- See the path `decimal-floats-in-few-bits` to pack such numbers.
- See the path `shortest-text-of-a-double` if the text itself is wanted.
- Zero, a sign, infinity and NaN are taken care of before.
- F and G are equally fast as long as the try succeeds. In G a number that fails it costs as much as in B, several times the time of D.
- The try in F and G has a limit of size, above which the scaled number is no longer exact.
- The table of powers was made before; that time is not counted.
- Not exactly the same result: within the last digit where two shortest decimals are equally near.
