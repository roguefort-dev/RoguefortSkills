# Buffer of a newly opened reader

Problem: Open a reader with a buffer of its own that may hold data of an earlier use.

Search words: zeroing, uninitialized, memset

## Versions

- **A**: the buffer is filled with zeros when a reader is opened
- **B** `zstd-056`: the buffer keeps its old bytes; only its position is set so that no request can fall into it

## Go straight to

- use: the reader loads and reads something; size: a buffer of 1,024 samples: **B** (`zstd-056`). Gain over A 1.44-1.47x.
- use: the reader loads and reads something; size: a buffer of tens of thousands of samples: **B** (`zstd-056`). Gain over A 35x.
- use: the reader is closed without a read: **B** (`zstd-056`). Gain over A 41-2643x.
- Anything else: **B** (`zstd-056`), the best over all measured cases without special needs. Gain over A 1.44-2643x.

## Notes

- See the path `samples-read-at-any-place-of-a-file` for the way the buffer is loaded.
- If a request can have any position, keep a flag "nothing loaded" instead of a special position.
- After a short load the rest of the buffer still holds old bytes: remember how many are valid.
- The load was a copy of 1,024 samples from memory here.
- If the buffer may go to a stranger, its old bytes must be cleared.
