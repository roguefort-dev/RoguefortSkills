# Starts of words in a text

Problem: Write down where every word and every sign of a text begins; a word is a run of letters, digits, _, $ and bytes outside ASCII, and any other byte that is not blank is a sign of its own.

Search words: tokenizer, bit scan, trailing zeros, set bits, movemask

## Versions

- **A**: a loop goes from byte to byte to the end of each run of word bytes or of blanks; every sign is written down at once
- **B**: a table gives the class of each byte; the position is always written, and the count goes up at a sign, and at a word byte if the byte before is none
- **C**: 16 bytes are compared at once to one mask; the mask of the starts is tested bit by bit, and the last bytes go one at a time
- **D** `dolphin-173`: the same mask, but a loop takes only the set bits, the lowest first
- **E** `simdjson-002` + `simdjson-021` + `dolphin-173`: the same, and the last block is read past the end and cut with a mask. Not if there are no 64 readable bytes behind the text.
- **F** `simdjson-002` + `simdjson-016` + `dolphin-173`: masks of 64 bytes; one bit is carried from block to block, and a loop takes the set bits. Not if there are no 64 readable bytes behind the text.
- **G** `simdjson-002` + `simdjson-016` + `dolphin-173`: the same, but eight positions are written at a time, wanted or not, and the count is set right afterwards. Not if there are no 64 readable bytes behind the text.

## Go straight to

- size: any: **G** (`simdjson-002` + `simdjson-016` + `dolphin-173`). Gain over A 1.33-8.9x, B 1.46-9.8x, C 1.29-6.9x, D 1.19-3.5x, E 1.18-3.6x, F 1.10-1.62x.
  - If there are no 64 readable bytes behind the text: **D** (`dolphin-173`). Gain over A 1.12-3.4x, B 1.22-3.8x, C 1.09-2.7x.

## Notes

- See the path `position-of-a-byte-in-sixteen` if one byte is looked for among 16.
- See the path `position-of-a-byte-in-thirty-two` if one byte is looked for among 32.
- See the path `one-record-for-each-set-bit` if the masks are there already, and a record is written for each set bit.
- G writes up to 8 places past the last position: give the output that much room.
- Measured with pieces of 20 bytes to 1 MB, code, comments, tables of numbers and long strings, with instructions for 16 bytes (SSE2).
- The positions of the signs are a part of the output here. A list of the words alone was not measured.
