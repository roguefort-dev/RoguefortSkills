# Pack text to seven bits

Problem: Test whether a text is ASCII, and if so store each group of 8 characters in 7 bytes.

Search words: septet, gsm, pext

## Versions

- **A**: a loop tests the characters one by one, and a second loop puts their bits into the output one character at a time
- **B** `dragonfly-116`: the same test, then each output byte is made from two neighbouring characters
- **C** `dragonfly-116` + `meshopt-051` + `ffmpeg-171`: the test takes 8 bytes at a time, with a last word that overlaps; then three steps of masks and shifts close the gaps of a word. Not if up to 16 bytes behind the text and the output cannot be read and written.
- **D** `dragonfly-116` + `meshopt-051` + `simdjson-068`: the same steps in one pass: the top bits are collected while the text is converted, and tested at the end. Not if up to 16 bytes behind the text and the output cannot be read and written.
- **E** `dragonfly-116` + `ppsspp-186` + `simdjson-068`: one pass with the bit extract instruction for each word. Needs BMI2. Not if up to 16 bytes behind the text and the output cannot be read and written.
- **F** `dragonfly-116` + `simdjson-068`: one pass with 16 characters at a time: two multiply-and-add steps, a shift and a byte shuffle. Not if up to 16 bytes behind the text and the output cannot be read and written.

## Go straight to

- size: 8 to 64 characters: **E** (`dragonfly-116` + `ppsspp-186` + `simdjson-068`). Gain over A 3.0-7.4x, B 2.9-5.0x, C 1.47-2.4x, D 1.31-2.2x, F 1.15-1.41x.
  - On a processor without BMI2: **F** (`dragonfly-116` + `simdjson-068`). Gain over A 2.4-5.2x, B 2.3-3.6x, C 1.23-1.81x, D 1.06-1.56x.
    - If up to 16 bytes behind the text and the output cannot be read and written: **B** (`dragonfly-116`). Gain over A 1.04-1.47x.
- size: about 1,000 characters or more: **F** (`dragonfly-116` + `simdjson-068`). Gain over A 19-24x, B 8.4-20x, C 1.75-2.1x, D 1.54-1.76x, E 0.93-1.17x.
  - If up to 16 bytes behind the text and the output cannot be read and written: **B** (`dragonfly-116`). Gain over A 1.21-2.4x.
- Anything else: **B** (`dragonfly-116`), the best over all measured cases without special needs. Gain over A 1.04-2.4x.

## Notes

- See the path `unpack-text-from-seven-bits` for reading the text back.
- D, E and F have already written an output when they find that the text is not ASCII.
- On AMD processors before Zen 3 the bit extract instruction is slow. F needs SSSE3.
- Only ASCII texts were timed. For other texts A and B stop at the first wrong character, while D, E and F convert the whole text first.
