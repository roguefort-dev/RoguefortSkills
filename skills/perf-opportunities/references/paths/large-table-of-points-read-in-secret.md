# Large table of points read in secret

Problem: Read one entry of a table of large numbers without showing by time or addresses which one.

Search words: side channel, table lookup, cache timing, masked

## Versions

- **A**: every row is read and joined by OR under a mask; numbers in words of 51 bits
- **B** `ffmpeg-088`: a few columns at a time over all rows, with the sums in registers
- **C** `boringssl-080`: rows of packed numbers under a mask; the chosen one is unpacked at the end
- **D** `boringssl-080` + `ffmpeg-088`: packed numbers, a few columns at a time

## Go straight to

- size: tables that stay in the cache, or few entries: **A**. Gain over B 1.76-4.1x, C 1.09-1.57x, D 1.36-2.1x.
- size: dozens of entries in tables far larger than the cache:
  - Compiled for plain x86-64: **A**. Gain over B 1.56x, C 1.01x, D 0.98x.
  - Compiled with AVX-512 allowed: **C** (`boringssl-080`). Gain over A 1.22x, B 2.1x, D 1.24x.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `row-of-a-table-read-in-secret` if the rows are plain bytes in a small table.
- Look at the machine code: the compiler may turn the mask into a branch. A direct read is several times faster but shows the entry through the cache.
- Packed rows take a fifth less memory.
- The packed form has no room for carries: C and D need numbers in which each word is below 2^51.
