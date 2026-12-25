# Pages of a mapped file

Problem: List the records of a mapped file and send each one with a number that is worked out on the way.

Search words: mmap, scan, offset, header

## Versions

- **A**: the number is written into the record in the mapped file, and the record is sent from there
- **B** `aeron-129`: the record is copied into the reply, and the number is written there

## Go straight to

- use: the time of the pass counts: **B** (`aeron-129`). Gain over A 35-49x.
- use: the time until the disk has caught up counts: **B** (`aeron-129`). Gain over A 14-15x.
- Anything else: **B** (`aeron-129`), the best over all measured cases without special needs. Gain over A 14-49x.

## Notes

- Map the file read-only: then a write by mistake shows up at once.
- The first version also changes the file, which other readers can see.
- Measured on Windows with each record on a page of its own, after the pages were written back. The first write to such a page is probably what costs most, so with many records on a page the first version should lose less.
