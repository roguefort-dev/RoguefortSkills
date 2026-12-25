# Start values of small fields

Problem: Every record that is taken gets the same start values in four fields of 2 bytes that lie side by side.

Search words: store merging, initialization, wide store, bit field

## Versions

- **A**: a store for each field, one right after the other
- **B**: a store for each field that the compiler cannot join, because they stand in different functions or other writes lie between them
- **C** `luajit-056`: the four values are put together into one word of 8 bytes for each record, and stored once
- **D** `zlibng-027`: the word is made once when the program sets up, and stored for each record

## Go straight to

- use: the fields are only written: **D** (`zlibng-027`). Gain over A 1.40-1.88x, B 1.62-2.2x, C 1.00-1.03x.
- use: the four fields are loaded as one word right behind: **D** (`zlibng-027`). Gain over A 1.88-8.5x, B 2.1-8.8x, C 0.99-1.01x.
- Anything else: **D** (`zlibng-027`), the best over all measured cases without special needs. Gain over A 1.40-8.5x.

## Notes

- See the path `pairs-copied-right-after-writing` if the load behind the stores is the problem and the values differ for each record.
- The order of the fields in the word depends on the byte order of the machine: build the word through the fields themselves or with a conversion.
- The fields must lie together without a gap, or the gap must belong to nobody else.
- Compilers join stores of constants, but here one value was known only at set-up, and then A stayed at more than one store.
