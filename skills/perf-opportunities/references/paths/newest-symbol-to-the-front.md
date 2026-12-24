# Newest symbol to the front

Problem: A move-to-front list of up to 256 symbols.

## Versions

- **A**: entries moved back one by one
- **B** `croaring-009`: one block move
- **C**: overlapping blocks of 16, from the end
- **D** `meshopt-072`: the first 16 places in a register, turned by a shuffle

## Go straight to

- any stream: **D** (`meshopt-072`). Faster than A 2.2-9.0x, B 1.11-12x, C 1.54-9.5x.

## Notes

- For byte symbols in long streams; a short list of recent items in an application gains nothing.
