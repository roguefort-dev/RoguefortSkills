# One set inside another

Problem: Is every member of one hash set also in another one?

Search words: set containment, subset, intersection

## Versions

- **A**: the second set is copied, and all members are looked up
- **B** `croaring-008`: the common members are counted, and the count is compared with the size
- **C** `croaring-025`: the members are looked up until one is missing
- **D** `dolphin-302` + `croaring-025`: the sizes are compared first; then the same
- **E** `pebble-084` + `dolphin-302` + `croaring-025`: sizes first; then a small filter that each set keeps can say no; then the same. Not if the sets keep no filter, or members are taken out without making the filter anew.

## Go straight to

- size: up to a few thousand members: **E** (`pebble-084` + `dolphin-302` + `croaring-025`). Gain over A 0.96-17773x, B 0.82-16916x, C 0.82-10x, D 0.90-13x. Slower than B in "subset? 8 in 8, a inside b" (compiled for plain x86-64), C in "subset? 8 in 8, a inside b" (compiled for plain x86-64).
  - If the sets keep no filter, or members are taken out without making the filter anew: **D** (`dolphin-302` + `croaring-025`). Gain over A 0.82-6884x, B 0.78-5802x, C 0.82-3.3x. Slower than A in "subset? 3000 in 3000, a inside b" (compiled with AVX-512), B in "subset? 3000 in 3000, a inside b" (compiled with AVX-512), C in "subset? 8 in 8, a inside b but for one" (compiled with AVX-512).
- size: hundreds of thousands of members: **C** (`croaring-025`). Gain over A 1.32-575440x, B 0.96-453949x, D 0.89-1.13x, E 1.00-1.64x. Slower than D in "subset? 200000 in 200000, a few in common" (compiled for plain x86-64).
- Anything else: **D** (`dolphin-302` + `croaring-025`), the best over all measured cases without special needs. Gain over A 0.82-582315x. Slower than A in "subset? 3000 in 3000, a inside b" (compiled with AVX-512).

## Notes

- See the path `two-sets-with-a-common-member` if one common member is enough.
- See the path `ids-in-both-of-two-large-sets` if the common members themselves are needed.
- See the path `ids-in-any-of-two-large-sets` if the two sets are to be joined into one.
- The filter had 1,024 bits. With many more members than bits it is full and says nothing.
- If the first set is not the larger one, C and D look up the same members; small differences between them are no gain.
