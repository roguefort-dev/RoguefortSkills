# Library behind each small program

Problem: A compiler needs a few functions of a large standard library for each small program.

Search words: snapshot, startup, builtins, tree shaking

## Versions

- **A**: the text of the whole library is parsed for each program
- **B** `luajit-028`: the parsed library is stored in a compact form and loaded as a whole
- **C** `ispc-006` + `luajit-028`: the stored form has an index of names; only the functions that the program reaches are loaded

## Go straight to

- size: any: **C** (`ispc-006` + `luajit-028`). Gain over A 3.8-34x, B 0.99-8.0x.

## Notes

- The stored form must be made again when the library or the compiler changes. The files were in memory, so the time to read them is not included.
