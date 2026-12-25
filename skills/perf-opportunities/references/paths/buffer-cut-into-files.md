# Buffer cut into files

Problem: Rows come in calls of 1 to 100 and are written as files of about 100 rows.

Search words: flush, capacity, coalesce

## Versions

- **A**: when the next call does not fit any more, buffer and call are written together as one file
- **B** `redis-078`: the buffer is filled to the limit, written, and the rest of the call begins the next one

## Go straight to

- use: as few files as possible (fewest thousand files): **A**. Gain over B 1.37x.
- use: no file above the limit (fewest rows): **B** (`redis-078`). Gain over A 2.0x.

## Notes

- See the path `choice-of-files-to-merge` for the merges afterwards.
- This is a count, no time is measured. B splits a call over two files: a reader may see half of it unless both are published together.
- Not exactly the same result: within the borders of the files: A writes files of up to twice the limit.
