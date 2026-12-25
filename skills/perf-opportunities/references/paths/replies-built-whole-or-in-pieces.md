# Replies built whole or in pieces

Problem: Write a nested reply as JSON and send it; most replies are small, and some may be a megabyte.

Search words: http, buffer pool, chunked, serialize

## Versions

- **A**: a writer that stops anywhere when its buffer of 16 KB is full, and goes on after the buffer is sent
- **B** `redis-086`: the kind of request decides: after ten small replies it is built whole, after a large one with the writer of A. Takes more memory.
- **C** `redis-086`: always built whole, with room for the size of the last reply of this kind. Takes more memory.
- **D** `seastar-002`: always built whole, in a list of blocks of 16 KB. Takes more memory.
- **E**: always built whole in one buffer that grows. Takes more memory.
- **F** `simdutf-006`: before each item one test whether its longest form fits into the rest of the buffer; if not, the buffer is sent first

## Go straight to

- size: any: **F** (`simdutf-006`). Gain over A 1.09-1.16x, B 0.92-1.13x, C 0.86-1.02x, D 0.97-1.02x, E 1.02-1.52x. Slower than C in "replies of 1 MB" (compiled for plain x86-64).
- use: largest buffer; size: some or all replies of 1 MB (fewest KB): **A**. Gain over B 1.00-77x, C 72-77x, D 54x, E 77-84x, F 1.00x.

## Notes

- See the path `output-of-unknown-length` if the whole output is needed in one piece.
- F needs an upper bound for the length of each item: here 20 bytes for a number, and for a text its length and two quotes. Letters that have to be escaped make the bound larger.
- Sending is a copy into a fixed block here. If a send can stop because the other side is slow, F has to wait or keep its place between two items.
