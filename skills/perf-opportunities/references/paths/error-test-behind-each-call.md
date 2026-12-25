# Error test behind each call

Problem: An expensive question for errors follows every call to a library, though errors come only while the program is developed.

Search words: debug, validation, compile time, geterror, assertion

## Versions

- **A**: the question for errors stands behind every call
- **B** `flycast-013`: the compiler leaves the question out of the normal build. Not if an error has to be noticed in normal use.
- **C** `flycast-013`: a flag, tested as unlikely, switches the question on at run time; the test itself is a function apart. Not if an error has to be noticed in normal use.

## Go straight to

- size: any: **B** (`flycast-013`). Gain over A 49-68x, C 1.00x.
  - If an error has to be noticed in normal use: **A**.

## Notes

- Not exactly the same result: within errors: B and C do not report them in normal use.
