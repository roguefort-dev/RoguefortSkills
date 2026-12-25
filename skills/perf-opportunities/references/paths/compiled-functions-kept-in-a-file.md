# Compiled functions kept in a file

Problem: A program compiles the same functions, such as shaders, at each start and can keep the compiled forms in files.

Search words: shader cache, pipeline cache, disk cache, checksum

## Versions

- **A**: everything is compiled at each start
- **B** `melonds-139`: a file for each function; its key holds device and driver. Not if the file can be damaged.
- **C** `pcsx2-226`: one file, read whole; the key of each entry holds device and driver. Not if the file can be damaged.
- **D** `pcsx2-226`: one file with an index in front: the index is read, then only the entries in use. Not if the file can be damaged.
- **E** `pcsx2-226`: one file with device and driver in its head and one sum over all contents, tested at the start
- **F** `pcsx2-226`: the same, with the sum made byte by byte
- **G** `pcsx2-226`: one file, and a sum for each entry that is tested when it is used

## Go straight to

- shape: small functions (some KB), all used: **E** (`pcsx2-226`). Gain over A 3.1-11x, B 11-38x, C 0.88-0.99x, D 1.04-2.2x, F 1.81-3.7x, G 1.01-1.04x. Slower than C in "500 functions of 4 KB, all used, file good" (compiled for plain x86-64).
- shape: large functions (64 KB), all used: **D** (`pcsx2-226`). Gain over A 17-27x, B 3.4-5.4x, C 1.23-1.64x, E 1.31-1.83x, F 5.6-8.6x, G 1.30-1.94x.
  - If the file can be damaged: **E** (`pcsx2-226`). Gain over A 12-15x, F 4.1-4.7x, G 1.00-1.10x.
- shape: one function in ten is used: **D** (`pcsx2-226`). Gain over A 3.7-14x, B 1.86-14x, C 1.84-7.9x, E 2.3-9.6x, F 12-45x, G 1.98-8.3x.
  - If the file can be damaged: **G** (`pcsx2-226`). Gain over A 1.69-1.98x, E 1.14-1.29x, F 5.4-6.1x.
- shape: one entry of the file is damaged: **G** (`pcsx2-226`). Gain over A 2.8-14x, E 3.4-15x, F 4.1-18x.
- Anything else: **G** (`pcsx2-226`), the best over all measured cases without special needs. Gain over A 1.69-14x.

## Notes

- See the path `compiled-code-read-from-a-file` if the file holds machine code with addresses that must be adapted.
- The compiler here is a stand-in of a few nanoseconds for each byte. A real one takes far longer, so the gain over A is larger, and the order of the versions with a file stays.
- Without a sum a changed bit runs damaged code. With one sum over all, a single damaged entry means compiling everything again.
- The key must hold everything that changes the compiled form: source, options, version of the compiler, device and driver.
- The files were in the cache of the system.
