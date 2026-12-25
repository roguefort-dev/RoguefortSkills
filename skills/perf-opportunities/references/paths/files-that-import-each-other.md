# Files that import each other

Problem: Find for each file of an import graph the length of the shortest way back to itself, if there is one.

Search words: cycle, strongly connected, bfs, shortest path

## Versions

- **A**: a search in breadth starts at each file and goes through all that can be reached
- **B** `oxc-013`: one pass marks the groups of files that reach each other; a search starts only in groups of two or more files and stays inside the group
- **C** `oxc-013`: the same, but a search may leave its group
- **D** `esbuild-003`: one pass with three states for each file tells if there is any cycle; only then the searches of A run
- **E**: files that nobody imports or that import nothing are taken away again and again; searches run only from and through the rest

## Go straight to

- shape: no cycle at all: **D** (`esbuild-003`). Gain over A 16-982x, B 1.40-1.88x, C 1.55-1.83x, E 1.69-2.3x.
- shape: a few small cycles: **B** (`oxc-013`). Gain over A 8.5-613x, C 1.00-1.07x, D 8.9-599x, E 0.95-636x. B and C do nearly the same work here, but only B stays fast when a group grows.
- shape: one large group of files that reach each other: **E**. Gain over A 8.9-76x, B 0.94-1.19x, C 1.43-2.6x, D 9.1-73x.
- Anything else: **B** (`oxc-013`), the best over all measured cases without special needs. Gain over A 8.0-668x.

## Notes

- The test of D stops at the first cycle that it meets. It can stand in front of B too; that was not measured.
- In B and C a file that imports itself needs a test of its own: it is alone in its group, but its way back has the length 1.
- Keep the open files on a stack of your own: the way through the imports can be long.
- E keeps each file on a way from one cycle to another. With several cycles in a large graph nearly all files stay, and the searches cost as much as in A.
