# Lines of a log in a buffer

Problem: Write a short line to a log file for each event.

Search words: printf, system call, buffered write

## Versions

- **A**: a write to the file for each line
- **B** `fmt-094`: lines go to a buffer of 64 KB, which is written when it is full. Not if a line must be in the file when the program dies.
- **C** `mesen2-148`: only the last 1,000 lines are kept, in memory. Not if the log must be in a file. Not if a line must be in the file when the program dies.

## Go straight to

- size: lines of about 60 bytes: **C** (`mesen2-148`). Gain over A 30x, B 3.8-4.5x.
  - If the log must be in a file: **B** (`fmt-094`). Gain over A 6.6-8.1x.
    - If a line must be in the file when the program dies: **A**.

## Notes

- See the path `log-lines-from-hot-path` if making the text costs more than writing it.
- See the path `scratch-data` if the data is temporary and read back.
- Measured on Windows with NTFS, one thread, no wait for the disk.
- If the log is off for most users, test a flag before the text of the line is made (`mesen2-148`). That costs next to nothing.
- Write the buffer when the program ends and from its handler for crashes, or the last lines are lost.
- Not exactly the same result: within what is kept: B writes the same lines, but later; C keeps only the last 1,000 lines.
