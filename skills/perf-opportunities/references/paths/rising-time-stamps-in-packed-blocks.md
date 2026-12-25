# Rising time stamps in packed blocks

Problem: Keep a long column of rising time stamps of 64 bits in little memory and read single ones or all of them.

Search words: bit packing, frame of reference, timestamp, gorilla

## Versions

- **A**: plain numbers of 64 bits
- **B** `duckdb-070`: blocks of 128 values: the first value, and the distance of each value from it in as few bits as the largest one needs
- **C** `duckdb-070`: blocks of 128 values: the differences between neighbours, less the smallest one, in as few bits as needed
- **D** `duckdb-068` + `duckdb-070`: both sizes are computed for each block, and the smaller of B and C is written
- **E** `tantivy-104`: blocks of 128 values: a start, a step, and the distance of each value from that straight line in as few bits as needed
- **F** `folly-157`: the low bits of all values are packed; the high parts are single set bits in a long bitmap, with a position stored for every 128 values

## Go straight to

- use: the bytes count; shape: a steady step, with a small jitter or a pause now and then (fewest bytes): **C** (`duckdb-070`). Gain over A 4.8-49x, B 1.88-19x, D 1.00x, E 0.99-1.01x, F 1.42-14x. E needs practically the same number of bytes, reads single values many times faster than C, and is also ahead in reading all values and in packing. Take E unless every byte counts.
- use: the bytes count; shape: distances at random (fewest bytes): **F** (`folly-157`). Gain over A 3.4x, B 1.32x, C 1.02x, D 1.02x, E 1.13x.
- use: reads at random places; shape: a steady step without jitter: **E** (`tantivy-104`). Gain over A 1.21-1.54x, B 3.9-4.9x, C 17-19x, D 16-18x, F 12-18x.
- use: reads at random places; shape: jitter, pauses or distances at random: **A**. Gain over B 2.9-3.5x, C 17-29x, D 17-29x, E 1.51-3.5x, F 9.4-17x.
- use: all values are read in order: **A**. Gain over B 2.4-2.9x, C 2.9-3.4x, D 2.9-3.4x, E 2.3-2.9x, F 2.5-3.0x.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `sorted-ids-in-few-bytes` if the numbers are 32-bit ids and always read as a whole list.
- See the path `encode-a-block-of-numbers` if blocks of changing numbers are encoded and decoded as a whole.
- To read one value, C and D must add up to 127 differences; B and E compute it in one step.
- The values must rise, or the widths come out wrong.
- 8 million values were measured, which is 64 MB in the plain form.
- Packed values were taken out one at a time, not with vectors. Vectors would make reading all values faster in B to E.
