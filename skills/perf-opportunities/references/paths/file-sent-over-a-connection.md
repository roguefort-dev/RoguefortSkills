# File sent over a connection

Problem: Send a whole file over a connection.

Search words: sendfile, zero-copy, kernel tls, splice, http

## Versions

- **A**: read and send with a buffer of 64 KB
- **B**: the whole file is read into one buffer and sent. Takes more memory.
- **C** `h2o-041` + `haproxy-149`: one call of the system sends the file

## Go straight to

- size: up to 256 KB: **A**. Gain over B 0.86-1.00x, C 0.87-1.18x. Slower than B in "send a file of 256 KB" (compiled with AVX-512), C in "send a file of 64 KB" (compiled for plain x86-64). Up to 64 KB the runs differ by more than the versions; at 256 KB B was a little ahead in every run.
- size: about 4 MB: B was ahead of A in every run; C changed places with both, so measure it before you choose.
  - Compiled for plain x86-64: **C** (`h2o-041` + `haproxy-149`). Gain over A 1.29x, B 1.00x.
  - Compiled with AVX-512 allowed: **B**. Gain over A 1.31x, C 1.12x.
    - If memory is tight: **C** (`h2o-041` + `haproxy-149`). Gain over A 1.17x.
- size: about 64 MB: **C** (`h2o-041` + `haproxy-149`). Gain over A 1.27-1.45x, B 1.40-1.82x. C was ahead of A in every run.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `bytes-passed-between-two-ends` if the source can also be a connection.
- See the path `pass-file-on` if the file is copied to a disk.
- Measured on Windows, both ends on one machine, with files that lie in the cache of the system. The times differed much from run to run: measure your own case.
