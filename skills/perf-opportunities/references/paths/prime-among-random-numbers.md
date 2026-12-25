# Prime among random numbers

Problem: Say whether a random odd number of 256 to 1,024 bits is prime, with small divisors first and 8 rounds of the Miller-Rabin test behind them.

Search words: trial division, montgomery, rsa, sieve

## Versions

- **A**: 2,048 small primes are tried by division, then all 8 rounds are always done
- **B** `curl-014`: 2,048 small primes; the test ends at the first round that fails
- **C** `boringssl-005` + `curl-014`: the same with 512 small primes
- **D** `boringssl-005` + `curl-014`: with 128 small primes
- **E** `boringssl-005` + `curl-014`: with 32 small primes
- **F** `boringssl-005` + `curl-014`: with 8 small primes
- **G** `curl-014`: no small primes; the test ends at the first round that fails
- **H** `curl-014` + `jpegturbo-041`: 2,048 small primes, tried 8 at a time with scaled reciprocals in place of divisions
- **I** `boringssl-005` + `curl-014` + `jpegturbo-041`: 512 small primes, 8 at a time with reciprocals
- **J** `boringssl-005` + `curl-014` + `jpegturbo-041`: 128 small primes, 8 at a time with reciprocals
- **K** `boringssl-005` + `curl-014` + `jpegturbo-041`: 32 small primes, 8 at a time with reciprocals
- **L** `boringssl-005` + `curl-014` + `jpegturbo-041`: 8 small primes, 8 at a time with reciprocals
- **M** `boringssl-005`: 128 small primes by division, then all 8 rounds

## Go straight to

- size: numbers of 256 or 512 bits:
  - Compiled for plain x86-64: **D** (`boringssl-005` + `curl-014`). Gain over A 4.2-6.2x, B 1.40-2.9x, C 1.03-1.34x, E 1.07-1.25x, F 1.38-1.58x, G 4.0-4.5x, H 1.38-3.1x, I 1.03-1.42x, J 1.01-1.05x, K 1.11-1.26x, L 1.41-1.59x, M 5.2-6.0x.
  - Compiled with AVX-512 allowed: **I** (`boringssl-005` + `curl-014` + `jpegturbo-041`). Gain over A 4.6-7.1x, B 1.51-3.4x, C 1.12-1.56x, D 1.09-1.17x, E 1.25-1.36x, F 1.60-1.72x, G 4.3-5.3x, H 1.12-1.61x, J 0.97-1.05x, K 1.19-1.35x, L 1.58-1.71x, M 5.6-6.9x.
- size: numbers of about 1,024 bits: **H** (`curl-014` + `jpegturbo-041`). Gain over A 5.2-5.5x, B 1.05-1.16x, C 0.99-1.06x, D 1.23-1.31x, E 1.63-1.73x, F 2.3-2.4x, G 6.9-7.3x, I 0.98-1.02x, J 1.23-1.29x, K 1.63-1.73x, L 2.3-2.4x, M 7.8-8.2x.
- Anything else: **D** (`boringssl-005` + `curl-014`), the best over all measured cases without special needs. Gain over A 4.2-6.2x.

## Notes

- The best number of small primes grows with the cost of a round. Find it by timing your own test.
- The measured rounds use fixed bases. That is enough for random numbers of your own; for numbers from strangers draw the bases at random and do more rounds.
- The early end shows only how soon a rejected number failed; a number that is kept passes every round. But if the kept number is to stay secret, the measured rounds are not safe: they read a table at places taken from the number and have branches that depend on it. Use powers that take the same steps for every number.
- The measured numbers have their highest bit set; the start values of the rounds rely on it.
