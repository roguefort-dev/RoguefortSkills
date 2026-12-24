# Lower case header name

Problem: Check a short name for illegal bytes and make it lower case.

## Versions

- **A**: a full test and conversion for each byte
- **B** `curl-090`: a table with 256 entries that gives the letter or "illegal"
- **C**: a loop for each class of bytes
- **D** `haproxy-086` + `capnp-035`: eight bytes in one word
- **E** `postgresql-125`: 16 bytes with a vector range test, rare bytes handled apart

## Go straight to

- shape: letters and hyphens, few other signs: **E** (`postgresql-125`). Gain over A 3.0-4.4x, B 2.0-3.4x, C 2.1-3.1x, D 1.81-2.2x.
- shape: many digits and rare signs: **B** (`curl-090`). Gain over A 1.35-1.85x, C 1.31-1.70x, D 1.44-1.72x, E 1.23-1.49x.
- Anything else: **E** (`postgresql-125`), the best over all measured cases without special needs.

## Notes

- See the path `ascii-lowercase` if no byte is illegal.
- D and E read past the end of the name and write the same bytes back: that memory must be readable and writable, and no other thread may change it.
- All versions stop at the first illegal byte: one must stand behind the name, such as the colon.
