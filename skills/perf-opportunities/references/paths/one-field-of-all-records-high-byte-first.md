# One field of all records high byte first

Problem: Read one field of every record of a table that is stored with the high byte first.

Search words: byte swap, big endian, bswap, unaligned

## Versions

- **A**: all records are turned into native ones first
- **B**: in the stored bytes, byte by byte, with a test of the limit for each record
- **C** `curl-101`: in the stored bytes with shifts, with a test of the limit for each record
- **D** `aeron-041` + `duckdb-096`: one load and a byte swap for each record; the limit is tested once in front of the loop

## Go straight to

- size: any: **D** (`aeron-041` + `duckdb-096`). Gain over A 2.3-6.7x, B 2.1-7.8x, C 2.3-7.6x.

## Notes

- See the path `lookup-in-a-table-with-high-byte-first` if single keys are searched.
