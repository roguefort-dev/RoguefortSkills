# Compiled code read from a file

Problem: Load compiled code with its list of functions and its references to addresses from a file, then use it.

Search words: snapshot, code cache, aot, relocation, precompiled

## Versions

- **A**: the whole file read into a buffer, the packed lists decoded into memory of their own, the code copied, each reference written
- **B** `rocksdb-149`: lists and code read apart: the code goes straight to its final memory, the lists are decoded as before
- **C** `nginx-084`: the file is a finished image; one read, then the base address is added to each place in a list of references
- **D** `tigerbeetle-038`: the file is mapped into memory and used as it is; references are distances from their own place. Not if the file can change while it is in use, or if the code cannot be made to run at any address.

## Go straight to

- use: about 10 functions of the file are used: **D** (`tigerbeetle-038`). Gain over A 1.64-59x, B 1.31-36x, C 1.19-20x.
  - If the file can change while it is in use, or if the code cannot be made to run at any address: **C** (`nginx-084`). Gain over A 1.38-3.0x, B 1.10-2.2x.
- use: all functions of the file are used: **C** (`nginx-084`). Gain over A 1.29-2.6x, B 1.15-1.94x, D 0.80-1.56x. Slower than D in "60 functions, 39 KB of code, 60 used, one load" (compiled with AVX-512).
- Anything else: **C** (`nginx-084`), the best over all measured cases without special needs. Gain over A 1.29-3.0x.

## Notes

- C and D trust the offsets in the file. Check at least size, version and a checksum if the file can be damaged or come from others.
- D needs memory of the file that may be executed.
- The files were in the cache of the system: from a slow disk the size of the file counts as well, which is nearly the same for all.
