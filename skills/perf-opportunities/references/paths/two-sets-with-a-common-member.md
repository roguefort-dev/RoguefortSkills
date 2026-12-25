# Two sets with a common member

Problem: Do two hash sets have a member in common?

Search words: disjoint, intersection, probe

## Versions

- **A**: the set of the common members is made, and its size is looked at
- **B** `croaring-008`: the common members are counted
- **C** `croaring-025`: the members of the second set are looked up in the first until one is found, whatever their sizes
- **D** `dolphin-302` + `croaring-025`: the members of the smaller set are looked up in the larger one until one is found
- **E** `pebble-084` + `dolphin-302` + `croaring-025`: a small filter that each set keeps can say no first; then the same. Not if the sets keep no filter.

## Go straight to

- size: at most a few dozen members in the smaller set: **E** (`pebble-084` + `dolphin-302` + `croaring-025`). Gain over A 1.64-5384x, B 0.94-13x, C 0.68-508x, D 0.71-15x. Slower than C in "common member? 8 in 8, a inside b" (compiled with AVX-512), D in "common member? 8 in 8, a inside b" (compiled for plain x86-64).
  - If the sets keep no filter: **D** (`dolphin-302` + `croaring-025`). Gain over A 1.19-5753x, B 0.87-12x, C 0.81-499x. Slower than B in "common member? 8 in 8, unrelated" (compiled for plain x86-64), C in "common member? 8 in 8, a inside b but for one" (compiled with AVX-512).

## Notes

- See the path `one-set-inside-another` if all members must be common.
- See the path `ids-in-both-of-two-large-sets` if the common members themselves are needed.
- See the path `ids-in-any-of-two-large-sets` if the two sets are to be joined into one.
- If the sets share nothing, every member of one must be looked up; only the filter can avoid that.
- With thousands of members in both sets take D as well. With equal sizes C does the same work, but if the second set is by far the larger one, C still walks it.
