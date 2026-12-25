# Sort wide records in place

Problem: Sort an array of records of 32 to 512 bytes by a 32-bit key; the result must stand in the same array.

Search words: argsort, cycle, permutation, radix sort, indirect

## Versions

- **A**: the sort of the library moves the records themselves
- **B** `entt-003`: only the index is sorted, by looking at the records; then each record moves once, along the cycles of the order
- **C** `highway-006` + `entt-003`: key and index are packed into one 64-bit number and sorted; then each record moves once along the cycles
- **D** `highway-006`: the same packed numbers; the records are copied in order to a second array and back

## Go straight to

- shape: records of 32 bytes: **D** (`highway-006`). Gain over A 1.21-2.6x, B 2.3-2.8x, C 1.15-1.48x.
- shape: records of 128 bytes or more: **C** (`highway-006` + `entt-003`). Gain over A 1.53-3.1x, B 1.23-2.2x, D 1.04-1.49x.
- Anything else: **D** (`highway-006`), the best over all measured cases without special needs. Gain over A 1.21-2.7x.

## Notes

- See the path `sort-wide-records` if the result can go into another array.
- See the path `large-records-in-three-sort-orders` if several orders are tried and only the best one is kept.
- See the path `radix-sort-row-numbers` if only the row numbers in order are wanted.
- D needs a second array for all records, B and C only the index or the packed numbers.
- All keys were different here.
- Each time holds the making of a new input too, so the gains in sorting alone are larger, most of all with wide records.
- Not exactly the same result: within the order of records with equal keys, which C and D keep.
