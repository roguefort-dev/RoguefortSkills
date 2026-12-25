# Byte that takes a marker behind it

Problem: Copy bytes to an output in which a zero must follow each byte 255.

Search words: byte stuffing, escaping, jpeg, bit writer

## Versions

- **A**: each byte is stored and tested
- **B** `highway-028`: byte and zero are always written, the position moves by one or two. Not if the output has no free bytes behind the last one: up to 32 more are written.
- **C** `highway-028` + `jpegturbo-032`: 8 bytes are tested as one word and stored in one piece; a word with a 255 goes through the loop that always writes both. Not if the output has no free bytes behind the last one: up to 32 more are written.
- **D** `jpegturbo-032`: the same, but a word with a 255 goes through the loop with a test. Not if the output has no free bytes behind the last one: up to 32 more are written.
- **E** `simdjson-095`: 32 bytes are always copied; at the first 255 the zero is put in and the copy goes on behind it. Not if the output has no free bytes behind the last one: up to 32 more are written. Needs AVX2.
- **F** `simdjson-044`: 8 bytes are spread by a shuffle from a table if one of them is 255; more take the loop. Not if the output has no free bytes behind the last one: up to 32 more are written. Needs AVX2.

## Go straight to

- hits: no 255, or about one in 256 bytes: **E** (`simdjson-095`). Gain over A 2.1-19x, B 2.7-22x, C 1.08-3.5x, D 1.10-3.2x, F 1.38-6.0x.
  - If the output has no free bytes behind the last one: up to 32 more are written: **A**.
- hits: one 255 in about 40 bytes: **C** (`highway-028` + `jpegturbo-032`). Gain over A 1.20-1.81x, B 0.97-1.58x, D 1.04-1.35x, E 0.84-1.28x, F 1.02-1.27x. Slower than E in "one in 40, pieces of 65536 bytes: ns per byte" (compiled with AVX-512).
  - If the output has no free bytes behind the last one: up to 32 more are written: **A**.
- hits: one 255 in about 6 bytes: **B** (`highway-028`). Gain over A 2.8-3.4x, C 1.34-2.0x, D 2.7-3.4x, E 1.44-1.83x, F 2.1-3.0x.
  - If the output has no free bytes behind the last one: up to 32 more are written: **A**.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- B writes only one byte behind the end, the others whole words or vectors.
