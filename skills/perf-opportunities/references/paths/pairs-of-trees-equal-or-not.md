# Pairs of trees equal or not

Problem: Tell for given pairs of nodes whether their subtrees are equal.

Search words: structural hash, merkle, hash consing, common subexpression

## Versions

- **A**: both trees are walked together until a difference is found
- **B**: all nodes get a 64-bit hash first; only pairs with equal hashes are walked
- **C** `polars-046`: all nodes get a 128-bit hash made with multiplications; no walk. Not if somebody could choose trees so that two different ones get the same hash.
- **D** `polars-046`: all nodes get a cryptographic hash of 256 bits; no walk
- **E** `duckdb-038`: all nodes get the number of the first equal node from a hash table; then two numbers are compared

## Go straight to

- shape: nearly all pairs are equal: A, C and E lie close together here.
  - Compiled for plain x86-64: **E** (`duckdb-038`). Gain over A 0.61-1.51x, B 0.82-1.99x, C 0.64-1.36x, D 10-18x. Slower than A in "200 pairs, equal chains of 100" (compiled for plain x86-64), B in "200 pairs, equal chains of 100" (compiled for plain x86-64), C in "200 pairs, equal chains of 100" (compiled for plain x86-64).
  - Compiled with AVX-512 allowed: **C** (`polars-046`). Gain over A 1.06-1.44x, B 1.43-1.78x, D 13-17x, E 0.81-1.64x. Slower than E in "200000 pairs, equal chains of 100" (compiled with AVX-512).
    - If somebody could choose trees so that two different ones get the same hash: **A**. Gain over B 1.24-1.35x, D 12-16x, E 0.74-1.54x. Slower than E in "200000 pairs, equal chains of 100" (compiled with AVX-512).
- shape: about half of the pairs are equal, the others differ only far below: **B**. Gain over A 1.15-2.2x, C 0.85-3.0x, D 14-49x, E 0.81-5.8x. Slower than C in "5000 pairs, half the chains equal" (compiled with AVX-512), E in "200000 pairs, half the chains equal" (compiled for plain x86-64).
- shape: the pairs differ at the top: **A**. Gain over B 29-47x, C 92-134x, D 1485-1765x, E 95-152x.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `find-equal-subtrees` if the first equal node is wanted for every node.
- See the path `pairs-of-trees-prepared-by-threads` if several threads make the trees.
- B to E work on all nodes first: the time for that is in the figures, with four times as many pairs as trees.
- The time to prepare counts once for each node, the walk for each pair: the more often a tree is asked for, the more B to E pay.
- Not exactly the same result: within the trust in a wide hash: C and D take two trees as equal if their hashes are equal; A, B and E are exact.
