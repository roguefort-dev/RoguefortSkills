# Pieces that lie side by side

Problem: Copy many pieces of a known size, such as the rows of a picture or the buffers of channels, into one block without gaps.

Search words: memcpy, stride, pitch, blit

## Versions

- **A**: one copy for each piece
- **B** `pcsx2-235`: the distance between rows is compared with their length: if equal, one copy for all
- **C** `duckdb-102`: all places in the list are compared first; if they touch each other, one copy for all
- **D** `duckdb-102`: neighbours are joined while walking through the list, and a gap ends a copy
- **E** `duckdb-102`: one copy for each piece, with the length as a constant, so that no call is needed

## Go straight to

- size: pieces of 64 bytes; shape: no gaps: **B** (`pcsx2-235`). Gain over A 1.98-3.0x, C 1.15-1.40x, D 1.14-1.41x, E 1.14-1.27x.
- size: pieces of 64 bytes; shape: a gap behind each: **E** (`duckdb-102`). Gain over A 1.42-1.76x, B 1.46-1.81x, C 1.50-1.73x, D 1.48-1.75x.
- size: pieces of 64 bytes; shape: one gap in the middle: **E** (`duckdb-102`). Gain over A 1.59-2.5x, B 1.62-2.5x, C 1.65-2.7x, D 0.88-1.15x. Slower than D in "16 rows of 64 bytes, one gap in the middle" (compiled for plain x86-64).
- size: pieces of 1 to 4 KB, up to 64 KB in all: **A**. Gain over B 0.90-1.01x, C 0.90-1.02x, D 0.90-1.01x. Slower than B in "8 channels of 1 KB, no gaps" (compiled for plain x86-64), C in "8 channels of 1 KB, no gaps" (compiled for plain x86-64).
- size: large pieces, megabytes in all; shape: no gaps: **A**. Gain over B 1.18-1.91x, C 1.14-1.91x, D 1.14-1.91x.
- size: large pieces, megabytes in all; shape: gaps: **A**. Gain over B 0.95-1.00x, C 0.95-1.00x, D 0.99-2.1x.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- If each piece costs a system call or a command to a device, the number of copies decides, and B to D pay for every size.
- In a joined copy of megabytes the copy function of the system changed its method and got slower. That was measured with the C library of Windows; measure it on yours.
- E works only if the length is known when the code is compiled.
