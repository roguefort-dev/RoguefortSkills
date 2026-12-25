# Utf 8 test of a text column

Problem: Test whether every text of a column, lying in one block of bytes with a list of borders, is valid UTF-8.

Search words: validate, columnar, char boundary, ascii

## Versions

- **A**: each text tested
- **B** `polars-032`: the block tested at once, then that no text starts inside a character
- **C** `duckdb-110` + `polars-032`: first asked whether all bytes are below 128; if not, as B

## Go straight to

- hits: all bytes valid: **C** (`duckdb-110` + `polars-032`). Gain over A 1.02-250x, B 0.99-14x.
- hits: often a wrong byte; size: texts of up to 40 bytes: **B** (`polars-032`). Gain over A 1.53-3.0x, C 0.98-1.03x.
- hits: often a wrong byte; size: texts of hundreds of bytes: **A**. Gain over B 11x, C 8.4-8.6x. The test of single texts ends at the first wrong one.
- Anything else: **C** (`duckdb-110` + `polars-032`), the best over all measured cases without special needs. Gain over A 0.12-250x. Slower than A in "UTF-8 test, texts of 100 to 1000, one wrong byte, per text" (compiled with AVX-512).

## Notes

- See the path `text-column-in-one-piece` if the letters are changed.
- See the path `quoted-length-of-a-text-column` if quotes are counted.
- See the path `validate-mostly-plain-text` if each text stands alone.
- B and C also test bytes that belong to no text: a wrong byte in a gap between texts makes the answer wrong.
- B and C do not tell which text is wrong.
