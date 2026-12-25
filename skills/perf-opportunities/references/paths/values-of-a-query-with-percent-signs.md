# Values of a query with percent signs

Problem: Cut a query such as `a=x%20y&b=1+2` at the `&` and decode its values.

Search words: url decode, query string, parser, memchr

## Versions

- **A**: the next `&` is searched; then the value is read again and appended byte by byte, with branches for `%`, `+` and the kinds of hex digits
- **B** `curl-090`: the same with a table of 256 bytes for the hex digits
- **C** `curl-090` + `nginx-093`: the part in front of the first `%` or `+` is copied at once
- **D** `curl-090` + `nginx-093` + `redis-104`: the search for the `&` also remembers the first `%` or `+`
- **E** `sqlite-014` + `curl-090` + `nginx-093`: one loop: a table marks `%`, `+` and `&`; the bytes between two marks are copied at once
- **F** `sqlite-014` + `curl-090` + `nginx-093` + `haproxy-086`: the same, but the next mark is searched with words of 8 bytes
- **G** `envoy-011` + `curl-090`: the values are decoded over the query itself, with a place to read and a place to write. Not if the text of the query is still needed or may not be written to.

## Go straight to

- shape: nearly nothing is escaped: **F** (`sqlite-014` + `curl-090` + `nginx-093` + `haproxy-086`). Gain over A 3.7-7.2x, B 3.8-7.9x, C 2.9-5.3x, D 2.7-4.6x, E 1.59-1.98x, G 0.91-2.8x.
- shape: about 1 byte in 20 is escaped: **E** (`sqlite-014` + `curl-090` + `nginx-093`). Gain over A 1.36-1.70x, B 1.25-1.54x, C 1.26-1.54x, D 1.45-1.66x, F 0.92-0.94x, G 0.88-1.04x. Slower than G in "12 short values, 1 byte in 20 escaped" (compiled for plain x86-64).
- shape: 1 byte in 3 is escaped, as in text of another alphabet: **G** (`envoy-011` + `curl-090`). Gain over A 1.61-1.68x, B 1.34-1.36x, C 1.25-1.33x, D 1.42-1.49x, E 1.68-1.70x, F 1.50-1.53x.
  - If the text of the query is still needed or may not be written to: **B** (`curl-090`). Gain over A 1.20-1.24x, C 0.94-0.98x, D 1.06-1.10x, E 1.25-1.26x, F 1.12-1.13x.
- Anything else: **F** (`sqlite-014` + `curl-090` + `nginx-093` + `haproxy-086`), the best over all measured cases without special needs. Gain over A 1.07-7.2x.

## Notes

- See the path `names-written-in-title-case` if letters change in place and the length stays.
- See the path `unescape-into-a-new-text` if the escapes begin with a backslash.
- See the path `far-letters-behind-percent-signs` if the question is only whether a byte above 127 is in the text.
- A `%` without two hex digits stayed as it was in all versions. Check what your format wants.
- The time of the version that writes over the query contains one copy of the query.
