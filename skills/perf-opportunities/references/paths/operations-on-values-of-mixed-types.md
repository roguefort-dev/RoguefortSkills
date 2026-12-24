# Operations on values of mixed types

Problem: An operator of an interpreter that takes values of any type.

## Versions

- **A**: the function for the two types is searched, then called
- **B** `sqlite-135`: both whole numbers tested first
- **C**: one switch on the operation and both types together
- **D** `cpython-080`: each place in the program turns into a variant for the types it sees, tried again after a fixed wait
- **E** `cpython-080` + `luajit-118`: the same, the wait grows after each failure
- **F** `cpython-080` + `cpython-064`: variants, and a table of guard and action for rare pairs
- **G** `cpython-080` + `cpython-064` + `luajit-118`: all three

## Go straight to

- size: small loops; rate: each place keeps its types: **F** (`cpython-080` + `cpython-064`). Gain over A 2.3-2.8x, B 2.0-2.9x, C 2.1-2.6x, D 0.94-1.56x, E 0.98-1.65x, G 1.00-1.63x.
- size: small loops; rate: some places change their types:
  - Compiled for plain x86-64: **E** (`cpython-080` + `luajit-118`). Gain over A 1.58x, B 1.52x, C 1.49x, D 1.10x, F 1.20x, G 1.01x.
  - Compiled with AVX-512 allowed: **D** (`cpython-080`). Gain over A 1.45x, B 1.39x, C 1.35x, E 0.93x, F 1.05x, G 0.93x.
- size: thousands of different operations; rate: each place keeps its types: **D** (`cpython-080`). Gain over A 1.11-2.0x, B 0.98-2.2x, C 1.07-1.55x, E 0.95-1.26x, F 0.74-1.40x, G 0.79-1.39x. Slower than F in "3000 operations, all floats" (compiled with AVX-512), G in "3000 operations, all floats" (compiled with AVX-512).
- size: thousands of different operations; rate: some places change their types: **C**. Gain over A 1.36-1.40x, B 1.03-1.11x, D 1.18-1.19x, E 1.10x, F 1.19-1.20x, G 1.05-1.11x.
- rate: the types change at every place: **C**. Gain over A 1.08-1.15x, B 1.03-1.16x, D 1.31-1.70x, E 1.13-1.20x, F 1.33-1.76x, G 1.14-1.20x.
- Anything else: **D** (`cpython-080`), the best over all measured cases without special needs.

## Notes

- The short way for whole numbers must keep the overflow test of the general function.
- D to G write into the program while it runs: threads that share it need copies of their own or atomic writes.
