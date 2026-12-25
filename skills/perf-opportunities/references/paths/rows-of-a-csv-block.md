# Rows of a csv block

Problem: Count the rows in a block of text with cells, some of them in quotes.

Search words: popcount, newline

## Versions

- **A**: all cells are converted into columns, then the rows are counted
- **B** `jpegturbo-011`: the same scan byte by byte, but cells are only counted
- **C** `jpegturbo-011` + `folly-077` + `simdjson-046`: cells are only counted, their ends found with masks for 64 bytes
- **D**: only the line breaks are counted. Not if a cell in quotes may contain a line break.

## Go straight to

- size: any: **D**. Gain over A 46-107x, B 36-58x, C 3.4-13x.
  - If a cell in quotes may contain a line break: **C** (`jpegturbo-011` + `folly-077` + `simdjson-046`). Gain over A 7.1-28x, B 4.3-13x.

## Notes

- See the path `csv-block-to-columns` if the values are needed.
- B and C divide the number of cells by the number of columns: with lines of different lengths, count the line breaks outside of quotes.
- The block must end with a line break: A counts a last line without one, the others do not.
