# Imports of every new instance

Problem: Find the functions that a module imports by their two names and compare their types, each time an instance of the module starts.

Search words: linking, wasm, intern, signature

## Versions

- **A**: every start looks each import up by its names and compares the whole type, list by list
- **B** `postgresql-103`: names and types are resolved once for the module; a start copies the resolved list. Not if a definition can change between two starts.
- **C** `luajit-022`: equal types were given one number when they were loaded; the start still looks up the names, but compares numbers
- **D** `mgba-084`: the resolved list stays with the module, together with the number of the last change of the definitions; it is made anew only when that number differs

## Go straight to

- use: each module is started again and again, definitions stay: **D** (`mgba-084`). Gain over A 4.6-54x, B 0.94-1.01x, C 3.8-27x.
- use: each module is started again and again; rate: a definition changes after 2 to 10 starts of each module: **D** (`mgba-084`). Gain over A 1.62-8.5x, C 0.99-5.3x.
- use: each module is started once: **C** (`luajit-022`). Gain over A 1.23-1.95x, B 1.21-1.96x, D 1.23-1.95x.
- Anything else: **D** (`mgba-084`), the best over all measured cases without special needs. Gain over A 1.00-54x.

## Notes

- Each change of a definition must raise the number that D compares. One forgotten place gives old code to new instances.
- C and D can be used together: numbers for the types make the list cheaper to build.
- The list of B and D belongs to one set of definitions. If a module can start against several sets, keep one list for each of them, or compare the set as well.
