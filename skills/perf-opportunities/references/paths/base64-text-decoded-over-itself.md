# Base64 text decoded over itself

Problem: Decode a Base64 text into bytes and find wrong characters; the text itself is no longer needed.

## Versions

- **A**: a table for each character and a test for each, written over the text
- **B** `curl-090`: a table with negative values for wrong characters, one test for four of them
- **C** `curl-090`: the same table, all values are joined with OR, one test at the end
- **D** `simdutf-018`: tables that are asked with two characters at once
- **E** `embree-068` + `simdutf-019` + `simdutf-058`: 16 characters at once in a register; 16 bytes are stored over the text though only 12 count. Not if the processor has no byte shuffle (SSSE3).
- **F** `embree-068` + `simdutf-019`: the same, with stores of exactly 12 bytes. Not if the processor has no byte shuffle (SSSE3).
- **G** `simdutf-019` + `simdutf-058`: the same, into a second buffer. Not if the processor has no byte shuffle (SSSE3). Takes more memory.
- **H** `curl-090`: one test at the end, into a second buffer. Takes more memory.

## Go straight to

- size: any: **F** (`embree-068` + `simdutf-019`). Gain over A 1.67-4.9x, B 1.44-4.4x, C 1.73-5.3x, D 1.88-5.5x, E 0.87-1.05x, G 0.85-2.6x, H 1.75-5.3x. Slower than E in "1000000 characters, 30% of the texts wrong" (compiled for plain x86-64), G in "1000000 characters, 30% of the texts wrong" (compiled for plain x86-64).
  - If the processor has no byte shuffle (SSSE3): **B** (`curl-090`). Gain over A 1.09-1.16x, C 1.02-1.30x, D 1.08-1.47x, H 1.02-1.31x.

## Notes

- See the path `base64-text-in-lines` if the text may hold line breaks.
- The text here has no breaks and no "=" at the end, and its length is a multiple of four: treat the last group apart.
- G writes up to 4 bytes more than count: leave room behind the second buffer.
- When a wrong character is found, part of the text is already overwritten: keep a copy if you want to show it.
- Tables that are asked with the text can tell a watcher of the cache about it: not for secret keys.
- The times hold a copy of the text into place, which is the same for all versions.
