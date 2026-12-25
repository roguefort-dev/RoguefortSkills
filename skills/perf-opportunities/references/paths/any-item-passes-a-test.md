# Any item passes a test

Problem: Does any item of a list pass a test (here: is any number zero)?

Search words: exists, predicate

## Versions

- **A**: a test and a branch for each item, with an exit at the first hit
- **B** `memchr-021`: the answers of 8 items are joined with OR before each exit
- **C** `memchr-021`: the answers of 32 items are joined before each exit
- **D** `memchr-021`: the answers of 256 items are joined before each exit
- **E** `ppsspp-104`: the answers are joined in 16 lanes, which are looked at once for each 256 items
- **F**: all answers are joined, no exit

## Go straight to

- size: about 16 items: **B** (`memchr-021`). Gain over A 1.30-2.3x, C 1.00-2.4x, D 1.00-2.8x, E 1.02-1.12x, F 0.99-1.03x.
- size: about 100 items or more: **C** (`memchr-021`). Gain over A 1.27-10x, B 0.98-1.51x, D 0.96-11x, E 1.32-6.9x, F 0.93-66x.
- Anything else: **C** (`memchr-021`), the best over all measured cases without special needs. Gain over A 0.90-10x.

## Notes

- See the path `any-number-that-is-not-zero` if the question is whether any bit is set at all.
- The items behind the hit are tested too: the test must have no side effect, and all items must be readable.
- If the hit nearly always is among the first three items, a few single tests before the blocks help.
