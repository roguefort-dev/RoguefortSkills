# File name from an address

Problem: Cut the file name out of an address: end at "?" or "#", start behind the last "/", decode percent signs.

Search words: url, basename, percent-encoding, parsing

## Versions

- **A**: a scan for each of the four signs, byte by byte; the name is always decoded into a new text, byte by byte
- **B** `fmt-008`: four scans; without a percent sign the name is a view into the address, else the runs between the signs are copied as blocks
- **C** `curl-010`: one scan for all four signs, byte by byte; if there is none but "/", the name is a view; else everything as in A
- **D** `curl-010` + `fmt-008`: the same scan; else as in B
- **E** `curl-010` + `fmt-008`: a vector search for each sign in turn, 16 bytes at a time
- **F** `sqlite-111` + `fmt-008`: one test of 8 bytes at a time for "?", "#" and "%"; if there is none, the last "/" is searched from the end; else as in B
- **G** `duckdb-115` + `fmt-008`: one scan by 32 bytes that looks for all four signs; else as in B. Needs AVX2.
- **H** `simdjson-037` + `fmt-008`: the same, but "?", "#" and "%" are found with two tables of 16 entries. Needs AVX2.

## Go straight to

- hits: about 1 in 100 addresses holds "?", "#" or "%": **G** (`duckdb-115` + `fmt-008`). Gain over A 7.5-18x, B 2.1-7.3x, C 1.52-17x, D 1.28-18x, E 1.11-1.96x, F 1.20-2.3x, H 0.98-1.02x.
  - On a processor without AVX2: **E** (`curl-010` + `fmt-008`). Gain over A 6.8-9.1x, B 1.86-3.7x, C 1.37-8.2x, D 1.16-9.0x, F 1.09-1.18x.
- hits: 30 in 100 addresses or more hold "?", "#" or "%": **E** (`curl-010` + `fmt-008`). Gain over A 6.1-8.2x, B 2.8-3.4x, C 9.3-11x, D 6.9-8.0x, F 1.89-3.3x, G 1.39-3.2x, H 1.45-3.1x.
- Anything else: **E** (`curl-010` + `fmt-008`), the best over all measured cases without special needs. Gain over A 6.1-9.8x.

## Notes

- See the path `far-letters-behind-percent-signs` if nothing is cut out or decoded, only the question for bytes above 127 is asked.
- The view is only good as long as the address stays in memory.
