# Sum of products modulo a prime

Problem: Add up the products of two lists of numbers modulo a prime of 12, 23 or 61 bits.

Search words: lazy reduction, mersenne, modular, inner product

## Versions

- **A**: the remainder after each product; the compiler knows the prime. Not if the prime is known only when the program runs.
- **B**: the same, but the prime is known only when the program runs
- **C** `jpegturbo-041`: the remainder is found with a multiply-high by a stored inverse and one correction
- **D** `golang-108`: the second list is stored multiplied by a power of two, so that a remainder needs no division. Needs a storage order of its own.
- **E** `h2o-075`: products are added in 32 bits as long as the sum cannot overflow (387 of them with 12 bits), then one remainder
- **F** `h2o-075`: the same in 64 bits, with one remainder at the end (enough for 2^24 products of 12 bits)
- **G** `h2o-075`: the same in 64 bits for a prime of 23 bits, with a remainder after 2^18 products
- **H**: for the prime 2^61 - 1: the remainder of a number of 128 bits after each product, by the library
- **I**: for the prime 2^61 - 1: after each product the upper bits are added to the lower ones by a shift
- **J** `h2o-075`: for the prime 2^61 - 1: 63 products are added in 128 bits, then one remainder by a shift
- **K** `h2o-075`: the same after 8 products

## Go straight to

- size: about 4 pairs; shape: a prime of 12 bits: **B**. Gain over A 1.01-1.28x, C 1.08-1.09x, D 1.68-1.83x, E 1.12x, F 1.01-1.02x.
- size: about 4 pairs; shape: a prime of 23 bits: **A**. Gain over B 1.24-1.30x, C 1.17-1.27x, D 1.85-1.95x, G 1.06-1.16x.
  - If the prime is known only when the program runs: **G** (`h2o-075`). Gain over B 1.12-1.17x, C 1.09-1.10x, D 1.59-1.83x.
- size: 64 pairs or more; shape: a prime of 12 bits: **E** (`h2o-075`). Gain over A 13-44x, B 13-53x, C 14-55x, D 8.1-25x, F 1.12-2.3x.
- size: 64 pairs or more; shape: a prime of 23 bits: **G** (`h2o-075`). Gain over A 8.2-24x, B 10-31x, C 9.9-29x, D 5.9-13x.
- size: about 4 pairs; shape: the prime 2^61 - 1: **I**. Gain over H 1.77-1.79x, J 1.00-1.16x, K 0.91-1.11x.
- size: 64 pairs or more; shape: the prime 2^61 - 1: **J** (`h2o-075`). Gain over H 7.4-11x, I 2.9-4.1x, K 1.27-1.48x.

## Notes

- See the path `sum-of-products-of-polynomials` if polynomials are multiplied.
- See the path `transform-modulo-a-small-prime` if a transform is worked out modulo the prime.
- See the path `power-modulo-a-long-number` if the modulus has several words.
- Work out the number of products before a remainder from the largest product: the largest value of the sum divided by the square of the prime less one.
- All numbers must be below the prime.
- The shift works only for primes just below a power of two. At the end the sum must be brought below the prime.
