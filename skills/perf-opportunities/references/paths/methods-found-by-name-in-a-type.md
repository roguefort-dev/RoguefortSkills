# Methods found by name in a type

Problem: Look up a few wanted names among the methods of a type; only public methods count.

Search words: reflection, name lookup, metadata

## Versions

- **A**: for each wanted name all records are loaded, tested for public, and their names compared
- **B** `sqlite-003`: the hashes of the names are gathered in an array first; a name is compared only if its hash is equal
- **C** `sqlite-003`: the same array, eight hashes compared at once
- **D** `sqlite-003`: the hash stands in each record from the start and is compared before the name. Not if no hash can be stored with the methods when they are loaded.
- **E** `redis-003`: a hash table over the public methods is made for the call
- **F** `redis-018`: methods and wanted names are sorted, then both lists are walked together

## Go straight to

- size: fewer than about 10 methods: **A**. Gain over B 1.55-1.86x, C 1.55-1.72x, D 1.09-1.62x, E 1.72-1.82x, F 1.96-2.5x.
- size: 40 methods and more; use: a few names wanted: **D** (`sqlite-003`). Gain over A 1.15-2.6x, B 1.27-10x, C 1.20-9.2x, E 1.34-11x, F 2.4-68x.
  - If no hash can be stored with the methods when they are loaded: **A**. Gain over B 1.04-4.6x, C 1.04-4.2x, E 1.08-5.1x, F 1.64-31x.
- size: about 40 methods; use: a third of the names wanted: **C** (`sqlite-003`). Gain over A 1.02-1.42x, B 1.02-1.10x, D 0.68-1.25x, E 0.99-1.04x, F 1.87-2.6x. Slower than D in "40 methods, 80% public, 13 wanted" (compiled for plain x86-64).
- size: hundreds of methods and more; use: a third of the names wanted: **E** (`redis-003`). Gain over A 3.9-47x, B 2.4-11x, C 1.23-2.3x, D 1.44-41x, F 3.9-5.8x.
- Anything else: **E** (`redis-003`), the best over all measured cases without special needs. Gain over A 0.20-47x. Slower than A in "300 methods, 80% public, 3 wanted" (compiled for plain x86-64).

## Notes

- See the path `equal-records-of-several-fields` if every record must be matched with the first one equal to it.
- The hash in the record is made when the type is loaded; that time is not in the numbers.
- If the same type is asked again, keep the table; then it pays much earlier.
