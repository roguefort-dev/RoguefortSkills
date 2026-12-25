# Short strings out of json

Problem: Decode strings from a JSON text into string objects that hold short texts inside themselves.

Search words: unescape, small string, two pass, memcpy

## Versions

- **A**: the text is decoded into a scratch area and then copied into the string
- **B** `simdjson-100`: 24 bytes are loaded; if the closing quote is among them and no backslash is before it, they are written straight into the string, else the slow way

## Go straight to

- size: short strings without escapes: **B** (`simdjson-100`). Gain over A 4.1-4.2x.
- size: about 1 string in 5 is long: **B** (`simdjson-100`). Gain over A 1.59-1.61x.
- Anything else: **B** (`simdjson-100`), the best over all measured cases without special needs. Gain over A 1.59-4.2x.

## Notes

- See the path `structure-of-json-text` if the brackets, commas and colons are wanted.
- B reads 24 bytes from the start of each string, so there must be readable bytes behind the input. Bytes behind the text stay in the string object; do not compare or hash them.
