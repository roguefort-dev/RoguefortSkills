# Time identifiers compared

Problem: Say which of two time-based identifiers of 16 bytes comes first, when the order looks at their bytes in another sequence than they are stored in.

Search words: uuid, uuidv7, memcmp, byte swap

## Versions

- **A**: byte after byte, in the sequence of the order
- **B** `scylladb-051`: two words are loaded, the parts of the time are put in order by shifts, and the words are compared
- **C** `scylladb-051`: the same, but both words are joined to one number of 128 bits before the comparison
- **D** `duckdb-005`: the identifiers are stored with their bytes in the order of comparison, and are compared as bytes. Not if the stored form of the identifiers cannot be changed.
- **E** `duckdb-005`: they are stored as one number of 128 bits in the order of comparison. Not if the stored form of the identifiers cannot be changed.

## Go straight to

- order: the times differ in their first bytes, as random ones do: **E** (`duckdb-005`). Gain over A 1.29-1.35x, B 1.35-1.67x, C 1.93-2.7x, D 1.07-1.13x.
  - If the stored form of the identifiers cannot be changed: **A**. Gain over B 1.04-1.24x, C 1.46-2.1x.
- order: the times are equal: **E** (`duckdb-005`). Gain over A 1.63-1.64x, B 1.27-1.33x, C 1.96-2.7x, D 1.16-1.22x.
  - If the stored form of the identifiers cannot be changed: **B** (`scylladb-051`). Gain over A 1.22-1.29x, C 1.54-2.0x.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `order-of-time-identifiers` if a list is to be sorted.
- See the path `search-in-sorted-time-identifiers` if one is looked up in a sorted list.
- See the path `packed-times-compared-field-by-field` if the values are packed times or versions with several fields.
- Stored in the order of comparison, an identifier no longer holds the bits of its version, which the order leaves out; they must be known to give the original bytes back.
- Times that lie close together share their first bytes: A goes through these too, so such pairs lie between the two cases.
