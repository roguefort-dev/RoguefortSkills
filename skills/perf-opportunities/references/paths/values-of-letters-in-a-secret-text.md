# Values of letters in a secret text

Problem: Turn each letter of a secret base64 text into its 6 bits without showing the letters through time or memory.

Search words: constant time, side channel, range compare

## Versions

- **A**: letter by letter a chain of selects with masks; two comparisons for each range, and a barrier hides every mask from the compiler
- **B** `sqlite-110`: the same with one comparison for each range: `c - low <= high - low` without a sign
- **C**: the masked cases are joined with OR instead of selects; two comparisons, barriers
- **D** `sqlite-110`: joined with OR; one comparison, barriers
- **E** `boringssl-065`: selects and two comparisons without a barrier, so that the compiler can use vectors. Not if nobody looks at the machine code after each change of the compiler.
- **F** `boringssl-065` + `sqlite-110`: selects and one comparison without a barrier. Not if nobody looks at the machine code after each change of the compiler.
- **G** `boringssl-065`: joined with OR; two comparisons, no barrier. Not if nobody looks at the machine code after each change of the compiler.
- **H** `boringssl-065` + `sqlite-110`: joined with OR; one comparison, no barrier. Not if nobody looks at the machine code after each change of the compiler.
- **I** `simdjson-037`: 16 letters at once: the upper four bits of a letter choose its range and what is added from small tables in registers; the letters behind the last 16 go one by one, with barriers. Not if the processor cannot shuffle bytes in a register (SSSE3).

## Go straight to

- size: a text of about 64 letters: **I** (`simdjson-037`). Gain over A 21-23x, B 19-20x, C 21-25x, D 18-19x, E 1.13-1.44x, F 1.23-1.39x, G 1.43-2.6x, H 1.43-2.6x.
  - If the processor cannot shuffle bytes in a register (SSSE3): **E** (`boringssl-065`). Gain over A 15-20x, B 13-18x, C 15-22x, D 12-17x, F 0.96-1.08x, G 0.99-2.3x, H 0.99-2.3x.
    - If nobody looks at the machine code after each change of the compiler: **D** (`sqlite-110`). Gain over A 1.19-1.20x, B 1.05-1.06x, C 1.19-1.30x.
- size: a text of 1,600 letters or more:
  - Compiled for plain x86-64: **I** (`simdjson-037`). Gain over A 43-45x, B 37-39x, C 43-45x, D 37-39x, E 1.80-1.84x, F 1.73-1.76x, G 1.83-1.88x, H 1.84-1.88x.
    - If the processor cannot shuffle bytes in a register (SSSE3): **E** (`boringssl-065`). Gain over A 24x, B 21x, C 24-25x, D 20-21x, F 0.96x, G 1.02-1.03x, H 1.02-1.03x.
      - If nobody looks at the machine code after each change of the compiler: **D** (`sqlite-110`). Gain over A 1.15-1.16x, B 1.00-1.01x, C 1.16-1.17x.
  - Compiled with AVX-512 allowed: **E** (`boringssl-065`). Gain over A 68-84x, B 60-74x, C 74-92x, D 56-69x, F 0.97x, G 1.61-1.71x, H 1.61-1.71x, I 1.89-2.2x.
    - If nobody looks at the machine code after each change of the compiler: **I** (`simdjson-037`). Gain over A 36-38x, B 32-34x, C 39-42x, D 30-31x.
      - If the processor cannot shuffle bytes in a register (SSSE3): **D** (`sqlite-110`). Gain over A 1.21-1.22x, B 1.07-1.08x, C 1.32-1.33x.
- Anything else: **D** (`sqlite-110`), the best over all measured cases without special needs. Gain over A 1.15-1.22x.

## Notes

- See the path `row-of-a-table-read-in-secret` if a secret number chooses a row of a table.
- See the path `characters-of-a-set-in-16-bit-text` if the text is not secret and the question is only whether each character belongs to a set.
- Without barriers a compiler may turn a select into a branch. Look for branches in the machine code of each build that is shipped.
- A table of 256 bytes shows through the cache which letters were read, so it is no version here. The versions without barriers were faster than it as well.
