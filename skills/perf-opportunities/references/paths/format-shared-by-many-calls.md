# Format shared by many calls

Problem: Write many numbers with a parsed format that is kept, when the width may come from the call.

Search words: format string, printf

## Versions

- **A**: each call copies the format, sets the width and hands on the copy
- **B** `fmt-012`: the format is copied only if it takes its width from the call
- **C** `fmt-012` + `fmt-013`: a test for "no format at all" leads to a function without one; else copied only if needed
- **D**: the width travels beside the shared format as an argument of the writer; nothing is copied

## Go straight to

- use: calls without a format: **C** (`fmt-012` + `fmt-013`). Gain over A 1.22-1.84x, B 1.21-1.57x, D 1.23-1.64x.
- size: a format of 32 bytes; use: calls with a format, or a mixture: **A**. Gain over B 0.91-1.00x, C 0.93-1.03x, D 0.92-0.99x.
- size: a format of 288 bytes; use: few or no widths from the call: **B** (`fmt-012`). Gain over A 1.05-1.24x, C 0.95-1.04x, D 0.98-1.04x.
- size: a format of 288 bytes; use: all widths from the call: **D**. Gain over A 1.07-1.21x, B 1.06-1.21x, C 1.08-1.19x.
- Anything else: **D**, the best over all measured cases without special needs. Gain over A 0.94-1.27x.

## Notes

- The writer must treat the shared format as read-only. D needs a writer whose arguments can be changed.
- The two functions of C must give the same text for a format in which nothing is set: test it.
