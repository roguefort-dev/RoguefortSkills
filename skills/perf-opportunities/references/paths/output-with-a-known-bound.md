# Output with a known bound

Problem: Encode bytes into a new buffer, when the output can have at most twice the size of the input.

Search words: upper bound, escape, worst case

## Versions

- **A**: before each item the room is tested, and the buffer grows if it is too small
- **B** `simdjson-020`: stretches without a mark are appended in one piece
- **C**: one append of the library for each byte
- **D**: a buffer for the worst case, cleared by a pass, then written without tests
- **E**: a buffer for the worst case that the allocator hands out as zeros, then written without tests
- **F** `ffmpeg-269` + `haproxy-066` + `ppsspp-196`: a buffer for the worst case that is not cleared, written without tests
- **G** `libdeflate-079`: a first pass counts the exact size, a second one writes without tests
- **H** `simdutf-006`: the input is cut into parts that fit in the free room even in the worst case; between the parts the buffer may grow
- **I** `ffmpeg-269` + `flycast-169`: one buffer for the worst case is kept for all calls and written without tests. Not if each output must stay while the next one is made.

## Go straight to

- use: time counts; size: about 100 bytes: **I** (`ffmpeg-269` + `flycast-169`). Gain over A 1.95-6.0x, B 2.2-4.3x, C 2.0-5.3x, D 1.10-1.72x, E 1.09-1.77x, F 1.09-1.58x, G 1.13-2.3x, H 1.34-1.62x.
  - If each output must stay while the next one is made: **D**. Gain over A 1.77-3.5x, B 2.0-2.6x, C 1.82-3.1x, E 0.98-1.05x, F 0.91-1.03x, G 1.03-1.51x, H 0.94-1.24x.
- use: time counts; size: 4 KB to 64 KB: **H** (`simdutf-006`). Gain over A 1.11-3.3x, B 0.95-1.86x, C 1.20-2.8x, D 0.98-1.26x, E 0.95-1.31x, F 0.97-1.12x, G 1.01-1.89x, I 0.96-1.09x.
- use: time counts; size: several MB: **I** (`ffmpeg-269` + `flycast-169`). Gain over A 1.27-3.9x, B 1.33-1.82x, C 1.34-3.5x, D 1.08-1.76x, E 1.00-1.41x, F 1.02-1.29x, G 1.05-2.1x, H 1.09-1.17x.
  - If each output must stay while the next one is made: **H** (`simdutf-006`). Gain over A 1.14-3.4x, B 1.14-1.58x, C 1.20-3.1x, D 0.99-1.53x, E 0.90-1.22x, F 0.94-1.11x, G 0.97-1.76x. Slower than E in "4 MB, half marked, ns per byte" (compiled for plain x86-64).
- use: the room that stays in use counts (fewest bytes per byte): **G** (`libdeflate-079`). Gain over A 1.22-1.98x, B 1.00-1.88x, C 1.22-1.98x, D 1.29-1.98x, E 1.29-1.98x, F 1.29-1.98x, H 1.06-1.86x, I 1.29-1.98x.
- Anything else: **H** (`simdutf-006`), the best over all measured cases without special needs. Gain over A 1.11-3.7x.

## Notes

- See the path `output-of-unknown-length` if there is no useful upper bound.
- The bound must hold for every input, or writing without tests goes past the end.
