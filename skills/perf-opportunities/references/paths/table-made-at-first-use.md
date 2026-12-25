# Table made at first use

Problem: A table of a checksum is made at the first use, and each call tests whether it is ready.

Search words: crc, lazy initialization, acquire

## Versions

- **A**: ready is meant to be seen from the first entry, which is 0 also in the finished table, so the table is made at every call
- **B** `dolphin-079`: a flag of its own says that the table is ready

## Go straight to

- size: about 16 bytes for each call: **B** (`dolphin-079`). Gain over A 1.65-1.71x.

## Notes

- See the path `tools-made-at-the-start` if the question is whether to build many tables at the start or on demand.
- With several threads the flag must be set after the table is written, with release and acquire, or by the once-function of the language.
