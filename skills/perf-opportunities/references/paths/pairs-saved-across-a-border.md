# Pairs saved across a border

Problem: Save registers in pairs of 16 bytes in the frame of a function and load them again.

Search words: alignment, stack frame, prologue, cache line

## Versions

- **A**: the pairs stand right behind the local variables, wherever these end
- **B** `dotnet-116`: the first pair begins at the next multiple of 16
- **C** `tigerbeetle-037`: the first pair begins at the next cache line. Not if frames must stay small.
- **D** `x264-049`: each pair is stored and loaded as two halves

## Go straight to

- shape: a pair lies across the border of two pages: **B** (`dotnet-116`). Gain over A 3.9-4.0x, C 0.98-1.01x, D 1.23x.
- shape: a pair lies across the border of two cache lines: **B** (`dotnet-116`). Gain over A 1.08-1.16x, C 1.00x, D 1.02-1.29x.
- shape: no pair lies across a border, or only a few by chance: **A**. Gain over B 0.95-1.09x, C 0.96-1.09x, D 0.97-1.30x.
- Anything else: **B** (`dotnet-116`), the best over all measured cases without special needs. Gain over A 0.92-4.0x.

## Notes

- The place inside the frame helps only if the frame itself begins at a multiple of 16.
- The slow case comes and goes with the place where the stack begins, so it shows up as runs of different speed.
