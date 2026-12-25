# Skip in difference coded values

Problem: Skip some values in a column that stores packed differences in blocks of 128, and read on from there.

Search words: bit packing, block skip, parquet, unpack

## Versions

- **A**: each value is decoded and thrown away
- **B** `pebble-039` + `velox-097`: the packed differences are added up without making the values; each one is read with one load of a word
- **C** `velox-097`: the same, but where 32 or more values of a block are needed the whole block is unpacked by a routine for its bit width, then added up
- **D** `harfbuzz-052`: the header of each block holds the sum of its differences, so whole blocks are skipped without reading them. Needs a storage order of its own.
- **E** `rocksdb-059`: the first value of each block is stored, so the skip goes straight to the last block. Needs a storage order of its own.

## Go straight to

- size: skips of about 10 values: **E** (`rocksdb-059`). Gain over A 1.13-2.4x, B 0.97-1.66x, C 1.17-1.57x, D 0.98-1.59x.
  - If the storage order is given: **B** (`pebble-039` + `velox-097`). Gain over A 0.87-2.3x, C 0.94-1.46x. Slower than A in "steps of 0 to 7, skips of about 10: ns per skip" (compiled with AVX-512).
- size: skips of about 100 values: **E** (`rocksdb-059`). Gain over A 3.2-10x, B 1.29-1.73x, C 1.09-2.3x, D 1.27-1.60x.
  - If the storage order is given: **B** (`pebble-039` + `velox-097`). Gain over A 1.84-8.0x, C 0.63-1.43x. Slower than C in "steps of 0 to 7, skips of about 100: ns per skip" (compiled with AVX-512).
- size: skips of 1,000 values or more: **E** (`rocksdb-059`). Gain over A 23-1189x, B 5.4-171x, C 2.6-133x, D 1.90-14x.
  - If the storage order is given: **C** (`velox-097`). Gain over A 2.6-22x, B 1.03-3.9x.
- Anything else: **C** (`velox-097`), the best over all measured cases without special needs. Gain over A 0.92-22x.

## Notes

- D and E need 8 bytes more for each block. All times contain the reading of four values after each skip.
- The sums must wrap around in the same way as the decoder does. One load of a 64-bit word is enough for differences of up to 57 bits.
- C was written with routines for widths up to 12 bits.
- The loads read past the packed values: leave 16 spare bytes behind the column. Test a skip against the end of the column first.
