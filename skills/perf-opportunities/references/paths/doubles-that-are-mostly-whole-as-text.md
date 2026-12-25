# Doubles that are mostly whole as text

Problem: Write 64-bit floats as the shortest text that gives the same number again.

Search words: floating point, itoa, ryu, dtoa

## Versions

- **A**: the general search for the shortest digits for every number
- **B** `yyjson-029`: a number that is unchanged by a turn into a 32-bit integer and back is written as an integer, digit by digit from the end
- **C** `yyjson-029` + `luajit-072`: the same test; the integer is written from the front in groups of four digits, by multiplications
- **D** `yyjson-029` + `luajit-072` + `fmt-020`: the same, and whole numbers below 1,000 are copied from a table of texts
- **E** `caffeine-032`: the texts of recent numbers are kept in 1,024 places, found by a hash of the bits
- **F** `yyjson-029` + `caffeine-032`: whole numbers as in B, the others with the kept texts
- **G** `caffeine-032` + `rocksdb-097`: as E, but a long pass over new numbers neither asks nor fills the kept texts. Not if the program cannot tell a long pass over new numbers from normal use.

## Go straight to

- shape: whole numbers below 1,000: **D** (`yyjson-029` + `luajit-072` + `fmt-020`). Gain over A 19x, B 4.4-4.6x, C 3.8-3.9x, E 5.8-6.0x, F 4.6-4.8x.
- shape: larger whole numbers, few with a fraction: **C** (`yyjson-029` + `luajit-072`). Gain over A 3.1-6.2x, B 1.11-1.51x, D 0.95-1.11x, E 2.4-6.5x, F 1.11-1.58x.
- shape: ever new numbers with a fraction: **A**. Gain over B 1.00-1.01x, C 1.00x, D 1.00-1.01x, E 1.04x, F 1.04-1.05x.
- hits: a few hundred numbers with fractions, again and again: **E** (`caffeine-032`). Gain over A 11x, B 11x, C 11x, D 11x, F 1.05x.
- hits: a few hundred numbers again and again, and long passes over new ones between them: **G** (`caffeine-032` + `rocksdb-097`). Gain over A 1.45-1.46x, B 1.47-1.48x, C 1.46-1.47x, D 1.46x, E 1.15-1.17x, F 1.12-1.17x.
  - If the program cannot tell a long pass over new numbers from normal use: **E** (`caffeine-032`). Gain over A 1.25-1.26x, B 1.27x, C 1.26-1.27x, D 1.25-1.27x, F 0.96-1.02x.
- Anything else: **F** (`yyjson-029` + `caffeine-032`), the best over all measured cases without special needs. Gain over A 0.96-10x.

## Notes

- See the path `shortest-text-of-a-double` if the numbers have fractions and are ever new, or the code tries one digit more each time.
- All versions write minus zero as "0". If the sign counts, test for it before the turn into an integer.
- One place of the kept texts holds the bits and the text; compare all 64 bits before the text is used. An empty place needs a mark that no input can have.
- In C and C++ the turn of a number outside the range of the integer, or of NaN, is undefined: test the range first.
