# Copy written in a short or long form

Problem: Write each copy of a compressed stream in 2 bytes if its distance is small, else in 3 bytes.

Search words: lz4, lz77, back-reference, varint, encoder

## Versions

- **A**: a branch on the distance, then byte by byte
- **B** `simdjson-044`: a branch, then the whole item as one word; the fields are joined with OR. Not if two bytes behind the output may not be written.
- **C** `simdjson-044` + `snappy-047`: the same, the fields are joined with additions. Not if two bytes behind the output may not be written.
- **D** `simdjson-044` + `snappy-047` + `zstd-081`: the same, with a barrier so that the compiler keeps the branch. Not if two bytes behind the output may not be written.
- **E** `snappy-020` + `simdjson-044`: no branch: one common word, one of two constants is added, and the length is chosen. Not if two bytes behind the output may not be written.
- **F** `snappy-020` + `simdjson-044` + `zstd-081`: the same, with the conditional move written in assembly. Not if two bytes behind the output may not be written.

## Go straight to

- order: near and far copies are mixed at random; shape: all copies are known before: **E** (`snappy-020` + `simdjson-044`). Gain over A 1.27-4.0x, B 1.30-4.1x, C 1.36-4.1x, D 1.27-4.2x, F 1.14-1.17x.
  - If two bytes behind the output may not be written: **A**.
- order: all copies have one form, or the forms follow a pattern; shape: all copies are known before: **A**. Gain over B 1.02-1.15x, C 1.02-1.28x, D 1.03-1.23x, E 1.39-1.59x, F 1.58-1.82x.
- shape: the place of the next copy depends on the last one, as in a compressor: **A**. Gain over B 0.96-1.08x, C 0.96-1.10x, D 0.99-1.08x, E 1.14-1.23x, F 1.14-1.19x.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `number-in-as-few-bytes-as-needed` if a number of 1 to 4 bytes is written.
- See the path `long-copy-cut-in-pieces` if a copy is too long for one item.
- The chained case has table reads between the copies, and only the length of a copy led to the next one.
- One byte behind the output is enough for B, C and D. E and F always write four bytes, also for the short form.
- All lengths were 4 to 11, which the short form can hold. If others occur, the test for the short form must ask for the length too.
