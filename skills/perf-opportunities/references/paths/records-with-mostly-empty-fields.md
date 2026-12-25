# Records with mostly empty fields

Problem: Records have six yes/no fields, ten numbers of which most can be missing, and a rare block of settings; store many of them.

Search words: struct layout, optional, memory footprint, side table

## Versions

- **A**: every number and the block have a mark of their own beside them
- **B** `redis-061`: the large fields come first, and all marks stand together as bytes at the end
- **C** `memcached-005`: the yes/no fields are bits in one word; numbers and block keep a mark of their own
- **D** `duckstation-285`: all marks and yes/no fields are bits in one word, and the numbers are bare
- **E** `duckstation-285` + `nginx-034`: the same, and the rare block has an allocation of its own behind a pointer
- **F** `duckstation-285` + `ppsspp-059`: the same, but the blocks lie in a table beside the records, and the record holds the place there
- **G** `envoy-037` + `ppsspp-059`: a number that never occurs says "missing"; the blocks lie in a table beside the records. Not if every value of a number can occur, so that none is left to say "missing".
- **H** `envoy-050`: only the numbers that are always there are fields; the others are pairs (number of the field, value) in one list for all records. Not if fields are set or removed after the record is made.

## Go straight to

- use: memory; rate: 1 number in 20 is there (fewest bytes): **H** (`envoy-050`). Gain over A 5.9-6.0x, B 4.6-4.7x, C 5.9-6.0x, D 3.9-4.0x, E 2.3-2.4x, F 2.0x, G 2.0x.
  - If fields are set or removed after the record is made: **F** (`duckstation-285` + `ppsspp-059`). Gain over A 2.9x, B 2.3x, C 2.9x, D 1.95-1.96x, E 1.16x, G 1.00x.
- use: memory; rate: most numbers are there (fewest bytes): **F** (`duckstation-285` + `ppsspp-059`). Gain over A 2.9x, B 2.3x, C 2.9x, D 1.95-1.96x, E 1.16x, G 1.00x, H 1.12x.
- use: records are made: **D** (`duckstation-285`). Gain over A 2.4-2.9x, B 4.2-5.7x, C 2.3-2.7x, E 4.0-5.0x, F 3.3-4.4x, G 3.3-4.1x, H 3.6-9.8x.
- use: the numbers that are always there are read, record after record: **H** (`envoy-050`). Gain over A 1.05-21x, B 1.03-3.0x, C 1.23-21x, D 1.14-9.3x, E 1.06-5.4x, F 1.08-5.0x, G 1.01-2.4x.
  - If fields are set or removed after the record is made: **G** (`envoy-037` + `ppsspp-059`). Gain over A 1.04-8.7x, B 0.90-1.64x, C 1.21-8.7x, D 1.07-4.0x, E 0.98-2.3x, F 0.97-2.1x. Slower than B in "1000 records, optional numbers in 60%: read common fields" (compiled with AVX-512).
    - If every value of a number can occur, so that none is left to say "missing":
      - Compiled for plain x86-64: **E** (`duckstation-285` + `nginx-034`). Gain over A 1.00-2.1x, B 0.98-1.55x, C 1.16-2.1x, D 1.07-1.28x, F 1.01-1.02x.
      - Compiled with AVX-512 allowed: **B** (`redis-061`). Gain over A 2.2-7.0x, C 2.1-7.0x, D 1.18-3.2x, E 1.09-1.88x, F 1.08-1.72x.
- use: one number that may be missing is read, in random records: **G** (`envoy-037` + `ppsspp-059`). Gain over A 1.39-6.0x, B 1.05-1.77x, C 1.31-5.9x, D 1.16-2.2x, E 1.10-2.0x, F 1.11-2.1x, H 1.70-16x.
  - If every value of a number can occur, so that none is left to say "missing": **B** (`redis-061`). Gain over A 1.23-5.5x, C 1.23-5.3x, D 1.10-1.24x, E 1.04-1.16x, F 1.05-1.18x, H 1.32-14x.
- use: the rare block is looked for in every record: **F** (`duckstation-285` + `ppsspp-059`). Gain over A 2.3-13x, B 2.1-11x, C 2.3-14x, D 1.81-8.8x, E 1.22-4.4x, G 0.97-1.04x, H 2.0-12x.
- Anything else: **D** (`duckstation-285`), the best over all measured cases without special needs. Gain over A 0.93-4.9x.

## Notes

- See the path `optional-fields-of-objects` if objects have a few dozen optional fields and one of them is read.
- Test for a missing number without a branch if missing ones come at random. In A and C the compiler probably still made one: with most numbers there, a read took five times as long as in B.
- Blocks in the table of F, G and H stay there when a record is removed: note the free places.
- B left the place of the block in each record, so it is still large.
- B and D copy the rare block whole, from the input or from an empty constant. A program that made the empty block anew for each record took much longer with AVX-512, D several times as long.
