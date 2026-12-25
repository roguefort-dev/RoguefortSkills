# Pack groups with shared codes

Problem: Write groups of short bit fields.

Search words: bit writer, bit packing, encoder, bit stream

## Versions

- **A**: a call of the bit writer for each field, byte by byte
- **B** `brotli-082`: one word store for each field
- **C** `x264-096`: a value and its code piece joined into one field
- **D** `x264-094`: joined fields, bits kept in a register and stored when full
- **E** `astcenc-095`: fields merged into five writes
- **F** `astcenc-095`: the whole group merged, one write
- **G** `astcenc-095`: the whole group merged with the bit deposit instruction (BMI2). Needs BMI2.

## Go straight to

- size: any: **G** (`astcenc-095`). Gain over A 2.7-5.9x, B 3.7-10x, C 2.2-5.1x, D 1.73-3.5x, E 2.0-5.0x, F 1.11-1.70x.
  - On a processor without BMI2: **F** (`astcenc-095`). Gain over A 2.0-4.4x, B 2.8-7.8x, C 1.67-3.8x, D 1.31-2.6x, E 1.51-3.8x.

## Notes

- See the path `bits-added-to-a-buffer-in-place` if single fields follow each other without a group that is known as a whole.
- B to G store a whole word at a time: leave 8 bytes free behind the end.
- F and G: a whole group must fit into 57 bits, or it needs two writes.
- The bit deposit instruction is very slow on AMD processors before Zen 3.
