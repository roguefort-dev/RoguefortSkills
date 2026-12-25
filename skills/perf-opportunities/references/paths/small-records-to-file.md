# Small records to file

Problem: Write many small records to a file, one after the other.

Search words: buffered write, writev, system call

## Versions

- **A**: a write call for each record
- **B** `nats-038`: records are copied into a buffer of 4 KB, which is written when it is full. Not if each record must reach the system before the next one is made, or none may be lost when the program ends early.
- **C** `nats-038` + `nginx-018`: the same with a buffer of 64 KB. Not if each record must reach the system before the next one is made, or none may be lost when the program ends early.
- **D** `nats-038` + `nginx-018`: a buffer of 64 KB, but records of 32 KB or more are written without a copy. Not if each record must reach the system before the next one is made, or none may be lost when the program ends early.
- **E** `nats-038` + `nginx-018`: a buffer of 1 MB. Not if each record must reach the system before the next one is made, or none may be lost when the program ends early.
- **F** `h2o-024` + `zstd-043`: all records are copied into one buffer and written with a single call. Not if each record must reach the system before the next one is made, or none may be lost when the program ends early. Not if all records together do not fit into memory.

## Go straight to

- size: any: **E** (`nats-038` + `nginx-018`). Gain over A 4.6-319x, B 2.6-9.7x, C 1.10-1.51x, D 1.11-2.1x, F 0.87-0.95x. Slower than F in "6,732 records, 20 bytes" (compiled with AVX-512).
  - If each record must reach the system before the next one is made, or none may be lost when the program ends early: **A**.

## Notes

- See the path `small-records-written-to-a-new-file` if files are small and the time to create one counts.
- The files had 128 KB to 1 MB, so the buffer of 1 MB took all or nearly all of a file. Longer files were not measured.
- The time is for calls into the file cache of Windows. Nothing was forced to disk.
- A buffer smaller than the records is worse than no buffer: every record is then copied in parts and still needs its own calls.
- Each file was there at its full length and was written over. A file that grows costs more for each call; that was not measured.
