# Pairs of trees prepared by threads

Problem: Eight threads each prepare their own trees; afterwards one thread compares trees of different threads.

Search words: structural hash, intern

## Versions

- **A**: nothing is prepared; both trees are walked together
- **B** `polars-046`: each thread gives its nodes a 128-bit hash made with multiplications; no walk. Not if somebody could choose trees so that two different ones get the same hash. Needs several free threads.
- **C** `polars-046`: the same with a cryptographic hash of 256 bits. Needs several free threads.
- **D** `duckdb-038`: one thread gives all nodes the number of the first equal node, with one hash table
- **E** `duckdb-038`: eight threads do so with 256 tables, each behind a lock. Needs several free threads.

## Go straight to

- size: any: **B** (`polars-046`). Gain over A 5.0-11x, C 9.8-15x, D 6.1-69x, E 7.8-34x.
  - If somebody could choose trees so that two different ones get the same hash: **A**. Gain over C 1.37-2.1x, D 0.68-7.0x, E 0.78-6.9x. Slower than D in "2000000 prepared by eight threads, few different trees" (compiled for plain x86-64), E in "2000000 prepared by eight threads, few different trees" (compiled for plain x86-64).

## Notes

- See the path `pairs-of-trees-equal-or-not` if one thread does everything.
- See the path `find-equal-subtrees` if the first equal node is wanted for every node.
- The threads were already awake; starting them costs more than a small job.
- Not exactly the same result: within the trust in a wide hash: B and C take two trees as equal if their hashes are equal; A, D and E are exact.
