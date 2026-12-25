# Csv block to columns

Problem: Read a block of text with rows of cells, some in quotes, into typed columns.

Search words: parser, delimiter

## Versions

- **A**: a text of its own is made for each cell, then converted
- **B** `netty-152`: a scan byte by byte; each cell is converted in place as soon as its end is found
- **C** `duckdb-130`: the ends of all cells go on a list first, then one column after the other is converted
- **D** `duckdb-130` + `ffmpeg-269`: the same; the first line and a count of the line breaks give the size of the list, which is written without a test. Not if lines may have different numbers of cells.
- **E** `duckdb-130` + `ffmpeg-269`: the same, the ends found with eight bytes in a word. Not if lines may have different numbers of cells.
- **F** `duckdb-130` + `ffmpeg-269` + `folly-077` + `simdjson-046`: the same, the ends found with masks for 64 bytes; a running XOR of the quotes tells what lies inside them. Not if lines may have different numbers of cells.

## Go straight to

- shape: short cells, or many in quotes: **F** (`duckdb-130` + `ffmpeg-269` + `folly-077` + `simdjson-046`). Gain over A 3.5-4.2x, B 1.32-1.62x, C 1.56-1.66x, D 1.47-1.76x, E 1.24-1.59x.
  - If lines may have different numbers of cells: **B** (`netty-152`). Gain over A 2.5-2.9x, C 1.03-1.22x.
- shape: texts of 100 bytes or more in a cell: **E** (`duckdb-130` + `ffmpeg-269`). Gain over A 2.4-2.7x, B 1.72-2.2x, C 1.75-1.99x, D 1.90-2.4x, F 0.93-1.03x.
  - If lines may have different numbers of cells: **C** (`duckdb-130`). Gain over A 1.34-1.43x, B 0.98-1.21x.
- Anything else: **B** (`netty-152`), the best over all measured cases without special needs. Gain over A 1.13-2.9x.

## Notes

- See the path `rows-of-a-csv-block` if only the number of rows is asked.
- See the path `last-row-end-of-a-block` for the place where a block can be cut.
- See the path `separators-outside-quotes` if only the places of the separators are wanted.
- See the path `split-line-into-fields` if there are no quotes and only some fields are used.
- D, E and F write past the list if a later line has more cells, if the block ends in the middle of a line, or if a cell in quotes in the first line contains a line break: compare the number of cells of each line, or test the end of the list.
- No version handles a doubled quote inside a cell; the text columns need a second look for that.
- A last line without a line break loses its last cell (A, B) or is left out (C), and D to F are not made for it: add the line break, or cut the block after the last full line.
