# Compute then write strips

Problem: Compute a result strip by strip and write each strip to a file.

Search words: double buffering, async io, writer thread, streaming

## Versions

- **A** `h2o-056`: one buffer: compute, write, compute, write
- **B** `tigerbeetle-089`: two buffers; a new thread is started for each write. Needs several free threads.
- **C** `tigerbeetle-089`: two buffers that go round between the computing thread and one writer thread. Needs several free threads.

## Go straight to

- use: computing takes a quarter of the time of the write: **A** (`h2o-056`). Gain over B 1.72-13x, C 1.06-1.67x.
- size: strips of about 1 MB; use: computing takes about as long as the write: **C** (`tigerbeetle-089`). Gain over A 1.43-1.46x, B 1.54-1.56x.
  - On one thread: **A** (`h2o-056`).
- size: strips of about 64 KB; use: computing takes about as long as the write:
  - Compiled for plain x86-64: **A** (`h2o-056`). Gain over B 6.6x, C 1.08x.
  - Compiled with AVX-512 allowed: **C** (`tigerbeetle-089`). Gain over A 1.18x, B 6.5x.
    - On one thread: **A** (`h2o-056`).
- use: computing takes about four times as long as the write: **C** (`tigerbeetle-089`). Gain over A 1.12-1.38x, B 1.10-3.6x.
  - On one thread: **A** (`h2o-056`).
- Anything else: **A** (`h2o-056`), the best over all measured cases without special needs.

## Notes

- The writes went to the cache of the system. With a slow disk the write takes longer, which moves you to another case.
- With a writer thread, an error of a write is seen one strip later: ask for it before the end.
