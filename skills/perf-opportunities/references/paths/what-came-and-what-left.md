# What came and what left

Problem: Each round gives the numbers of the items that are visible now, each once; which ones came and which ones left since the last round.

Search words: set difference, diff, sparse set, enter/leave

## Versions

- **A**: two hash sets, each asked for the items of the other
- **B** `box2d-014`: both lists are kept sorted and walked side by side
- **C** `box2d-014`: the same, but equal lists are found first by comparing them as a whole
- **D** `bevy-091`: a byte for each item with a bit for now and one for before; all bytes are looked at. Not if the numbers of the items are not small.
- **E** `bevy-091`: the same, eight bytes at a time. Not if the numbers of the items are not small.
- **F** `croaring-001`: two bitmaps, compared word by word. Not if the numbers of the items are not small.
- **G** `meshopt-013`: each item keeps the number of the round in which it was last seen. Not if the numbers of the items are not small.

## Go straight to

- hits: about 1 in 100 items visible; order: the numbers come sorted: **C** (`box2d-014`). Gain over A 3.4-23x, B 0.81-3.1x, D 8.0-153x, E 2.3-23x, F 1.07-6.1x, G 0.78-5.3x. Slower than B in "4096 items, 1% visible, 2% replaced, sorted" (compiled with AVX-512), G in "4096 items, 1% visible, 2% replaced, sorted" (compiled for plain x86-64).
- hits: about 1 in 100 items visible; order: the numbers come in any order: **F** (`croaring-001`). Gain over A 2.7-5.0x, B 1.27-3.9x, C 1.24-3.5x, D 6.6-35x, E 1.92-3.8x, G 0.62-1.65x. Slower than G in "4096 items, 1% visible, 2% replaced, any order" (compiled for plain x86-64).
  - If the numbers of the items are not small: **C** (`box2d-014`). Gain over A 1.24-3.5x, B 0.93-1.35x.
- hits: about half of the items visible; rate: nothing or little changes in a round: **E** (`bevy-091`). Gain over A 15-40x, B 1.62-19x, C 0.81-18x, D 1.73-4.7x, F 0.72-2.3x, G 2.2-3.8x. Slower than C in "4096 items, 50% visible, nothing changes, sorted" (compiled with AVX-512), F in "262144 items, 50% visible, nothing changes, any order" (compiled with AVX-512).
  - If the numbers of the items are not small: **C** (`box2d-014`). Gain over A 1.10-42x, B 1.00-3.1x.
- hits: about half of the items visible; rate: half of them are replaced in a round: **F** (`croaring-001`). Gain over A 12-31x, B 3.5-17x, C 3.5-17x, D 3.3-5.5x, E 2.5-4.4x, G 4.1-15x.
  - If the numbers of the items are not small: **C** (`box2d-014`). Gain over A 1.62-5.6x, B 0.99-1.03x.
- Anything else: **C** (`box2d-014`), the best over all measured cases without special needs. Gain over A 1.10-42x.

## Notes

- The number of the round (G) must not wrap, or all marks must be cleared when it does. The first round must not have the number that follows the empty mark.
- No number may come twice in a round: B, C and G would then report wrong items.
- Both answers are sorted here. A and G need a sort for it, which falls away if the order does not matter.
