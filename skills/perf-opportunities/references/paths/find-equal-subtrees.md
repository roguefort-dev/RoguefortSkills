# Find equal subtrees

Problem: Find for every node of expression trees the first node whose whole subtree is equal.

Search words: common subexpression, hash consing, value numbering, dag

## Versions

- **A**: each node keeps a 64-bit hash made from those of its children; equal hashes are proved by a walk over both trees
- **B**: the hash of the whole subtree is worked out anew at each node, and then the walk
- **C** `polars-046`: a 128-bit hash made with multiplications from those of the children; no walk. Not if somebody could choose trees so that two different ones get the same hash.
- **D** `polars-046`: the same with a cryptographic hash of 256 bits
- **E** `duckdb-038`: the key is exact: kind, value and the numbers of the first equal node of each child

## Go straight to

- shape: small or balanced trees: **E** (`duckdb-038`). Gain over A 0.87-5.2x, B 1.15-9.2x, C 1.07-1.95x, D 5.6-33x. Slower than A in "200000 small trees, all different" (compiled for plain x86-64).
- shape: long chains, 100 nodes deep: **C** (`polars-046`). Gain over A 6.3-19x, B 24-59x, D 11-19x, E 0.94-1.34x.
  - If somebody could choose trees so that two different ones get the same hash: **E** (`duckdb-038`). Gain over A 5.8-17x, B 22-46x, D 10-16x.
- Anything else: **E** (`duckdb-038`), the best over all measured cases without special needs. Gain over A 0.87-17x. Slower than A in "200000 small trees, all different" (compiled for plain x86-64).

## Notes

- See the path `pairs-of-trees-equal-or-not` if only given pairs must be compared.
- See the path `equal-instructions-joined` if the operands have numbers already, so that the key of a node is a few words.
- In A and B two different trees can have the same hash. If the walk fails, go on with the next tree of this hash; the measured code only stops there.
- Children must be worked on before their parents.
- The walks are recursive here: very deep trees need a stack of your own.
- If the search runs often, keep the hash table and clear it for each call. With thousands of different trees a new table in each call can cost more than all other work.
- Not exactly the same result: within the trust in a wide hash: C and D take two trees as equal if their hashes are equal; A, B and E are exact.
