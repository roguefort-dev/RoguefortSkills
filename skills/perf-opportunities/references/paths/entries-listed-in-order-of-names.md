# Entries listed in order of names

Problem: List the entries of a hash table in the order of their names.

Search words: iterate, ordered, compact

## Versions

- **A**: the text of each name is made, then the texts are sorted and each is looked up
- **B**: the same with texts that are ready
- **C** `bun-008`: references to the entries are sorted by the text of the name
- **D** `bun-008`: each name has a stored rank, and references are sorted by it. Not if names can occur that are not in a fixed set known before.
- **E** `bun-008`: rank and place stand in one number, and these numbers are sorted. Not if names can occur that are not in a fixed set known before.
- **F** `bun-008`: a bit for each rank; the place of an entry is the number of set bits below its own. Not if names can occur that are not in a fixed set known before.
- **G** `stockfish-095`: the place of an entry is the number of smaller ranks, counted by comparing with all. Not if names can occur that are not in a fixed set known before.
- **H**: a slot for each rank and a mask of the filled slots. Not if names can occur that are not in a fixed set known before.

## Go straight to

- size: any: **H**. Gain over A 11-61x, B 4.5-35x, C 2.9-23x, D 2.2-6.3x, E 2.0-2.8x, F 1.43-2.8x, G 2.3-4.1x.
  - If names can occur that are not in a fixed set known before: **C** (`bun-008`). Gain over A 2.2-4.9x, B 1.31-2.3x.

## Notes

- Each name stands in the table once. The bit set and the slots need room for the largest rank. In E rank and place must fit into one number.
