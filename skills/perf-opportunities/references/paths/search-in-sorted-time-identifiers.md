# Search in sorted time identifiers

Problem: Find the place of a time-based identifier of 16 bytes in a sorted list, when the order looks at the bytes in another sequence than they are stored in.

Search words: uuid, byte shuffle, bswap, composite key

## Versions

- **A**: each comparison goes byte after byte, in the sequence of the order
- **B** `scylladb-051`: each comparison loads two words of both identifiers, puts the parts in order by shifts, and compares words
- **C** `scylladb-051` + `dolphin-172`: the wanted identifier is changed to a number in the order of comparison once; in the loop only the other one is changed
- **D** `duckdb-005`: the list holds the bytes in the order of comparison, and the wanted one is changed once. Not if the stored form of the identifiers cannot be changed.
- **E** `duckdb-005` + `dolphin-172`: the list holds numbers of 128 bits in the order of comparison, and the wanted one is changed once. Not if the stored form of the identifiers cannot be changed.

## Go straight to

- size: about a thousand identifiers: **E** (`duckdb-005` + `dolphin-172`). Gain over A 2.2x, B 1.92-1.97x, C 1.75-1.78x, D 1.48-1.60x.
  - If the stored form of the identifiers cannot be changed: **C** (`scylladb-051` + `dolphin-172`). Gain over A 1.23-1.26x, B 1.10-1.11x.
- size: about a million identifiers: **D** (`duckdb-005`). Gain over A 1.11-1.15x, B 1.15-1.17x, C 1.13-1.21x, E 0.97-1.00x.
  - If the stored form of the identifiers cannot be changed: **A**. Gain over B 1.00-1.06x, C 1.02-1.05x.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `order-of-time-identifiers` if a list is to be sorted.
- See the path `time-identifiers-compared` if only two identifiers are compared.
- All versions were measured with the same halving loop: without a branch in the list of a thousand, with a branch in the long one.
- Stored in the order of comparison, an identifier no longer holds the bits of its version, which the order leaves out; they must be known to give the original bytes back.
- The times were random, so that the first bytes mostly decide. In a list whose times lie close together A goes through more bytes in each comparison.
