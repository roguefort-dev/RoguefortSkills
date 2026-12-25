# Version written as text

Problem: Append a version such as `1.26.4rc1` to a text that grows.

Search words: itoa, formatting, semver, digit

## Versions

- **A**: each number becomes a text; the texts are collected, joined and appended
- **B**: everything is formatted into one new text, which is appended
- **C** `netty-058` + `haproxy-070`: the formatter of the library writes each number straight into the target
- **D** `netty-058` + `haproxy-070` + `pebble-058`: the digits are appended to the bytes of the target; a number of one digit has a test of its own
- **E** `netty-058` + `haproxy-070` + `haproxy-099`: room for the longest version is reserved once; then two digits at a time are written from a table

## Go straight to

- size: small numbers as in an index: **E** (`netty-058` + `haproxy-070` + `haproxy-099`). Gain over A 3.5-3.6x, B 3.5x, C 2.8-2.9x, D 1.24-1.26x.
- size: numbers of all sizes, such as dates: **E** (`netty-058` + `haproxy-070` + `haproxy-099`). Gain over A 2.7x, B 2.6-2.7x, C 1.97-2.0x, D 1.11-1.12x.
- Anything else: **E** (`netty-058` + `haproxy-070` + `haproxy-099`), the best over all measured cases without special needs. Gain over A 2.7-3.6x.

## Notes

- See the path `version-texts-read` for the way back.
- The version with one reservation writes without checks: the room must hold the longest number for every part, and the suffix.
