# Guard zones between regions

Problem: Place many separate memory regions so that an access that runs past the end of one can never reach another one.

Search words: guard page, mmap, sandbox, bounds check, wasm

## Versions

- **A** `envoy-104`: an unmapped zone behind each region, as large as the farthest possible access
- **B** `wasmtime-094`: two keys that change from region to region; the neighbour cannot be opened with the current key and serves as the zone. Not if the processor and the system give a program no access keys for pages.
- **C** `wasmtime-094`: the same with 7 keys. Not if the processor and the system give a program no access keys for pages.
- **D** `wasmtime-094`: the same with 15 keys. Not if the processor and the system give a program no access keys for pages.
- **E**: no zone; every access is compared with the size of the region. Not if a test before every access costs too much.

## Go straight to

- size: regions of 4 GB; use: as many regions as possible (most regions): **B** (`wasmtime-094`). Gain over A 1.01-2.0x, C 1.00x, D 1.00x, E 1.00x.
  - If the processor and the system give a program no access keys for pages: **E**. Gain over A 1.01-2.0x.
    - If a test before every access costs too much: **A** (`envoy-104`).
- size: regions of 64 KB to 256 MB with a reach of 4 GB; use: as many regions as possible (most regions): **E**. Gain over A 17-65517x, B 8.5-32764x, C 2.4-9359x, D 1.13-4368x.
  - If a test before every access costs too much: **D** (`wasmtime-094`). Gain over A 15x, B 7.5x, C 2.1x.
    - If the processor and the system give a program no access keys for pages: **A** (`envoy-104`).
- size: regions of 4 GB; use: one user opens as many regions as possible (most regions): **E**. Gain over A 1.01-2.0x, B 2.0x, C 7.0x, D 15x.
  - If a test before every access costs too much: **A** (`envoy-104`). Gain over B 1.00-1.98x, C 3.5-6.9x, D 7.5-15x.
- size: regions of 64 KB to 256 MB with a reach of 4 GB; use: one user opens as many regions as possible (most regions): **E**. Gain over A 17-65517x, B 17-65517x, C 17-65517x, D 17-65517x.
  - If a test before every access costs too much: **A** (`envoy-104`). Gain over B 1.00x, C 1.00x, D 1.00x.

## Notes

- See the path `register-machine-that-checks-memory` if the tests stay, and the interpreter spends its time on the steps around them.
- These numbers are counted for addresses of 47 bits; no time was measured.
- In B, C and D the regions of one user must have the same key, so they cannot be neighbours. The key must be set at every change from one user to another.
- The farthest access is the largest index plus the largest fixed offset plus the size of the access.
- The zones are behind the regions. If an offset can be negative, a zone in front is needed too.
