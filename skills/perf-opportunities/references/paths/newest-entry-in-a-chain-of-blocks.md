# Newest entry in a chain of blocks

Problem: Find the newest number that is not above a limit, in a chain of blocks of rising numbers in which each block only knows the one before it.

Search words: version chain, mvcc, posting list

## Versions

- **A**: every number is read, from the end of the last block backward
- **B** `questdb-013`: only the first number of each block is compared until the right block is found, then a binary search in it
- **C** `questdb-013`: only the first number of each block is compared, then the right block is read from its end
- **D** `kafka-075`: a list with the first number of each block is kept beside the chain; a binary search in the list, then one in the block
- **E** `kafka-075` + `kafka-078`: the same list, but its last four entries are compared first

## Go straight to

- size: blocks of about 32 numbers; order: the answer is in one of the last few blocks: **C** (`questdb-013`). Gain over A 1.39-1.48x, B 1.19-1.31x, D 1.22-2.7x, E 1.19-1.36x.
- size: blocks of about 32 numbers, 64 blocks or more; order: the answer is anywhere: **D** (`kafka-075`). Gain over A 8.4-444x, B 1.82-53x, C 1.71-50x, E 0.98-1.02x.
- size: blocks of about 256 numbers; order: the answer is in one of the last few blocks: **B** (`questdb-013`). Gain over A 2.2-2.6x, C 1.27-1.31x, D 1.19-1.63x, E 1.02-1.06x.
- size: blocks of about 256 numbers; order: the answer is anywhere: **D** (`kafka-075`). Gain over A 3.2-1964x, B 1.03-41x, C 1.34-43x, E 1.00-1.05x.
- Anything else: **E** (`kafka-075` + `kafka-078`), the best over all measured cases without special needs. Gain over A 1.04-1958x.

## Notes

- See the path `search-in-append-only-index` if all keys lie in one array that grows at its end.
- D and E must add an entry to the list whenever a block is added.
- No block may be empty.
