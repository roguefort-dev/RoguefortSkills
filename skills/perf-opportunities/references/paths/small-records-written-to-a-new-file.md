# Small records written to a new file

Problem: Write many small records to a new file.

Search words: buffered write, mmap, preallocate

## Versions

- **A**: a call of the system for each record
- **B** `redis-153`: a buffer of 8 KB, written when it is full and at the end
- **C** `redis-153`: a buffer of 128 KB
- **D** `nats-038`: all records are put together in memory and written with one call

## Go straight to

- size: 20 records of 10 to 50 bytes: **B** (`redis-153`). Gain over A 1.21x, C 1.01-1.08x, D 0.99-1.03x.
- size: 2,000 records of 10 to 50 bytes: **C** (`redis-153`). Gain over A 16-17x, B 1.24-1.34x, D 1.00-1.02x.
- Anything else: **D** (`nats-038`), the best over all measured cases without special needs. Gain over A 1.18-17x.

## Notes

- See the path `records-a-short-jump-apart` if the small pieces are read.
- See the path `small-records-to-file` if records of several kilobytes are among them.
- Creating the file is part of the time and is most of it with 20 records: B, C and D are then the same. D holds the whole file in memory.
- Write out the rest of the buffer at the end and look at the error of that call. What is still in the buffer is lost if the program dies.
