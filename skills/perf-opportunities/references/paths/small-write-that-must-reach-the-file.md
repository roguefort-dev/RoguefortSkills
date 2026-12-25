# Small write that must reach the file

Problem: Write 4 KB to a file on Windows and flush them, again and again.

Search words: fsync, flushfilebuffers, preallocate, write through, sqlite

## Versions

- **A**: the full flush: data, facts of the file, and the cache of the disk
- **B** `libuv-077`: the data of the file only, without the cache of the disk. Not if the data must survive a loss of power.
- **C** `libuv-077`: the data and the facts of the file, without the cache of the disk. Not if the data must survive a loss of power.

## Go straight to

- size: 4 KB (fewest us): **C** (`libuv-077`). Gain over A 23-25x, B 1.70-1.84x.
  - If the data must survive a loss of power: **A**.

## Notes

- Not exactly the same result: within what survives: all versions survive the end of the program, only A a loss of power.
