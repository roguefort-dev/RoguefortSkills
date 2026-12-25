# Small files served again and again

Problem: Answer requests for files, some of which are asked for again and again, with a head and the content in one output buffer.

Search words: sendfile, open file cache, http, static file, mmap

## Versions

- **A**: the file is opened, read and closed for each answer
- **B** `nginx-075`: the open handle and the size are kept; each answer reads the content with a system call
- **C** `nginx-075` + `fasthttp-025`: contents of up to 8 KB are kept in memory, for a limited number of files, and their handles closed; larger files as in B
- **D**: all contents are kept in memory. Takes more memory.
- **E** `nginx-075` + `victoriametrics-097`: each file stays mapped into memory; an answer copies from the mapping. Not if a file may be cut short while it is served.

## Go straight to

- size: files of up to 8 KB: **C** (`nginx-075` + `fasthttp-025`). Gain over A 35x, B 2.9-3.0x, D 1.08x, E 1.10-1.13x.
- size: files of about 64 KB: **D**. Gain over A 12x, B 1.94-1.98x, C 1.71-1.75x, E 0.97-1.01x.
  - If memory is tight: **E** (`nginx-075` + `victoriametrics-097`). Gain over A 12x, B 1.92-2.0x, C 1.73-1.76x.
    - If a file may be cut short while it is served: **C** (`nginx-075` + `fasthttp-025`). Gain over A 6.8x, B 1.11-1.16x.
- size: small and large files mixed: **D**. Gain over A 7.2-7.3x, B 1.48x, C 1.23-1.24x, E 0.99-1.04x.
  - If memory is tight: **E** (`nginx-075` + `victoriametrics-097`). Gain over A 7.0-7.4x, B 1.43-1.49x, C 1.18-1.25x.
    - If a file may be cut short while it is served: **C** (`nginx-075` + `fasthttp-025`). Gain over A 5.9x, B 1.19-1.21x.
- Anything else: **C** (`nginx-075` + `fasthttp-025`), the best over all measured cases without special needs. Gain over A 5.9-35x.

## Notes

- See the path `open-file-cache` if only the open file and its size are needed.
- All kept versions compare time and size of the file again now and then; the times hold this check.
- If all files are larger than the limit of C, it does the same as B.
- C and D need no open handle for the files they hold; B and E keep one for each file, so limit their number.
- All files were in the cache of the system. Reading a mapping of a file that is not stops the thread until the disk has answered.
- B, and C for larger files, read with the size from the last check: if a file was cut short since, the read gives fewer bytes and must not be repeated for ever.
- An empty file cannot be mapped: E needs a branch for it.
- Measured on Windows; what opening a file costs differs much between systems.
- Not exactly the same result: within files that change: A always reads the present content, the others can serve the old one until their next check.
