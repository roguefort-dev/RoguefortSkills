# Range of one paged set into another

Problem: Put all ids of a set that lie in a range into another set; both are sorted pages of 512 bits.

Search words: roaring, copy range

## Versions

- **A**: every number of the range is looked up in the source, and added if it is there
- **B**: the ids are read out of the words of the source with a count of trailing zeros and added one by one
- **C** `croaring-034`: the same, but the ids of each byte come from a table
- **D**: the ids are read out of the words, and each addition tries the page of the last one first
- **E** `duckdb-101`: whole words of the source are put into the target with OR; both ends of the range are masked
- **F** `duckdb-101`: the same, and the page of the last word is tried first

## Go straight to

- size: any: **F** (`duckdb-101`). Gain over A 7.9-238x, B 1.21-40x, C 2.0-65x, D 1.09-14x, E 0.99-2.1x.

## Notes

- See the path `paged-set-inside-another` to compare two such sets.
- See the path `many-ranges-into-a-paged-set` if ranges of numbers are added and not ids of another set.
- The target was empty before each measurement. New pages are put into a sorted list, which is dear if many pages behind them have to move.
