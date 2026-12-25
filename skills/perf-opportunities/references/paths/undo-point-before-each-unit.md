# Undo point before each unit

Problem: A decoder gets its input in pieces, and a unit may be cut off at the end of a piece; it must be able to go back to the start of that unit.

Search words: bookmark, bit reader, resume, rollback, checkpoint

## Versions

- **A**: the whole state is copied before each unit
- **B** `brotli-079`: only the few values that a unit changes are copied before each unit
- **C** `jpegturbo-001`: the state is copied only when fewer bytes are left than the largest unit needs. Not if the largest size of a unit is not known.
- **D** `jpegturbo-001`: the same, and a second decoder without tests for the end of the input runs until then. Not if the largest size of a unit is not known.

## Go straight to

- size: units of 1 byte: **D** (`jpegturbo-001`). Gain over A 3.0-8.9x, B 1.19-4.3x, C 1.01-1.27x.
  - If the largest size of a unit is not known: **B** (`brotli-079`). Gain over A 1.09-3.8x.
- size: units of 1 to 4 bytes, a state of a few numbers: **B** (`brotli-079`). Gain over A 1.07-1.11x, C 0.88-1.03x, D 0.89-1.00x. Slower than C in "state of 24 bytes, units of 1 to 4 bytes, pieces of 65536: ns per byte" (compiled for plain x86-64), D in "state of 24 bytes, units of 1 to 4 bytes, pieces of 65536: ns per byte" (compiled for plain x86-64).
- size: units of 1 to 4 bytes, a state of hundreds of bytes: **B** (`brotli-079`). Gain over A 2.7-3.6x, C 0.93-1.21x, D 0.99-1.23x.
- Anything else: **B** (`brotli-079`), the best over all measured cases without special needs. Gain over A 1.07-3.8x.

## Notes

- If a unit can fail for another reason than missing input, C and D must handle that without going back.
