# Trees that hold few keys

Problem: Keep a great many ordered maps of which most hold only a few keys.

Search words: small map, b-tree, sorted array, linear search

## Versions

- **A**: a tree whose first leaf has room for 16 pairs at once
- **B**: a tree whose first leaf grows from 1 to 2, 4, 8 and 16 pairs
- **C** `h2o-013`: the first leaf with 16 pairs lies inside the owner, without an allocation
- **D** `netty-036`: one pair lies inside the owner; a second one makes a leaf that grows
- **E**: one sorted array for each map, which grows
- **F**: the ordered map of the standard library

## Go straight to

- use: memory counts; hits: most maps hold 1 to 4 keys (fewest bytes): **D** (`netty-036`). Gain over A 4.0-6.3x, B 1.10-1.33x, C 4.1-6.5x, E 1.21-1.83x, F 2.8-4.5x.
- use: memory counts; hits: maps hold up to 16 keys, or some hundred (fewest bytes): **E**. Gain over A 1.51-1.70x, B 1.09-1.70x, C 1.55-1.77x, D 1.09-1.70x, F 1.17-1.56x.
- use: filling the maps; hits: nearly all maps hold one key: **D** (`netty-036`). Gain over A 4.1-9.0x, B 5.6-6.5x, C 2.8-3.3x, E 3.3-8.2x, F 5.5-10x.
- use: filling the maps; hits: most maps hold several keys: **C** (`h2o-013`). Gain over A 0.97-1.64x, B 0.98-2.3x, D 0.97-1.57x, E 0.90-1.35x, F 1.16-2.3x.
- use: searching; hits: nearly all maps hold one key: **D** (`netty-036`). Gain over A 1.56-1.97x, B 1.36-1.74x, C 1.32-1.52x, E 1.08-1.33x, F 2.4-2.6x.
- use: searching; hits: most maps hold several keys: **E**. Gain over A 1.14-2.4x, B 1.20-2.5x, C 0.66-1.84x, D 1.13-2.6x, F 1.06-3.3x. Slower than C in "search 200000 trees, mostly 1 to 4 keys" (compiled with AVX-512).
- Anything else: **D** (`netty-036`), the best over all measured cases without special needs. Gain over A 0.88-9.0x. Slower than A in "build 1000 trees, 1 to 16 keys" (compiled for plain x86-64).

## Notes

- See the path `few-texts-as-keys-of-a-map` if each map has three to eight texts as keys and needs no order.
- In E every new key moves all larger ones. That was measured up to 200 keys; with many thousands use a tree.
- The memory of F is an estimate.
- Freed memory was kept for the next request here, so an allocation was cheap. With a slow allocator C and D gain more.
- C takes 312 bytes for each map, also for an empty one.
