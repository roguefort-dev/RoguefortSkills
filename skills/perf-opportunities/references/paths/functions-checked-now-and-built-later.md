# Functions checked now and built later

Problem: Load a program text with many functions and translate those that are called.

Search words: lazy compilation, lazy initialization

## Versions

- **A**: everything is translated when the text is loaded
- **B** `v8-040`: all functions are checked at the start; a function is translated at its first call, and its inner functions are checked again
- **C** `v8-040` + `simdjson-023`: the same, but the check notes where inner functions end, so that they are passed over later
- **D** `sqlite-040`: no check; the ends of the functions are found by counting brackets, and a function is translated at its first call. Not if errors in functions that are never called must be reported at the start.

## Go straight to

- rate: about 3 functions in 100 are called: **D** (`sqlite-040`). Gain over A 4.1-5.3x, B 3.2-4.1x, C 3.3-4.0x.
  - If errors in functions that are never called must be reported at the start: **B** (`v8-040`). Gain over A 1.28-1.40x, C 0.99-1.01x.
- rate: about 30 functions in 100 are called: **D** (`sqlite-040`). Gain over A 2.0-3.2x, B 2.1-3.3x, C 2.1-2.4x.
  - If errors in functions that are never called must be reported at the start: **C** (`v8-040` + `simdjson-023`). Gain over A 0.99-1.36x, B 0.99-1.41x.
- rate: all functions are called: **A**. Gain over B 1.68-3.2x, C 1.60-1.70x, D 1.11-1.74x.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- In D brackets inside texts and comments must be passed over.
- The text must stay in memory as long as functions can still be translated.
