# One of a few files in a folder

Problem: Find which of a few possible file names exists in a folder, for example a file with settings.

Search words: open, readdir, syscall, file system, listing

## Versions

- **A**: the folder is listed, and each entry is compared with the names
- **B** `oxc-116`: the system is asked for each name; after a hit the folder is listed to see the exact spelling
- **C** `oxc-116`: the system is asked for each name. Not if the file system ignores upper and lower case and the exact spelling matters.

## Go straight to

- size: up to some dozen files in the folder; shape: two possible names; hits: usually none is there: **B** (`oxc-116`). Gain over A 1.52-1.72x, C 0.97-0.98x.
- size: up to some dozen files in the folder; shape: two possible names; hits: usually only the second name is there: **C** (`oxc-116`). Gain over A 1.08-1.25x, B 2.1x.
  - If the file system ignores upper and lower case and the exact spelling matters: **A**. Gain over B 1.70-1.96x.
- size: up to some dozen files in the folder; shape: about ten possible names; hits: none is there, or only the last one: **A**. Gain over B 2.9-4.5x, C 2.8-3.6x.
- size: a thousand files or more in the folder: **C** (`oxc-116`). Gain over A 2.8-150x, B 1.00-2.2x.
  - If the file system ignores upper and lower case and the exact spelling matters: **B** (`oxc-116`). Gain over A 2.2-143x.
- Anything else: **B** (`oxc-116`), the best over all measured cases without special needs. Gain over A 0.22-143x. Slower than A in "3 files, 10 names, the last is there" (compiled with AVX-512).

## Notes

- See the path `file-names-looked-up-beside-a-listing` if the program lists the folder anyway.
- See the path `files-looked-for-in-many-folders` if the same folders are searched again and again.
- Measured on Windows, with the folders in the cache of the system.
- Listing ends with the best name of the list; asking in the order of the names gives the same one.
- B and C stop at the first name that exists. If one of the first names of the list is usually there, C is the faster one also with ten names.
