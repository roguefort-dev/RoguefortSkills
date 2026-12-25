# Divide floats by one number

Problem: Divide all numbers of a list of floats by the same number.

Search words: reciprocal, multiply

## Versions

- **A**: a division for each item
- **B**: the divisor is tested once; if its reciprocal is safe, each item is multiplied by it, else divided
- **C** `liquiddsp-036`: the reciprocal is stored with the divisor, each item is multiplied by it, no test. Not if the divisor can be so small or so large that its reciprocal is not a normal number.

## Go straight to

- size: up to about 16 floats of 32 bits; shape: ordinary divisor: **A**. Gain over B 0.94-1.25x, C 0.97-1.24x.
- size: up to about 16 floats of 64 bits; shape: ordinary divisor: **B**. Gain over A 1.05-1.75x, C 0.88-1.00x. Slower than C in "64 bits, 3 items, ordinary divisor" (compiled for plain x86-64).
- size: 100 items or more; shape: ordinary divisor: **B**. Gain over A 1.34-4.1x, C 0.87-1.05x. Slower than C in "64 bits, 100 items, ordinary divisor" (compiled for plain x86-64).
- shape: the divisor is so small that its reciprocal overflows: **A**. Gain over B 0.94-1.29x.
- Anything else: **B**, the best over all measured cases without special needs. Gain over A 0.78-4.1x. Slower than A in "32 bits, 3 items, tiny divisor" (compiled for plain x86-64).

## Notes

- See the path `lists-divided-by-another-list` if each place has a divisor of its own, used for several lists.
- See the path `numbers-brought-near-one` if the divisor is the largest item and only the size of the numbers matters.
- With a reciprocal a quotient that should be a whole number can come out just below it: do not cut it to an integer afterwards.
- Not exactly the same result: within the last digit.
