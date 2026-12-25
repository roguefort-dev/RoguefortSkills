# Read announcements for a loaded file

Problem: Tell the system which part of a mapped file will be read next, but without a system call for every read when the file is in memory anyway.

Search words: read-ahead, madvise, page cache

## Versions

- **A**: every read is announced with a system call
- **B**: a system call asks whether the part is in memory; only a missing part is announced
- **C** `lucene-141`: the same question, but after 1,024 answers "in memory" in a row only every 256th read asks; a missing part starts the count again. Not if every missing part must be announced.
- **D** `redis-032`: every 256th read is announced, whatever happens. Not if data may be missing in memory, since most missing parts are then read without an announcement.

## Go straight to

- hits: all parts in memory, or 1 of 100,000 missing; use: few system calls (fewest per read): **D** (`redis-032`). Gain over A 256x, B 256x, C 1.26x.
  - If data may be missing in memory, since most missing parts are then read without an announcement: **C** (`lucene-141`). Gain over A 204x, B 204x.
    - If every missing part must be announced: **A**. Gain over B 1.00x.
- hits: at least 1 part in 100 missing; use: few system calls and no missing part without an announcement (fewest per 1,000 reads): **A**. Asking first only adds calls here.

## Notes

- Nothing was timed: system calls and parts that were missing without an announcement were counted.
- The version that asks seldom announces nearly none of the parts that are missing one at a time (1 of 100,000), and sees a file that was pushed out of memory up to 255 reads late in each thread; those reads wait for the disk.
