# Facts about the names of many files

Problem: Count facts about names that are numbered within each file, for many files.

Search words: dense array, symbol

## Versions

- **A**: a hash map for each file with the key (file, number); the maps are joined at the end
- **B** `esbuild-035`: arrays by file, then by number; every file makes the whole outer array and fills only its own place
- **C** `esbuild-036`: arrays by file, then by number; a file makes only its own part, the outer array is put together once
- **D**: one flat array for all names, with a start for each file

## Go straight to

- size: any: **C** (`esbuild-036`). Gain over A 1.08-11x, B 1.01-20x, D 0.95-1.31x.
- use: memory for the outer arrays (fewest KB for the outer arrays): **C** (`esbuild-036`). Gain over B 1.00-3000x.

## Notes

- The numbers must be dense within a file. With only 2 of 100 names in use the arrays were still ahead of the map.
