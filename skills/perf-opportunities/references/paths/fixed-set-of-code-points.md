# Fixed set of code points

Problem: Test whether a code point belongs to a fixed set of about 30 scattered values.

Search words: set membership, unicode

## Versions

- **A**: the list of the values is gone through
- **B** `fmt-032`: a switch with all values, which the compiler turns into range tests and masks
- **C** `fmt-032`: one mask of 64 bits for each group of 64 that has several members, chosen by range tests; the other members are compared one by one
- **D** `sqlite-111`: a mask for values below 128, then the list
- **E** `tigerbeetle-019`: binary search without branches
- **F**: the wide ranges without members are tested first, then the list

## Go straight to

- shape: Latin text, mostly members, or any code points: **C** (`fmt-032`). Gain over A 1.63-5.7x, B 1.04-2.7x, D 1.30-3.1x, E 0.73-3.1x, F 1.19-3.8x. Slower than E in "English, 4000 code points, count hits, ns each" (compiled for plain x86-64).
- shape: Chinese text: **E** (`tigerbeetle-019`). Gain over A 3.2-4.2x, B 1.42-1.69x, C 1.23-1.45x, D 3.2-3.8x, F 1.09-1.67x.
- Anything else: **C** (`fmt-032`), the best over all measured cases without special needs. Gain over A 1.63-5.7x.
