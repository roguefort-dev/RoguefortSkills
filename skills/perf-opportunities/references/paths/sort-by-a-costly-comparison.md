# Sort by a costly comparison

Problem: Sort row numbers by three fields of their records (two names, then a row of bytes); the records lie behind pointers, in no order.

Search words: argsort, sort key, multikey quicksort, cached key

## Versions

- **A**: a quicksort; each comparison goes to both records and compares field after field
- **B** `dotnet-043`: a merge sort with the same comparison; two halves that are already in order are not merged
- **C** `dotnet-043`: the same, and parts of up to 6 rows are sorted by insertion
- **D**: the stable sort of the library with the same comparison
- **E**: the unstable sort of the library with the same comparison
- **F** `rayon-007`: the fields of each record are joined to one row of bytes, all in one buffer, with a zero byte between them; the stable sort of the library compares these bytes. Not if a name can hold a zero byte.
- **G** `postgresql-011`: the beginning that all first fields share is found; the 8 bytes behind it stand as a number beside each row, and the records are read only if two numbers are equal

## Go straight to

- size: 100 rows; order: random: **F** (`rayon-007`). Gain over A 1.59-1.66x, B 1.43-1.51x, C 1.27-1.31x, D 1.24-1.36x, E 1.30-1.34x, G 1.22-1.29x.
  - If a name can hold a zero byte: **G** (`postgresql-011`). Gain over A 1.29-1.36x, B 1.15-1.19x, C 1.01-1.06x, D 1.00-1.11x, E 1.04-1.09x.
- size: 100 rows; order: sorted but for a few rows: **C** (`dotnet-043`). Gain over A 1.86-2.0x, B 1.20-1.24x, D 2.0x, E 2.7-2.9x, F 1.69-2.2x, G 1.44-1.53x.
- size: 5,000 rows or more; order: random: **F** (`rayon-007`). Gain over A 2.2-3.4x, B 2.3-3.5x, C 2.2-3.6x, D 1.74-3.0x, E 1.67-2.9x, G 2.2-3.8x.
  - If a name can hold a zero byte: **E**. Gain over A 1.17-1.34x, B 1.22-1.38x, C 1.18-1.31x, D 1.03-1.05x, G 1.19-1.34x.
- size: 5,000 rows; order: sorted but for a few rows: **F** (`rayon-007`). Gain over A 1.34-1.64x, B 1.14-1.31x, C 1.12-1.26x, D 1.89-2.3x, E 1.66-2.1x, G 1.10-1.27x.
  - If a name can hold a zero byte: **C** (`dotnet-043`). Gain over A 1.19-1.30x, B 1.01-1.05x, D 1.68-1.83x, E 1.48-1.70x, G 0.98-1.02x.
- Anything else: **C** (`dotnet-043`), the best over all measured cases without special needs. Gain over A 0.95-2.0x.

## Notes

- See the path `sort-by-several-columns` if all fields are short and lie in columns.
- See the path `order-by-score-then-name` if a number comes first and the name only decides ties.
- A and E do not keep the order of rows that are equal in all fields. All rows were different here.
- The quicksort of A is quadratic for some orders of the input. If strangers choose the rows, take another version.
- F needs memory for all keys at once. The time to join them is in the measured time.
- For plain numbers take the sort of the library: it was several times as fast as A and B there.
- Not exactly the same result: within the order of rows that are equal in all fields, which A and E do not keep.
