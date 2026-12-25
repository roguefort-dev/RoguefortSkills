# Ranges and rising ids into a paged set

Problem: Add ids that come in rising order to a set that is stored as pages of 512 bits.

Search words: roaring, cached cursor

## Versions

- **A**: the page of each id is found with a binary search
- **B** `melonds-010`: the page of the id before is tried first
- **C** `harfbuzz-014`: one search for the first id of a page; an inner loop sets the bits of all following ids of this page
- **D** `harfbuzz-014`: the same, and an innermost loop collects the bits of one 64-bit word before it is written
- **E** `dolphin-286`: no pages: one bit for each possible id, cleared before use. Not if the ids have no small known upper bound.

## Go straight to

- order: ids side by side or with steps up to 8: **D** (`harfbuzz-014`). Gain over A 2.2-5.1x, B 1.52-2.8x, C 1.02-1.73x, E 0.81-1.38x. Slower than E in "3000 rising ids, steps up to 8, ns per id" (compiled for plain x86-64).
- order: steps up to 100 (about ten ids in a page): **E** (`dolphin-286`). Gain over A 2.8-11x, B 1.88-4.8x, C 1.37-3.1x, D 2.6-7.5x.
  - If the ids have no small known upper bound: **C** (`harfbuzz-014`). Gain over A 1.54-3.4x, B 1.25-1.54x, D 1.90-2.4x.
- order: steps so large that nearly every id has a page of its own: **E** (`dolphin-286`). Gain over A 3.2-7.1x, B 3.0-7.0x, C 3.1-5.9x, D 3.3-6.5x.
  - If the ids have no small known upper bound: **C** (`harfbuzz-014`). Gain over A 1.03-1.23x, B 0.91-1.21x, D 1.04-1.11x.
- Anything else: **C** (`harfbuzz-014`), the best over all measured cases without special needs. Gain over A 1.03-3.9x.

## Notes

- See the path `many-ranges-into-a-paged-set` if whole ranges are added.
- See the path `is-each-id-in-a-small-set` if ids are looked up.
- The versions with inner loops need rising ids. Test the order on the way and stop at an id that is smaller than the one before; what was added until then stays in the set.
