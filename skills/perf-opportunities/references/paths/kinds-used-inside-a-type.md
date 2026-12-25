# Kinds used inside a type

Problem: Ask whether a type that is made of other types contains one of a few forbidden kinds.

Search words: bitmask, flags, type check, cache key

## Versions

- **A**: one walk through the parts of the type for each forbidden kind
- **B** `fmt-010`: one walk that tests for all forbidden kinds, and none at all if nothing is forbidden
- **C**: one walk that tests for all forbidden kinds
- **D** `ppsspp-253`: one loop over the table of types makes a set of the kinds inside each type; a question is one AND
- **E** `rocksdb-107`: the answer for a type is kept after the first question

## Go straight to

- use: nothing is forbidden, and each type is asked about once or twice: **B** (`fmt-010`). Gain over A 1.39-2.2x, C 17-152x, D 1.13-1.79x, E 1.32-1.54x.
- use: nothing is forbidden, and each type is asked about dozens of times: **D** (`ppsspp-253`). Gain over A 2.5-3.1x, B 1.66-1.99x, C 32-297x, E 0.98-1.09x.
- use: one kind or more is forbidden: **D** (`ppsspp-253`). Gain over A 14-518x, B 13-229x, C 13-229x, E 1.97-31x.
- Anything else: **D** (`ppsspp-253`), the best over all measured cases without special needs. Gain over A 0.78-518x. Slower than A in "up to 200 parts, 1 of 60 basic types, nothing forbidden, 2 questions for each" (compiled with AVX-512).

## Notes

- D needs a table in which the parts stand before the types that use them. E is valid for one set of forbidden kinds. Both must be made again if a type changes.
- A type must not contain itself, not even through others; else A, B, C and E never end.
