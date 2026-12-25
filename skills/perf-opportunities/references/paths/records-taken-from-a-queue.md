# Records taken from a queue

Problem: Take records of a fixed size out of a ring and read them.

Search words: span, zero-copy

## Versions

- **A**: each record is copied out, then read
- **B** `rocksdb-082`: the record is read where it lies; then the read position moves on

## Go straight to

- size: any: **B** (`rocksdb-082`). Gain over A 1.99-2.7x.

## Notes

- The writer must not use the place again before the reader has moved on, so a slow reader blocks it longer.
