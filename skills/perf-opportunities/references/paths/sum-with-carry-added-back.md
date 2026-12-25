# Sum with carry added back

Problem: Add up a block of 16-bit words so that every carry comes back in at the low end (the check sum of Internet packets).

Search words: internet checksum, ones complement, adc, tcp

## Versions

- **A**: the sum has 16 bits, and the carry is added back after each word
- **B** `opus-060` + `h2o-075`: the 16-bit words are added into a wide number, and the upper half is folded in once at the end
- **C** `seastar-085`: words of 32 bits are added into a number of 64 bits, and folded once at the end
- **D** `postgresql-130`: a plain loop adds 16-bit words into a sum of 32 bits, which the compiler can turn into vector code; the block is cut every 65,536 words, where the sum goes into one of 64 bits
- **E**: the same sums, with 16 additions written out by hand in each round
- **F**: the same sums, but the address is turned into a whole number and back in each round
- **G**: words of 64 bits; the carry of each addition is added back at once
- **H**: words of 64 bits are split into a lower and an upper half with a sum for each; both are folded at the end

## Go straight to

- size: about 20 to 60 bytes: **C** (`seastar-085`). Gain over A 1.19-3.0x, B 0.96-1.21x, D 0.96-1.11x, E 1.00-1.16x, F 1.31-1.98x, G 1.23-1.42x, H 1.24-1.48x.
- size: about 1,500 bytes: **D** (`postgresql-130`). Gain over A 15-28x, B 1.64-2.6x, C 0.97-1.43x, E 1.24-2.8x, F 6.5-12x, G 2.5-4.5x, H 0.96-1.23x.
- size: 64 KB or more: **H**. Gain over A 19-42x, B 1.32-3.4x, C 0.94-1.69x, D 0.94-1.14x, E 1.37-3.9x, F 7.5-17x, G 3.2-7.1x.
- Anything else: **D** (`postgresql-130`), the best over all measured cases without special needs. Gain over A 1.18-38x.

## Notes

- A last single byte counts as a word whose missing half is 0. All versions also take blocks that begin at an odd address.
- In D, E and F the cut is needed: without it a sum of 32 bits can overflow.
- B, C, D and H are fast for long blocks because the compiler makes vector code of them. E and F hide the simple loop from it: look at the code.
