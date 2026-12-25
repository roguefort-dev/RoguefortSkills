# Groups joined by links

Problem: Links between items arrive one after the other, and in between comes the question whether two items belong to the same group.

Search words: disjoint set, path compression, connected component

## Versions

- **A**: each item holds the number of its group; a link runs over all items and renames the second group
- **B**: each group has a list of its members; a link renames and moves the second group
- **C** `box2d-016`: the same lists, but the smaller group is renamed and moved
- **D** `box2d-011`: a parent for each item, the lower root stays, and paths are halved during each search

## Go straight to

- size: 300,000 items; rate: about one question for each link: **D** (`box2d-011`). Gain over B 1.37-1.39x, C 1.11-1.22x.
- size: 300,000 items; rate: ten questions for each link: **C** (`box2d-016`). Gain over D 1.22-1.26x. Measured with few links and small groups only.
- size: up to 2,000 items: **C** (`box2d-016`). Gain over A 1.02-154x, B 0.46-295x, D 1.45-4.3x. Slower than B in "2,000 items in a chain, linked in falling order" (compiled with AVX-512).
- Anything else: **C** (`box2d-016`), the best over all measured cases without special needs. Gain over A 1.02-154x.

## Notes

- See the path `flood-fill-a-region` if the items are pixels and one region is wanted.
- See the path `regions-of-touching-cells` if the items are the cells of a picture and the links are its neighbours.
- See the path `regions-of-touching-cells-on-threads` for the cells of a picture on several threads.
- The numbers of the groups differ between the versions; only the question "same group?" has the same answer.
- None of them can take a link away.
- For links that come from several threads at once there is `jolt-067`, atomic parents; that case was not measured here.
