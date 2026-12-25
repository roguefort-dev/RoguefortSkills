# Comments beside nodes

Problem: For each node, in the order of the text, find the comments before it, inside it and right behind it that were not taken yet.

Search words: ast, printer, attach, trivia

## Versions

- **A**: three binary searches in the list of all comments for each node
- **B**: three binary searches in the part of the list that is not taken yet
- **C** `kafka-011`: one cursor in the sorted comments, which moves on with the nodes
- **D** `oxc-049`: the place of the next comment is kept; a node that ends well before it skips everything, the others search
- **E** `oxc-049` + `kafka-011`: the same test first, the other nodes move the cursor

## Go straight to

- hits: at most about one comment for 20 nodes, or all comments at the front: **E** (`oxc-049` + `kafka-011`). Gain over A 2.9-65x, B 2.4-43x, C 1.72-3.2x, D 0.96-3.1x.
- hits: about one comment for two nodes: **C** (`kafka-011`). Gain over A 9.6-11x, B 12-14x, D 5.2-6.0x, E 0.78-1.16x. Slower than E in "1000 nodes, one for 2 nodes" (compiled with AVX-512).
- Anything else: **E** (`oxc-049` + `kafka-011`), the best over all measured cases without special needs. Gain over A 2.9-65x.

## Notes

- The comments must be sorted by place. The kept place changes whenever a comment is taken.
- The test must include the distance behind the node in which a comment still belongs to it.
