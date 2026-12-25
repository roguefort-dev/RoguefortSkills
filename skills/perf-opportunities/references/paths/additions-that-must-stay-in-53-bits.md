# Additions that must stay in 53 bits

Problem: Add two whole numbers that are in the range of 53 bits, and find out whether the sum is still in it.

Search words: overflow check, small integer

## Versions

- **A**: the sum is compared with the lowest and with the highest number; both answers are joined into one branch
- **B**: the same two compares, each with a branch of its own
- **C**: both numbers are shifted up by 11 bits, so that the sum overflows the register exactly if it leaves the range; the overflow flag is tested, the sum is shifted back
- **D** `mgba-044`: 2^52 is added to the sum; it is in range if no bit from 53 up is set
- **E** `memchr-021`: the sums of a block of 64 are written and their bad bits joined with OR; only a block with a bad one is looked at again

## Go straight to

- use: each sum decides how the program goes on: **B**. Gain over A 1.00-1.75x, C 1.11-1.66x, D 0.98-1.30x.
- use: lists of sums, hardly any out of range: **A**. Gain over B 1.07-2.8x, C 1.00-2.2x, D 0.78-1.01x, E 0.67-1.46x. Slower than D in "500,000 sums, 0% out of range, lists" (compiled with AVX-512), E in "1,000 sums, 0% out of range, lists" (compiled for plain x86-64).
- use: lists of sums, many out of range: **A**. Gain over B 4.0-5.9x, C 0.94-2.2x, D 0.98-1.08x, E 1.05-5.9x.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- Both numbers must be in range before the sum: C loses the upper bits of a larger one.
- C and D need a range that ends at a power of two (-2^52 to 2^52 - 1). For another one, such as -(2^53 - 1) to 2^53 - 1, take A or B.
- E writes a sum that is out of range first and replaces it by the mark afterwards: nobody may read the output in between.
