# Long number in decimal text

Problem: Write a long binary number in decimal.

Search words: big integer, bignum, divide and conquer, itoa, radix

## Versions

- **A**: the whole number is divided by ten for each digit
- **B** `abseil-059`: divided by a billion for each nine digits
- **C** `luajit-075`: the number is built up again in groups of nine digits, from the highest word on
- **D**: divided by the largest power of ten in a word, 19 digits per pass, with a division of two words by one
- **E** `fmt-050`: 19 digits per pass, with a reciprocal instead of the division
- **F** `golang-019` + `fmt-050`: split in the middle by a large power of ten, down to 8 words, then 19 digits per pass
- **G** `golang-019` + `fmt-050`: the same, split down to 30 words

## Go straight to

- size: up to 32 words: **E** (`fmt-050`). Gain over A 3.6-14x, B 1.45-2.0x, C 1.28-1.55x, D 0.96-1.19x, F 1.00-1.07x, G 0.94-1.01x.
- size: 128 words or more: **G** (`golang-019` + `fmt-050`). Gain over A 41-72x, B 5.2-11x, C 3.4-7.2x, D 2.4-4.8x, E 1.92-4.0x, F 1.00-1.06x.
- Anything else: **G** (`golang-019` + `fmt-050`), the best over all measured cases without special needs. Gain over A 3.6-72x.

## Notes

- See the path `print-wide-integers` if the numbers have 128 or 256 bits.
- See the path `decimal-text-to-a-long-number` if the text is read, not written.
- See the path `long-number-from-hex-text` if the text is hexadecimal and is read.
- The powers of ten for the splitting are made once and kept; making them is not in these times.
