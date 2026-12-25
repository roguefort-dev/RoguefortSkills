# And of bitmaps at any bit

Problem: Join two pieces of bitmaps with AND into a third one, where each piece may begin at any bit; the bits around the output stay as they are.

Search words: bit offset, unaligned, validity bitmap

## Versions

- **A**: one bit after the other
- **B** `duckdb-101`: steps that stay inside one 64-bit word of each of the three bitmaps
- **C** `duckdb-101`: 63 bits at a time: two neighbouring words of each input are shifted together, and the result is merged into the output
- **D** `duckdb-101` + `zlibng-025`: first up to 7 bits, until the output is at a byte; then whole words are shifted together and stored without a merge

## Go straight to

- size: about 20 bits: **C** (`duckdb-101`). Gain over A 4.5-6.7x, B 1.58-2.3x, D 1.04-1.59x.
- size: about 200 bits or more: **D** (`duckdb-101` + `zlibng-025`). Gain over A 19-156x, B 2.2-11x, C 1.25-6.6x.
- Anything else: **D** (`duckdb-101` + `zlibng-025`), the best over all measured cases without special needs. Gain over A 2.8-156x.

## Notes

- See the path `ones-in-a-bitmap` if the ones are to be counted: that is a second loop.
- See the path `flags-stored-as-runs-to-a-bitmap` if the bitmap is made from runs of equal flags.
- B, C and D read and write whole words: up to 8 bytes behind the last bit must belong to the buffers.
- All versions read and write back bits beside the piece: two threads may not write pieces that share a word.
- The output must lie apart from the inputs, or begin at the same bit of the same buffer.
