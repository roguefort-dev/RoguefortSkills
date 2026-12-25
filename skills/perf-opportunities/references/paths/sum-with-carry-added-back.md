# Sum with carry added back

Problem: Add up a block of 16-bit words so that every carry comes back in at the low end (the check sum of Internet packets).

Search words: internet checksum, ones complement, adc, tcp

## Versions

- **A**: the sum has 16 bits, and the carry is added back after each word
- **B** `opus-060` + `h2o-075`: the 16-bit words are added into a wide number, and the upper half is folded in once at the end
- **C** `seastar-085`: words of 32 bits are added into a number of 64 bits, and folded once at the end
- **D**: 16-bit words are added into sums of 32 bits; the block is cut every 65,536 words, where these sums go into one of 64 bits
- **E**: words of 64 bits; the carry of each addition is added to the next one
- **F**: words of 64 bits are split into a lower and an upper half with a sum for each; both are folded at the end

## Go straight to

- size: about 20 to 60 bytes: **C** (`seastar-085`). Gain over A 1.20-3.0x, B 1.00-1.21x, D 0.96-1.11x, E 1.24-1.42x, F 1.25-1.49x.
- size: about 1,500 bytes or more: **F**. Gain over A 16-42x, B 1.21-3.4x, C 0.80-1.69x, D 0.82-1.14x, E 2.5-7.1x. Slower than C in "1460 bytes, ns per block" (compiled with AVX-512), D in "1460 bytes, ns per block" (compiled with AVX-512).
- Anything else: **D**, the best over all measured cases without special needs. Gain over A 1.15-38x.

## Notes

- A last single byte counts as a word whose missing half is 0. All versions also take blocks that begin at an odd address.
- In D the cut is needed: without it a sum of 32 bits can overflow.
