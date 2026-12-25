# Group of a token kind

Problem: Say for each token of a source text whether its kind belongs to a fixed group of kinds, such as the assignment operators.

Search words: bitmask, enum, range check, lexer, set membership

## Versions

- **A**: the kind is compared with each member of the group, one comparison after the other
- **B**: a table with a yes or no for each of the 256 kinds
- **C** `haproxy-097`: one table of 256 bytes for up to eight groups, one bit for each group
- **D** `dolphin-173`: 256 bits in four words; the word is picked by the upper bits of the kind, the bit by the lower ones
- **E** `sqlite-102`: the members have numbers in a row, so a subtraction and one comparison answer. Not if the numbers of the kinds are given and cannot be chosen.

## Go straight to

- use: the answer decides a branch: **B**. Gain over A 1.16-5.0x, C 0.93-1.34x, D 1.16-1.44x, E 0.82-1.42x. Slower than E in "operators only, one of 14 kinds, with a jump" (compiled with AVX-512).
- use: the answers are added up or stored, without a branch:
  - Compiled for plain x86-64: **B**. Gain over A 3.3-21x, C 1.17-1.31x, D 1.75-1.89x, E 2.3x.
  - Compiled with AVX-512 allowed: **E** (`sqlite-102`). Gain over A 2.7-76x, B 3.6x, C 3.2-3.3x, D 7.7-7.8x.
    - If the numbers of the kinds are given and cannot be chosen: **C** (`haproxy-097`). Gain over A 0.84-23x, B 1.08-1.11x, D 2.3-2.4x. Slower than A in "kinds as in source, one of 5 kinds, added up" (compiled with AVX-512).
- Anything else: **B**, the best over all measured cases without special needs. Gain over A 0.76-21x. Slower than A in "operators only, one of 5 kinds, added up" (compiled with AVX-512).

## Notes

- See the path `several-groups-of-a-token-kind` if the same token is asked about several groups.
- See the path `binding-strength-of-a-token` if the question is how tightly an operator binds.
- See the path `kind-and-its-parents` if the kinds inherit from each other and the question is whether one is a heir of another.
- The tables need a place for every value that a kind can have. With more than 256 kinds they grow.
- In E two groups that overlap can not always both have their numbers in a row.
- If the answers are added up, count them in bytes, at most 255 at a time, and add each count to the large counter. A compiler without wide vectors otherwise widens every answer to 64 bits. Counted in bytes, the range test of E is the fastest in every build.
