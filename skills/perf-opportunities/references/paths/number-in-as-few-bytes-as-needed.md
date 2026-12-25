# Number in as few bytes as needed

Problem: Write numbers in as many bytes as each needs, 1 to 4, behind a tag that tells the count.

Search words: leb128, bit scan, bit width, vint

## Versions

- **A**: a loop writes the low byte and shifts until nothing is left
- **B** `simdjson-044` + `abseil-037`: a bit scan gives the count; 4 bytes are always stored, and the place moves on by the count. Not if 3 bytes behind the output may not be written.
- **C** `simdjson-044`: a chain of comparisons with one store for each count. Not if 3 bytes behind the output may not be written.

## Go straight to

- shape: nearly all numbers fit in 1 byte: **C** (`simdjson-044`). Gain over A 2.1-2.5x, B 2.2x.
  - If 3 bytes behind the output may not be written: **A**.
- shape: the byte counts are mixed: **B** (`simdjson-044` + `abseil-037`). Gain over A 4.5-8.4x, C 3.8-7.0x.
  - If 3 bytes behind the output may not be written: **A**.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `copy-written-in-a-short-or-long-form` if each item has one of two fixed layouts.
- The bit scan of B is wrong for zero. Set the lowest bit for the scan, or keep zero out as here. A must be told what zero looks like too.
