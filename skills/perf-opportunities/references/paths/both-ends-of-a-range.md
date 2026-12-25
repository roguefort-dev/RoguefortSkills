# Both ends of a range

Problem: Find both ends of a range in a sorted array.

Search words: equal range, lower bound, upper bound

## Versions

- **A**: two binary searches with branches, one after the other
- **B**: the second search starts at the first result
- **C** `croaring-003`: the second search doubles its steps from the first result
- **D** `folly-044`: two searches without branches
- **E** `folly-044` + `tigerbeetle-080`: without branches, both possible next places requested ahead
- **F** `croaring-044`: both searches in lockstep with prefetch hints
- **G** `croaring-044` + `folly-044`: both searches in lockstep without branches

## Go straight to

- size: up to about 64,000 keys: **G** (`croaring-044` + `folly-044`). Gain over A 3.2-4.1x, B 2.2-3.9x, C 1.98-4.1x, D 1.05-1.17x, E 1.24-1.50x, F 2.2-4.0x.
- size: millions of keys; shape: short ranges: **C** (`croaring-003`). Gain over A 1.36-1.38x, B 1.13-1.14x, D 1.60-1.62x, E 1.09-1.10x, F 1.00-1.02x, G 1.34-1.37x.
- size: millions of keys; shape: ranges of any length: **F** (`croaring-044`). Gain over A 1.47-1.50x, B 2.2x, C 2.4x, D 1.43-1.44x, E 1.07-1.14x, G 1.17-1.20x.
- size: tree leaves of 15 to 61 entries; use: always the same few leaves: **D** (`folly-044`). Gain over A 2.2-2.4x, B 2.2-2.5x, C 2.1-2.4x, E 1.27-1.35x, F 2.1-2.4x, G 0.91-0.95x.
- size: tree leaves of 15 to 61 entries; use: many different leaves: **A**. Gain over B 0.99-1.13x, C 1.04-1.19x, D 1.37-1.68x, E 1.21-1.30x, F 1.11-1.13x, G 1.22-1.53x.
- Anything else: **G** (`croaring-044` + `folly-044`), the best over all measured cases without special needs. Gain over A 0.66-4.1x. Slower than A in "61 pointers in a leaf, many leaves" (compiled for plain x86-64).

## Notes

- The lower end must not be above the upper end: B and C then give the first place twice, the others do not.
