# End of a head that arrives in pieces

Problem: Find the empty line that ends the head of a message while the message arrives in pieces.

Search words: http, crlf, resume scan, terminator

## Versions

- **A**: the whole buffer is searched again byte by byte after each piece
- **B** `nginx-020` + `kafka-013` + `haproxy-003`: the place to go on from is remembered, three bytes back
- **C**: the number of end bytes matched so far is carried over to the next piece
- **D**: the whole buffer is searched again, 16 bytes at a time
- **E** `nginx-020` + `kafka-013` + `haproxy-003`: the place is remembered, and the search takes 16 bytes at a time
- **F** `ffmpeg-034`: no search until the buffer is twice as long as at the last one, then byte by byte. Not if the end must be noticed as soon as it arrives.
- **G** `ffmpeg-034`: the same, 16 bytes at a time. Not if the end must be noticed as soon as it arrives.

## Go straight to

- size: pieces of 100 bytes or more: **E** (`nginx-020` + `kafka-013` + `haproxy-003`). Gain over A 4.5-278x, B 3.0-9.5x, C 2.9-9.6x, D 1.01-32x, F 4.4-22x, G 0.99-1.95x.
- size: pieces of 1 to 16 bytes: **G** (`ffmpeg-034`). Gain over A 25-120x, B 1.45-3.2x, C 0.93-2.9x, D 4.1-15x, E 1.52-1.89x, F 1.32-5.4x.
  - If the end must be noticed as soon as it arrives: **C**. Gain over A 25-43x, B 1.11-1.55x, D 4.1-6.0x, E 0.66-1.81x. Slower than E in "2000 bytes in pieces of 16" (compiled for plain x86-64).
- Anything else: **E** (`nginx-020` + `kafka-013` + `haproxy-003`), the best over all measured cases without special needs. Gain over A 4.5-278x.

## Notes

- F and G need one more search when no piece comes any more. A client that waits for the answer sends none.
