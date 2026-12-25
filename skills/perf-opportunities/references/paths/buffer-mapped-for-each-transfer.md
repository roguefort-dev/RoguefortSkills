# Buffer mapped for each transfer

Problem: Write data into a buffer that is shared by mapping, again and again.

Search words: mmap, persistent mapping, upload, staging

## Versions

- **A**: map, copy, unmap for each transfer
- **B** `duckstation-074`: the buffer is mapped once and stays mapped

## Go straight to

- size: any: **B** (`duckstation-074`). Gain over A 8.4-310x.

## Notes

- The other side must be told which part is new and must not read it before it is complete.
- A mapping that stays takes address space and keeps its pages in use.
- Measured on Windows.
