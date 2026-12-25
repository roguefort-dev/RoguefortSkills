# Product of many numbers

Problem: Multiply a list of small whole numbers into one long number, such as a factorial.

Search words: bignum, balanced tree, product tree

## Versions

- **A**: the long result is multiplied by one factor after the other
- **B**: factors are joined in a machine word while they fit; the long result is multiplied by one full word after the other
- **C** `rayon-027`: the list is cut in halves again and again, the two products are multiplied word by word
- **D** `rayon-027` + `golang-018`: halves as in C; two long products are multiplied with three products of half the size instead of four
- **E** `rayon-027` + `golang-018`: factors joined in words first as in B, then halves as in D
- **F** `ffmpeg-005` + `golang-018`: factors joined in words first; then the two shortest numbers, taken from a heap, are always multiplied next

## Go straight to

- size: about 15 factors: **A**. Gain over B 1.15-1.37x, C 2.0-4.3x, D 2.1-4.4x, E 1.05-1.46x, F 2.2-4.7x.
- size: 100 to 1,000 factors: **B**. Gain over A 1.11-5.1x, C 2.0-6.5x, D 1.50-6.7x, E 1.21-2.2x, F 2.1-5.8x.
- size: 10,000 factors or more: **E** (`rayon-027` + `golang-018`). Gain over A 3.5-9.9x, B 1.28-2.4x, C 2.3-3.9x, D 1.04-1.41x, F 1.04-1.49x.
- Anything else: **B**, the best over all measured cases without special needs. Gain over A 0.73-5.1x. Slower than A in "15 factors, random of 32 bits" (compiled for plain x86-64).

## Notes

- See the path `product-of-two-long-numbers` if there are only two factors and both are long.
- See the path `product-of-many-factors` if the numbers are floats and the product leaves their range.
- The factors have at most 32 bits. Test for a factor of zero first, or zero words stay in the number.
- D, E and F use the three smaller products only for parts of 32 words or more.
