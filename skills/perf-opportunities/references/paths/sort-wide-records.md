# Sort wide records

Problem: Put records of 32 to 512 bytes with a 32-bit key into a second array in sorted order.

Search words: argsort, radix sort, permutation

## Versions

- **A**: the records themselves are sorted, then copied
- **B** `rayon-007`: pairs of key and index are sorted, then each record is copied once
- **C** `highway-006`: key and index are packed into one 64-bit number; these are sorted, then each record is copied once
- **D**: only the index is sorted; each comparison reads the keys in two records

## Go straight to

- size: any: **C** (`highway-006`). Gain over A 1.41-3.1x, B 1.02-1.27x, D 1.23-2.1x.

## Notes

- See the path `sort-wide-records-in-place` if the records must end in the array they came from.
- See the path `sort-long-byte-keys` if the key itself is 16 bytes long or more.
- See the path `radix-sort-row-numbers` if only the row numbers in order are wanted.
- All keys were different here.
- The packed form has room for keys of 32 bits and an index of 32 bits. Longer keys need a number of 128 bits.
- Each time holds the making of a new input too, so the gains in sorting alone are larger, most of all with wide records.
- Not exactly the same result: within the order of records with equal keys, which only C keeps.
