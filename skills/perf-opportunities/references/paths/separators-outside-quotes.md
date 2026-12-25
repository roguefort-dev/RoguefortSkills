# Separators outside quotes

Problem: Find the places of all separators in a text that do not lie inside quotes.

Search words: csv, prefix xor, movemask

## Versions

- **A**: byte by byte, with a flag that says whether a quote is open
- **B**: the same without branches: each place is written, and the counter moves on only for a separator
- **C** `duckdb-130`: a table of byte classes; one short loop runs to the next separator or quote, another to the closing quote
- **D** `simdjson-046`: masks for 64 bytes say where separators and quotes are; a running XOR of the quote bits gives the bytes inside quotes
- **E** `simdjson-046`: the same, but the running XOR is left out for a block without a quote
- **F** `simdjson-046`: as D, but eight places are written at a time, whether they are needed or not
- **G** `simdjson-046`: as D, with one carry-less multiplication for the running XOR. Not if the processor has no carry-less multiplication.

## Go straight to

- shape: a separator about every 3 bytes: **F** (`simdjson-046`). Gain over A 6.6-9.8x, B 2.8-4.1x, C 5.1-8.5x, D 1.15-1.38x, E 1.07-1.50x, G 1.08-1.27x.
- shape: a separator about every 12 bytes; size: texts of 256 KB or more: **F** (`simdjson-046`). Gain over A 6.1-14x, B 4.8-7.1x, C 5.0-8.6x, D 1.46-1.76x, E 1.07-1.85x, G 1.57-1.73x.
- shape: a separator about every 12 bytes; size: texts of about 2,000 bytes: **E** (`simdjson-046`). Gain over A 9.3-17x, B 5.5-9.4x, C 6.5-11x, D 1.18-2.2x, F 0.94-1.79x, G 1.12-1.67x.
- shape: a separator about every 80 bytes: **E** (`simdjson-046`). Gain over A 12-32x, B 10-27x, C 5.8-19x, D 1.25-2.2x, F 2.4-4.1x, G 1.03-2.1x.
- Anything else: **E** (`simdjson-046`), the best over all measured cases without special needs. Gain over A 5.0-32x.

## Notes

- See the path `csv-block-to-columns` if the cells must be converted into columns.
- See the path `record-starts-in-quoted-text` if only the starts of the records are wanted.
- A quote only opens or closes. A doubled quote inside quotes comes out right, a backslash before a quote does not.
- F writes up to 7 places behind the last one. B needs room for as many places as the text has bytes.
- A text that ends inside quotes is an error of the input; test for it at the end.
