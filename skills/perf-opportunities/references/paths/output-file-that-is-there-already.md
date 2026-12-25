# Output file that is there already

Problem: A tool writes its result to a file that is still there from its last run.

Search words: truncate, system call, page cache, overwrite, preallocate

## Versions

- **A**: the file is created anew, which cuts the old one to length zero, and written. Not if the old result has to survive a crash while the new one is written.
- **B**: a new file is written under another name and then takes the place of the old one. Not if the disk may not have room for the old and the new file together.
- **C** `mold-090`: the old file gets another name, its length is set, its bytes are written over, and it gets its name back. Not if the old result has to survive a crash while the new one is written.
- **D** `mold-091`: the old file is opened and deleted; a new one is written, and another thread closes the old one. Not if the old result has to survive a crash while the new one is written. Not if the disk may not have room for the old and the new file together.

## Go straight to

- size: up to 4 MB: **A**. Gain over B 1.53-3.0x, C 1.29-10x, D 3.1-11x.
  - If the old result has to survive a crash while the new one is written: **B**.
- size: 32 MB: **A**. Gain over B 1.09-1.11x, C 0.91-1.11x, D 1.12-1.16x.
  - If the old result has to survive a crash while the new one is written: **B**.

## Notes

- Measured on Windows (NTFS) only, with one write call and nothing forced to the disk. The cards of C and D speak of Linux and of files of hundreds of megabytes; neither was timed here.
- On Windows with NTFS, C was a little ahead of A only for 32 MB with the length unchanged. When the length changed each time, it was not.
- C keeps old bytes in every gap that is not written.
