# Both ends of a range

Problem: Find both ends of a range in a sorted array.

## Versions

- **A**: two binary searches with branches, one after the other
- **B**: the second search starts at the first result
- **C** `croaring-003`: the second search doubles its steps from the first result
- **D** `folly-044`: two searches without branches
- **E** `tigerbeetle-080`: without branches, both possible next places requested ahead
- **F** `croaring-044`: both searches in lockstep with prefetch hints
- **G** `croaring-044` + `folly-044`: both searches in lockstep without branches

## Go straight to

- up to about 64,000 keys: **G** (`croaring-044` + `folly-044`). Faster than A 3.2-4.1x, B 2.2-4.0x, C 1.98-4.1x, D 1.05-1.17x, E 1.24-1.5x, F 2.2-4.0x.
- millions of keys, short ranges: **C** (`croaring-003`). Faster than A 1.35-1.39x, B 1.14-1.16x, D 1.6-1.81x, E 1.07-1.2x, F 1.0-1.07x, G 1.34-1.55x.
- millions of keys, ranges of any length: **F** (`croaring-044`). Faster than A 1.46x, B 2.2-2.3x, C 2.4-2.5x, D 1.52-1.6x, E 1.11-1.17x, G 1.19-1.24x.
- small tree leaves, always the same few: **G** (`croaring-044` + `folly-044`). Faster than A 2.2-2.7x, B 2.3-2.8x, C 2.3-2.6x, D 1.04-1.1x, E 1.4-1.44x, F 2.3-2.6x.
- small tree leaves, many different ones: **A** (as described above). Faster than B 1.02-1.13x, C 1.06-1.19x, D 1.59-1.63x, E 1.29-1.33x, F 1.1-1.17x, G 1.43-1.55x.
