# Groups for rows longer than a subgroup

Problem: A kernel changes each item of a matrix by itself, and the size of its workgroup is taken from the matrix, whose rows are longer than a subgroup.

Search words: local size, workgroup_size, idle lanes, wave64

A compute kernel, timed on a graphics card (RX 6800 XT), not on a processor.

## Versions

- **A**: 48 lanes on one row, so that a quarter of a subgroup of 64 has no work
- **B** `ncnnvk-045`: the group is rounded up to 64 lanes on one row; lanes behind the end of the row return at once
- **C** `mesa-169`: 64 lanes by four rows, four full subgroups in one group
- **D**: 8 by 8 lanes
- **E**: the rows are ignored: 64 lanes go over the matrix as one long list

## Go straight to

- shape: rows of about 100 items: **C** (`mesa-169`). Gain over A 2.2x, B 1.52x, D 1.65x, E 1.26x.
- shape: rows of about 1,000 items; size: a few million items, which the cache holds: **C** (`mesa-169`). Gain over A 1.33x, B 1.02x, D 1.56x, E 1.53x.
- shape: rows of about 1,000 items; size: tens of millions of items, beyond the cache: **A**. Gain over B 1.01x, C 1.01x, D 1.00x, E 1.00x.
- Anything else: **C** (`mesa-169`), the best over all measured cases without special needs. Gain over A 0.99-2.2x.

## Notes

- See the path `groups-for-rows-shorter-than-a-subgroup` if a row has fewer items than a subgroup has lanes.
- See the path `row-sums` if the items of a row are added up.
- The subgroup size was fixed at 64 for all versions. E works only if the rows lie without gaps.
