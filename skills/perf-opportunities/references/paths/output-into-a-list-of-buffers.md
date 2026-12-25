# Output into a list of buffers

Problem: Write runs of bytes one after the other into a list of buffers, where a run may cross from one buffer to the next.

Search words: iovec, buffer chain, memcpy

## Versions

- **A**: the place is a buffer number and an offset; the list is read again for each piece
- **B** `folly-151`: the place is a pointer and the rest of the current buffer; each piece is tested against the total room and the rest
- **C** `folly-151` + `redis-119`: the same, but the total room is tested once for each run
- **D** `folly-151` + `redis-119`: the same, and a run of up to 16 bytes is copied as 16 bytes if the buffer has the room. Not if up to 15 bytes behind each run cannot be read.
- **E**: all runs go into one flat buffer, with 16 bytes for a short run, and that buffer is copied to the list at the end. Not if up to 15 bytes behind each run cannot be read.

## Go straight to

- size: runs of up to 16 bytes: **E**. Gain over A 9.4-11x, B 9.2-10x, C 8.9-10x, D 1.25-3.1x.
  - If up to 15 bytes behind each run cannot be read: **A**. Gain over B 0.98x, C 0.94-0.96x.
- size: runs of up to about 60 bytes: **E**. Gain over A 1.29-1.72x, B 1.27-1.72x, C 1.24-1.66x, D 0.98-1.47x.
  - If up to 15 bytes behind each run cannot be read: **A**. Gain over B 0.98-1.01x, C 0.96-0.97x.
- size: runs of up to a few thousand bytes: **A**. Gain over B 0.99-1.06x, C 0.95-1.00x, D 0.97-0.98x, E 0.99-1.63x.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- The flat buffer of E needs room for the whole output, and nothing reaches the list before the end.
- D writes up to 15 bytes behind the end of a run, inside the same buffer; the next run covers them, but behind the last one they stay.
