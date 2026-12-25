# Destination that lends its memory

Problem: Produce blocks and hand them to a destination that is known only through an interface.

Search words: sink, virtual call, allocator, zero-copy

## Versions

- **A**: each block goes to a scratch buffer that is kept, then it is appended
- **B**: a new scratch buffer for each block, then appended
- **C** `haproxy-070`: the destination is asked for room for each block; if it has some, the block is made there, else in the scratch buffer
- **D** `zstd-058`: the destination is asked once for room for all blocks in the worst case; without it the scratch buffer is used
- **E** `aeron-047`: a slot of exactly the size of the block is claimed, filled and committed. Not if the size of a block is known only after it was made.

## Go straight to

- size: blocks of about 64 bytes; shape: destination with memory of its own: **D** (`zstd-058`). Gain over A 1.43-1.80x, B 4.6-5.6x, C 1.20-1.46x, E 1.13-1.35x.
- size: blocks of 1,000 bytes or more; shape: destination with memory of its own: **C** (`haproxy-070`). Gain over A 1.10-1.20x, B 1.11-2.4x, D 0.98-1.18x, E 0.98-1.03x.
- shape: destination that only reads the bytes, such as a sum: **A**. Gain over B 1.11-2.6x, C 0.99-1.08x, D 0.98-1.02x, E 0.99-1.08x.
- Anything else: **D** (`zstd-058`), the best over all measured cases without special needs. Gain over A 0.97-1.80x.

## Notes

- See the path `reply-with-its-length-in-front` if a whole reply is written behind its length.
- Lent memory counts only after the commit, and it must not move between the two.
- A producer that writes whole words needs a few more bytes than the block: ask for them too.
