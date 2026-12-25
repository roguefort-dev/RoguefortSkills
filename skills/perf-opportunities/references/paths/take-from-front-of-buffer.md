# Take from front of buffer

Problem: Bytes wait in a buffer to be written; each write takes some from the front, and new ones may come in behind.

Search words: ring buffer, memmove, compact

## Versions

- **A**: after each write the rest is moved to the front
- **B**: a start position is kept; the rest is moved when a thirty-second of the buffer is dead
- **C**: a start position is kept; the rest is moved when half of the buffer is dead
- **D** `curl-065`: a list of chunks of 16 KB, with a few spare ones
- **E** `dolphin-041`: a ring that doubles when it is full
- **F** `uws-003`: nothing is copied; only the position in the source is kept. Not if the bytes are gone or may change once they were handed over.
- **G** `redis-028`: a start and an end position; the rest is moved only when new bytes do not fit and the gap in front is as large as the rest

## Go straight to

- use: a body of 4 to 64 KB comes at once and leaves in parts: **F** (`uws-003`). Gain over A 2.8-14x, B 3.0-11x, C 2.1-2.7x, D 2.0-2.8x, E 2.6-2.9x, G 2.1-2.4x.
  - If the bytes are gone or may change once they were handed over: **G** (`redis-028`). Gain over A 1.24-6.8x, B 1.31-5.2x, C 1.03-1.30x, D 0.99-1.24x, E 1.23-1.26x.
- use: a body of about 4 MB comes at once and leaves in parts: **F** (`uws-003`). Gain over A 61-83x, B 39-68x, C 13-18x, D 1.81-2.2x, E 12-17x, G 12-16x.
  - If the bytes are gone or may change once they were handed over: **D** (`curl-065`). Gain over A 33-38x, B 21-31x, C 7.1-8.0x, E 6.5-7.5x, G 6.5-7.4x.
- use: about 4 KB always wait, and new bytes come after each write: **C**. Gain over A 3.2x, B 3.2-3.3x, D 1.32-1.43x, E 1.30-1.33x, G 1.07-1.09x.
- use: 64 KB to 4 MB always wait, and new bytes come after each write: **E** (`dolphin-041`). Gain over A 12-324x, B 6.8-37x, C 1.43-2.9x, D 1.02-1.13x, G 1.42-3.7x.
- Anything else: **D** (`curl-065`), the best over all measured cases without special needs. Gain over A 1.00-313x.

## Notes

- See the path `first-in-first-out-queue` if whole elements wait and not bytes.
- For the body, A to E and G begin with a new buffer each time. With 4 MB that of all but D came anew from the system for every body; a buffer that is kept from one body to the next was not timed.
- D and E may need more and shorter writes, because the waiting bytes do not lie in one piece.
- With F the headers in front of a body still have to be kept.
