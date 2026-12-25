# Product of two long numbers

Problem: Multiply two whole numbers of many machine words.

Search words: karatsuba, bignum, schoolbook, toom

## Versions

- **A**: each word of the one is multiplied with all words of the other, and the row is added to the result
- **B** `h2o-075`: the products that belong to the same word of the result are added up first, in three words, and the carry is passed on once for each column
- **C** `golang-018`: both numbers are cut in halves; three products of halves instead of four, again and again down to 16 words
- **D** `golang-018`: the same down to 32 words
- **E** `golang-018`: the same down to 64 words

## Go straight to

- size: up to 16 words each: **A**. Gain over B 1.28-1.50x, C 1.00-1.19x, D 1.00-1.18x, E 1.00-1.19x.
- size: 32 words or more each, and the lengths can be halved down to 16 words: **C** (`golang-018`). Gain over A 1.18-9.4x, B 1.50-10x, D 1.14-1.25x, E 1.18-1.71x.
- size: one of the numbers has an odd length of about 37 words: **A**. Gain over B 1.13-1.16x, C 0.94-0.98x, D 0.94-0.98x, E 0.94-0.98x.
- Anything else: **C** (`golang-018`), the best over all measured cases without special needs. Gain over A 0.84-9.4x. Slower than A in "4 by 4 words, per product of two words" (compiled for plain x86-64).

## Notes

- See the path `product-of-many-numbers` if a whole list is multiplied.
- See the path `square-of-a-long-number` if both factors are the same number.
- C, D and E multiply an odd length word by word, so nothing is gained there. If the lengths differ, the longer number is cut into pieces as long as the shorter one.
- C, D and E need room for the differences of the halves and the inner products, about six times the length of a number.
- C, D and E compare the halves with branches, so their time depends on the numbers. Do not use them in this form for secret numbers.
