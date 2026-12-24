# Root of a quotient modulo a prime

Problem: The square root of a quotient modulo a large prime.

## Versions

- **A**: the inverse as one power, the root as a second one, bit by bit
- **B** `boringssl-010`: the same two powers with planned chains
- **C** `libsodium-004`: root and quotient from one power, bit by bit
- **D** `libsodium-004` + `boringssl-010`: one power with a planned chain
- **E** `boringssl-009`: one inverse for 16 numbers, then a root for each. Not if the numbers come one at a time.

## Go straight to

- size: any: **D** (`libsodium-004` + `boringssl-010`). Gain over A 4.0-4.3x, B 1.98x, C 2.0-2.1x, E 1.08-1.09x.

## Notes

- See the path `inverses-modulo-a-prime` if only the quotient is wanted.
- See the path `power-with-a-public-exponent` if any other power is wanted.
- The test whether a root exists branches on the outcome: for public inputs.
