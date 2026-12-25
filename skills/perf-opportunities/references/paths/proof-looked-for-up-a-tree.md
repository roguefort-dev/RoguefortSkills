# Proof looked for up a tree

Problem: For each node of a tree look among its ancestors for one that is about the same variable and proves the claim of the node; at most four such ancestors are tried.

Search words: depth-first, cycle check

## Versions

- **A**: walk up from parent to parent until a proof is found, four related nodes were tried, or the root is reached
- **B** `box2d-074`: the walk ends after 128 nodes. Not exact.
- **C** `box2d-074` + `libdeflate-010`: the walk ends after 24 nodes. Not if proofs that lie more than two dozen nodes up must be found, too. Not exact.
- **D** `box2d-074` + `libdeflate-010`: the walk ends after 1,000 nodes. Not exact.
- **E**: one walk over the whole tree, depth first, keeps the last node of each variable on the way; each node gets a link to its nearest related ancestor, and only these links are followed. Not if the questions come one at a time while the tree still changes.

## Go straight to

- shape: a shallow tree with few variables, so a related node is always near: **A**. Gain over B 1.02-1.03x, C 1.02-1.04x, D 0.99-1.03x, E 1.03-1.20x.
- shape: a shallow tree with thousands of variables: **E**. Gain over A 1.07-1.25x, B 1.08-1.30x, C 1.09-1.29x, D 1.07-1.29x.
  - If the questions come one at a time while the tree still changes: **A**. Gain over B 1.01-1.04x, C 1.01-1.03x, D 1.00-1.03x.
- shape: a deep tree, or long chains: **E**. Gain over A 2.3-169x, B 2.3-20x, C 1.35-3.2x, D 2.3-105x.
  - If the questions come one at a time while the tree still changes: **C** (`box2d-074` + `libdeflate-010`). Gain over A 1.71-60x, B 1.73-6.7x, D 1.70-35x.
    - If proofs that lie more than two dozen nodes up must be found, too: **B** (`box2d-074`). Gain over A 0.99-9.8x, D 0.99-5.2x.
      - If the result must be exact: **A**.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- In deep trees a limit of 24 nodes found between a quarter and four fifths of the proofs, one of 128 nodes half of them to nearly all. Count what your own limit misses.
- The limit counts every node, not only related ones, or a walk without any related node never ends early.
- E needs a few numbers for each node, and one for each variable. The time holds the making of the lists of children.
- Not exactly the same result: within the proofs that the versions marked as approximate miss, because they lie further up.
