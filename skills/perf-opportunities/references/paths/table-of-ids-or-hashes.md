# Table of ids or hashes

Problem: Look up and insert whole-number keys (ids, or hashes) in a hash table that takes the place from the low bits and a short tag from the top bits.

Search words: swiss table, metadata, probing, fingerprint

## Versions

- **A**: the general keyed hash of the library (SipHash)
- **B** `entt-043`: the key itself is the hash. Not if keys come from outside and can be chosen to collide.
- **C** `bevy-063`: one multiplication by a constant whose low half is 1. Not if keys come from outside and can be chosen to collide.
- **D** `meshopt-006`: upper half folded down, a multiplication, folded again. Not if keys come from outside and can be chosen to collide.
- **E**: the two halves of a 128-bit product joined with XOR. Not if keys come from outside and can be chosen to collide.

## Go straight to

- shape: keys are ids in sequence (or an id with a counter in the upper half); hits: nearly all keys are present, or the table is filled: **B** (`entt-043`). Gain over A 2.0-6.3x, C 0.83-1.14x, D 1.35-2.0x, E 1.12-2.2x. Slower than C in "50000 ids in sequence, new table filled" (compiled for plain x86-64).
  - If keys come from outside and can be chosen to collide: **A**.
- shape: keys are ids in sequence (or an id with a counter in the upper half); hits: many keys are absent; size: the table is at most about half full: **B** (`entt-043`). Gain over A 5.9-14x, C 0.89-1.48x, D 1.69-4.4x, E 1.68-2.8x. Slower than C in "1000 ids in sequence, not found" (compiled with AVX-512).
  - If keys come from outside and can be chosen to collide: **A**.
- shape: keys are ids in sequence (or an id with a counter in the upper half); hits: many keys are absent; size: the table can become fuller than half: **E**. Gain over A 1.62-1.90x, B 112-134x, C 12-15x, D 0.96-1.06x.
  - If keys come from outside and can be chosen to collide: **A**.
- shape: keys are random 64-bit hashes: **B** (`entt-043`). Gain over A 1.41-4.6x, C 0.69-1.23x, D 0.72-1.32x, E 0.69-1.28x. Slower than C in "2000000 keys that are hashes, not found" (compiled with AVX-512), D in "2000000 keys that are hashes, not found" (compiled with AVX-512), E in "2000000 keys that are hashes, not found" (compiled with AVX-512).
  - If keys come from outside and can be chosen to collide: **A**.
- shape: keys whose low bits are all zero (addresses, multiples of a power of two): **D** (`meshopt-006`). Gain over A 1.75-5.5x, B 28-706x, C 4.3-89x, E 0.80-1.71x. Slower than E in "1000 multiples of 65,536, new table filled" (compiled for plain x86-64).
  - If keys come from outside and can be chosen to collide: **A**.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `absent-keys-and-table-fill` if the table itself can be changed.
- With B and C ids in sequence fill one long run, and an absent key can cost a walk over the whole run if the table is well filled. B also gives all small ids the same tag, so it compares the keys too.
- B and C are bad for every kind of key that differs only in high bits.
- Not exactly the same result: within the order in which a loop meets the entries.
