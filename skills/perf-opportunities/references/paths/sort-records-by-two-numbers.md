# Sort records by two numbers

Problem: Sort records of 16 bytes by a 4-byte group and then an 8-byte number, both stored low byte first. Equal records keep their order.

Search words: radix sort, composite key, byte swap, msd

## Versions

- **A**: the comparison decodes the groups of both records, and the numbers only if the groups are equal
- **B** `redis-020`: the numbers are stored high byte first, and the comparison calls the library to compare 12 bytes. Needs a storage order of its own.
- **C** `redis-020`: the same stored form; the 12 bytes are read as one number of 128 bits. Needs a storage order of its own.
- **D** `jemalloc-081`: both pairs are compared without a branch, and the results are joined as two times the first plus the second
- **E** `jemalloc-081`: group and number are joined to one number of 128 bits in each comparison
- **F** `postgresql-011`: the group stands beside the row number; the record is read only on a tie
- **G**: both numbers of all records are decoded once, into an array of keys with row numbers

## Go straight to

- shape: hardly two records with the same group: **F** (`postgresql-011`). Gain over A 1.39-1.46x, B 2.1-2.5x, C 1.51-1.67x, D 1.54-1.83x, E 1.08-1.22x, G 1.39-1.74x.
- shape: many records in each group, or a single group: **E** (`jemalloc-081`). Gain over A 1.16-1.37x, B 2.3-3.3x, C 1.38-1.57x, D 1.36-1.70x, F 1.15-1.63x, G 1.27-1.60x.
- Anything else: **E** (`jemalloc-081`), the best over all measured cases without special needs. Gain over A 1.15-1.37x.

## Notes

- See the path `sort-by-several-columns` if there are more than two fields, or a text among them.
- See the path `smaller-and-larger-of-two-wide-keys` if only one pair of keys is put in order, as in a step of a merge.
- The stored form of B and C pays elsewhere: a file or tree can then compare keys of any fields as bytes. It is no gain for the sort itself.
- F and G need an array for the keys, and at the end the records are copied into their order.
