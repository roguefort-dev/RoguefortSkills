# Check sum made of two running sums

Problem: Work out a check sum of two running sums (a += byte, b += a, both modulo 65,521), as in Adler-32.

Search words: checksum, deferred reduction

## Versions

- **A**: both remainders are taken after each byte
- **B**: the plain loop, with the remainders only after as many bytes as the sums can hold (5,552)
- **C** `zlibng-047`: in groups of 16 bytes: b grows by 16 times the old a plus the bytes times the weights 16 to 1; a plain loop
- **D** `zlibng-047`: the same with groups of 32 bytes and products of bytes and weights in AVX2. Needs AVX2.
- **E** `libdeflate-065`: the bytes are added up for each of the 32 places; the weights are multiplied in once per 4,096 bytes. Needs AVX2.

## Go straight to

- size: 16 bytes:
  - Compiled for plain x86-64: **B**. Gain over A 4.5x, C 1.33x, D 1.35x, E 1.36x.
  - Compiled with AVX-512 allowed: **C** (`zlibng-047`). Gain over A 5.8x, B 1.24x, D 1.67x, E 1.74x.
- size: 256 bytes or more: **E** (`libdeflate-065`). Gain over A 55-151x, B 5.9-15x, C 3.6-15x, D 0.94-1.74x.
  - On a processor without AVX2: **B**. Gain over A 9.5-10x, C 1.01-1.07x.
- Anything else: **C** (`zlibng-047`), the best over all measured cases without special needs. Gain over A 3.4-16x.

## Notes

- The number of bytes between two remainders follows from the largest possible sums. State it as a formula in the code.
- With 16 bytes D and E have no whole group of 32 and run only their rest loop: their time there says nothing about the technique.
