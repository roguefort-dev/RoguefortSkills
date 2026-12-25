# Separators of a tree node

Problem: Find the child of a search tree node: the first separator text that is not below the key.

Search words: b-tree, memcmp, linear search

## Versions

- **A**: a binary search that compares the whole texts
- **B** `libdeflate-007`: the same, but bytes that are known to be equal at both ends of the range are skipped
- **C** `duckdb-060`: the first 8 bytes of each separator stand as a number beside the pointer; the text is read only if they are equal
- **D**: the start that all separators share is compared once; the 8 bytes behind it stand as a number beside the pointer
- **E** `highway-077`: the same numbers, but all of the node are compared and the smaller ones are counted
- **F** `valkey-065`: the four bytes behind the shared start lie in four columns, one for each place; plain loops compare whole columns
- **G** `valkey-065`: the same columns compared with vectors; if several separators are equal in all four bytes, a binary search among them. Needs AVX2.
- **H** `valkey-065`: the same with vectors; equal ones are compared one by one. Needs AVX2.
- **I**: the binary search of the library

## Go straight to

- shape: texts that differ within a few bytes behind their shared start: **G** (`valkey-065`). Gain over A 1.90-6.4x, B 2.2-5.5x, C 1.38-4.3x, D 1.26-2.7x, E 0.88-2.7x, F 1.74-3.7x, H 0.96-1.12x, I 1.96-12x. Slower than E in "numbered names, 32 separators, one node" (compiled with AVX-512).
  - On a processor without AVX2: **D**. Gain over A 1.38-3.2x, B 1.27-3.3x, C 0.90-3.0x, E 0.89-1.52x, F 1.24-2.0x, I 1.41-5.9x. Slower than C in "random bytes, 60 separators, 20,000 nodes" (compiled for plain x86-64), E in "numbered names, 32 separators, one node" (compiled for plain x86-64).
- shape: long paths that stay equal for many bytes: **A**. Gain over B 1.25-1.63x, C 1.04-1.10x, D 0.94-1.01x, E 1.09-1.46x, F 1.42-2.8x, G 1.04-1.19x, H 0.99-1.33x, I 1.25-2.0x.
- Anything else: **D**, the best over all measured cases without special needs. Gain over A 0.99-3.5x.

## Notes

- See the path `keys-that-begin-alike` if the block has more than 64 texts.
- See the path `small-sorted-node-search` if the keys of the node are whole numbers.
- The columns were made for at most 64 separators, one bit for each. The stored bytes must be made again whenever the node changes.
- Texts shorter than the stored bytes are filled up with zeros, so equal stored bytes always need a look at the texts.
