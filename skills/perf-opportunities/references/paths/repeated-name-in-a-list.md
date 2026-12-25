# Repeated name in a list

Problem: Tell whether a name stands twice in a list of names, such as parameters or the keys of an object.

Search words: quadratic, linear search

## Versions

- **A**: each name is compared with all earlier ones
- **B**: the hash set of the library, whose hash resists chosen keys
- **C**: a hash set with a quick hash. Not if strangers choose the names and lists can be long.
- **D**: the same, with room for all names from the start. Not if strangers choose the names and lists can be long.
- **E** `mgba-197`: a word of 64 bits is asked first; the earlier names are compared only if the bit of the name is set
- **F** `postgresql-126`: the hashes of the earlier names stand in a row and are compared in vectors. Not if strangers choose the names and lists can be long.
- **G**: all hashes are sorted, and names with equal hashes compared. Not if strangers choose the names and lists can be long.
- **H** `envoy-012`: up to 8 names as in A, else as in D. Not if strangers choose the names and lists can be long.
- **I** `envoy-012`: up to 16 names as in A, else as in D. Not if strangers choose the names and lists can be long.
- **J** `envoy-012`: up to 32 names as in A, else as in D. Not if strangers choose the names and lists can be long.
- **K** `envoy-012`: the first 16 names as in A, then a hash set is filled. Not if strangers choose the names and lists can be long.

## Go straight to

- size: 2 to 4 names: **A**. Gain over B 5.4-24x, C 3.9-18x, D 3.9-18x, E 1.03-1.83x, F 3.0-14x, G 3.5-16x, H 1.01-1.13x, I 0.99-1.14x, J 0.95-1.14x, K 1.00-1.19x.
- size: 8 to 32 names: **E** (`mgba-197`). Gain over A 1.37-2.4x, B 6.4-25x, C 3.1-14x, D 1.21-6.2x, F 1.08-4.8x, G 2.1-6.8x, H 1.20-2.9x, I 1.19-2.5x, J 1.32-2.5x, K 1.38-2.4x.
- size: 100 to 1,000 names: **J** (`envoy-012`). Gain over A 4.2-31x, B 4.4-6.4x, C 2.0-2.7x, D 1.00-1.07x, E 3.2-32x, F 1.08-4.9x, G 1.76-2.3x, H 1.00-1.02x, I 1.00-1.01x, K 1.02-1.20x.
  - If strangers choose the names and lists can be long: **B**. Gain over A 0.96-4.9x, E 0.73-5.0x. Slower than E in "100 names, the last one a repeat" (compiled for plain x86-64).
- size: mostly 1 to 8 names, a few lists of up to 300: **I** (`envoy-012`). Gain over A 2.7-3.5x, B 5.4-6.4x, C 3.0-3.4x, D 1.80-1.94x, E 2.4-3.0x, F 1.69-1.88x, G 2.3-2.6x, H 1.02-1.04x, J 1.02-1.07x, K 1.13-1.17x.
  - If strangers choose the names and lists can be long: **E** (`mgba-197`). Gain over A 1.12-1.15x, B 2.1-2.2x.
- Anything else: **E** (`mgba-197`), the best over all measured cases without special needs. Gain over A 0.55-2.4x. Slower than A in "2 names, all different" (compiled for plain x86-64).

## Notes

- E takes a cheap value from the first and last letter and the length, so it needs names that are not empty. In long lists all bits are set and it does the work of A.
- The time of A, E and F grows with the square of the length: put a limit on lists from strangers, or use B.
- Names with the same first letter, last letter and length set the same bit in E, which then does the work of A. The names here were random letters.
