# Errors through several layers

Problem: An expected error, such as a timeout, goes up through several layers that each look at it.

Search words: result type, stack trace, exception, sentinel

## Versions

- **A**: the error is thrown; each layer catches it, looks at it and throws it again
- **B**: the same with a picture of the stack in each new error
- **C**: the error is thrown once and caught by the last layer only. Not if a layer in between must react to the error.
- **D** `seastar-096`: the error is part of the returned value
- **E** `kafka-084`: the error is returned as a pointer to an object of any type on the heap
- **F** `netty-084`: one error object for each kind, made once, is returned. Not if the error must say which request failed.

## Go straight to

- rate: no call fails: **F** (`netty-084`). Gain over A 1.12-1.25x, B 1.19-1.25x, C 0.99-1.18x, D 1.16-1.22x, E 1.37-1.64x.
  - If the error must say which request failed:
    - Compiled for plain x86-64: **A**. Gain over B 1.00-1.06x, C 0.96-1.03x, D 0.94-1.08x, E 1.14-1.22x.
    - Compiled with AVX-512 allowed: **C**. Gain over A 1.23-1.25x, B 1.23-1.26x, D 1.16-1.20x, E 1.45-1.65x.
      - If a layer in between must react to the error: **A**. Gain over B 1.00x, D 0.94-0.96x, E 1.18-1.32x.
- rate: 1 call in 100 fails: **F** (`netty-084`). Gain over A 16-18x, B 17-18x, C 3.0-4.9x, D 1.03-1.23x, E 1.23-1.47x.
  - If the error must say which request failed: **D** (`seastar-096`). Gain over A 14-18x, B 15-18x, C 2.4-4.5x, E 1.17-1.29x.
- rate: half of the calls or more fail: **F** (`netty-084`). Gain over A 569-1897x, B 636-2000x, C 77-407x, D 0.91-1.45x, E 2.6-8.6x.
  - If the error must say which request failed: **D** (`seastar-096`). Gain over A 536-1648x, B 606-1739x, C 69-383x, E 2.2-7.8x.
- Anything else: **D** (`seastar-096`), the best over all measured cases without special needs. Gain over A 0.92-1648x.

## Notes

- See the path `results-that-are-mostly-ok` if the question is what a returned result looks like.
- If no call fails, A to D and F are equal; small differences come from the place of the code.
- B stores only the addresses of the calls; turning them into text costs about 13 microseconds.
- Not exactly the same result: within what the error can tell: F cannot name the request that failed.
