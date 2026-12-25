# Running sum of a long list

Problem: On a graphics processor every item of one long list needs the sum of all items up to it.

Search words: prefix sum, cumulative sum, scan

A compute kernel, timed on a graphics card (RX 6800 XT), not on a processor.

## Versions

- **A**: one workgroup walks through the whole list, 64 items at a time
- **B** `bevy-147`: three dispatches: running sums inside blocks of 1,024, running sum of the block totals, then the total before each block is added to its items
- **C** `bevy-147`: the same with blocks of 4,096
- **D** `bevy-147`: as B, but the sums inside a block go through shared memory and not through a subgroup operation
- **E** `bevy-147`: three dispatches: only the total of each block of 1,024, running sum of the totals, then running sums that begin with the total before the block; each result is written once
- **F** `bevy-147`: the same with blocks of 4,096
- **G** `bevy-147`: two dispatches: running sums inside blocks of 1,024, then each workgroup adds up the totals before its block itself and adds that to its items
- **H** `bevy-147`: the same with blocks of 4,096
- **I** `bevy-147`: the same with blocks of 16,384
- **J** `bevy-147`: two dispatches: only the totals of blocks of 1,024, then each workgroup adds up the totals before its block itself and writes the running sums
- **K** `bevy-147`: the same with blocks of 4,096
- **L** `bevy-147`: the same with blocks of 16,384
- **M** `bevy-147` + `onetbb-001`: as E, but a block whose start is known already is finished in the first dispatch, and the last one leaves it out
- **N** `bevy-147` + `onetbb-001`: the same with blocks of 4,096

## Go straight to

- size: about 1 million items: **J** (`bevy-147`). Gain over A 232x, B 2.3x, E 1.15x.
- size: about 4 million items: **K** (`bevy-147`). Gain over A 360x, B 2.3x, C 1.51x, D 2.7x, E 1.32x, F 1.06x, G 1.21x, H 1.21x, J 1.15x, M 1.22x, N 1.06x.
- size: about 67 million items (256 MB): **N** (`bevy-147` + `onetbb-001`). Gain over B 1.53x, C 1.51x, D 1.79x, E 1.17x, F 1.11x, I 1.38x, L 1.13x, M 1.04x.
- Anything else: **E** (`bevy-147`), the best over all measured cases without special needs. Gain over A 202-273x.

## Notes

- See the path `running-sum-on-threads` if threads of a processor do it.
- In the test only the first block knew its start early, so what M and N gain with the longest list does not come from blocks that were finished early. The reason was not found.
- In G to L every workgroup reads all totals before its own block, so that work grows with the square of the number of blocks. It was used for up to 4,096 blocks.
- M and N keep a mark in the highest bit, so their sums must stay below 2^31.
