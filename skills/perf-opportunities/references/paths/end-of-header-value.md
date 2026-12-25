# End of header value

Problem: Find the end of a header value and refuse control characters in it.

Search words: http, crlf, swar, validation

## Versions

- **A**: one pass finds the line break, a second pass tests the bytes
- **B**: the same two passes with the search of the library
- **C**: one pass does both
- **D** `haproxy-087`: a line break is written behind the text, so the loop needs no test for the end
- **E** `haproxy-086` + `haproxy-087`: four bytes at a time in a register, the rest byte by byte
- **F** `haproxy-086` + `haproxy-087`: the same with eight bytes
- **G** `haproxy-086` + `haproxy-087`: eight bytes; the place is taken from the lowest mark in the word
- **H** `postgresql-125` + `haproxy-087`: 16 bytes at a time

## Go straight to

- size: any: **H** (`postgresql-125` + `haproxy-087`). Gain over A 2.2-30x, B 2.3-17x, C 1.73-13x, D 1.49-8.7x, E 1.38-4.6x, F 1.28-3.9x, G 0.78-1.92x. Slower than G in "1 to 100 bytes, 8192 KB of text, ns per value" (compiled with AVX-512).

## Notes

- See the path `lower-case-header-name` if the letters of a name are made small.
- See the path `text-without-forbidden-bytes` if the end of the text is known.
- See the path `text-written-with-escapes` if the text is written out with escapes.
- D to H write a line break behind the text and read up to 16 bytes behind it, so the buffer must be writable and long enough.
- All versions here refuse a tab too and let the byte 127 pass. HTTP allows a tab in a value and forbids the byte 127, so add both tests if you need them.
