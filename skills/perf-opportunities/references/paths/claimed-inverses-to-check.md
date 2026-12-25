# Claimed inverses to check

Problem: A sender gives pairs of numbers and says that they are inverse to each other modulo a prime; test each pair.

Search words: modular inverse, batch verification, hint

## Versions

- **A**: the inverse is computed as a power and compared
- **B**: the inverse is computed with the algorithm of Euclid and compared
- **C** `boringssl-009`: all inverses of a group from one inversion and three products each, then compared
- **D** `boringssl-004`: one product: it must be 1, and the claimed number must be in range
- **E** `boringssl-011`: one sum of all products, each times a random factor; if it is wrong, the halves are tested
- **F** `boringssl-011` + `h2o-075`: the same, the sum reduced only once in 32 products

## Go straight to

- size: any: **D** (`boringssl-004`). Gain over A 39-154x, B 17-65x, C 3.5-24x, E 0.93-20x, F 0.94-19x.

## Notes

- See the path `inverses-modulo-a-prime` if nobody gives the inverses and they have to be computed.
- The product alone also accepts the right number plus the prime: test the range too.
- The sender must not be able to guess the random factors of E and F.
- Refuse the number 0 first: A, B and C take 0 as its own inverse, and in C one 0 spoils the results of its whole group.
- Not exactly the same result: within a chance of about one in 2^60 that E or F accept a wrong pair.
