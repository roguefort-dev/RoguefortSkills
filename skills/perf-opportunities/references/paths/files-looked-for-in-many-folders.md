# Files looked for in many folders

Problem: Find a module by name in a list of folders, each with five possible endings.

Search words: module resolution, import, negative cache, stat, directory

## Versions

- **A**: each possible file is asked for with a call to the system
- **B** `ripgrep-060`: the listing of each folder is kept as a set; for each search the system is asked only for the time of the folders, and a changed folder is listed again
- **C** `h2o-061`: the listings are made at the start of a round of 20 names and used without a question. Not if a file that is added or deleted must be noticed at once.
- **D** `nginx-075`: the answer for each name is kept, and only this file is asked for again; names not found are searched each time. Not if a file with the same name can appear in an earlier folder or with an earlier ending.

## Go straight to

- size: about 40 files in a folder: **C** (`h2o-061`). Gain over A 8.4-9.6x, B 2.8-3.4x, D 1.86-4.3x.
  - If a file that is added or deleted must be noticed at once: **B** (`ripgrep-060`). Gain over A 2.7-3.1x, D 0.66-1.27x. Slower than D in "10 folders with 40 files" (compiled with AVX-512).
- size: about 1,000 files in a folder: **D** (`nginx-075`). Gain over A 3.6-5.1x, B 1.22-1.67x, C 2.1-3.5x.
  - If a file with the same name can appear in an earlier folder or with an earlier ending: **B** (`ripgrep-060`). Gain over A 2.9-3.0x, C 1.73-2.1x.
- Anything else: **B** (`ripgrep-060`), the best over all measured cases without special needs. Gain over A 2.7-3.1x.

## Notes

- See the path `one-of-a-few-files-in-a-folder` if a few names are looked for once in a single folder.
- See the path `open-file-cache` if the place of the file is known and only opening it again costs time.
- B relies on the time of the folder: a file that is added within the same tick of that clock is missed. So list a folder again if its time is not older than the listing by more than a tick. Some file systems do not keep this time.
- The set tells letters of different case apart and does not say whether a name is a file or a folder. Where the file system differs, compare the same way.
