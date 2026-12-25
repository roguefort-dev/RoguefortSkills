# Order of time identifiers

Problem: Sort time-based identifiers of 16 bytes, whose order looks at the bytes of the time in another sequence than they are stored in.

Search words: uuid, sort key, byte shuffle, radix sort, bswap

## Versions

- **A**: the comparison goes byte after byte, in the sequence of the order
- **B** `scylladb-051`: the comparison loads two words, puts the parts of the time in order by shifts, and compares words
- **C** `duckdb-005`: each identifier is changed to bytes in the order of comparison, these are sorted, and each is changed back. Not if the four bits of the version are not the same in all identifiers.
- **D** `scylladb-051` + `dolphin-172`: each identifier is changed to one number of 128 bits, the numbers are sorted, and each is changed back. Not if the four bits of the version are not the same in all identifiers.

## Go straight to

- size: any: **D** (`scylladb-051` + `dolphin-172`). Gain over A 1.96-2.6x, B 1.23-1.80x, C 1.00-1.41x.
  - If the four bits of the version are not the same in all identifiers: **B** (`scylladb-051`). Gain over A 1.42-1.75x.

## Notes

- See the path `time-identifiers-compared` if two identifiers are compared.
- See the path `search-in-sorted-time-identifiers` if one is looked up in a sorted list.
- The order does not look at the bits of the version, so they are lost in C and D and must be put back.
- The times were random, so that the first byte mostly decides. Times that lie close together share their first bytes, and A then goes through more of them.
