# Kind and its parents

Problem: Ask whether an object is of a kind or of one of the kinds that inherit from it.

Search words: subtype, instanceof, class hierarchy, inheritance

## Versions

- **A**: the kind of the object is followed through links from parent to parent
- **B** `sqlite-102`: the object holds one bit for its kind and one for each parent; a test with a constant mask. Not if the objects cannot get another field. Not if there are more kinds than a word has bits.
- **C** `dolphin-173`: a table gives a word with the bits of all parents for each kind. Not if there are more kinds than a word has bits.
- **D** `haproxy-097`: a table with one byte for each pair of kinds
- **E**: the kinds are numbered so that all heirs of a kind follow it; one subtraction and one comparison. Not if the objects cannot get another field. Not if a kind can have several direct parents.
- **F** `sqlite-102`: bits in the object, the wanted bit read from a table. Not if the objects cannot get another field. Not if there are more kinds than a word has bits.
- **G**: the numbers as in E; first number and count of the wanted kind read from tables. Not if the objects cannot get another field. Not if a kind can have several direct parents.

## Go straight to

- use: the wanted kind stands in the program: **B** (`sqlite-102`). Gain over A 2.6-59x, C 1.19-2.5x, D 1.24-2.9x, E 0.92-1.20x.
  - If the objects cannot get another field: **C** (`dolphin-173`). Gain over A 1.96-32x, D 0.87-1.32x. Slower than D in "60 kinds, up to 20 levels, 96 KB of objects, one wanted kind, two paths, per object" (compiled with AVX-512).
    - If there are more kinds than a word has bits: **D** (`haproxy-097`). Gain over A 2.1-24x.
- use: the wanted kind comes with each question: **C** (`dolphin-173`). Gain over A 3.9-34x, D 1.37-1.42x, F 1.02-1.05x, G 1.18-1.28x.
  - If there are more kinds than a word has bits: **G**. Gain over A 3.2-29x, D 1.11-1.17x.
    - If the objects cannot get another field: **D** (`haproxy-097`). Gain over A 2.8-24x.
- Anything else: **D** (`haproxy-097`), the best over all measured cases without special needs. Gain over A 2.1-24x.

## Notes

- See the path `group-of-a-token-kind` if the kinds have no parents and the question is whether a kind is in a fixed group.
- See the path `several-groups-of-a-token-kind` if a kind without parents is asked about several fixed groups.
- If a kind has several parents, A must follow all of them. The table of D grows with the square of the number of kinds.
