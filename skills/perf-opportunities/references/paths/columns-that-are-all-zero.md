# Columns that are all zero

Problem: Many columns come with a buffer that holds only zeros, for example "no value is missing".

Search words: null bitmap, allocation

## Versions

- **A**: each column gets memory of its own that is cleared
- **B** `polars-089`: one block of zeros (8 MB) that is never freed serves every column up to its size; larger ones get their own
- **C** `filament-050`: one shared block of the largest size, with a use count
- **D** `pebble-040`: no buffer, only a tag "all zero"; the reader answers from the tag. Not if readers need the address of a buffer.

## Go straight to

- size: buffers of up to 1 MB: **D** (`pebble-040`). Gain over A 5.0-26239x, B 1.15-23769x, C 1.51-24230x.
  - If readers need the address of a buffer: **B** (`polars-089`). Gain over A 1.05-995x, C 1.00-1.33x.
- size: buffers of 16 MB: **D** (`pebble-040`). Gain over A 468062-749249x, B 441240-775194x, C 229767-365449x.
  - If readers need the address of a buffer: **C** (`filament-050`). Gain over A 2.0-2.1x, B 1.92-2.1x.
- Anything else: **B** (`polars-089`), the best over all measured cases without special needs. Gain over A 0.97-995x.

## Notes

- The shared zeros must never be written: a writer has to make its own copy first.
- If several threads take and drop references to one buffer, the use count of C makes this tens of times slower than with B or D.
- Every reader has to know the tag. One that does not reads a buffer that is not there.
