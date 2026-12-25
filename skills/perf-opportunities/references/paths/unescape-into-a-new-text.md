# Unescape into a new text

Problem: Take the backslashes out of an escaped text and give the result as a new text.

Search words: json, memchr, in-place

## Versions

- **A**: the new text grows byte by byte
- **B**: room for the length of the source is reserved, then the bytes are appended one by one
- **C**: one pass counts the length, a second one writes it
- **D**: room for the length of the source, the bytes are stored without a test for room
- **E** `fmt-008`: the next backslash is searched with vectors, and everything before it is copied in one step
- **F** `simdjson-095`: 16 bytes are always copied; the place of the first backslash among them says how many count
- **G** `duckdb-084` + `fmt-008`: the escapes are counted with vectors, then the pieces between them are copied into a buffer of the exact size

## Go straight to

- size: about 10 bytes: **D**. Gain over A 1.30-1.81x, B 1.06-1.09x, C 1.20-1.41x, E 1.10-1.18x, F 1.03-1.11x, G 1.05-1.41x.
- size: 100 bytes or more; hits: no escape: **F** (`simdjson-095`). Gain over A 5.0-32x, B 2.0-24x, C 4.5-63x, D 1.36-9.5x, E 1.03-1.59x, G 0.98-1.61x.
- size: 100 bytes or more; hits: one escape in 40 bytes or more: **F** (`simdjson-095`). Gain over A 2.4-4.3x, B 1.53-3.9x, C 2.5-9.5x, D 1.14-2.6x, E 1.09-2.7x, G 1.59-3.6x.
- Anything else: **F** (`simdjson-095`), the best over all measured cases without special needs. Gain over A 1.19-32x.

## Notes

- See the path `plain-text-with-few-marks` if the backslashes are only dropped and line ends become spaces in the same pass.
- See the path `quote-a-name` for the other way, from the plain text to the quoted one.
- F needs 16 bytes more room than the source is long. B, D, E and F reserve as much as the source is long.
- Here an escape stands for the character after the backslash; a letter with a meaning of its own needs a look into a table at that place.
