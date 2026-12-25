# Inputs converted for several uses

Problem: Operations read inputs that are stored in a compact form and must be widened first; several operations can read the same input.

Search words: dequantize, half float, scratch buffer, memo

## Versions

- **A**: each operation converts its input into a shared scratch buffer
- **B** `duckdb-094`: the same, but nothing is done if the scratch buffer already holds this input
- **C** `ffx-012`: each input gets a buffer of its own, filled at the first use. Takes more memory.
- **D** `cpython-035`: converted while computing at the first use, into a buffer of its own at the second. Takes more memory.
- **E** `ffx-012`: the number of uses is known: converted into a buffer of its own if there are several, else while computing. Takes more memory.
- **F** `duckstation-003`: never stored: each operation converts the numbers while it computes

## Go straight to

- shape: the conversion is one instruction, such as 16-bit floats: **F** (`duckstation-003`). Gain over A 1.65-2.6x, B 1.14-2.6x, C 1.15-2.6x, D 1.01-1.74x, E 1.01-1.95x.
- shape: the conversion is dear, such as sums of differences; use: one use: **A**. Gain over B 1.00x, C 1.00x, D 0.92-1.00x, E 0.92-1.00x, F 0.92-1.00x.
- shape: the conversion is dear; use: several uses, one right after the other: **B** (`duckdb-094`). Gain over A 1.76-6.0x, C 0.81-1.01x, D 1.32-1.88x, E 0.80-1.01x, F 1.63-6.3x. Slower than C in "4 KB, differences, 8 uses in a row" (compiled for plain x86-64), E in "4 KB, differences, 8 uses in a row" (compiled for plain x86-64).
- shape: the conversion is dear; use: several uses, with other inputs between: **E** (`ffx-012`). Gain over A 1.73-5.4x, B 1.74-5.4x, C 0.99-1.01x, D 1.39-1.97x, F 1.60-5.4x.
  - If memory is tight: **A**. Gain over B 0.99-1.01x, F 0.92-1.07x.
- Anything else: **B** (`duckdb-094`), the best over all measured cases without special needs. Gain over A 0.77-6.0x. Slower than A in "4 KB, 16-bit floats, 8 uses in turn with others" (compiled with AVX-512).

## Notes

- If an input already has the wide form, let the operation read it where it stands (`jpegturbo-064`); a copy into the scratch buffer is lost time.
- In B every other writer of the scratch buffer must clear the note, and so must a change of the input in place. In C to E a change of the input makes its buffer invalid.
