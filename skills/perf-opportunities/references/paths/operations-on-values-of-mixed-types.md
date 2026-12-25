# Operations on values of mixed types

Problem: An operator of an interpreter that takes values of any type.

Search words: dynamic dispatch, inline cache, polymorphic, bytecode

## Versions

- **A**: the function for the two types is searched, then called
- **B** `sqlite-135`: both whole numbers tested first
- **C**: one switch on the operation and both types together
- **D** `cpython-080`: each place in the program turns into a variant for the types it sees, tried again after a fixed wait
- **E** `cpython-080` + `luajit-118`: the same, the wait grows after each failure
- **F** `cpython-080` + `cpython-064`: variants, and a table of guard and action for rare pairs
- **G** `cpython-080` + `cpython-064` + `luajit-118`: all three

## Go straight to

- size: small loops; rate: each place keeps its types: **F** (`cpython-080` + `cpython-064`). Gain over A 2.4-2.8x, B 2.2-2.9x, C 2.0-2.6x, D 0.92-1.66x, E 0.98-1.83x, G 0.98-1.90x.
- size: small loops; rate: some places change their types:
  - Compiled for plain x86-64: **D** (`cpython-080`). Gain over A 1.49x, B 1.43x, C 1.40x, E 1.06x, F 1.11x, G 0.93x.
  - Compiled with AVX-512 allowed: **E** (`cpython-080` + `luajit-118`). Gain over A 1.73x, B 1.65x, C 1.47x, D 1.11x, F 1.13x, G 0.97x.
- size: thousands of different operations; rate: each place keeps its types: **D** (`cpython-080`). Gain over A 1.14-1.96x, B 1.02-2.1x, C 1.03-1.51x, E 0.91-1.22x, F 0.80-1.40x, G 0.83-1.40x. Slower than F in "3000 operations, all floats" (compiled with AVX-512), G in "3000 operations, all floats" (compiled with AVX-512).
- size: thousands of different operations; rate: some places change their types: **C**. Gain over A 1.36-1.48x, B 1.08-1.15x, D 1.15-1.21x, E 1.05-1.15x, F 1.17-1.23x, G 1.07-1.09x.
- rate: the types change at every place: **C**. Gain over A 1.09-1.18x, B 1.04-1.10x, D 1.26-1.72x, E 1.11-1.23x, F 1.30-1.77x, G 1.11-1.16x.
- Anything else: **D** (`cpython-080`), the best over all measured cases without special needs. Gain over A 0.65-2.9x. Slower than A in "24 operations, all places change" (compiled with AVX-512).

## Notes

- The short way for whole numbers must keep the overflow test of the general function.
- D to G write into the program while it runs: threads that share it need copies of their own or atomic writes.
