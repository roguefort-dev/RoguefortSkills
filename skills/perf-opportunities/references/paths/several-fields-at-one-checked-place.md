# Several fields at one checked place

Problem: Read several fields of a record at a place that comes from outside and may lie past the end of the memory.

Search words: bounds check, hoist, wasm, coalesce, range check

## Versions

- **A**: each field has its own check against the end
- **B** `sqlite-117`: only the start is checked; 64 spare bytes behind the memory cover the largest record. Not if no spare bytes can lie behind the memory, or such a record must be refused.
- **C** `h2o-070`: one check that the last byte of the last field lies inside
- **D** `sqlite-117`: the place is limited to the start of the spare bytes without a branch, and a wrong record is dropped afterwards. Not if no spare bytes can lie behind the memory, or such a record must be refused.

## Go straight to

- rate: at most 3 in 100 places are wrong; size: 30 KB, inside the processor cache: **C** (`h2o-070`). Gain over A 1.47-3.1x, B 0.97-1.01x, D 1.11-1.31x.
- rate: 4 in 10 places are wrong at random; size: 30 KB: **D** (`sqlite-117`). Gain over A 2.4-3.0x, B 1.49-2.8x, C 1.58-2.7x.
  - If no spare bytes can lie behind the memory, or such a record must be refused: **C** (`h2o-070`). Gain over A 1.05-1.53x.
- size: 512 MB, much larger than the processor cache: **C** (`h2o-070`). Gain over A 1.15-1.63x, B 0.88-1.00x, D 1.11-1.55x. Slower than B in "3 fields, 512 MB, all places right, per record" (compiled with AVX-512).
- Anything else: **C** (`h2o-070`), the best over all measured cases without special needs. Gain over A 1.05-3.1x.

## Notes

- The sum of place and length must not wrap: compare the place with the length minus the record, after a test that the memory is that long.
- The spare bytes must be at least as many as the largest offset plus the size of that field.
- Not exactly the same result: within one kind of wrong place: a record that begins inside and ends outside is refused by A and C, while B and D read the spare bytes.
