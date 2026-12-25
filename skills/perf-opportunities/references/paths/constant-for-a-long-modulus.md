# Constant for a long modulus

Problem: Compute 2^(2N) mod m for an odd modulus m that fits into N bits (whole words), the constant that brings numbers into the scaled form for products modulo m.

Search words: montgomery, r squared, modular exponentiation, rsa

## Versions

- **A**: the number 1 is doubled 2N times, with a subtraction if the value gets too large
- **B** `boringssl-003`: begins with the largest power of two below m and does only the doublings that are left
- **C** `boringssl-001`: a few doublings, then squarings, each of which doubles the exponent
- **D** `boringssl-001` + `boringssl-003`: begins with the power below m, then squarings from 8 or a little more on
- **E** `boringssl-001` + `boringssl-003`: the same, but more doublings, and squarings only at the end
- **F** `netty-167`: a long division, digit by digit. Its time depends on the input: not for secrets.
- **G** `netty-167` + `fmt-050`: the long division, each digit through a reciprocal of the first word. Its time depends on the input: not for secrets.

## Go straight to

- size: modulus of up to about 400 bits: **F** (`netty-167`). Gain over A 59-89x, B 38-54x, C 25-51x, D 4.5-6.6x, E 4.6-7.1x, G 0.81-1.10x. Slower than G in "modulus of 377 bits, for each constant" (compiled for plain x86-64).
  - If the input is secret: **D** (`boringssl-001` + `boringssl-003`). Gain over A 12-14x, B 7.7-9.1x, C 4.8-7.8x, E 1.03-1.08x.
- size: modulus of about 1,000 bits or more: **F** (`netty-167`). Gain over A 116-191x, B 68-99x, C 59-113x, D 10-21x, E 9.9-15x, G 0.96-1.03x.
  - If the input is secret: **E** (`boringssl-001` + `boringssl-003`). Gain over A 11-13x, B 6.6-7.3x, C 5.7-7.8x, D 1.00-1.45x.
- Anything else: **E** (`boringssl-001` + `boringssl-003`), the best over all measured cases without special needs. Gain over A 11-13x.

## Notes

- See the path `long-division-by-a-secret-number` if any long number is divided by a secret one.
- See the path `power-modulo-a-long-number` if the products or the power themselves are to be computed.
- The time of F and G depends on the modulus: never for a secret one, such as a prime factor of a private key.
- B, D and E show the length of the modulus in bits. That must be public.
- The squarings of C, D and E work for odd moduli only.
- F and G as measured need a modulus of at least two words whose highest word is not 0.
