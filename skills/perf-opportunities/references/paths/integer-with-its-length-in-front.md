# Integer with its length in front

Problem: Write whole numbers as text with its length in front, as in "$3\r\n123\r\n".

Search words: redis, itoa, bulk string, digits

## Versions

- **A**: a format string
- **B**: a text of the number and a text of its length are made, then all parts are appended
- **C** `h2o-043`: the digits are written behind a gap, one by one, then the header is written into the gap
- **D** `h2o-043` + `folly-040`: the same, two digits at a time from a table
- **E** `h2o-043` + `luajit-072`: the same, digits from the front in groups of four
- **F** `h2o-043`: the same, digits by the function of the library
- **G** `duckdb-084`: the digits are counted first, then everything is written at its final place
- **H** `haproxy-099`: a small buffer is filled from right to left, digits, header and all, then appended once

## Go straight to

- size: any: **H** (`haproxy-099`). Gain over A 3.4-5.4x, B 5.2-9.2x, C 1.11-2.2x, D 1.01-1.21x, E 1.18-2.2x, F 2.0-2.7x, G 1.25-1.63x.

## Notes

- See the path `line-of-texts-and-numbers` if several texts and numbers make one line.
- See the path `reply-with-its-length-in-front` if many values stand behind one length.
