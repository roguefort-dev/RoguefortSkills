# Errors through asynchronous layers

Problem: Pass an error of an asynchronous call through four levels to the one that handles it.

Search words: result type, propagation, await, exception, promise

## Versions

- **A**: each level catches the exception and throws it again
- **B** `seastar-096`: the error is a value in the result; each level looks at a flag and passes it on

## Go straight to

- rate: no errors:
  - Compiled for plain x86-64: **A**. Gain over B 1.03x.
  - Compiled with AVX-512 allowed: **B** (`seastar-096`). Gain over A 1.12x.
- rate: 1 call in 100 fails, or more: **B** (`seastar-096`). Gain over A 15-355x.
- Anything else: **B** (`seastar-096`), the best over all measured cases without special needs. Gain over A 0.97-355x.

## Notes

- Without errors both take the same time: the look at the flag costs nothing that could be measured for certain.
- Measured with plain nested calls, without a queue or a wait.
