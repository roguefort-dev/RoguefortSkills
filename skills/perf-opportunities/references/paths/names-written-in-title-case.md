# Names written in title case

Problem: Bring short ASCII names to the form Content-Type in place: upper case at the start and after a dash, else lower case.

Search words: canonical, title case, swar

## Versions

- **A**: byte by byte, with branches for the case and for the dash
- **B** `curl-090`: two tables with the finished byte; the byte before chooses the table
- **C** `curl-090`: two tables, and a loop for each part of the name between two dashes
- **D** `fasthttp-047` + `haproxy-086`: 8 bytes in a word, dashes found by arithmetic and shifted by one byte; the tail is copied into a word filled up with zeros
- **E** `fasthttp-047`: the same, but the tail is read with two loads that overlap, without a copy
- **F** `fasthttp-047`: 16 bytes in a vector first, then 8 in a word

## Go straight to

- size: any: **E** (`fasthttp-047`). Gain over A 1.90-6.7x, B 1.84-1.92x, C 1.04-1.38x, D 2.3-2.4x, F 2.2-2.3x.

## Notes

- See the path `lower-case-header-name` if all letters become lower case and illegal bytes must be found.
- See the path `ascii-lowercase` if only the case changes and dashes mean nothing.
- See the path `values-of-a-query-with-percent-signs` if percent signs are decoded and the text gets shorter.
