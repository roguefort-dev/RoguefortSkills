# Letters that a narrow code lacks

Problem: Write text in a code of 7 bits; characters outside of it become a question mark, an escape, or nothing.

Search words: ascii, encode, transcode, utf-8

## Versions

- **A**: for each character outside the registered handler is called and returns a new text
- **B** `curl-088`: usual characters are copied in runs, the handler is called for each other one
- **C** `cpython-022`: the handler is called once for a whole run of characters outside
- **D** `cpython-022`: a run of characters outside is handled in place, without a call, for the usual reactions
- **E** `cpython-022` + `curl-088`: the same, and usual characters are copied in runs
- **F** `simdutf-003`: a strict loop copies until something is wrong, the bad stretch is patched, and the loop starts again

## Go straight to

- hits: no characters outside, or about 1 in 100: **F** (`simdutf-003`). Gain over A 1.56-3.7x, B 0.88-3.4x, C 1.62-3.8x, D 1.61-2.3x, E 0.88-1.25x. Slower than B in "question mark, none outside, 50000" (compiled with AVX-512), E in "question mark, none outside, 50000" (compiled with AVX-512).
- hits: about 1 character in 10 outside, or more: **D** (`cpython-022`). Gain over A 0.85-151x, B 0.99-152x, C 0.92-15x, E 0.89-1.03x, F 0.94-1.18x. Slower than A in "left out, 10% outside, 50000" (compiled for plain x86-64), E in "question mark, 10% outside, 40" (compiled for plain x86-64).
- Anything else: **F** (`simdutf-003`), the best over all measured cases without special needs. Gain over A 0.73-150x. Slower than A in "left out, 10% outside, 50000" (compiled for plain x86-64).

## Notes

- See the path `wide-text-into-a-given-buffer` if the target is UTF-8, which has all letters.
- C is the same only if the answer of the handler for a run is made of its answers for the single characters.
