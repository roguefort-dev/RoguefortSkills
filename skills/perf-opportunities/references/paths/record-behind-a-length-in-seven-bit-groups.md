# Record behind a length in seven bit groups

Problem: Write records behind their length, which is stored in groups of seven bits and so has no fixed width.

Search words: varint, protobuf, length prefix, backpatch, two pass

## Versions

- **A** `jolt-056`: a first walk over the fields adds up the size, the length is written, and a second walk writes the fields; each level does this again
- **B** `redis-168`: one first walk keeps the sizes of all levels in a list, and the second walk takes them from there
- **C** `scylladb-047`: the fields go into a scratch buffer; then the length and a copy of the buffer go to the output
- **D** `h2o-043`: one byte is left free for the length; if the length needs more, the fields are moved back to make room
- **E** `victoriametrics-109`: a buffer is filled from its end to its front, the length last; then it is copied to the output
- **F** `victoriametrics-109`: all records of a batch are written from the end of one buffer to its front, the last record first. Not if records are handed on one by one, or if the output must begin at a fixed place.

## Go straight to

- size: up to about 300 bytes; shape: no records inside: **D** (`h2o-043`). Gain over A 1.04-1.21x, B 1.05-1.27x, C 1.01-1.27x, E 1.23-1.31x, F 1.11-1.21x.
- size: texts of 64 KB; shape: no records inside: **A** (`jolt-056`). Gain over B 1.00x, C 1.85-1.90x, D 1.75-1.76x, E 1.85-1.90x, F 1.00-1.02x.
- size: few bytes in each record; shape: records inside records, several levels deep: **D** (`h2o-043`). Gain over A 1.92-2.1x, B 1.19-1.22x, C 1.12-1.14x, E 1.02-1.05x, F 0.98-0.99x.
- size: 1 KB or more in each record; shape: records inside records, several levels deep: **F** (`victoriametrics-109`). Gain over A 1.57-1.67x, B 1.15-1.17x, C 2.4-2.5x, D 2.7x, E 1.34x.
  - If records are handed on one by one, or if the output must begin at a fixed place: **B** (`redis-168`). Gain over A 1.37-1.43x, C 2.1x, D 2.3x, E 1.15-1.17x.
- Anything else: **B** (`redis-168`), the best over all measured cases without special needs. Gain over A 0.95-1.73x.

## Notes

- See the path `record-behind-its-length` if the length always has four bytes.
- See the path `records-behind-their-lengths` if the records are read.
- D moves the content of long records once for each level around it.
- E and F grow their buffer at the front: everything written so far moves when it is full.
