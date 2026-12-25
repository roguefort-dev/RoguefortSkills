# Long number over one word

Problem: Divide a long number by one word.

Search words: bignum, reciprocal, barrett, multiply-high, limb

## Versions

- **A**: the library divides two words by one for each word
- **B**: one step for each bit
- **C**: two ordinary divisions for each word if the divisor is below 2^32, else the library
- **D** `boringssl-070`: the division instruction for two words by one, written as assembly. Not if the program also runs on processors that have no such instruction, or a slow one (older x86-64).
- **E** `fmt-050`: two products with a reciprocal, which is made anew for each number
- **F** `fmt-050`: two products with a reciprocal that was made before. Not if each number has a divisor of its own.

## Go straight to

- size: any: **D** (`boringssl-070`). Gain over A 1.51-2.0x, B 13-68x, C 1.37-1.96x, E 0.86-2.1x, F 0.86-1.66x. Slower than E in "4096 words, always 10^19, per word" (compiled with AVX-512), F in "4096 words, always 10^19, per word" (compiled with AVX-512).
  - If the program also runs on processors that have no such instruction, or a slow one (older x86-64): **E** (`fmt-050`). Gain over A 0.75-1.86x, B 8.1-51x, C 0.73-1.86x, F 0.80-1.00x. Slower than A in "1 words, divisor of 40 to 64 bits, per word" (compiled for plain x86-64), C in "1 words, divisor below 2^32, per word" (compiled for plain x86-64), F in "1 words, divisor below 2^32, per word" (compiled for plain x86-64).

## Notes

- See the path `remainders-by-the-same-long-number` if only the remainders are wanted, or the divisor is longer than one word.
- The instruction faults if the quotient does not fit one word, so the remainder must go in as the upper word. Test for a divisor of zero first, in every version.
