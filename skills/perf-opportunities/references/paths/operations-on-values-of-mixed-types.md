# Operations on values of mixed types

Problem: An operator of an interpreter that takes values of any type.

## Versions

- **A**: the function for the two types is searched, then called
- **B** `sqlite-135`: both whole numbers tested first
- **C**: one jump on both types together
- **D** `cpython-080`: each place in the program turns into a variant for the types it sees, tried again after a fixed wait
- **E** `cpython-080` + `luajit-118`: the same, the wait grows after each failure
- **F** `cpython-080` + `cpython-064`: variants, and a table of guard and action for rare pairs
- **G** `cpython-080` + `cpython-064` + `luajit-118`: all three

## Go straight to

- small loops with stable types: **F** (`cpython-080` + `cpython-064`). Faster than A 2.3-2.8x, B 2.0-2.9x, C 2.1-2.6x, D 0.94-1.56x, E 0.98-1.65x, G 1.0-1.63x.
- small loops, some places change type: **G** (`cpython-080` + `cpython-064` + `luajit-118`). Faster than A 1.57x, B 1.5-1.51x, C 1.46-1.48x, D 1.08-1.1x, E 0.99-1.0x, F 1.14-1.19x.
- thousands of different operations, stable types: **G** (`cpython-080` + `cpython-064` + `luajit-118`). Faster than A 1.62-2.2x, B 1.08-2.3x, C 1.13-1.66x, D 1.03-1.26x, E 1.02-1.35x, F 0.94-1.17x.
- types change all the time: **C** (as described above). Faster than A 1.08-1.4x, B 1.03-1.16x, D 1.18-1.7x, E 1.1-1.2x, F 1.19-1.76x, G 1.05-1.2x.
