# Sizes of all files of a cache

Problem: At its start a cache needs the name and the size of each of its files.

Search words: stat, readdir, manifest, startup, metadata

## Versions

- **A**: the folder is listed, and the system is asked for the size of each file by its name
- **B**: the folder is listed, and the size comes with each entry. Not if the system lists only names and kinds of files, not their sizes (Linux and most others except Windows).
- **C** `clickhouse-111`: the folder is listed; the size stands in the name, which the file got when it was complete. Not if the names of the files cannot be chosen.
- **D**: one file with all names and sizes, written when the cache was closed, is read; the folder is not listed. Not if the program may have ended without writing the list, or others change the folder.

## Go straight to

- size: about 100 files: **D**. Gain over A 57-58x, B 2.1x, C 2.1x.
  - If the program may have ended without writing the list, or others change the folder: **C** (`clickhouse-111`). Gain over A 28x, B 0.99-1.01x.
    - If the names of the files cannot be chosen: **B**. Gain over A 28x.
      - If the system lists only names and kinds of files, not their sizes (Linux and most others except Windows): **A**.
- size: thousands of files: **D**. Gain over A 515-537x, B 11-12x, C 11x.
  - If the program may have ended without writing the list, or others change the folder: **C** (`clickhouse-111`). Gain over A 47x, B 1.01-1.02x.
    - If the names of the files cannot be chosen: **B**. Gain over A 46x.
      - If the system lists only names and kinds of files, not their sizes (Linux and most others except Windows): **A**.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `facts-about-many-files` if more than the size is asked for, or only for some files.
- See the path `index-of-a-folder-of-stored-files` if the files of one key are looked for.
- Measured on Windows with folder and list in the cache of the system. Writing the list and giving the files their names are not in the times.
- D: remove the list once it is read, so that a start after a crash finds none and lists the folder.
- C and D do not notice a file that was cut short. Test the length when the file is first read.
- B: the size in the listing can be a little old for a file that is still being written, and for a link it is that of the link itself.
