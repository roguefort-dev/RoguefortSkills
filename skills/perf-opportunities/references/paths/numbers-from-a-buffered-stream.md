# Numbers from a buffered stream

Problem: Read lists of decimal numbers from a buffered stream, and leave the bytes behind the list in the stream.

Search words: atoi, swar, istream

## Versions

- **A**: a call for each byte, which tests for an error and for the end of the buffer
- **B** `haproxy-163`: the digits of one number are read straight from the buffer, then the stream moves on once; the calls are used only if the number reaches the end of the buffer
- **C** `haproxy-163` + `envoy-137`: the buffer is looked at once for the whole list, and the stream moves on at the end of the list or of the buffer
- **D** `haproxy-163` + `envoy-137` + `simdjson-089`: the same, and eight digits at a time are converted as one 64-bit word
- **E** `haproxy-163` + `envoy-137` + `ffmpeg-272`: the same, but 8 bytes are loaded with one test and their digits are taken out of the register one by one

## Go straight to

- size: numbers of 1 to 3 digits: **C** (`haproxy-163` + `envoy-137`). Gain over A 1.56-2.2x, B 1.15-1.43x, D 1.09-1.26x, E 1.19-1.42x.
- size: numbers of 8 to 16 digits: **D** (`haproxy-163` + `envoy-137` + `simdjson-089`). Gain over A 1.94-3.1x, B 1.21-1.42x, C 1.10-1.28x, E 1.25-1.38x.
- Anything else: **C** (`haproxy-163` + `envoy-137`), the best over all measured cases without special needs. Gain over A 1.56-2.4x.

## Notes

- No version tests for numbers that are too large for 64 bits.
- Only A tests the error mark of the stream for each byte. The others must test it when they fill the buffer.
