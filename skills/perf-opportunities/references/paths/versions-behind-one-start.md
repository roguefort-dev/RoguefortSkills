# Versions behind one start

Problem: Find out which of up to 64 marked versions lie behind a branch.

Search words: reachability, commit graph, generation number, git, ancestor

## Versions

- **A**: a full search from the branch for each marked version
- **B** `git-020` + `meshopt-013`: a search for each, which does not go below the level of the marked version; a mark is the number of the question
- **C** `redis-010` + `meshopt-013`: one walk that ends when all of them are found
- **D** `redis-010` + `meshopt-013` + `git-020`: one walk that does not go below the lowest level of all marked versions
- **E** `redis-010` + `meshopt-013` + `git-020` + `git-024`: the same; when the lowest one is found, the bound rises to the next
- **F** `redis-010` + `meshopt-013` + `git-020` + `git-024`: the same, and the version with the highest level is taken first, from a heap
- **G** `box2d-001` + `redis-010`: the versions lie in the order of their age; one loop goes from the branch back to the oldest marked version and passes a mark on to the parents. Needs a storage order of its own.

## Go straight to

- use: the marked versions are close to the branch, and all lie behind it: **G** (`box2d-001` + `redis-010`). Gain over A 13534-17106x, B 5.0-8.1x, C 77-362x, D 2.6-12x, E 1.11-2.4x, F 7.0-22x.
  - If the storage order is given: **E** (`redis-010` + `meshopt-013` + `git-020` + `git-024`). Gain over A 6748-7045x, B 3.3-4.8x, C 38-319x, D 1.30-11x, F 3.5-20x.
- use: the marked versions are spread over the whole history: **E** (`redis-010` + `meshopt-013` + `git-020` + `git-024`). Gain over A 572-585x, B 5.9-21x, C 7.3-43x, D 7.2-41x, F 20-61x, G 1.36-5.3x.
- use: one marked version is old and does not lie behind the branch: **G** (`box2d-001` + `redis-010`). Gain over A 1090-1269x, B 7.1-11x, C 6.7-11x, D 6.6-10x, E 6.8-11x, F 14-21x.
  - If the storage order is given: **C** (`redis-010` + `meshopt-013`). Gain over A 162-173x, B 0.96-1.08x, D 0.95-1.00x, E 0.96-1.01x, F 1.40-2.8x.
- Anything else: **E** (`redis-010` + `meshopt-013` + `git-020` + `git-024`), the best over all measured cases without special needs. Gain over A 161-7045x.

## Notes

- See the path `versions-ahead-and-behind` if the versions behind a branch are to be counted.
- See the path `starts-that-reach-a-version` if one version is given and the branches are asked.
- See the path `halving-point-of-a-history` if a version is wanted that splits the open ones into halves.
- See the path `bitmaps-of-chosen-versions` if the same questions come again and again, so that stored sets of versions pay.
- See the path `objects-behind-some-but-not-others` if a list of objects is wanted, not a yes or no for versions.
- The numbers of the levels must be stored with the versions, and the number of the question can wrap around: clear the marks then.
- With an old marked version that does not lie behind the branch, no walk with a stack was clearly ahead of another: each must see nearly everything.
