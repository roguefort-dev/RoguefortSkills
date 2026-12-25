# Common keys of groups

Problem: Find all pairs of groups that share keys (edges, tags, words), and how many.

Search words: self-join, adjacency, sparse matrix, co-occurrence

## Versions

- **A**: every pair of groups is compared key by key
- **B**: the keys of each group are sorted, then every pair is merged
- **C** `bevy-024`: a map from key to the groups that hold it, and a second map that counts each pair
- **D** `bevy-024` + `highway-006`: key and group in one word, sorted; equal keys lie side by side
- **E** `bevy-024` + `meshopt-078`: the owners of each key are placed by counting, then all pairs are sorted. Not if the keys are not small whole numbers.
- **F** `bevy-024` + `meshopt-078` + `meshopt-011`: owners placed by counting; for each group an array of counts that is cleared through the list of what was touched. Not if the keys are not small whole numbers.

## Go straight to

- size: up to a few hundred groups: **F** (`bevy-024` + `meshopt-078` + `meshopt-011`). Gain over A 6.0-151x, B 4.8-125x, C 5.6-38x, D 1.57-3.6x, E 1.07-1.45x.
  - If the keys are not small whole numbers: **D** (`bevy-024` + `highway-006`). Gain over A 3.0-43x, B 2.4-35x, C 2.7-13x.
- size: thousands of groups: **E** (`bevy-024` + `meshopt-078`). Gain over C 7.3-24x, D 1.37-2.2x, F 1.04-1.24x.
  - If the keys are not small whole numbers: **D** (`bevy-024` + `highway-006`). Gain over C 5.4-12x.
- Anything else: **D** (`bevy-024` + `highway-006`), the best over all measured cases without special needs. Gain over A 3.0-43x.

## Notes

- Each key may stand in a group only once; otherwise the versions count differently.
