# Equal files from many packages

Problem: Store the files of many packages; many files are equal, above all between versions of a package.

Search words: content-addressed, hard link, content hash

## Versions

- **A**: each file gets a new place
- **B** `ppsspp-009`: a hash of the content is looked up; a file that is known becomes a link. Not if a package may change its files in place.
- **C** `ppsspp-009` + `uv-095`: the same, but files under 100 bytes are kept with the package. Not if a package may change its files in place.
- **D** `ppsspp-009` + `uv-095`: the same with a limit of 4,096 bytes. Not if a package may change its files in place.
- **E** `ppsspp-009` + `uv-095` + `meshopt-007`: tiny files are kept with the package; others are hashed only if a file of that length was seen before. Not if a package may change its files in place.

## Go straight to

- use: time, in memory; hits: versions share most of their files: **A**. Gain over B 1.38-1.54x, C 1.21-1.28x, D 1.17-1.23x, E 1.00-1.02x.
- use: time, in memory; hits: no large file comes twice: **E** (`ppsspp-009` + `uv-095` + `meshopt-007`). Gain over A 1.12-1.15x, B 2.9-3.1x, C 2.9-3.0x, D 2.7-2.9x.
  - If a package may change its files in place: **A**.
- use: bytes kept; hits: versions share most of their files (fewest MB): **B** (`ppsspp-009`). Gain over A 2.0x, C 1.00x, D 1.03x, E 1.00x.
  - If a package may change its files in place: **A**.
- use: links to make (fewest links): **D** (`ppsspp-009` + `uv-095`). Gain over A 2.2-2.3x, B 2.2-2.3x, C 1.35x, E 1.35x.
  - If a package may change its files in place: **A**.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- The files are taken as equal if their hashes are. Use a cryptographic hash if others can write into the store.
- The times are for memory. On a disk each new file or link costs far more.
- Not exactly the same result: within the place of the bytes: B to E keep equal files once, so that packages share them.
