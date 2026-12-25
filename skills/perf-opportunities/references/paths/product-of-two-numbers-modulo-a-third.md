# Product of two numbers modulo a third

Problem: Work out a * b mod m for whole numbers of up to 64 bits.

Search words: mulmod, montgomery, barrett, reciprocal, 128-bit

## Versions

- **A**: the product in 128 bits, and the remainder of a division of 128 bits. Not if there is no product of 128 bits.
- **B** `fftw-018`: doubling and adding, bit by bit of the smaller factor, with a subtraction of m where needed
- **C** `fmt-050`: a reciprocal of m is made once; two multiplications give the quotient, which is off by two at most and is corrected. Not if there is no product of 128 bits. Not if m is used for a few products only, or can be 2^62 or more.
- **D**: the product and the remainder in 64 bits. Not if m can be 2^32 or more.
- **E**: the smaller factor is cut into pieces so short that each product fits into 64 bits; a remainder in 64 bits for each piece and for each shift. Not if m can be 2^63 or more.

## Go straight to

- size: m below 2^32: **D**. Gain over A 1.15-1.79x, B 2.3-20x, C 1.34-1.91x, E 1.30-1.96x.
  - If m can be 2^32 or more: **A**. Gain over B 1.30-17x, C 0.94-1.25x, E 0.92-1.38x.
    - If there is no product of 128 bits: **E**. Gain over B 1.19-15x.
      - If m can be 2^63 or more: **B** (`fftw-018`).
- size: m of about 40 bits; use: separate products, or one factor is always below 256: **A**. Gain over B 1.30-19x, C 0.99-1.19x, E 0.94-2.5x.
  - If there is no product of 128 bits: **E**. Gain over B 1.19-8.1x.
    - If m can be 2^63 or more: **B** (`fftw-018`).
- size: m of about 40 bits; use: factors of any size, and each product needs the one before: **C** (`fmt-050`). Gain over A 1.12-1.16x, B 5.9-6.6x, E 1.63-1.70x.
  - If there is no product of 128 bits: **E**. Gain over B 3.6-3.9x.
    - If m can be 2^63 or more: **B** (`fftw-018`).
- size: m of about 62 bits; use: one factor is always below 256: **A**. Gain over B 1.26-4.2x, C 0.98-1.28x, E 2.5-5.7x.
  - If there is no product of 128 bits: **B** (`fftw-018`). Gain over E 1.36-2.0x.
- size: m of about 62 bits; use: factors of any size: **C** (`fmt-050`). Gain over A 1.20-1.27x, B 9.2-29x, E 18-50x.
  - If there is no product of 128 bits: **B** (`fftw-018`). Gain over E 1.69-1.96x.
- Anything else: **B** (`fftw-018`), the best over all measured cases without special needs. Gain over A 0.04-0.79x. Slower than A in "a list, m of 62 bits, any factors" (compiled with AVX-512).

## Notes

- See the path `products-modulo-a-prime-in-a-chain` if the modulus is a fixed prime of several words.
- See the path `power-modulo-a-long-number` if the numbers have several words.
- See the path `remainders-by-the-same-long-number` if the numbers are longer than 64 bits.
- B and E are for machines and languages without a product in 128 bits. B needs a round for each bit of the smaller factor. The pieces of E are as long as the number of bits that m leaves free in 64: a factor of 40 bits makes two pieces with m of 40 bits, one of 62 bits makes 31 pieces with m of 62 bits, and there B is ahead. Sizes of m between these two were not timed.
- The time for making the reciprocal is not in the figures of C.
- The time of B and E depends on the factor. For secret numbers take none of these but a form without branches and divisions.
