# Roots of the first whole numbers

Problem: Make a table of a root or a power of every whole number below n.

Search words: sieve, lookup table, cbrt, powf, multiplicative

## Versions

- **A**: the function of the library is called for every entry
- **B** `ffmpeg-017`: it is called for primes only; a sieve multiplies the value of each prime into all its multiples, and once more into those of its square, its cube and so on
- **C**: it is called for primes only; a linear sieve finds the smallest prime factor p of each n, and f(n) = f(p) * f(n / p)

## Go straight to

- size: about 64 entries; use: a cube root or a power function: **B** (`ffmpeg-017`). Gain over A 1.55-3.1x, C 0.93-1.14x.
- size: 1,000 to 10,000 entries; use: a cube root or a power function: **C**. Gain over A 2.6-6.3x, B 0.95-1.17x.
- size: 100,000 entries or more; use: a cube root or a power function: **C**. Gain over A 2.5-6.7x, B 1.09-1.22x.
- size: any; use: a square root, which is one instruction: **A**. Gain over B 1.16-9.1x, C 1.63-7.3x.
- Anything else: **C**, the best over all measured cases without special needs. Gain over A 0.14-6.7x. Slower than A in "square root, one instruction, 2000000 entries (ns)" (compiled with AVX-512).

## Notes

- It works only if f(a * b) = f(a) * f(b), as for roots and powers. A logarithm needs sums in place of products.
- Keep the products in 64-bit floats and round at the end. Set the entry of 0 by itself; that of 1 is 1.
- B knows a prime by its entry, which is still 1. If the function can give 1 for a prime, keep a separate mark.
- The same table was made again and again. A program that makes its table once may gain a little less with 64 or 1,000 entries, because the processor has not learnt the branches.
- While it is made, B needs a 64-bit float for each entry, C also a 32-bit number and a list of the primes.
- Not exactly the same result: within the last digit: B and C multiply rounded factors, so now and then a float is the neighbour of the right one.
