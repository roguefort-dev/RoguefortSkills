# Power modulo a long number

Problem: Multiply or raise numbers of 2 to 64 words of 64 bits modulo a long number.

Search words: modular exponentiation, rsa, montgomery, bignum, reduction

## Versions

- **A**: a long division after every product, with the division instruction for each digit
- **B** `fmt-050`: the same, but each digit comes from two multiplications with a reciprocal
- **C** `golang-108`: the numbers are kept multiplied by a power of two; after each word of the product one word is reduced away by a multiplication. Not if the modulus can be even.
- **D** `golang-108` + `h2o-075`: the same form, but the whole product is made first and then reduced. Not if the modulus can be even.
- **E** `golang-108`: for a single product one factor is changed into this form by a first product, so two are needed. Not if the modulus can be even.

## Go straight to

- use: a power with an exponent of hundreds of bits: **C** (`golang-108`). Gain over A 1.06-1.80x, B 1.08-2.1x, D 0.99-1.07x.
  - If the modulus can be even: **A**. Gain over B 0.97-1.16x.
- use: a single product: **A**. Gain over B 0.96-1.26x, E 1.15-1.83x.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `power-with-a-public-exponent` if the modulus is a fixed prime.
- See the path `products-modulo-a-prime-in-a-chain` if the modulus fits into one word.
- See the path `product-brought-below-a-long-modulus` if the modulus is 2^255 - 19.
- See the path `transform-modulo-a-small-prime` if a transform is worked out modulo a prime of one word.
- See the path `sum-of-products-modulo-a-prime` if the prime is small and products are added up.
- See the path `sum-of-products-of-polynomials` if polynomials modulo a small prime are multiplied.
- See the path `constant-for-a-long-modulus` if the constant that brings numbers into the scaled form is made anew for each modulus.
- The gain in a power shrinks with the length of the number and is small at 64 words.
- The change into the form and back is part of the time of a power. The constants for each modulus are made in front and are not timed; they need one long division.
- No version takes the same time for all numbers. For a secret exponent or secret numbers all branches and table places that depend on them must go.
- The numbers must already be below the modulus.
