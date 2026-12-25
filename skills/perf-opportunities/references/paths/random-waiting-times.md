# Random waiting times

Problem: Draw random waiting times (numbers with an exponential distribution).

Search words: log, ziggurat

## Versions

- **A**: minus the logarithm of an even random number, with the 64-bit function of the library
- **B**: the same with the 32-bit function
- **C** `abseil-019`: 256 strips under the curve: a random word chooses a strip and a place in it, one compare accepts nearly always; a loop with the exponential function does the rest
- **D** `volk-046` + `cmsisdsp-028`: four generators side by side and an own logarithm (exponent bits and a polynomial) for 64 numbers at a time; the rest of a block is thrown away
- **E** `volk-046` + `cmsisdsp-028` + `sqlite-053`: the same, and numbers that are left of a block of 64 are kept for the next calls

## Go straight to

- size: 1 to 16 numbers for each call: **E** (`volk-046` + `cmsisdsp-028` + `sqlite-053`). Gain over A 1.55-12x, B 1.35-6.2x, C 1.11-2.3x, D 2.7-18x.
- size: 1,000 numbers or more for each call: **D** (`volk-046` + `cmsisdsp-028`). Gain over A 3.1-19x, B 2.3-9.8x, C 1.20-3.2x, E 0.98-1.02x.
- Anything else: **E** (`volk-046` + `cmsisdsp-028` + `sqlite-053`), the best over all measured cases without special needs. Gain over A 1.55-19x.

## Notes

- The versions with 32-bit numbers have a largest result of about 17, those with 64 bits one of about 37. The strips have no such end.
- An own function for AVX2 in place of what the compiler makes from the loops over 64 numbers gave no further gain.
- Not exactly the same result: within other numbers of the same distribution.
