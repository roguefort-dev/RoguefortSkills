# Sort long byte keys

Problem: Sort entries of a key of 16 or 32 bytes and a row number; keys compare byte by byte, equal keys by row number.

Search words: radix sort, memcmp, msd

## Versions

- **A** `tigerbeetle-005`: a radix sort from the last byte to the first with a second array; a byte that is the same in all entries gets no pass
- **B**: a radix sort from the first byte: entries are copied to their parts in a second array and back, each part goes on with its next byte; a byte that is the same in the whole part is skipped; parts below 64 entries go to the library sort
- **C** `questdb-005`: the same without a second array: entries are swapped into their parts in place
- **D**: as C, but bytes that are the same in the whole part are not skipped
- **E**: the sort of the library, which compares the bytes
- **F** `duckdb-005`: the sort of the library; keys are compared as whole 64-bit words with the first byte on top
- **G** `highway-006` + `rayon-007`: 8 bytes from the first place where any two keys differ stand beside the position; these pairs are sorted, ties compare the entries, then each entry moves once

## Go straight to

- size: any: **B**. Gain over A 1.20-7.0x, C 1.04-1.62x, D 1.00-11x, E 1.76-5.0x, F 1.20-2.1x, G 1.13-3.4x.

## Notes

- See the path `sort-by-many-number-columns` if the key is still a row of number columns.
- See the path `sort-wide-records` if the key is a short number and the rest of the entry is large.
- See the path `version-numbers-in-order` if the keys are version numbers.
- If there is no memory for a second array, take C.
- Without the row number in the key only A keeps the order of equal keys.
- B goes as deep as the key is long. With longer keys limit the depth and hand the rest to the library.
