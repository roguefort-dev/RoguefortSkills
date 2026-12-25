# Parts with few items

Problem: Search in many parts that hold a few items each, with a tree over all parts.

Search words: forest, brute force

## Versions

- **A**: every part has a tree of its own below the tree over the parts
- **B** `embree-017`: the items of parts with at most 4 items stand directly in the upper tree

## Go straight to

- size: many parts of 1 to 4 items; shape: the items of a part lie close together: **B** (`embree-017`). Gain over A 1.10-1.18x.
- size: many parts of 1 to 4 items; shape: the items of a part lie far apart: **B** (`embree-017`). Gain over A 13x.
- size: parts of about 200 items: **A**. Gain over B 1.00x.
- use: the time to build the trees counts: **A**. Gain over B 1.00-1.52x.
- Anything else: **B** (`embree-017`), the best over all measured cases without special needs. Gain over A 0.66-13x. Slower than A in "50000 parts of 1-4 items, build, ns per part" (compiled for plain x86-64).

## Notes

- See the path `ready-trees-joined-into-one` if the trees of the parts are ready and large.
- See the path `tree-with-a-few-changed-parts` if the parts are larger and some of them change.
- A changed item of a small part changes the upper tree, and the search must know both kinds of entries.
- A part without items gets no entry in the upper tree.
- Not exactly the same result: within the order of the hits.
