# State saved and restored

Problem: Save a state of 64 fields before a helper that may change some of them, and put it back afterwards.

Search words: callee-saved, spill, fork, snapshot, dirty

## Versions

- **A**: all fields are copied away and copied back
- **B** `mesa-026`: a mask holds the fields that were ever changed from the default; only these are saved and put back
- **C** `jpegturbo-009`: the first write to a field notes its old value; afterwards only the noted fields are put back
- **D** `jpegturbo-009`: the caller names the fields that the helper writes, and only these are saved. Not if nobody can say which fields the helper writes.

## Go straight to

- size: fields of 4 bytes; rate: about 4 writes before the state is put back:
  - Compiled for plain x86-64: **D** (`jpegturbo-009`). Gain over A 1.21-1.25x, B 1.29-7.7x, C 1.12x.
    - If nobody can say which fields the helper writes: **A**. Gain over B 1.07-6.2x, C 0.90-0.93x. Slower than C in "fields of 4 bytes, 64 of 64 ever changed, 4 writes in between: ns per round" (compiled for plain x86-64).
  - Compiled with AVX-512 allowed: **A**. Gain over B 1.17-5.6x, C 0.97-0.99x, D 0.94-0.96x.
- size: fields of 64 bytes or more; rate: about 4 writes; use: only a few fields are ever changed: **D** (`jpegturbo-009`). Gain over A 3.8-7.0x, B 1.22-1.36x, C 1.19-2.6x.
  - If nobody can say which fields the helper writes: **B** (`mesa-026`). Gain over A 2.8-5.2x, C 0.87-2.1x. Slower than C in "fields of 256 bytes, 5 of 64 ever changed, 4 writes in between: ns per round" (compiled for plain x86-64).
- size: fields of 64 bytes or more; rate: about 4 writes; use: many fields are changed at some time: **D** (`jpegturbo-009`). Gain over A 3.7-7.1x, B 2.8-12x, C 1.19-2.6x.
  - If nobody can say which fields the helper writes: **C** (`jpegturbo-009`). Gain over A 1.58-4.2x, B 1.10-10x.
- size: fields of 4 bytes; rate: hundreds of writes before the state is put back: **A**. Gain over B 1.11-1.76x, C 1.32-1.72x, D 0.99-1.29x.
- size: fields of 64 bytes or more; rate: hundreds of writes: **D** (`jpegturbo-009`). Gain over A 1.12-1.30x, B 1.02-1.81x, C 1.00-1.62x.
  - If nobody can say which fields the helper writes:
    - Compiled for plain x86-64: **C** (`jpegturbo-009`). Gain over A 1.06-1.14x, B 1.01-1.43x.
    - Compiled with AVX-512 allowed: **A**. Gain over B 0.87-1.55x, C 0.80-1.37x. Slower than B in "fields of 256 bytes, 5 of 64 ever changed, 400 writes in between: ns per round" (compiled with AVX-512), C in "fields of 256 bytes, 5 of 64 ever changed, 400 writes in between: ns per round" (compiled with AVX-512).
- Anything else: **C** (`jpegturbo-009`), the best over all measured cases without special needs. Gain over A 0.58-4.2x. Slower than A in "fields of 4 bytes, 64 of 64 ever changed, 400 writes in between: ns per round" (compiled with AVX-512).

## Notes

- B and C need every write to go through one function. A write past it is not put back.
- D is wrong as soon as the helper writes a field that the caller did not name.
- The mask of B only grows. Clear a bit when a field gets its default again, or B ends as a slower A.
- With hundreds of writes the writes themselves are most of the time, and the test at each write of C costs more than the copy of small fields.
