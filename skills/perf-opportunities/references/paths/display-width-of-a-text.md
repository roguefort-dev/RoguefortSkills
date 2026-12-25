# Display width of a text

Problem: Compute how many columns each text of a list takes on a terminal.

Search words: wcwidth, east asian, ascii, unicode

## Versions

- **A**: each character is decoded and its width read from a table
- **B** `sqlite-111`: each character is decoded; a comparison answers for plain ASCII, the table for the others
- **C** `duckdb-105`: one loop over the bytes asks whether all are plain; then the width is the length, else the table for every character
- **D** `duckdb-105` + `sqlite-111`: the same question, asked for eight bytes at once in a 64-bit word
- **E**: the plain bytes at the start are counted, the table is used from the first other byte on
- **F** `duckdb-105`: one question for the whole column, whose texts lie in one block; if one byte is not plain, a question for each text

## Go straight to

- hits: all texts are plain ASCII: **F** (`duckdb-105`). Gain over A 9.3-84x, B 8.6-54x, C 1.14-11x, D 1.72-13x, E 1.76-11x.
- hits: one text in 20 has other characters; size: up to about 40 bytes: **E**. Gain over A 1.20-1.80x, B 1.14-1.48x, C 1.03-1.12x, D 1.21-1.42x, F 1.08-1.17x.
- hits: one text in 20 has other characters; size: hundreds of bytes: **C** (`duckdb-105`). Gain over A 12-14x, B 9.2-10x, D 1.07-1.28x, E 1.22-1.48x, F 1.25-1.46x.
- hits: nearly every text has another character near its end; size: up to 8 bytes: **A**. Gain over B 1.01x, C 1.18-1.19x, D 1.61-1.64x, E 1.07-1.08x, F 1.23-1.24x.
- hits: nearly every text has another character near its end; size: 10 bytes or more: **E**. Gain over A 1.40-24x, B 1.22-16x, C 1.78-22x, D 2.2-25x, F 1.81-23x.
- hits: nearly all characters are not ASCII: **A**. Gain over B 1.11-1.20x, C 1.02-1.54x, D 1.06-1.96x, E 0.98-1.20x, F 1.04-1.56x.
- Anything else: **F** (`duckdb-105`), the best over all measured cases without special needs. Gain over A 0.64-84x. Slower than A in "1 to 8 bytes, East Asian text" (compiled with AVX-512).

## Notes

- See the path `clusters-of-a-text` if the characters that a user sees are wanted, not columns.
- See the path `column-in-16-bit-units` if a place in the line is wanted as a number of 16-bit units.
- See the path `place-of-the-nth-character` if a position in the text is wanted, not a width.
- See the path `validate-mostly-plain-text` if the text is only tested for valid UTF-8.
- Plain means the bytes 32 to 126. Control characters have another width and must go to the table.
- All versions add up the widths of single characters. A picture joined from several characters takes less room than this sum.
