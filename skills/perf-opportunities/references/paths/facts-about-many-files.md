# Facts about many files

Problem: Find size and kind of each of 200 files in a folder.

Search words: stat, readdir, directory, system call, getdents

## Versions

- **A**: each file is opened, asked for its size, its times and its kind with a call each, and closed
- **B**: each file is opened, asked for everything with one call, and closed
- **C** `nginx-121`: one call with the name of the file; it is not opened by the program
- **D** `dolphin-214`: the files stay open; one call for everything on the open file. Not if a file can be replaced by another one with the same name.
- **E**: the call by name of the standard library
- **F**: the list of the folder is read, and the facts come with each entry. Not if only a few files of a large folder are asked for. Not if the system lists only names and kinds of files, not their sizes (Linux and most others except Windows).
- **G** `dolphin-214`: the facts are kept in memory after the first question. Not if a file can change while the program runs.

## Go straight to

- size: any: **G** (`dolphin-214`). Gain over A 564460-1162455x, B 300174-620939x, C 268641-558123x, D 45139-89675x, E 270209-556679x, F 6657-13718x.
  - If a file can change while the program runs: **F**. Gain over A 85x, B 45x, C 40-41x, D 6.5-6.8x, E 41x.
    - If only a few files of a large folder are asked for: **D** (`dolphin-214`). Gain over A 13x, B 6.6-6.9x, C 6.0-6.2x, E 6.0-6.2x.
      - If a file can be replaced by another one with the same name: **C** (`nginx-121`). Gain over A 2.1x, B 1.11-1.12x, E 1.00-1.01x.

## Notes

- See the path `start-of-a-file-asked-again` for the first bytes of a file.
- See the path `many-files-checked-for-changes` if the facts are known from before and only the changed files are wanted.
- See the path `file-names-looked-up-beside-a-listing` if only the existence of a few names is asked, and the folder is listed anyway.
- See the path `sizes-of-all-files-of-a-cache` if a program needs the sizes of its own files when it starts.
- Measured on Windows with the files in the cache of the system. The facts in the list of a folder can be a little old there for a file that is being written.
- Each file that stays open takes a handle, of which a process may have only so many.
- A, B and D need the right to read each file, and as written here they cannot open a folder. C, E and F need neither.
- The time to open the files (D) or to ask the first time (G) is not in the gains.
- Not exactly the same result: within symbolic links (C and F tell the facts of the link itself, the others those of the file it leads to) and the order: F gives the files in the order of the folder.
