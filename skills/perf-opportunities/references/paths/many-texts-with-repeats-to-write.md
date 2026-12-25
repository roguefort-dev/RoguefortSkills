# Many texts with repeats to write

Problem: Copy a column of texts, many of which repeat, into a write buffer, and note the place of the text of each row.

Search words: dictionary, string view, intern

## Versions

- **A**: every text is copied
- **B**: each text is looked up in a hash table; a repeat points to the bytes of the first one. Not if each row needs bytes of its own.
- **C** `zstd-022`: the first 256 texts are tried; the hash table is used only if they repeat. Not if each row needs bytes of its own.
- **D** `zstd-022`: 256 texts from the whole column are tried. Not if each row needs bytes of its own.
- **E** `memchr-004`: the hits are counted, and the search is given up when they are too few. Not if each row needs bytes of its own.
- **F** `duckdb-071`: each different text once and a code for each row; given up when half of the rows are different. Not if the reader wants a place and a length for each row. Not if each row needs bytes of its own.

## Go straight to

- use: time counts: **A**. Gain over B 2.8-7.2x, C 1.06-7.0x, D 1.05-7.0x, E 1.03-6.8x, F 2.6-7.2x.
- use: bytes written count; hits: many repeats everywhere (fewest bytes): **F** (`duckdb-071`). Gain over A 1.68-84x, B 1.00-1.98x, C 1.68-2.3x, D 1.68-2.3x, E 1.68-2.3x.
  - If the reader wants a place and a length for each row: **B**. Gain over A 1.62-47x, C 1.00-2.3x, D 1.00-2.3x, E 1.00-2.3x.
    - If each row needs bytes of its own: **A**.
- use: bytes written count; hits: no repeats (fewest bytes): **A**. Gain over B 1.00x, C 1.00x, D 1.00x, E 1.00x, F 1.00x.
- use: bytes written count; hits: repeats in a part of the rows only (fewest bytes): **F** (`duckdb-071`). Gain over A 1.00-5.5x, B 0.90-1.24x, C 0.90-5.5x, D 1.00-1.24x, E 0.90-5.5x.
  - If the reader wants a place and a length for each row: **B**. Gain over A 1.11-4.4x, C 1.00-4.4x, D 1.00-1.11x, E 1.00-4.4x.
    - If each row needs bytes of its own: **A**.

## Notes

- The hash of a whole text costs about as much as the copy. Looking for repeats pays if each byte costs again later: a disk, a network, a compressor.
- When F gives up, it writes a place and a length for each row, as A does: the reader must know both forms.
- Not exactly the same result: within which bytes a row points to; the text of each row is the same.
