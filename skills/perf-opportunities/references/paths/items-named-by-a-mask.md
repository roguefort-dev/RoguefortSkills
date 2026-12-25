# Items named by a mask

Problem: Go through the set bits of small masks and work on the item that each bit names, somewhere in a large array.

Search words: cache miss, pointer chasing

## Versions

- **A**: no prefetch
- **B** `seastar-082`: before the work on an item, the next one is prefetched into the first cache and the one after it into the second
- **C** `seastar-082`: before the work on an item, only the next one is prefetched
- **D** `ffmpeg-094`: all items of the group are prefetched before the first one is used
- **E** `ffmpeg-094`: the same, with every cache line of each item
- **F** `ffmpeg-094`: at the start of a group, the items of the next group are prefetched
- **G** `haproxy-140`: one word of each item of the group is loaded in a pass of its own before the work

## Go straight to

- size: the items fit in the cache: **A**. Gain over B 0.92-1.85x, C 0.87-1.35x, D 0.92-1.60x, E 0.93-2.2x, F 0.92-1.59x, G 0.93-1.84x. Slower than C in "1000 items of 256 bytes, 8 of 8, all words" (compiled with AVX-512).
- size: far more than the cache; use: one word of each item, no further work: **A**. Gain over B 1.21-1.73x, C 1.06-1.44x, D 0.89-1.78x, E 0.89-2.2x, F 0.74-1.64x, G 1.09-2.0x. Slower than D in "200000 items of 64 bytes, 8 of 8, one word" (compiled for plain x86-64), E in "200000 items of 64 bytes, 8 of 8, one word" (compiled for plain x86-64), F in "200000 items of 64 bytes, 8 of 8, one word" (compiled with AVX-512).
- size: far more than the cache; use: the whole item is read, or much work follows: **F** (`ffmpeg-094`). Gain over A 1.14-2.8x, B 1.06-2.1x, C 1.03-2.1x, D 1.03-1.90x, E 1.03-1.93x, G 1.01-2.4x.
- Anything else: **F** (`ffmpeg-094`), the best over all measured cases without special needs. Gain over A 0.61-2.8x. Slower than A in "2000000 items of 64 bytes, 2 of 8, one word" (compiled for plain x86-64).

## Notes

- See the path `table-slot-known-before-the-work` if there is one slot in each step, and its number is known before longer work.
- F needs the masks and numbers of the next group before this group is done.
