# Both ends of a range

Problem: Find both ends of a range in a sorted array.

## Versions

- **A**: two binary searches with branches, one after the other
- **B**: the second search starts at the first result
- **C** `croaring-003`: the second search doubles its steps from the first result
- **D** `folly-044`: two searches without branches
- **E** `folly-044` + `tigerbeetle-080`: without branches, both possible next places requested ahead
- **F** `croaring-044`: both searches in lockstep with prefetch hints
- **G** `croaring-044` + `folly-044`: both searches in lockstep without branches

## Go straight to

- size: up to about 64,000 keys: **G** (`croaring-044` + `folly-044`). Gain over A 3.2-4.1x, B 2.2-4.0x, C 1.98-4.1x, D 1.05-1.17x, E 1.24-1.50x, F 2.2-4.0x.
- size: millions of keys; shape: short ranges: **C** (`croaring-003`). Gain over A 1.35-1.39x, B 1.14-1.16x, D 1.60-1.81x, E 1.07-1.20x, F 1.00-1.07x, G 1.34-1.55x.
- size: millions of keys; shape: ranges of any length: **F** (`croaring-044`). Gain over A 1.46x, B 2.2-2.3x, C 2.4-2.5x, D 1.52-1.60x, E 1.11-1.17x, G 1.19-1.24x.
- size: tree leaves of 15 to 61 entries; use: always the same few leaves: **D** (`folly-044`). Gain over A 2.1-2.4x, B 2.2-2.5x, C 2.1-2.4x, E 1.27-1.36x, F 2.2-2.4x, G 0.91-0.96x.
- size: tree leaves of 15 to 61 entries; use: many different leaves: **A**. Gain over B 1.02-1.13x, C 1.06-1.19x, D 1.59-1.63x, E 1.29-1.33x, F 1.10-1.16x, G 1.43-1.55x.
- Anything else: **G** (`croaring-044` + `folly-044`), the best over all measured cases without special needs.

## Notes

- The lower end must not be above the upper end: B and C then give the first place twice, the others do not.
