# Copy target close behind source

Problem: A loop reads one buffer and writes another one on a different page; only the place of the target within its page can be chosen.

Search words: aliasing, 4k aliasing

## Versions

- **A**: the target starts 16 bytes behind the place of the source in the page
- **B**: the target starts 16 bytes before it
- **C**: the target starts 32 bytes behind it
- **D**: both start at the same place
- **E** `dav1d-058`: the target starts one cache line further
- **F** `highway-091`: the target starts four cache lines further
- **G**: the target starts half a page further

## Go straight to

- size: any: **D**. Gain over A 1.00-1.70x, B 1.00-1.60x, C 1.00-1.09x, E 1.00-1.16x, F 0.98-1.05x, G 1.00-1.03x.

## Notes

- See the path `buffers-at-equal-page-offsets` if many buffers are read together.
- See the path `rings-of-one-size-written-in-step` if several rings are written a few bytes at a time.
- A load seems to depend on an earlier store if the last 12 bits of both addresses overlap; whole vectors at the same place do not.
