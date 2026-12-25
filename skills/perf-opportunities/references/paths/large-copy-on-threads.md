# Large copy on threads

Problem: Copy a block of memory that may be many megabytes long.

Search words: memcpy, non-temporal, streaming store, rep movsb

## Versions

- **A**: one call of the copy function
- **B** `ppsspp-274`: the block cut into 2 parts, copied by threads that wait in a pool. Needs several free threads.
- **C** `ppsspp-274`: 4 parts. Needs several free threads.
- **D** `ppsspp-274`: 8 parts. Needs several free threads.
- **E** `pcsx2-054` + `h2o-076`: one thread with stores that go past the cache
- **F** `ppsspp-274` + `pcsx2-054`: 4 parts with stores that go past the cache. Needs several free threads.
- **G** `ppsspp-274` + `pcsx2-054`: 8 parts with stores that go past the cache. Needs several free threads.

## Go straight to

- size: up to about 1 MB; use: into memory that was used before, or the caller reads the copy at once: **A**. Gain over B 1.13-2.2x, C 1.10-6.3x, D 1.67-33x, E 1.52-2.6x, F 1.70-6.7x, G 1.79-32x.
- size: 8 MB and more; use: into memory that was used before: **D** (`ppsspp-274`). Gain over A 1.11-1.21x, B 1.05-1.10x, C 1.06-1.10x, E 1.15-1.23x, F 1.07-1.10x, G 0.96-1.01x.
  - On one thread: **A**. Gain over E 1.01-1.05x.
- size: 8 MB and more; use: into new memory: **G** (`ppsspp-274` + `pcsx2-054`). Gain over A 3.8-4.9x, B 2.7-3.0x, C 1.74-2.0x, D 0.94-2.2x, E 1.56-2.1x, F 0.95-1.07x.
  - On one thread: **E** (`pcsx2-054` + `h2o-076`). Gain over A 2.3-2.6x.
- size: 8 MB and more; use: the caller reads the copy at once: **D** (`ppsspp-274`). Gain over A 1.10-1.34x, B 1.04-1.30x, C 1.02-1.31x, E 1.09-1.34x, F 1.03-1.30x, G 0.96-1.24x.
  - On one thread: **A**. Gain over E 1.00-1.06x.
- size: about 1 MB; use: into new memory: **E** (`pcsx2-054` + `h2o-076`). Gain over A 1.02-1.07x, B 0.90-0.94x, C 0.96-1.01x, D 1.43-1.70x, F 0.87-0.98x, G 1.47-1.79x. Slower than B in "1024 KB into new memory, per KB" (compiled with AVX-512), F in "1024 KB into new memory, per KB" (compiled for plain x86-64).
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `threads-for-a-small-job` if jobs of any size come and the number of threads is chosen for each.
- The threads must wait in a pool; to start them for each copy costs more than a small copy. The two blocks must not overlap. E to G need one fence at the end of each part.
- To wake sleeping threads takes longer than one thread needs for 64 KB.
