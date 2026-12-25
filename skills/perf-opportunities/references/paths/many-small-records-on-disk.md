# Many small records on disk

Problem: Write, read and remove 300 small records.

Search words: small object, sqlite

## Versions

- **A**: each record has a file of its own
- **B** `nats-042`: all records lie in one file, and an index in memory tells their places

## Go straight to

- size: 300 records: **B** (`nats-042`). Gain over A 146-154x.

## Notes

- Neither version flushes to the disk. The space of removed records in the one file must be cleaned up some time.
- The index must be built again at the start of the program, or be stored too.
