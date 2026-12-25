# Records counted before reading

Problem: Read a file of records with different lengths into a new list, and reserve the right room for it.

Search words: size hint, untrusted, realloc

## Versions

- **A**: the whole file is parsed once only to count the records, then again to read them
- **B** `tokio-043`: a short loop hops from header to header by the length in each one and counts; then the file is parsed
- **C**: the list starts empty and grows by itself
- **D** `clickhouse-080`: as much room as the list of the file before needed. Not if the sizes of the files have nothing to do with each other.
- **E**: room for one record for every four words of the file. Takes more memory.
- **F**: room for one record for every word of the file; what is left is given back at the end. Takes more memory.

## Go straight to

- size: files of about 100 words: **E**. Gain over A 1.45-2.2x, B 1.11-1.22x, C 1.73-2.5x, D 1.25-1.27x, F 1.55-1.66x.
  - If memory is tight: **B** (`tokio-043`). Gain over A 1.20-1.91x, C 1.41-2.2x, D 1.02-1.14x.
- size: files of about 20,000 words: **E**. Gain over A 1.92-1.97x, B 1.11-1.25x, C 1.13-1.15x, D 1.02-1.05x, F 1.00-1.01x.
  - If memory is tight: **D** (`clickhouse-080`). Gain over A 1.83-1.91x, B 1.09-1.21x, C 1.09-1.12x.
    - If the sizes of the files have nothing to do with each other: **C**. Gain over A 1.68-1.73x, B 0.99-1.09x.
- size: files of millions of words: **E**. Gain over A 1.67-1.70x, B 1.10-1.21x, C 1.57-1.62x, D 0.99-1.44x, F 1.10-1.21x.
  - If memory is tight: **B** (`tokio-043`). Gain over A 1.39-1.53x, C 1.33-1.44x, D 0.90-1.20x.
- Anything else: **B** (`tokio-043`), the best over all measured cases without special needs. Gain over A 1.20-1.91x.

## Notes

- The loop of B must stop at a length of zero and at one that goes past the end of the file.
- The records had about seven words each. For E take a number of words that your records rarely fall below; if there are more records, the list grows and moves once more.
- A list in the time of each version is new, so the first touch of its memory is part of the time. If the list can be kept for the next file, do that instead.
