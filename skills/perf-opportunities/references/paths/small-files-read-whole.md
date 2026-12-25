# Small files read whole

Problem: Read a whole file, already in the cache of the system, into memory of exactly its size.

Search words: fstat, mmap, system call

## Versions

- **A**: the size is asked, then memory is taken and filled
- **B**: the same, and a last read makes sure that nothing more comes
- **C** `bun-077`: the first read goes into 16 KB on the stack; only if they are full, the size is asked
- **D** `bun-077`: the same with 4 KB on the stack
- **E** `velox-154`: the first read goes into a buffer of 256 KB that is kept between the files; what fits is copied out
- **F**: the size is never asked; the memory doubles until a read brings nothing
- **G**: the function of the standard library

## Go straight to

- size: up to 8 KB: **C** (`bun-077`). Gain over A 1.14-2.8x, B 3.4-3.5x, D 1.70-1.71x, E 1.01-1.50x, F 1.95-1.96x, G 1.21-1.23x.
- size: about 14 to 18 KB: **E** (`velox-154`). Gain over A 1.08-1.61x, B 1.96-1.97x, C 1.04-1.23x, D 2.0x, F 2.2x, G 1.14-1.15x.
- size: about 40 to 90 KB: **E** (`velox-154`). Gain over A 1.04-1.23x, B 1.46-1.47x, C 1.13-1.56x, D 1.48-1.51x, F 2.5x, G 1.10-1.11x.
- size: about 1 MB: **A**. Gain over B 0.98-1.03x, C 0.97-1.03x, D 0.98-1.01x, E 1.09-1.10x, F 4.3-4.4x, G 1.01x.
- Anything else: **E** (`velox-154`), the best over all measured cases without special needs. Gain over A 0.91-1.86x.

## Notes

- C, D and E take a read that brings less than was asked for as the end of the file. That is right for ordinary files, but not for pipes and sockets. If a file can grow at the same time, read on until nothing comes.
- C needs 16 KB of stack. E needs one buffer for each thread that reads.
- A gives nothing for special files that report a size of zero, and cuts off what is added while it reads.
- Measured on Windows. A call of the system can cost another time elsewhere.
