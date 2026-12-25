# Room for the writer of a pipe

Problem: One writer puts small pieces of bytes into a pipe and hands them over to one reader from time to time.

Search words: stream, flush, spsc

## Versions

- **A**: the lock of the pipe is taken for each piece, although the rest of the block already belongs to the writer
- **B**: the lock is taken for the first piece after a hand-over and for each new block
- **C** `aeron-065`: the writer keeps the end and the rest of its block for itself; the lock is taken only for a new block and to hand over
- **D** `dolphin-298`: no lock: a ring of 64 KB with one position for the writer and one for the reader

## Go straight to

- threads: two, the reader is on another core: **D** (`dolphin-298`). Gain over A 1.13-11x, B 0.94-8.8x, C 0.84-6.0x. Slower than C in "reader on another thread, pieces of 8 bytes, handed over after 64" (compiled with AVX-512).
- threads: one, which also empties the pipe; rate: handed over after each piece: **D** (`dolphin-298`). Gain over A 1.29-3.9x, B 1.29-3.9x, C 1.33-3.8x.
- threads: one, which also empties the pipe; rate: handed over after 16 pieces or more; size: up to 100 bytes for each: **C** (`aeron-065`). Gain over A 1.08-1.50x, B 0.99-1.14x, D 0.97-1.30x.
- threads: one, which also empties the pipe; rate: handed over after 16 pieces or more; size: about 1,500 bytes for each: **D** (`dolphin-298`). Gain over A 1.09-1.23x, B 1.05-1.16x, C 1.05-1.16x.
- Anything else: **D** (`dolphin-298`), the best over all measured cases without special needs. Gain over A 1.00-11x.

## Notes

- B, C and D are only right for a single writer, D also only for a single reader.
- D keeps each piece in one part, so a piece longer than half of the ring can wait for ever. A to C as measured take pieces up to the length of a block, here 4 KB; a longer one would be written past its end. Split long pieces first.
- The waiting side spins and then yields its core. A reader that sleeps needs a signal, which costs more than all of this.
- In all versions the writer waited at 64 KB of unread bytes.
