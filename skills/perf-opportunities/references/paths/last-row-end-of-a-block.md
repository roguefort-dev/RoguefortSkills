# Last row end of a block

Problem: Find the end of the last complete row in a block of text, so that the rest goes to the next block.

Search words: csv, memrchr, quote, newline

## Versions

- **A**: a scan from the front that follows the quotes and remembers each line break outside of them
- **B**: a scan from the front that remembers each line break. Not if a cell in quotes may contain a line break.
- **C** `simdjson-017`: a scan from the end that stops at the first line break. Not if a cell in quotes may contain a line break.

## Go straight to

- size: any: **C** (`simdjson-017`). Gain over A 248-5487x, B 20-2206x.
  - If a cell in quotes may contain a line break: **A**.

## Notes

- See the path `csv-block-to-columns` for the reading of the cells.
- If quoted cells can contain line breaks, a scan from the end cannot know whether it stands inside of quotes.
