# Packages fetched and unpacked

Problem: Fetch many packages over a few connections, unpack them and install them; all must be there as early as possible.

Search words: download, concurrency, http/2, decompress

## Versions

- **A**: packages are fetched in the order of the list and unpacked after their last byte; the install begins when all are there
- **B** `ffmpeg-229`: the largest package is fetched first
- **C** `duckdb-126` + `tigerbeetle-089`: each package is unpacked while it arrives
- **D**: each package is installed as soon as it is unpacked
- **E** `dav1d-077`: the install of a large package is cut into tasks that any thread can take
- **F** `zstd-128`: a transfer is cut into parts of at most 4 MB, which use several connections. Not if the server cannot send a part of a file.
- **G** `ffmpeg-229` + `duckdb-126`: largest first, unpacked while it arrives, installed at once
- **H** `ffmpeg-229` + `duckdb-126` + `dav1d-077` + `zstd-128`: all of these together. Not if the server cannot send a part of a file.

## Go straight to

- shape: all packages have about the same size; threads: about 8 connections: **A**. Gain over B 1.00x, C 0.99-1.00x, D 0.98x, E 1.00x, F 1.00x, G 0.97-0.98x, H 0.97-0.98x.
- size: about 40 packages; shape: all packages have about the same size; threads: about 50 connections: **C** (`duckdb-126` + `tigerbeetle-089`). Gain over A 1.26x, B 1.26x, D 1.17x, E 1.26x, F 1.26x, G 1.00x, H 1.00x.
- shape: hundreds of packages, a few of them large; threads: about 8 connections: **B** (`ffmpeg-229`). Gain over A 1.21x, C 1.18x, D 1.19x, E 1.21x, F 1.06x, G 0.98x, H 1.00x.
- shape: a few large packages decide the end: **H** (`ffmpeg-229` + `duckdb-126` + `dav1d-077` + `zstd-128`). Gain over A 2.7-24x, B 2.5-24x, C 2.5-22x, D 2.7-24x, E 2.7-23x, F 1.18-3.2x, G 2.4-22x.
  - If the server cannot send a part of a file: **B** (`ffmpeg-229`). Gain over A 1.00-1.07x, C 0.93-1.00x, D 1.00-1.06x, E 0.98-1.07x, G 0.91-0.93x.
- size: about 400 packages; shape: all packages have about the same size; threads: about 50 connections: **D**. Gain over A 1.14x, B 1.14x, C 1.10x, E 1.14x, F 1.14x, G 0.97x, H 0.97x.
- Anything else: **B** (`ffmpeg-229`), the best over all measured cases without special needs. Gain over A 1.00-1.21x.

## Notes

- See the path `requests-of-several-components` for the limit on requests at a time.
- See the path `files-of-a-package-and-their-marker` for writing the files of one package.
- Nothing was timed: the times come from a computed schedule. Assumed: 40 ms for each request and 1 ms for each 5 KB on a connection, however many connections are open; 1 ms to unpack 60 KB on one of 8 threads, but no thread at all if it is done while the package arrives; 1 ms to install 200 KB; memory for the packages in work costs nothing.
- If the checksum is known only at the end, unpack into a private folder and move it after the test.
