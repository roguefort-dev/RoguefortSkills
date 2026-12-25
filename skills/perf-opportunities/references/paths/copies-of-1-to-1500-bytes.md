# Copies of 1 to 1500 bytes

Problem: Copy pieces whose length changes from call to call; source and target do not overlap.

Search words: memcpy, rep movsb, erms, fsrm

## Versions

- **A**: a test of the alignment, a loop of 16 bytes at a time, then up to 15 single bytes
- **B** `mimalloc-027`: the end is one move that overlaps the one before; below 16 bytes two moves of 8 or 4 bytes that overlap, below 4 single bytes
- **C** `pcsx2-137`: the copy routine of the library
- **D**: the string instruction of the processor (rep movsb), written into the code. Not if the processor may be one whose string instruction starts slowly for short pieces (x86-64 without the flag FSRM).
- **E**: one move, then a loop whose target is always aligned, then one overlapping move at the end. Not if a piece can be shorter than 16 bytes.
- **F**: as E, but the first move is left out if both addresses are aligned. Not if a piece can be shorter than 16 bytes.

## Go straight to

- size: up to 64 bytes: **D**. Gain over A 1.84-2.7x, B 1.42-1.50x, C 1.55-1.92x.
  - If the processor may be one whose string instruction starts slowly for short pieces (x86-64 without the flag FSRM): **B** (`mimalloc-027`). Gain over A 1.27-1.79x, C 1.04-1.36x.
- size: 64 to 256 bytes: **B** (`mimalloc-027`). Gain over A 1.69-1.82x, C 1.07-1.11x, D 1.15-1.17x, E 0.98-1.11x, F 1.16-1.17x.
- size: about 1,500 bytes: **C** (`pcsx2-137`). Gain over A 1.45-2.1x, B 1.17-1.21x, D 1.19-1.29x, E 1.15-2.1x, F 1.38-1.44x.
- Anything else: **B** (`mimalloc-027`), the best over all measured cases without special needs. Gain over A 1.21-1.82x.

## Notes

- See the path `move-a-few-overlapping-bytes` if source and target may overlap.
- All loops move 16 bytes with one instruction, and the compiler was kept from putting the routine of the library in their place.
- Measured on a Ryzen 9 7900X, whose string instruction is quick for short pieces.
- If the length is known when the program is compiled, write a plain copy of that length: the compiler makes the moves itself.
