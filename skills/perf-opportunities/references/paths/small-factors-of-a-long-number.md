# Small factors of a long number

Problem: Find the first small odd prime that divides a long random number, or tell that none does.

Search words: trial division, gcd, modulo, remainder, multiply-high

## Versions

- **A**: for each prime a long division over all words, with the instruction that divides two words by one
- **B**: for each prime two ordinary remainders for each word
- **C** `golang-109`: the remainder by a product of three primes, then this one word is tested by each of the three
- **D** `golang-109`: the same with products of as many primes as fit into a word
- **E** `golang-109` + `fmt-054`: the same, and a prime is tested by a product with its inverse and a comparison
- **F** `golang-109` + `mimalloc-029`: the same, but the word is first reduced to 32 bits and tested by a product and a comparison
- **G** `golang-109` + `ffmpeg-111` + `fmt-054`: each word is multiplied by a stored remainder of 2^64, 2^128 and so on, all products are added in three words and reduced once

## Go straight to

- size: a number of two words: **E** (`golang-109` + `fmt-054`). Gain over A 3.3-4.1x, B 4.7-5.6x, C 1.89-2.2x, D 1.62-1.74x, F 1.67-2.0x, G 1.38-1.61x.
- size: a number of 16 words or more: **G** (`golang-109` + `ffmpeg-111` + `fmt-054`). Gain over A 14-20x, B 25-47x, C 6.0-9.4x, D 2.7-4.4x, E 2.5-4.3x, F 2.9-4.9x.
- Anything else: **G** (`golang-109` + `ffmpeg-111` + `fmt-054`), the best over all measured cases without special needs. Gain over A 2.4-20x.

## Notes

- See the path `zeros-at-the-end-of-a-number` if only the zeros at the end of a decimal number are taken off.
- The remainders by a product are taken with a stored reciprocal in C to G, so that no division instruction is left.
- G needs a stored remainder for each word of the longest number and each product. Making the tables was not timed.
- The inverse exists only for odd primes; test the lowest bit for 2.
- All versions stop at the first factor, so the time tells something about the number. That is harmless for a secret candidate only if it is thrown away then.
- Numbers of 3 to 15 words were not measured.
