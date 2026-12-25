# Seen paths with own keys

Problem: Give each different path in a stream a number; the map must own its keys, and the paths are only borrowed.

Search words: intern, get or insert, double lookup

## Versions

- **A**: each path is copied into a key of its own, looked up, and inserted if it is missing
- **B** `envoy-093`: the borrowed path is looked up; a copy is made only for an insertion
- **C** `envoy-093` + `seastar-005`: the same, and the hash is computed once for both steps
- **D** `envoy-093` + `seastar-005` + `tigerbeetle-001`: the same, and the empty place where the lookup ended is used for the insertion
- **E**: the map of the library: its call for "find or insert" gets a copy of each path
- **F** `envoy-093`: the map of the library: a lookup with the borrowed path, then an insertion with a copy

## Go straight to

- rate: about 95 of 100 paths are known already: **F** (`envoy-093`). Gain over A 2.4-5.8x, B 1.15-1.46x, C 1.15-1.47x, D 1.16-1.49x, E 2.3-5.4x.
- rate: up to half of the paths are known already: **F** (`envoy-093`). Gain over A 1.06-1.74x, B 0.97-1.32x, C 0.93-1.32x, D 0.91-1.28x, E 0.95-1.50x.
- Anything else: **F** (`envoy-093`), the best over all measured cases without special needs. Gain over A 1.06-5.8x.

## Notes

- Making the map and freeing it is in the times.
- A cheap hash was used in all versions. Do not use it for paths that strangers choose.
- Between lookup and insertion nobody else may change the map, or the place that D remembers is wrong.
