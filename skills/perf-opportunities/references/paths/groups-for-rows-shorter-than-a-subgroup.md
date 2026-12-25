# Groups for rows shorter than a subgroup

Problem: A kernel changes each item of a matrix by itself, and the size of its workgroup is taken from the matrix, whose rows are shorter than a subgroup.

Search words: local size, workgroup_size, idle lanes, wave32

A compute kernel, timed on a graphics card (RX 6800 XT), not on a processor.

## Versions

- **A**: rows of 20: a group of 20 lanes for each row
- **B**: rows of 6: a group of 6 lanes for each row
- **C** `ncnnvk-045`: the group is rounded up to 64 lanes, still for one row; lanes behind the end of the row return at once
- **D** `mesa-169`: rows of 20: 20 lanes by four rows
- **E** `ncnnvk-045` + `mesa-169`: rows of 20: four rows, and the width is raised to 32 lanes
- **F** `ncnnvk-045` + `mesa-169`: rows of 6: four rows, and the width is raised to 16 lanes
- **G**: 8 by 8 lanes; lanes behind the end of the row return at once
- **H**: the rows are ignored: 64 lanes go over the matrix as one long list

## Go straight to

- shape: rows of about 20 items: **D** (`mesa-169`). Gain over A 3.1-3.4x, C 3.1-3.4x, E 1.00-1.24x, G 1.17-1.23x, H 1.00-1.07x.
- shape: rows of about 6 items: **H**. Gain over B 9.9x, C 9.9x, F 2.7x, G 1.40x.
- Anything else: **H**, the best over all measured cases without special needs. Gain over A 3.1-3.2x.

## Notes

- See the path `groups-for-rows-longer-than-a-subgroup` if a row has more items than a subgroup has lanes.
- See the path `jobs-smaller-than-a-subgroup` if the items of a row depend on each other.
- See the path `row-sums` if the items of a row are added up.
- Rows of 20 were timed with subgroups of 64 and of 32 lanes, rows of 6 only with 64. H works only if the rows lie without gaps.
