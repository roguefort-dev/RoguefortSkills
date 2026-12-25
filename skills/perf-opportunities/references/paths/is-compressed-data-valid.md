# Is compressed data valid

Problem: Tell whether a block of compressed data (literals and copies) can be decoded without an error, when the output is not wanted.

Search words: lz4, validate, bounds check, decompress, checksum

## Versions

- **A**: decoded into a new buffer that is cleared first
- **B**: decoded into a new buffer that is not cleared
- **C**: decoded into a buffer that is kept
- **D** `snappy-011`: the parser of the decoder with an output that only counts; two tests for a distance of zero and a distance that is too large
- **E** `snappy-011` + `jemalloc-065`: the counting output; both errors of the distance found with one unsigned comparison
- **F** `snappy-011` + `jemalloc-065`: the counting output on a loop with a table entry for each tag

## Go straight to

- shape: text or records, with many short items: **D** (`snappy-011`). Gain over A 1.13-2.2x, B 1.05-1.98x, C 1.09-1.83x, E 0.91-0.98x, F 0.81-1.37x. Slower than F in "text, 64 KB, ns per block" (compiled with AVX-512).
- shape: long runs, short periods or data that cannot be compressed: **D** (`snappy-011`). Gain over A 4.2-355x, B 4.1-264x, C 3.9-218x, E 0.88-1.01x, F 0.88-1.14x. Slower than E in "short periods, 1000 bytes, ns per block" (compiled with AVX-512), F in "long runs, 1000 bytes, ns per block" (compiled with AVX-512).
- Anything else: **D** (`snappy-011`), the best over all measured cases without special needs. Gain over A 1.13-355x.

## Notes

- See the path `literals-and-copies-decoded` if the output is wanted.
- This tests only the form of the data. A checksum of the content still needs the output.
- The parser of all versions here reads up to 4 bytes behind the input before it tests for the end. Give it that room, or test before each read.
