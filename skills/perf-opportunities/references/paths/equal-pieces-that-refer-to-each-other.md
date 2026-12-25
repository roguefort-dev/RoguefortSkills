# Equal pieces that refer to each other

Problem: Join pieces of code that are equal together with everything they call.

Search words: identical code folding, partition refinement, digest, linker

## Versions

- **A**: all pieces go through a hash table again and again until nothing changes; only the code is in the hash
- **B** `mold-003`: the same, and the groups of the called pieces are in the hash too
- **C** `stockfish-023`: called pieces come before their callers, so that one pass is enough
- **D** `mold-003`: the passes are repeated, and the hash of the code is kept
- **E** `mold-003`: each piece has a digest of its code; it is joined with the digests of the called pieces until the number of groups stays the same. Not if two different pieces must never be joined by mistake.

## Go straight to

- shape: most pieces differ in their code; use: no cycles: **E** (`mold-003`). Gain over A 2.5-11x, B 2.8-17x, C 1.06-1.52x, D 1.79-14x.
  - If two different pieces must never be joined by mistake: **C** (`stockfish-023`). Gain over A 2.2-8.6x, B 2.5-12x, D 1.60-9.1x.
- shape: most pieces differ in their code; use: some calls form cycles: **E** (`mold-003`). Gain over A 4.8-11x, B 4.3-18x, C 1.32-1.73x, D 2.8-13x.
  - If two different pieces must never be joined by mistake: **C** (`stockfish-023`). Gain over A 3.5-8.1x, B 3.1-12x, D 2.0-8.2x.
- shape: most pieces have one of a few codes and differ in what they call: **C** (`stockfish-023`). Gain over A 4.8-101x, B 2.2-8.1x, D 1.72-6.1x, E 1.59-2.1x.
- Anything else: **C** (`stockfish-023`), the best over all measured cases without special needs. Gain over A 2.2-101x.

## Notes

- One pass in any order is not enough: pieces that call different copies of an equal piece stay apart.
- E compares digests of 64 bits only. Compare the pieces of a group, or take a longer digest, before you join them.
- Not exactly the same result: within cycles of calls: without them all find the same groups; with them C can leave equal pieces apart, and E also joins cycles that are equal as a whole.
