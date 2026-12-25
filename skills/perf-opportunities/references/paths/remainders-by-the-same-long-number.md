# Remainders by the same long number

Problem: Bring many products below the same long number: remainders of numbers with twice as many words of 64 bits.

Search words: barrett, modular reduction, montgomery, bignum, reciprocal

## Versions

- **A**: a long division for each number, with the division instruction of the processor for each word
- **B** `fmt-050`: the inverse of the top word of the divisor is made for each call, and each word of the quotient is estimated by a product
- **C** `fmt-050`: the same, and the inverse is kept as long as the divisor stays the same
- **D**: the inverse of the whole divisor is made for each call, and the quotient comes from two long products
- **E** `mimalloc-028`: the inverse of the whole divisor is kept as long as the divisor stays the same
- **F** `mimalloc-028`: one word: the inverse is kept; two products and at most two corrections give the remainder. Not if the divisor has more than one word.
- **G**: one word: a single division instruction of 128 by 64 bits. Not if the divisor has more than one word.

## Go straight to

- size: a divisor of one word: **G**. Gain over A 5.6-5.7x, B 6.1-6.5x, C 4.4-7.2x, D 31-33x, E 6.3-33x, F 1.35-2.1x.
  - If the divisor has more than one word: **A**. Gain over B 1.07-1.17x, C 0.78-1.29x, D 5.4-5.8x, E 1.12-5.9x. Slower than C in "1 limb, one divisor" (compiled for plain x86-64).
- size: a divisor of 2 words; rate: the same divisor for many numbers: **E** (`mimalloc-028`). Gain over A 1.13-1.18x, B 1.20-1.28x, C 1.01-1.04x, D 5.1-5.3x.
- size: a divisor of 4 to 64 words, or a divisor of 2 words or more that is new after ten numbers or fewer: **A**. Gain over B 0.95-1.09x, C 0.92-1.78x, D 2.4-4.8x, E 0.90-4.8x. Slower than E in "4 limbs, one divisor" (compiled for plain x86-64).
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `product-brought-below-a-long-modulus` if the modulus is known when the program is compiled.
- See the path `power-modulo-a-long-number` if many products follow each other with an odd modulus.
- See the path `long-number-over-one-word` if the quotient is wanted, and the divisor is a single word.
- See the path `product-of-two-numbers-modulo-a-third` if all numbers have at most 64 bits.
- For two words or more a kept inverse gained little on this processor (Zen 4, which divides fast). On a processor with a slow division the inverse of the top word matters more.
- The number has to be smaller than the square of the divisor, and for G its upper word smaller than the divisor; otherwise the instruction stops the program.
- The inverse of the whole divisor as it is made here is wrong for a power of two, which needs only a mask anyway.
- If the divisor is secret, the time of all these versions tells something about it.
