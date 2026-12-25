# Square of a long number

Problem: Work out the exact square of a number of 2 to 1,000 words of 64 bits.

Search words: bignum, karatsuba, limb, schoolbook

## Versions

- **A**: words of 32 bits, every word times every word
- **B** `postgresql-132`: words of 64 bits, every word times every word
- **C**: each pair of words once, then one pass to double, one for the squares of the words, one to add them
- **D** `dotnet-124`: each pair of words once, row by row; doubled and squares added in one pass at the end
- **E** `dotnet-124`: column by column, each product of a pair added twice to a sum of three words
- **F** `eigen-004`: cut in halves: two squares by the same way and one rectangle that is added twice. Its time depends on the input: not for secrets.
- **G** `golang-018` + `dotnet-124`: three squares of half the length down to 80 words, then as in D. Its time depends on the input: not for secrets.
- **H** `golang-018` + `dotnet-124`: three squares of half the length down to 40 words, then as in D. Its time depends on the input: not for secrets.
- **I** `dotnet-008` + `dotnet-124`: zero words at the low end cut off first, then as in D. Its time depends on the input: not for secrets.
- **J** `dotnet-008` + `golang-018` + `dotnet-124`: zero words cut off, then three squares of half the length down to 40 words. Its time depends on the input: not for secrets.

## Go straight to

- size: up to about 5 words; shape: no zero words at the low end: **E** (`dotnet-124`). Gain over A 5.8-6.7x, B 1.27-1.54x, C 1.40-1.96x, D 1.24-1.68x, F 1.30-1.99x, G 1.30-1.98x, H 1.30-1.99x, I 1.30-1.91x, J 1.37-2.2x.
- size: 16 to about 100 words; shape: no zero words at the low end: **D** (`dotnet-124`). Gain over A 7.0-9.2x, B 1.43-1.96x, C 1.05-1.17x, E 1.08-1.23x, F 1.25-1.32x, G 1.00-1.01x, H 0.94-1.01x, I 1.00-1.01x, J 0.94-1.02x.
- size: 256 words or more; shape: no zero words at the low end: **H** (`golang-018` + `dotnet-124`). Gain over A 14-25x, B 3.1-5.5x, C 1.65-2.8x, D 1.53-2.7x, E 1.89-3.2x, F 1.76-2.8x, G 1.03-1.06x, I 1.60-2.7x, J 0.98-1.00x.
  - If the input is secret: **D** (`dotnet-124`). Gain over A 8.7-9.2x, B 1.96-2.0x, C 1.01-1.08x, E 1.14-1.23x.
- size: up to about 100 words; shape: a third or more of the words zero at the low end: **I** (`dotnet-008` + `dotnet-124`). Gain over A 6.3-254x, B 1.44-54x, C 1.60-31x, D 1.40-28x, E 1.08-34x, F 1.47-35x, G 1.47-28x, H 1.47-25x, J 0.71-1.10x. Slower than J in "64 words, 90% zero at the low end" (compiled for plain x86-64).
  - If the input is secret: **D** (`dotnet-124`). Gain over A 4.4-9.2x, B 1.03-1.96x, C 1.05-1.23x, E 0.76-1.23x. Slower than E in "5 words, a third zero at the low end" (compiled with AVX-512).
- size: 256 words or more; shape: a third or more of the words zero at the low end: **J** (`dotnet-008` + `golang-018` + `dotnet-124`). Gain over A 26-980x, B 6.0-220x, C 3.1-111x, D 3.0-108x, E 3.5-127x, F 3.3-111x, G 1.88-46x, H 1.81-42x, I 1.00-2.2x.
  - If the input is secret: **D** (`dotnet-124`). Gain over A 8.6-9.2x, B 1.95-2.0x, C 1.00-1.04x, E 1.14-1.21x.
- Anything else: **D** (`dotnet-124`), the best over all measured cases without special needs. Gain over A 4.0-9.2x.

## Notes

- See the path `product-of-two-long-numbers` if the factors are different numbers.
- The versions that split the number stop a carry early, and the last two count zero words: their time tells something about the number.
