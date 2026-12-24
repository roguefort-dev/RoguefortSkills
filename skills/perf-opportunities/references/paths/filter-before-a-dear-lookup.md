# Filter before a dear lookup

Problem: A cheap filter stands in front of a dear look-up; decide whether to ask it.

## Versions

- **A**: every row goes to the look-up, without a filter
- **B**: every row goes through the filter first
- **C** `memchr-004`: the first batches are counted; if the filter drops few rows it stays off
- **D** `memchr-004`: the same, but the filter only rests and is tried again later, after longer and longer times

## Go straight to

- hits: half of the rows or fewer have a partner: **B**. Gain over A 1.12-3.1x, C 1.00-1.20x, D 0.99-1.22x.
- hits: nearly all rows have a partner: **A**. Gain over B 1.25-1.42x, C 0.88-1.06x, D 0.97-1.11x. Slower than C in "dear lookup, 1000000 keys, 100% found" (compiled for plain x86-64).
- hits: the share of rows with a partner changes on the way: **D** (`memchr-004`). Gain over A 0.94-1.20x, B 0.94-1.10x, C 0.98-1.24x.
- Anything else: **D** (`memchr-004`), the best over all measured cases without special needs.

## Notes

- See the path `prefilter-rows-by-join-keys` if the join table is an array indexed by the key.
