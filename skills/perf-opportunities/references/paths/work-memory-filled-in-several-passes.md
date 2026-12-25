# Work memory filled in several passes

Problem: Fill a large work area in one or more passes, as the hash of a password does, and leave no secret in it.

Search words: argon2, memory hard, page fault, huge page, zeroing

## Versions

- **A**: the area is cleared, each pass is added to it, and at the end it is erased twice
- **B** `ppsspp-028` + `dav1d-012` + `libsodium-009`: the first pass writes instead of adding, so nothing is cleared; erased twice
- **C** `libsodium-009`: cleared first, but erased only once
- **D** `ppsspp-028` + `dav1d-012` + `libsodium-009`: the first pass writes, and the area is erased once
- **E** `ppsspp-028` + `dav1d-012` + `libsodium-009`: the first pass writes, and nothing is erased. Not if anything in the memory is secret.

## Go straight to

- size: 16 KB to 1 MB: **D** (`ppsspp-028` + `dav1d-012` + `libsodium-009`). Gain over A 1.08-1.53x, B 1.01-1.15x, C 1.06-1.38x, E 0.85-0.98x. Slower than E in "1024 KB, 1 pass" (compiled for plain x86-64).
- size: 64 MB, one pass: **E** (`ppsspp-028` + `dav1d-012` + `libsodium-009`). Gain over A 1.73-2.2x, B 1.39-1.59x, C 1.54-1.89x, D 1.19-1.32x.
  - If anything in the memory is secret: **D** (`ppsspp-028` + `dav1d-012` + `libsodium-009`). Gain over A 1.45-1.67x, B 1.16-1.21x, C 1.29-1.44x.
- size: 64 MB, three passes that also read other blocks: **A**. Gain over B 0.97-0.98x, C 0.96-1.02x, D 0.95-0.97x, E 0.97-1.03x.
- Anything else: **D** (`ppsspp-028` + `dav1d-012` + `libsodium-009`), the best over all measured cases without special needs. Gain over A 1.03-1.67x.

## Notes

- See the path `multiply-large-matrices` if sums are gathered in an area that needs no erasing.
- Erase in a way that the compiler cannot remove. A plain clearing in front of a free is dropped.
- B is right only if the first pass reads nothing but blocks that it has written.
- The memory was kept from call to call. New pages from the system are zero already and cost time at their first use.
