# Lower case header name

Problem: Check a short name for illegal bytes and make it lower case.

## Versions

- **A**: a full test and conversion for each byte
- **B** `curl-090`: a table with 256 entries that gives the letter or "illegal"
- **C**: a loop for each class of bytes
- **D** `haproxy-086` + `capnp-035`: eight bytes in one word
- **E** `postgresql-125`: 16 bytes with a vector range test, rare bytes handled apart

## Go straight to

- usual names: **E** (`postgresql-125`). Faster than A 3.0-4.4x, B 2.0-3.4x, C 2.1-3.2x, D 1.81-2.2x.
- many digits and rare signs: **B** (`curl-090`). Faster than A 1.35-1.85x, C 1.31-1.7x, D 1.44-1.72x, E 1.23-1.49x.
