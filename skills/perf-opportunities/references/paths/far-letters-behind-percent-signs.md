# Far letters behind percent signs

Problem: Tell whether an address in percent notation holds a byte above 127, as it stands or behind a percent sign.

Search words: url, percent-encoding, ascii, unescape

## Versions

- **A**: the address is decoded into a new buffer, then the buffer is searched
- **B** `haproxy-066`: the same in one buffer that is kept and not cleared
- **C** `jpegturbo-006`: the address is read as it is, byte by byte; behind a percent sign the two digits are worked out with comparisons
- **D** `jpegturbo-006` + `simdjson-089`: the same, but the digits come from a table with 256 entries
- **E** `simdjson-067`: 32 bytes at a time: a test for bytes above 127, then a mask with a bit for each percent sign, of which only the digits are looked at
- **F** `postgresql-125`: a vector search jumps from one percent sign to the next; the piece between is tested for bytes above 127

## Go straight to

- size: any: **E** (`simdjson-067`). Gain over A 2.9-462x, B 2.3-464x, C 1.15-9.4x, D 0.87-14x, F 1.27-7.9x. Slower than D in "200 to 4,000 bytes, 1 letter in 4 encoded, another script" (compiled for plain x86-64).

## Notes

- See the path `file-name-from-an-address` if the name itself is wanted as text.
- A sign without two hex digits stays as it is in all versions. A decoder with other rules for broken signs needs the same rules in the scan.
