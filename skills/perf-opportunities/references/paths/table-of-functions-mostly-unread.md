# Table of functions mostly unread

Problem: Each new instance gets a large table of addresses that follow from a plan; later only some entries are read, a few written.

Search words: relocation, copy-on-write, calloc, indirection

## Versions

- **A**: all entries are computed at the start
- **B** `x264-029` + `mimalloc-011`: memory that is zero is asked for; an entry of zero is computed at its first read
- **C** `x264-029`: the same, but the program writes the empty mark to all entries itself
- **D** `x264-029`: one table is kept and cleared with zeros for the next instance. Not if several instances live at the same time.
- **E** `ppsspp-047`: a finished table is copied; its entries are distances, and each read adds the start of the instance. Not if the entries must be finished addresses, for example because other code reads them.
- **F** `lz4-053`: one table is kept and not cleared; a bit for each entry says whether it is filled. Not if several instances live at the same time.

## Go straight to

- size: about 100 entries; hits: 8 to 45 reads in all: **E** (`ppsspp-047`). Gain over A 0.87-1.78x, B 1.57-3.8x, C 1.53-3.6x, D 1.50-3.7x, F 1.65-3.9x. Slower than A in "100 entries, uses for 1 entry in 20, one life of a table" (compiled with AVX-512).
  - If the entries must be finished addresses, for example because other code reads them: **A**. Gain over B 0.88-4.4x, C 0.86-4.2x, D 0.86-4.2x, F 0.92-4.5x. Slower than B in "100 entries, 8 uses, one life of a table" (compiled for plain x86-64), C in "100 entries, 8 uses, one life of a table" (compiled for plain x86-64), D in "100 entries, 8 uses, one life of a table" (compiled for plain x86-64).
- size: 100 to 5,000 entries; hits: about 4 reads for each entry: **A**. Gain over B 2.9-3.7x, C 2.7-3.5x, D 2.8-3.9x, E 1.26-1.32x, F 3.1-4.0x.
- size: about 5,000 entries; hits: one read for 20 entries:
  - Compiled for plain x86-64: **E** (`ppsspp-047`). Gain over A 1.38x, B 1.65x, C 1.58x, D 1.62x, F 1.32x.
    - If the entries must be finished addresses, for example because other code reads them: **A**. Gain over B 1.20x, C 1.15x, D 1.18x, F 0.96x.
  - Compiled with AVX-512 allowed: **A**. Gain over B 2.4x, C 2.2x, D 2.4x, E 1.36x, F 1.97x.
- size: 5,000 entries or more; hits: only about 8 reads in all: **F** (`lz4-053`). Gain over A 19-673x, B 12-18x, C 12-681x, D 12-76x, E 24-1353x.
  - If several instances live at the same time: **B** (`x264-029` + `mimalloc-011`). Gain over A 1.41-43x, C 0.99-44x, E 1.91-91x.
- size: about a million entries; hits: one read for 20 entries: **F** (`lz4-053`). Gain over A 3.6-4.1x, B 6.2-6.9x, C 4.5-4.9x, D 1.76-1.88x, E 7.1-8.1x.
  - If several instances live at the same time: **A**. Gain over B 1.70-1.72x, C 1.21-1.24x, E 1.96-1.98x.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `first-state-from-a-plan` if a state of a few words is set back to its start.
- See the path `tools-made-at-the-start` if whole objects are built and not addresses.
- The time is that of a whole life: the table is made, read a little, and given back.
- If an entry can be empty on purpose, it needs a mark of its own that differs from "not yet filled".
- With several threads the first read of an entry must be safe for two threads at once.
