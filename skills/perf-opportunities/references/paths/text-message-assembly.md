# Text message assembly

Problem: Build a text message from a status line, header fields and a body, and send it.

Search words: http, writev, single buffer, format, string builder

## Versions

- **A**: a formatting routine makes a text for each line; the lines are joined and copied into the send buffer
- **B** `tigerbeetle-143`: the formatting routine writes each line straight into the send buffer
- **C** `envoy-150`: constant pieces, names and values are copied one after the other into the send buffer, and numbers are converted by a small loop
- **D** `envoy-150`: the same, but the size of the whole message is added up first, and no copy tests for room
- **E** `envoy-150` + `netty-162`: head as in C; the body stays where it is and is sent as a second part. Not if the send call takes only one buffer.

## Go straight to

- size: no body: **D** (`envoy-150`). Gain over A 6.0-6.9x, B 3.0-3.3x, C 0.95-1.08x, E 0.96-1.06x.
- size: a body of about 500 bytes: **D** (`envoy-150`). Gain over A 5.7-6.6x, B 2.7-3.2x, C 1.01-1.07x, E 0.79-1.03x. Slower than E in "3 fields, body of about 500 bytes" (compiled with AVX-512).
- size: a body of about 64 KB: **E** (`envoy-150` + `netty-162`). Gain over A 13-100x, B 6.7-53x, C 4.4-49x, D 4.3-49x.
  - If the send call takes only one buffer: **D** (`envoy-150`). Gain over A 2.0-3.1x, B 1.08-1.58x, C 1.00-1.04x.
- Anything else: **D** (`envoy-150`), the best over all measured cases without special needs. Gain over A 2.0-6.9x.

## Notes

- Measured with 3, 12 and 40 fields. With more fields the head is a larger part of the time and the body counts less.
- The send call itself was not timed. With E it gets two parts, and the body must stay unchanged until it has been sent.
