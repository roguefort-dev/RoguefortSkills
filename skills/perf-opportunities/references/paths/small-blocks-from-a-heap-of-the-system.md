# Small blocks from a heap of the system

Problem: One or more threads take and give back small blocks of 16 to 72 bytes from a heap of Windows.

Search words: malloc, thread-local, free list, allocator

## Versions

- **A**: all threads use the heap of the process
- **B** `pcsx2-074`: each thread has a heap of its own
- **C** `pcsx2-074`: each thread has a heap of its own that was made without a lock. Not if a block can be given back by another thread.

## Go straight to

- threads: 1: **A**. Gain over B 0.98-1.02x, C 2.5-2.6x.
- threads: 8: **B** (`pcsx2-074`). Gain over A 1.16-1.18x, C 2.5x.

## Notes

- C was the slowest in every run, with one thread and with eight.
