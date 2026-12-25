# Record behind its length

Problem: Write records behind their length in four bytes; a record can hold records that stand behind their lengths, too.

Search words: backpatch, length prefix, serialize, nested

## Versions

- **A** `jolt-056`: a first walk over the fields adds up the size, the length is written, and a second walk writes the fields; each level does this again
- **B** `redis-168`: one first walk keeps the sizes of all levels in a list, and the second walk takes them from there
- **C** `scylladb-047`: the fields go into a scratch buffer; then the length and a copy of the buffer go to the output
- **D** `simdjson-028`: four bytes are left free, the fields are written behind them, and the length is filled in at the end
- **E** `victoriametrics-109`: a buffer is filled from its end to its front, the length last; then it is copied to the output
- **F** `victoriametrics-109`: all records of a batch are written from the end of one buffer to its front, the last record first. Not if records are handed on one by one, or if the output must begin at a fixed place.

## Go straight to

- size: any: **D** (`simdjson-028`). Gain over A 1.00-2.2x, B 1.01-1.35x, C 1.04-2.6x, E 1.11-1.90x, F 1.03-1.29x.

## Notes

- See the path `record-behind-a-length-in-seven-bit-groups` if the length has as many bytes as it needs.
- See the path `reply-with-its-length-in-front` if a flat reply stands behind one length.
- Test that the length fits in four bytes before it is stored.
- E and F grow their buffer at the front: everything written so far moves when it is full.
