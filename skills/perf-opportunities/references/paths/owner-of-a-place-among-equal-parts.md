# Owner of a place among equal parts

Problem: The range of a hash is cut into equal parts; find the part that a hash belongs to.

Search words: multiply-shift, routing, divide, hash ring

## Versions

- **A**: a binary search among the last places of the parts
- **B** `scylladb-053`: the top bits of the hash are the number; a branch deals with the case of one part
- **C** `scylladb-053`: the shift is done in two steps, so that one part needs no branch

## Go straight to

- size: any: **B** (`scylladb-053`). Gain over A 23-195x, C 1.01-1.02x.

## Notes

- See the path `entries-ordered-by-a-hash` if a name has to be found in a sorted list.
- The number of parts must be a power of two.
