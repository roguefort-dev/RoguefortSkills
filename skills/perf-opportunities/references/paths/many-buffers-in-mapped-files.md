# Many buffers in mapped files

Problem: A program opens 24 buffers of 64 KB as mapped files, touches them and closes them again.

Search words: mmap, page fault, huge page, prefault, tlb

## Versions

- **A**: each buffer has a file and a map of its own
- **B** `aeron-122`: all buffers lie behind each other in one file with one map

## Go straight to

- size: 24 buffers of 64 KB: **B** (`aeron-122`). Gain over A 5.4-5.5x.

## Notes

- In one map a single buffer cannot be made larger or given back alone. Begin each buffer at the start of a page.
