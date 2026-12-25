# Text handed on with escapes

Problem: Hand a text on in JSON form (quotes, backslashes and control characters with a backslash) to a caller that takes any buffer.

Search words: writer, stream

## Versions

- **A**: a new text is always written, byte by byte
- **B** `envoy-077`: the first special byte is searched; if there is none, the text itself is handed on, else a new text is made: search the next special byte, copy the piece before it, again and again
- **C** `envoy-077` + `simdjson-095`: the same search; if there is a special byte, the new text gets room for six times the length, and from there on 16 bytes are stored at once and tested. Takes more memory.

## Go straight to

- hits: none, or special bytes in 5% of the texts: **B** (`envoy-077`). Gain over A 1.66-32x, C 0.86-1.07x. Slower than C in "about 100000 bytes, 5% of the texts" (compiled for plain x86-64).
- hits: 1 special byte in 4: **C** (`envoy-077` + `simdjson-095`). Gain over A 1.41-3.4x, B 1.36-3.6x.
  - If memory is tight: **A**. Gain over B 0.96-1.15x.
- hits: 1 special byte in 40: **C** (`envoy-077` + `simdjson-095`). Gain over A 1.56-4.2x, B 1.08-1.49x.
  - If memory is tight: **B** (`envoy-077`). Gain over A 1.39-3.0x.
- Anything else: **B** (`envoy-077`), the best over all measured cases without special needs. Gain over A 0.87-32x. Slower than A in "about 40 bytes, one in 4 bytes" (compiled with AVX-512).

## Notes

- See the path `text-written-with-escapes` if the text goes into an output buffer in any case.
- See the path `text-for-a-page-mostly-clean` if the text goes into a page of HTML.
- The caller must be able to take the old text or a new one, and the old one must live long enough.
- Measured with texts of 8 bytes to 100,000 bytes.
