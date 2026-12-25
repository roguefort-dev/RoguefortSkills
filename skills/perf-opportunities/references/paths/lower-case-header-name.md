# Lower case header name

Problem: Check a short name for illegal bytes and make it lower case.

Search words: validation, tolower, swar

## Versions

- **A**: a full test and conversion for each byte
- **B** `curl-090`: a table with 256 entries that gives the letter or "illegal"
- **C**: a loop for each class of bytes
- **D** `haproxy-086` + `capnp-035`: eight bytes in one word
- **E** `postgresql-125`: 16 bytes with a vector range test, rare bytes handled apart

## Go straight to

- shape: letters and hyphens, few other signs: **E** (`postgresql-125`). Gain over A 3.3-4.4x, B 1.93-3.4x, C 1.99-3.1x, D 1.86-2.2x.
- shape: many digits and rare signs: **B** (`curl-090`). Gain over A 1.37-2.1x, C 1.31-1.95x, D 1.44-1.72x, E 1.25-1.50x.
- Anything else: **E** (`postgresql-125`), the best over all measured cases without special needs. Gain over A 0.98-4.4x.

## Notes

- See the path `ascii-lowercase` if no byte is illegal.
- See the path `end-of-header-value` if the end of a value is looked for.
- D and E read past the end of the name and write the same bytes back: that memory must be readable and writable, and no other thread may change it.
- All versions stop at the first illegal byte: one must stand behind the name, such as the colon.
