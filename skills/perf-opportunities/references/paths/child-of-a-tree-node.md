# Child of a tree node

Problem: Find the child for a byte in a node of a prefix tree.

Search words: trie, radix tree, art, memchr

## Versions

- **A**: the edge bytes are compared one after the other
- **B** `haproxy-092`: memchr of the library
- **C** `haproxy-092`: the first two bytes are compared, then memchr
- **D**: 16 edge bytes at a time are compared in a vector, in the calling function
- **E** `croaring-077`: a kind of node for each size: up to 4 a loop, up to 16 one vector, up to 48 a table from byte to place, above that a place for every byte. Takes more memory.
- **F**: binary search in the edge bytes. Not if the edge bytes are not kept sorted.
- **G** `croaring-077`: smallest and largest edge byte, then what takes the least room: nothing, a bit map, the absent bytes, or the edge bytes. Not if the edge bytes are not kept sorted.

## Go straight to

- size: 1 edge: **A**. Gain over B 3.2-3.7x, C 0.90-0.95x, D 1.49-1.54x, E 0.98-1.03x, F 1.08-1.09x, G 1.05-1.06x.
- size: 2 to 4 edges: **D**. Gain over A 1.61-5.1x, B 2.1-2.3x, C 1.32-3.1x, E 1.25-1.92x, F 1.02-1.39x, G 1.49-1.76x.
- size: 8 to 16 edges: **D**. Gain over A 5.3-7.2x, B 2.1-2.3x, C 2.5-2.7x, E 0.93-1.02x, F 1.83-2.3x, G 2.1-2.6x.
- size: 36 to 100 edges: **E** (`croaring-077`). Gain over A 12-19x, B 2.5-4.1x, C 2.9-5.0x, D 1.57-10x, F 3.7-3.8x, G 3.5-5.6x.
  - If memory is tight: **B** (`haproxy-092`). Gain over A 4.4-4.9x, C 1.10-1.25x, D 0.61-2.5x, F 0.89-1.51x, G 0.87-2.2x. Slower than D in "36 edges, in order of arrival" (compiled with AVX-512), F in "100 edges, sorted" (compiled for plain x86-64), G in "100 edges, sorted" (compiled with AVX-512).
- size: 256 edges (every byte has a child); order: edges kept sorted: **G** (`croaring-077`). Gain over A 40-49x, B 10-11x, C 11x, D 15-18x, E 1.50x, F 6.3x.
  - If the edge bytes are not kept sorted: **E** (`croaring-077`). Gain over A 27-32x, B 6.8-7.2x, C 7.5-7.7x, D 10-12x.
    - If memory is tight: **B** (`haproxy-092`). Gain over A 3.9-4.5x, C 1.05-1.13x, D 1.40-1.78x.
- size: 256 edges (every byte has a child); order: edges as they came: **E** (`croaring-077`). Gain over A 26-32x, B 6.6-6.9x, C 7.4-7.5x, D 9.9-12x.
  - If memory is tight: **B** (`haproxy-092`). Gain over A 3.9-4.7x, C 1.09-1.13x, D 1.44-1.81x.
- size: mixed nodes, 8 of 10 with 1 or 2 edges: **D**. Gain over A 2.5x, B 1.38-1.41x, C 2.1x, E 1.78-1.88x, F 1.81-1.83x, G 2.2x.
- size: mixed nodes with 3 to 62 edges: **B** (`haproxy-092`). Gain over A 3.6x, C 1.27-1.28x, D 1.66-1.82x, E 1.11-1.22x, F 1.80-1.81x, G 2.1-2.6x.
- Anything else: **D**, the best over all measured cases without special needs. Gain over A 0.65-7.7x. Slower than A in "1 edges, in order of arrival" (compiled with AVX-512).

## Notes

- D reads up to 15 bytes behind the edges: they must belong to the node or the block, and a hit there must not count.
- The tables of E take 256 or 512 bytes for each large node.
- G takes the least memory. With all 256 edges in order it needs no search and is quicker than E.
- C and G look at the first edge at once, and E as measured has no kind for a node without edges: ask for an empty node first.
