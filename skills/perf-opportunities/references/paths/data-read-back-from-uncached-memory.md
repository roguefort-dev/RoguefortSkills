# Data read back from uncached memory

Problem: Read a block that lies in write-combining memory, such as a mapped buffer of a graphics card.

Search words: streaming load, movntdqa, readback, gpu

## Versions

- **A**: loads of 4 bytes directly from it
- **B**: loads of 8 bytes directly from it
- **C** `filament-043`: one copy with the routine of the library into ordinary memory, then the work on the copy
- **D** `mesa-178`: one copy with streaming loads (MOVNTDQA) into ordinary memory, then the work on the copy
- **E** `mesa-178`: the same in pieces of 4 KB
- **F** `duckstation-012`: the program keeps its own copy in ordinary memory and never reads back. Not if somebody else, such as the device, wrote the data. Takes more memory.

## Go straight to

- use: the whole block is read; size: 4 KB to 1 MB: **F** (`duckstation-012`). Gain over A 78-79x, B 39-40x, C 11-16x, D 1.43-1.58x, E 1.48-2.2x.
  - If somebody else, such as the device, wrote the data: **D** (`mesa-178`). Gain over A 50-55x, B 25-28x, C 7.3-11x, E 1.00-1.50x.
- use: scattered places are read, about a tenth of 64 KB: **F** (`duckstation-012`). Gain over A 91x, C 104x, D 5.4x.
  - If somebody else, such as the device, wrote the data: **D** (`mesa-178`). Gain over A 17x, C 19x.
- use: the memory turns out to be ordinary, cached memory: **A**. Gain over B 0.99-1.01x, C 1.05-1.51x, D 1.05-1.55x, E 1.05-1.08x, F 0.99-1.00x.
- Anything else: **D** (`mesa-178`), the best over all measured cases without special needs. Gain over A 0.65-55x. Slower than A in "ordinary memory, 1,600 places in 64 KB: ns per place" (compiled with AVX-512).

## Notes

- D and E need SSE4.1, an address that is a multiple of 16 and a fence before the first load.
- In ordinary memory the streaming loads work like usual ones, so the copy is only extra work.
- Wait until the device has finished before the copy is made.
