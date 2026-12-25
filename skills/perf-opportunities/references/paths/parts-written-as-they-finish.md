# Parts written as they finish

Problem: Threads finish the parts of a file in any order; write them to the file.

Search words: ordered output, pwrite, wait

## Versions

- **A**: early parts wait in memory until all before them are written
- **B**: the waiting parts are kept in a map by number
- **C** `onetbb-064`: the waiting parts are kept in a ring by number
- **D** `libjxl-103`: each part is written as soon as it is ready, with its number in front. Not if the format has no room for numbers.
- **E** `libjxl-103`: the same, and the reader puts the parts back in order. Not if the format has no room for numbers.

## Go straight to

- size: parts of about 100 bytes: **D** (`libjxl-103`). Gain over B 8.6-9.0x, C 2.2-2.3x, E 2.1-2.2x.
  - If the format has no room for numbers: **C** (`onetbb-064`). Gain over B 3.8-3.9x.
- size: parts of about 16 KB: **C** (`onetbb-064`). Gain over B 1.12-1.13x, D 1.00x, E 2.0x.
- use: the memory of waiting parts counts; shape: the parts cost different time (fewest parts): **D** (`libjxl-103`). Gain over A 3.7-256x.
  - If the format has no room for numbers: **A**.
- Anything else: **C** (`onetbb-064`), the best over all measured cases without special needs.

## Notes

- See the path `blocks-coded-by-threads-written-in-order` if the question is how the threads share the blocks.
- A reader of numbered parts gets them in any order: it must look them up by number or put them back in order, and it must notice a missing one.
- The ring needs a place for every number from the next one to be written up to the newest finished one, or parts are overwritten and lost. One slow part lets this distance grow without end, so a thread must wait before it starts a part that is too far ahead.
- The memory for waiting parts is counted in a model: one slow part near the start keeps nearly all others in memory.
- The times are those of keeping and copying the parts on one thread, into memory. Threads and a disk are not in them.
- Not exactly the same result: within the order of the parts in the file, which their numbers restore.
